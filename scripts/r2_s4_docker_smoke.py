"""Explicitly authorized CPU Docker fixture candidate; never pulls or runs Gemma.

The deterministic ADK controller validates Docker/tool orchestration only.
It is not scorer certification or genuine Gemma policy-recovery evidence.
"""
from __future__ import annotations
import argparse
import asyncio
import json
import re
import sys
import tempfile
import traceback
from pathlib import Path
from r2_s2_agent import DockerLease, EXPECTED_MODEL, IMAGE_ID, Trajectory, async_tool_bindings, clean_data, drive_session, require
from r2_s3_e2e import BROKEN, FIXED, TESTS, TEST_COMMAND, ISSUE, E2ELimits, deterministic_model, digest, final_after_patch, validate_patch, verify_e2e_trajectory
from sprint7_runtime_smoke import extract_b0_archive, validate_b0_archive


def validate_config(config: dict) -> None:
    require(isinstance(config, dict) and set(config) == {'execution_authorized', 'image_id', 'image_provenance', 'b0_archive'},
            'Unexpected Docker execution config')
    require(config['execution_authorized'] is True, 'Docker fixture execution is not authorized')
    require(isinstance(config['image_id'], str) and bool(IMAGE_ID.fullmatch(config['image_id'])), 'Reviewed local image ID required')
    provenance = config['image_provenance']
    require(isinstance(provenance, dict) and set(provenance) == {'source', 'immutable_reference', 'owner_approved'}
            and provenance['owner_approved'] is True and isinstance(provenance['source'], str)
            and bool(provenance['source'].strip()) and isinstance(provenance['immutable_reference'], str)
            and re.fullmatch(r'(?:[^\s@]+@)?sha256:[a-f0-9]{64}', provenance['immutable_reference']),
            'Owner-reviewed immutable image provenance required')
    require(isinstance(config['b0_archive'], str), 'Frozen B0 archive path required')


async def run_fixture(config: dict, evidence: Path) -> dict:
    validate_config(config)  # Must precede SDK imports, filesystem writes and API calls.
    require(sys.platform == 'linux', 'Official harness workspace paths require a Linux Python host')
    archive = Path(config['b0_archive']); validate_b0_archive(archive)
    trace = Trajectory(evidence, E2ELimits())
    result = {'status': 'FAIL', 'model': 'DETERMINISTIC_ADK_FIXTURE_NOT_GEMMA',
        'DOCKER_SANDBOX_VERIFIED': 'NOT_VERIFIED', 'SCORER_COMPATIBILITY_VERIFIED': 'NOT_VERIFIED',
        'POLICY_DENIAL_RECOVERY_VERIFIED': 'NOT_VERIFIED', 'retry_count': 0, 'container_ids': [], 'cleanup': []}
    leases = []
    with tempfile.TemporaryDirectory(prefix='r2-s4-docker-fixture-') as temporary:
        owned = Path(temporary).resolve()
        try:
            from adk_submission import ModelRegistry, compile_submission
            from swegemma.budget import EvaluationBudget
            from swegemma.config import build_submission_limits
            from swegemma.context import SwegemmaContext
            lease = DockerLease(config['image_id']); leases.append(lease)
            result['agent_container'] = await asyncio.to_thread(lease.start)
            result['container_ids'].append(lease.container_id)
            # Persist ownership before commands; no host bind mounts or Git calls.
            (evidence/'container_ids.json').write_text(json.dumps(result['container_ids']), encoding='utf-8')
            for name, content in [('calculator.py', BROKEN), ('test_calculator.py', TESTS)]:
                p = owned/name; p.write_text(content, encoding='utf-8', newline='\n')
                await asyncio.to_thread(lease.manager.copy_to, lease.container_id, p, '/workspace/'+name)

            async def command(target, text, expected):
                response = await asyncio.to_thread(target.manager.exec, target.container_id, text, timeout=10)
                record = {'command': text, 'exit_code': response.exit_code, 'stdout': response.stdout, 'stderr': response.stderr}
                trace.record('fixed_fixture_command', record)
                require(response.exit_code == expected, 'Trusted Docker fixture command failed: '+text)
                return record

            result['baseline_tests'] = await command(lease, TEST_COMMAND, 1)
            require('FAILED (failures=2)' in result['baseline_tests']['stderr'], 'Expected baseline failures missing')
            for text in ['git init', 'git add -- calculator.py test_calculator.py',
                'git -c user.name=Fixture -c user.email=fixture@local -c commit.gpgsign=false commit -m trusted-fixture-baseline',
                'git tag _swegemma_baseline']:
                await command(lease, text, 0)
            context = SwegemmaContext(docker_manager=lease.manager, container_id=lease.container_id,
                problem_statement=ISSUE['problem_statement'], hints_text=ISSUE['hints_text'], task_id=ISSUE['task_id'],
                repo=ISSUE['repo'], max_exec_seconds=10, budget=EvaluationBudget(time_minutes=3, tool_calls=6, turns=6))
            extract_b0_archive(archive, owned/'b0')
            registry = ModelRegistry(); registry.register(EXPECTED_MODEL, deterministic_model())
            limits, generation = build_submission_limits()
            generation.defaults = {**generation.defaults, 'max_output_tokens': 512,
                'thinking_config': {'thinking_budget': 128, 'include_thoughts': True}}
            agent = compile_submission(owned/'b0', tool_registry=async_tool_bindings(context.create_tools()),
                model_registry=registry, limits=limits, generation_constraints=generation)
            result['agent'] = await drive_session(agent, context, ISSUE, trace, lease.verify, E2ELimits(),
                completion_check=lambda event: final_after_patch(context, event))
            require(context.patch_submitted and result['agent']['status'] == 'TOOL_ROUND_TRIP_OBSERVED', 'Docker fixture tool loop incomplete')
            result['correlation'] = verify_e2e_trajectory(evidence)
            patch = context.submitted_patch; validate_patch(patch)
            (evidence/'repair.patch').write_text(patch, encoding='utf-8', newline='\n')
            result['patch_sha256'] = digest(patch.encode())
            result['modified_source'] = await command(lease, 'cat /workspace/calculator.py', 0)
            require(result['modified_source']['stdout'].encode() == FIXED.encode(), 'Unexpected modified source')
            require((await command(lease, 'cat /workspace/test_calculator.py', 0))['stdout'] == TESTS, 'Protected tests changed')
            # Fresh Docker container, not another directory in the first container.
            pristine = DockerLease(config['image_id']); leases.append(pristine)
            result['pristine_container'] = await asyncio.to_thread(pristine.start)
            require(pristine.container_id != lease.container_id, 'Verification container was reused')
            result['container_ids'].append(pristine.container_id)
            (evidence/'container_ids.json').write_text(json.dumps(result['container_ids']), encoding='utf-8')
            for name in ('calculator.py', 'test_calculator.py'):
                await asyncio.to_thread(pristine.manager.copy_to, pristine.container_id, owned/name, '/workspace/'+name)
            await asyncio.to_thread(pristine.manager.copy_to, pristine.container_id, evidence/'repair.patch', '/tmp/repair.patch')
            result['patch_check'] = await command(pristine, 'git apply --check --whitespace=error-all /tmp/repair.patch', 0)
            result['patch_apply'] = await command(pristine, 'git apply --whitespace=error-all /tmp/repair.patch', 0)
            result['pristine_tests'] = await command(pristine, TEST_COMMAND, 0)
            require('Ran 3 tests' in result['pristine_tests']['stderr'], 'Pristine tests not observed')
            result['status'] = 'TRUSTED_DOCKER_E2E_FIXTURE_PASS'
        except Exception as exc:
            result.update(error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
        finally:
            for lease in reversed(leases):
                identity = lease.container_id
                try:
                    await asyncio.to_thread(lease.close)
                    result['cleanup'].append({'container_id': identity, 'status': 'PASS'})
                except Exception:
                    result.update(status='FAIL_CLEANUP')
                    result['cleanup'].append({'container_id': identity, 'status': 'FAIL', 'traceback': traceback.format_exc()})
    if result['status'] == 'TRUSTED_DOCKER_E2E_FIXTURE_PASS': result['DOCKER_SANDBOX_VERIFIED'] = 'PASS_TRUSTED_FIXTURE_SCOPE'
    with (evidence/'DOCKER_FIXTURE_RESULT.json').open('x', encoding='utf-8') as handle:
        json.dump(clean_data(result), handle, indent=2, allow_nan=False); handle.write('\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--evidence-dir', required=True, type=Path)
    args = parser.parse_args()
    result = asyncio.run(run_fixture(json.loads(args.config.read_text(encoding='utf-8')), args.evidence_dir))
    print(result['status'])
    raise SystemExit(0 if result['status'] == 'TRUSTED_DOCKER_E2E_FIXTURE_PASS' else 1)
