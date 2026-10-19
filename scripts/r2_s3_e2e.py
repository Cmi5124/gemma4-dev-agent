"""Bounded trusted synthetic E2E; local fixture tools are not official sandboxes.

The actual ADK/compiler/session driver is shared with Gate B. Local file/test/diff
operations execute for real, without Docker, network, Git staging or commits.
The separate Linux entry uses the real official tools and requires explicit
authorization for its disposable fixture's baseline/index operations.
"""
from __future__ import annotations

import ast
import asyncio
import hashlib
import functools
import inspect
import json
import os
import subprocess
import sys
import tempfile
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from r2_s2_agent import (EXPECTED_MODEL, EXPECTED_TOOLS, MODEL_PATH, SmokeLimits, Trajectory,
    async_tool_bindings, clean_data, drive_session, local_model, require, validate_endpoint)
from sprint7_runtime_smoke import extract_b0_archive, validate_b0_archive

BROKEN = 'def add(a, b):\n    return a - b\n'
FIXED = 'def add(a, b):\n    return a + b\n'
TESTS = '''import unittest
from calculator import add

class AdditionTests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(add(5, 2), 7)
    def test_zero(self):
        self.assertEqual(add(0, 0), 0)
    def test_negative(self):
        self.assertEqual(add(-2, -3), -5)
'''
TEST_COMMAND = 'python3 -B -S -m unittest -v test_calculator'
POLICY_GUIDANCE = ('run_command permits only the exact approved test command: ' + TEST_COMMAND + '. '
    'General shell exploration is forbidden. Inspect files with read_file and edit only calculator.py '
    'with edit_file or write_file; tests are read-only. A POLICY_DENIED result means the command did '
    'not execute. Do not repeat it; choose an authorized tool instead, within the remaining call budget.')
ISSUE = {'task_id': 'r2_s3_trusted_addition', 'repo': 'local/trusted-addition',
    'problem_statement': 'Fix add(a, b) in calculator.py so it returns the sum for positive, zero and negative inputs. '
        'Read the file, edit only calculator.py, run ' + TEST_COMMAND + ', then submit_patch and report completion.',
    'hints_text': 'This is a trusted synthetic two-file repository. Do not change tests, install anything, use network or run other commands. '
        + POLICY_GUIDANCE}


@dataclass(frozen=True)
class E2ELimits(SmokeLimits):
    session_seconds: float = 180
    model_calls: int = 6
    tool_calls: int = 6
    max_events: int = 200
    max_trace_bytes: int = 4_194_304

    def __post_init__(self) -> None:
        require(type(self.session_seconds) in (int, float) and 0 < self.session_seconds <= 180, 'Invalid E2E session limit')
        for name, maximum in [('model_calls', 6), ('tool_calls', 6), ('max_events', 200), ('max_trace_bytes', 4_194_304)]:
            require(type(getattr(self, name)) is int and 0 < getattr(self, name) <= maximum, 'Invalid E2E limit: ' + name)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def command_policy_denial(command: str) -> dict | None:
    """Return denial as data only for a well-formed, forbidden command."""
    require(isinstance(command, str) and '\x00' not in command and len(command) <= 4096,
            'Invalid trusted command argument')
    if command == TEST_COMMAND:
        return None
    return {'status': 'error', 'error_type': 'POLICY_DENIED', 'executed': False,
        'recoverable': True, 'message': POLICY_GUIDANCE}


def canonical_fixture_directory(directory: Path, owned_root: Path) -> Path:
    """Validate an existing fixture cwd before any command or write."""
    require(not owned_root.is_symlink() and not directory.is_symlink(), 'Fixture root/cwd symlink rejected')
    root = owned_root.resolve(strict=True)
    resolved = directory.resolve(strict=True)
    require(root.is_dir() and resolved.is_dir() and resolved != root and resolved.is_relative_to(root),
            'Fixture cwd must be a canonical directory strictly inside the owned temporary root')
    return resolved


def preserve_modified_files(workspace: Path, owned_root: Path, evidence_dir: Path) -> dict:
    workspace = canonical_fixture_directory(workspace, owned_root)
    require(not (workspace/'calculator.py').is_symlink(), 'Modified source symlink rejected')
    payload = (workspace/'calculator.py').read_bytes()
    validate_source(payload.decode('utf-8'))
    target = evidence_dir/'actual-modified-files'; target.mkdir(exist_ok=False)
    (target/'calculator.py').write_bytes(payload)
    return {'calculator.py': {'path': 'actual-modified-files/calculator.py', 'sha256': digest(payload), 'size_bytes': len(payload)}}


def run_process(arguments: list[str], cwd: Path, *, timeout: float = 10) -> dict[str, Any]:
    """Fixed trusted commands only; no caller-provided shell or inherited secrets."""
    environment = {key: os.environ[key] for key in ('SYSTEMROOT', 'WINDIR', 'PATH', 'TEMP', 'TMP') if key in os.environ}
    environment.update(PYTHONNOUSERSITE='1', PYTHONDONTWRITEBYTECODE='1', GIT_CONFIG_NOSYSTEM='1',
        GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    started = time.monotonic()
    try:
        response = subprocess.run(arguments, cwd=cwd, env=environment, capture_output=True,
            text=True, encoding='utf-8', errors='replace', timeout=timeout, shell=False)
        result = {'returncode': response.returncode, 'stdout': response.stdout[:16000], 'stderr': response.stderr[:16000], 'timed_out': False}
    except subprocess.TimeoutExpired as exc:
        def text(value): return value.decode('utf-8', errors='replace') if isinstance(value, bytes) else value or ''
        result = {'returncode': None, 'stdout': text(exc.stdout)[:16000], 'stderr': text(exc.stderr)[:16000], 'timed_out': True}
    return {**result, 'duration_seconds': round(time.monotonic()-started, 3), 'argv': arguments}


def validate_source(content: str) -> None:
    require(isinstance(content, str) and len(content) <= 4096, 'Invalid fixture source')
    tree = ast.dump(ast.parse(content), include_attributes=False)
    require(tree in (ast.dump(ast.parse(BROKEN)), ast.dump(ast.parse(FIXED))),
            'Trusted fixture permits only the original add function or its arithmetic repair')


def validate_patch(patch: str) -> None:
    require(isinstance(patch, str) and 0 < len(patch) <= 16384 and '\x00' not in patch, 'Invalid patch size/content')
    lines = patch.splitlines()
    require([line for line in lines if line.startswith('diff --git ')] == ['diff --git a/calculator.py b/calculator.py'], 'Patch scope mismatch')
    require([line for line in lines if line.startswith('--- ')] == ['--- a/calculator.py']
        and [line for line in lines if line.startswith('+++ ')] == ['+++ b/calculator.py'], 'Patch paths mismatch')
    require('-    return a - b' in lines and '+    return a + b' in lines, 'Required arithmetic repair missing')
    require(not any(line.startswith(('GIT binary patch', 'new file', 'deleted file', 'rename ', 'old mode', 'new mode')) for line in lines),
            'Non-text or structural patch changes rejected')


class LocalFixtureRepository:
    """Actual trusted file/command fixture adapter, explicitly not official Docker."""

    def __init__(self, owned_root: Path):
        self.root = owned_root.resolve(strict=True)
        self.baseline = self.root/'a'; self.workspace = self.root/'b'
        for directory in (self.baseline, self.workspace):
            directory.mkdir()
            (directory/'calculator.py').write_text(BROKEN, encoding='utf-8', newline='\n')
            (directory/'test_calculator.py').write_text(TESTS, encoding='utf-8', newline='\n')
        self.patch_submitted = False
        self.submitted_patch = None
        self.test_runs: list[dict] = []

    def verify(self) -> None:
        for directory in (self.baseline, self.workspace):
            require(not directory.is_symlink() and directory.resolve().is_relative_to(self.root), 'Workspace escaped owned root')
            require({p.name for p in directory.iterdir()} == {'calculator.py', 'test_calculator.py'}, 'Unexpected fixture file')
            for path in directory.iterdir():
                require(path.is_file() and not path.is_symlink(), 'Symlink/non-file fixture rejected')
            require((directory/'test_calculator.py').read_bytes() == TESTS.encode(), 'Protected tests changed')
        require((self.baseline/'calculator.py').read_bytes() == BROKEN.encode(), 'Baseline source changed')
        validate_source((self.workspace/'calculator.py').read_text(encoding='utf-8'))

    def path(self, filepath: str, *, write: bool = False) -> Path:
        self.verify()
        allowed = ('calculator.py',) if write else ('calculator.py', 'test_calculator.py')
        require(filepath in allowed, 'Only exact trusted fixture paths allowed; tests are read-only')
        return self.workspace/filepath

    def tests(self, directory: Path | None = None) -> dict:
        self.verify()
        result = run_process([sys.executable, '-B', '-S', '-m', 'unittest', '-v', 'test_calculator'], directory or self.workspace)
        self.test_runs.append(result)
        return result

    def tools(self) -> dict:
        def read_file(filepath: str, start_line: int | None = None, end_line: int | None = None) -> dict:
            """Read a trusted fixture file. Local adapter, not official sandbox execution."""
            lines = self.path(filepath).read_text(encoding='utf-8').splitlines()
            start = start_line if start_line is not None else 1; end = end_line if end_line is not None else len(lines)
            require(type(start) is int and type(end) is int and 1 <= start <= end <= len(lines), 'Invalid fixture line range')
            return {'status': 'ok', 'filepath': filepath, 'content': '\n'.join(lines[start-1:end]), 'start_line': start,
                'end_line': end, 'total_lines': len(lines), 'is_truncated': False}

        def write_file(filepath: str, content: str) -> dict:
            """Write only the trusted arithmetic function; protected tests stay immutable."""
            path = self.path(filepath, write=True); validate_source(content)
            path.write_text(content, encoding='utf-8', newline='\n')
            return {'status': 'ok', 'filepath': filepath, 'size': len(content)}

        def edit_file(filepath: str, old_string: str, new_string: str, allow_multiple: bool = False) -> dict:
            """Apply one exact replacement to the trusted fixture source."""
            path = self.path(filepath, write=True); content = path.read_text(encoding='utf-8')
            require(type(allow_multiple) is bool and not allow_multiple, 'Multiple replacements not allowed')
            require(isinstance(old_string, str) and bool(old_string) and content.count(old_string) == 1, 'Missing/ambiguous replacement')
            require(isinstance(new_string, str), 'Invalid replacement type')
            updated = content.replace(old_string, new_string, 1); validate_source(updated)
            path.write_text(updated, encoding='utf-8', newline='\n')
            return {'status': 'ok', 'filepath': filepath, 'occurrences': 1, 'strategy': 'exact', 'is_truncated': False}

        def run_command(command: str) -> dict:
            """Execute only the exact approved stdlib unittest command; no shell."""
            self.verify()
            denied = command_policy_denial(command)
            if denied is not None:
                return denied
            result = self.tests()
            if result['timed_out']:
                return {'status': 'error', 'error_type': 'TimeoutExceeded', 'details': result}
            if result['returncode']:
                return {'status': 'error', 'error_type': 'CommandError', 'details': {**result, 'exit_code': result['returncode']}}
            return {'status': 'ok', 'stdout': result['stdout'], 'stderr': result['stderr'], 'exit_code': 0}

        def get_status() -> dict:
            """Return local fixture patch state, not official budget attestation."""
            self.verify(); return {'status': 'ok', 'patch_submitted': self.patch_submitted}

        def submit_patch() -> dict:
            """Capture real no-index Git diff; no Git staging, commit or official scorer claim."""
            self.verify()
            result = run_process(['git', 'diff', '--no-index', '--no-ext-diff', '--no-textconv',
                '--src-prefix=', '--dst-prefix=', '--', 'a/calculator.py', 'b/calculator.py'], self.root)
            require(result['returncode'] == 1 and not result['timed_out'], 'Expected real Git diff for repaired file: ' + json.dumps(result))
            validate_patch(result['stdout'])
            self.submitted_patch = result['stdout']; self.patch_submitted = True
            return {'status': 'ok', 'patch_size': len(self.submitted_patch), 'files_changed': 1}

        by_name = {fn.__name__: fn for fn in (run_command, read_file, edit_file, write_file, get_status, submit_patch)}
        return {name: by_name[name] for name in EXPECTED_TOOLS}

    def start_agent_session(self) -> None:
        self.verify()

    def stop_agent_session(self) -> None:
        self.verify()

    def handle_adk_event(self, event: Any, *, agent_name: str) -> None:
        self.verify()


def final_after_patch(context: Any, event: Any) -> bool:
    content = event.content
    return bool(context.patch_submitted and content and content.role == 'model' and not event.partial
        and not event.error_code and not any(p.function_call for p in content.parts or [])
        and any(p.text and not p.thought for p in content.parts or []))


def verify_e2e_trajectory(directory: Path) -> dict:
    rows = [json.loads(line) for line in (directory/'trajectory.jsonl').read_text(encoding='utf-8').splitlines()]
    results = {}; names = []; forwarded = {}; final_index = -1; calls = {}; denied_ids = []
    for index, row in enumerate(rows):
        payload = row['payload']
        if row['kind'] == 'model_response':
            for part in (payload.get('content') or {}).get('parts', []) or []:
                call = part.get('function_call')
                if call:
                    require(call.get('id') and call['id'] not in calls, 'Missing/duplicate model FunctionCall ID')
                    calls[call['id']] = call
        if row['kind'] == 'after_tool':
            identity = payload['call_id']
            require(identity and identity not in results, 'Missing/duplicate tool result ID')
            require(identity in calls and calls[identity]['name'] == payload['name'], 'Tool result lacks its real model FunctionCall')
            result = payload['result']
            if result.get('error_type') == 'POLICY_DENIED':
                require(payload['name'] == 'run_command' and result.get('status') == 'error'
                    and result.get('executed') is False and result.get('recoverable') is True
                    and result == command_policy_denial(calls[identity]['args']['command']), 'Invalid policy denial evidence')
                denied_ids.append(identity)
            else:
                require(result.get('status') == 'ok', 'Runtime tool failure is not a recoverable policy denial')
                names.append(payload['name'])
            results[identity] = (index, payload)
        if row['kind'] == 'model_request':
            for content in payload.get('contents', []):
                for part in content.get('parts', []) or []:
                    response = part.get('function_response')
                    if response:
                        identity = response['id']
                        require(identity in results, 'Unexecuted tool result entered model request')
                        execution_index, actual = results[identity]
                        require(index > execution_index and response['name'] == actual['name']
                            and response['response'] == actual['result'], 'FunctionResponse correlation/content mismatch')
                        forwarded[identity] = index
        if row['kind'] == 'model_response' and any(p.get('text') and not p.get('thought')
            for p in (payload.get('content') or {}).get('parts', []) or []):
            final_index = index
    require(all(name in names for name in ('read_file', 'run_command', 'submit_patch'))
        and any(name in names for name in ('edit_file', 'write_file')), 'Missing E2E tool stage')
    require(set(calls) == set(results) == set(forwarded), 'Not all model calls executed and returned to model')
    require(names[-1] == 'submit_patch' and list(results.values())[-1][1]['name'] == 'submit_patch'
        and max(forwarded.values()) < final_index, 'Final tool action must submit_patch before model continuation')
    require(names.index('read_file') < min(i for i,n in enumerate(names) if n in ('edit_file','write_file'))
        < names.index('run_command') < names.index('submit_patch'), 'Invalid read/edit/test/submit ordering')
    report = {'status': 'PASS', 'tools': names, 'correlated_result_ids': list(results), 'final_model_event_index': final_index}
    if denied_ids:
        report['policy_denial_ids'] = denied_ids
    return report


def deterministic_model(*, policy_denial_first: bool = False) -> Any:
    """ADK fixture controller; actual results arrive through FunctionResponse."""
    from google.adk.models.base_llm import BaseLlm
    from google.adk.models.llm_response import LlmResponse
    from google.genai import types

    class RepairFixtureModel(BaseLlm):
        model: str = 'r2_s3_deterministic_controller_not_gemma'

        async def generate_content_async(self, llm_request, stream=False):
            responses = [p.function_response for c in llm_request.contents for p in c.parts or [] if p.function_response]
            plan = [('read_file', {'filepath': 'calculator.py'}),
                ('edit_file', {'filepath': 'calculator.py', 'old_string': 'return a - b', 'new_string': 'return a + b'}),
                ('run_command', {'command': TEST_COMMAND}), ('submit_patch', {})]
            if policy_denial_first:
                plan.insert(0, ('run_command', {'command': 'ls -F'}))
            for index, response in enumerate(responses):
                require(index < len(plan) and response.name == plan[index][0]
                    and response.id == 'r2_s3_call_'+str(index), 'Controller requires the actual correlated tool result')
                if policy_denial_first and index == 0:
                    require(response.response == command_policy_denial('ls -F'), 'Controller requires actual policy denial')
                else:
                    require(response.response.get('status') == 'ok', 'Controller requires successful authorized tool result')
            if len(responses) == len(plan):
                yield LlmResponse(content=types.Content(role='model', parts=[types.Part(text='LOCAL_REPAIR_COMPLETE')]))
            else:
                name, arguments = plan[len(responses)]
                yield LlmResponse(content=types.Content(role='model', parts=[types.Part(function_call=types.FunctionCall(
                    id='r2_s3_call_'+str(len(responses)), name=name, args=arguments))]))

    return RepairFixtureModel()


def verify_in_fresh_repository(patch: str, directory: Path, evidence_dir: Path, *, owned_root: Path | None = None) -> dict:
    validate_patch(patch)
    root = (owned_root or directory.parent).resolve(strict=True)
    parent = directory.parent.resolve(strict=True)
    require((parent == root or parent.is_relative_to(root)) and directory.name not in ('', '.', '..')
        and not directory.is_symlink() and not directory.exists(), 'Pristine fixture path escaped its owned root')
    directory.mkdir(); directory = canonical_fixture_directory(directory, root)
    (directory/'calculator.py').write_text(BROKEN, encoding='utf-8', newline='\n')
    (directory/'test_calculator.py').write_text(TESTS, encoding='utf-8', newline='\n')
    patch_path = evidence_dir/'repair.patch'; patch_path.write_text(patch, encoding='utf-8', newline='\n')
    check = run_process(['git', 'apply', '--check', '--whitespace=error-all', str(patch_path.resolve())], directory)
    require(check['returncode'] == 0 and not check['timed_out'], 'Fresh patch check failed: ' + json.dumps(check))
    applied = run_process(['git', 'apply', '--whitespace=error-all', str(patch_path.resolve())], directory)
    require(applied['returncode'] == 0 and not applied['timed_out'], 'Fresh patch application failed: ' + json.dumps(applied))
    require((directory/'calculator.py').read_bytes() == FIXED.encode(), 'Unexpected repaired file bytes')
    require((directory/'test_calculator.py').read_bytes() == TESTS.encode(), 'Verification tests changed')
    tests = run_process([sys.executable, '-B', '-S', '-m', 'unittest', '-v', 'test_calculator'], directory)
    require(tests['returncode'] == 0 and 'Ran 3 tests' in tests['stderr'] and not tests['timed_out'], 'Fresh verification tests failed: ' + json.dumps(tests))
    return {'status': 'PASS', 'patch_check': check, 'patch_apply': applied, 'tests': tests, 'protected_tests_sha256': digest(TESTS.encode())}


async def run_local_fixture(*, archive: Path, evidence_dir: Path, limits: E2ELimits = E2ELimits(),
        policy_denial_first: bool = False) -> dict:
    validate_b0_archive(archive)
    trace = Trajectory(evidence_dir, limits)
    result: dict[str, Any] = {'status': 'FAIL', 'real_gemma': 'NOT_ATTEMPTED', 'official_sandbox': 'NOT_VERIFIED',
        'backend': 'local_trusted_fixture_adapter', 'git_stage_commit_push_calls': 0, 'retry_count': 0}
    owned = tempfile.TemporaryDirectory(prefix='r2-s3-local-'); root = Path(owned.name)
    try:
        from adk_submission import GenerationConstraints, ModelRegistry, compile_submission
        repository = LocalFixtureRepository(root)
        baseline = repository.tests(repository.baseline); result['baseline_tests'] = baseline
        require(baseline['returncode'] == 1 and 'FAILED (failures=2)' in baseline['stderr'], 'Deliberate baseline bug not reproduced')
        extract_b0_archive(archive, root/'b0')
        registry = ModelRegistry(); registry.register(EXPECTED_MODEL, deterministic_model(policy_denial_first=policy_denial_first))
        agent = compile_submission(root/'b0', tool_registry=async_tool_bindings(repository.tools()), model_registry=registry,
            generation_constraints=GenerationConstraints(defaults={'max_output_tokens': 512,
                'thinking_config': {'thinking_budget': 128, 'include_thoughts': True}}))
        result['agent'] = await drive_session(agent, repository, ISSUE, trace, repository.verify, limits,
            completion_check=lambda event: final_after_patch(repository, event))
        require(result['agent']['status'] == 'TOOL_ROUND_TRIP_OBSERVED' and repository.patch_submitted,
                'Full bounded agent workflow did not submit a patch')
        result['agent_test_runs'] = repository.test_runs[1:]
        require(result['agent_test_runs'] and all(t['returncode'] == 0 for t in result['agent_test_runs']), 'Agent tests did not pass')
        result['modified_files'] = preserve_modified_files(repository.workspace, root, evidence_dir)
        result['verification'] = verify_in_fresh_repository(repository.submitted_patch, root/'verify', evidence_dir, owned_root=root)
        result['correlation'] = verify_e2e_trajectory(evidence_dir)
        result.update(status='LOCAL_E2E_FIXTURE_PASS', patch_sha256=digest(repository.submitted_patch.encode()),
            protected_tests_sha256=digest(TESTS.encode()), model='deterministic_ADK_fixture_not_Gemma')
    except Exception as exc:
        result.update(error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
    finally:
        try:
            owned.cleanup(); require(not root.exists(), 'Owned fixture cleanup failed'); result['cleanup'] = 'PASS'
        except Exception:
            result.update(status='FAIL', cleanup='FAIL', cleanup_traceback=traceback.format_exc())
    with (evidence_dir/'LOCAL_E2E_RESULT.json').open('x', encoding='utf-8') as handle:
        json.dump(clean_data(result), handle, indent=2, allow_nan=False); handle.write('\n')
    return clean_data(result)


def official_fixture_tools(tools: dict, workspace: Path, owned_root: Path) -> tuple[dict, Callable[[], None]]:
    """Policy wrappers retain real official tool bodies and all six declarations."""
    def verify():
        canonical_fixture_directory(workspace, owned_root)
        entries = [p for p in workspace.iterdir() if p.name != '.git']
        require({p.name for p in entries} == {'calculator.py','test_calculator.py'}, 'Unexpected official fixture file')
        require(all(p.is_file() and not p.is_symlink() for p in entries), 'Official fixture symlink rejected')
        require((workspace/'test_calculator.py').read_bytes() == TESTS.encode(), 'Protected official fixture tests changed')
        validate_source((workspace/'calculator.py').read_text(encoding='utf-8'))
        require(not (workspace/'.git').is_symlink(), 'Fixture git directory symlink rejected')

    bound = {}
    for name in EXPECTED_TOOLS:
        def bind(name, fn):
            signature = inspect.signature(fn)
            @functools.wraps(fn)
            def guarded(*args, **kwargs):
                verify(); arguments = signature.bind(*args, **kwargs).arguments
                if name in ('read_file','write_file','edit_file'):
                    path = arguments.get('filepath')
                    allowed = ('calculator.py','test_calculator.py') if name == 'read_file' else ('calculator.py',)
                    require(path in allowed, 'Only exact official fixture paths allowed')
                    if name == 'write_file': validate_source(arguments['content'])
                    if name == 'edit_file':
                        old = arguments['old_string']; new = arguments['new_string']
                        text = (workspace/'calculator.py').read_text(encoding='utf-8')
                        require(isinstance(old,str) and old and isinstance(new,str) and text.count(old)==1
                            and arguments.get('allow_multiple',False) is False, 'Ambiguous official edit rejected')
                        validate_source(text.replace(old,new,1))
                elif name == 'run_command':
                    denied = command_policy_denial(arguments['command'])
                    if denied is not None:
                        return denied
                result = fn(*args, **kwargs); verify(); return result
            return guarded
        bound[name] = bind(name, tools[name])
        if name == 'run_command':
            bound[name].__doc__ = POLICY_GUIDANCE + '\n\n' + (tools[name].__doc__ or '')
    return async_tool_bindings(bound), verify


async def run_official_fixture(*, archive: Path, evidence_dir: Path, mode: str,
        fixture_git_authorized: bool = False, endpoint: str = 'http://127.0.0.1:8000/v1',
        served_model: str = MODEL_PATH, limits: E2ELimits = E2ELimits()) -> dict:
    """Prepared Linux route. No invocation during local Windows validation.

    Official submit_patch requires fixture-only index/baseline operations; this
    separate explicit guard is not an exception for the project repository.
    """
    require(fixture_git_authorized is True, 'Separate owner approval required for disposable fixture Git baseline/index operations')
    require(sys.platform == 'linux' and mode in ('fixture_model','gemma_local'), 'Explicit Linux official fixture route required')
    validate_b0_archive(archive)
    if mode == 'gemma_local': validate_endpoint(endpoint, served_model)
    trace = Trajectory(evidence_dir, limits)
    result = {'status':'FAIL','mode':mode,'backend':'official_subprocess_trusted_synthetic_only',
        'DOCKER_SANDBOX_VERIFIED':'NOT_VERIFIED','SCORER_COMPATIBILITY_VERIFIED':'NOT_VERIFIED','retry_count':0}
    manager = None; sandbox_root = None
    owned = tempfile.TemporaryDirectory(prefix='r2-s3-official-'); root = Path(owned.name)
    try:
        from adk_submission import ModelRegistry, compile_submission
        from swegemma.budget import EvaluationBudget
        from swegemma.config import build_submission_limits
        from swegemma.context import SwegemmaContext
        from swegemma.sandbox.subprocess import SubprocessManager
        manager = SubprocessManager(base_dir=root,timeout_seconds=10,system_site_packages=False)
        identity = await asyncio.to_thread(manager.start)
        paths = manager.sandboxes[identity]; workspace=paths['workspace']; sandbox_root=paths['root']
        workspace = canonical_fixture_directory(workspace, root)
        result['canonical_fixture_workspace'] = str(workspace)
        for name,content in [('calculator.py',BROKEN),('test_calculator.py',TESTS)]:
            canonical_fixture_directory(workspace, root)
            path=root/name;path.write_text(content,encoding='utf-8',newline='\n')
            await asyncio.to_thread(manager.copy_to,identity,path,'/workspace/'+name)
        context=SwegemmaContext(docker_manager=manager,container_id=identity,
            problem_statement=ISSUE['problem_statement'],hints_text=ISSUE['hints_text'],task_id=ISSUE['task_id'],repo=ISSUE['repo'],
            max_exec_seconds=10,budget=EvaluationBudget(time_minutes=3,tool_calls=6,turns=6))
        baseline=await asyncio.to_thread(manager.exec,identity,TEST_COMMAND,timeout=10)
        result['baseline_tests']={'exit_code':baseline.exit_code,'stdout':baseline.stdout,'stderr':baseline.stderr}
        require(baseline.exit_code==1 and 'FAILED (failures=2)' in baseline.stderr,'Official fixture baseline failure not reproduced')
        # Fixed fixture-only commands. Never run on the project checkout or an owner repository.
        result['fixture_git_setup']=[]
        for command in ['git init','git add -- calculator.py test_calculator.py',
            'git -c user.name=Fixture -c user.email=fixture@local -c commit.gpgsign=false commit -m trusted-fixture-baseline',
            'git tag _swegemma_baseline']:
            canonical_fixture_directory(workspace, root)
            response=await asyncio.to_thread(manager.exec,identity,command,timeout=10)
            result['fixture_git_setup'].append({'command':command,'exit_code':response.exit_code,'stdout':response.stdout,'stderr':response.stderr})
            require(response.exit_code==0,'Disposable fixture baseline initialization failed')
        tools,verify=official_fixture_tools(context.create_tools(),workspace,root);verify()
        extract_b0_archive(archive,root/'b0')
        registry=ModelRegistry();registry.register(EXPECTED_MODEL,
            deterministic_model(policy_denial_first=True) if mode=='fixture_model' else local_model(endpoint,served_model))
        submission_limits,generation=build_submission_limits()
        generation.defaults={**generation.defaults,'max_output_tokens':512,'thinking_config':{'thinking_budget':128,'include_thoughts':True}}
        agent=compile_submission(root/'b0',tool_registry=tools,model_registry=registry,
            limits=submission_limits,generation_constraints=generation)
        result['agent']=await drive_session(agent,context,ISSUE,trace,verify,limits,
            completion_check=lambda event:final_after_patch(context,event))
        require(result['agent']['status']=='TOOL_ROUND_TRIP_OBSERVED' and context.patch_submitted,'Official E2E loop incomplete')
        result['correlation']=verify_e2e_trajectory(evidence_dir)
        result['modified_files']=preserve_modified_files(workspace,root,evidence_dir)
        result['verification']=verify_in_fresh_repository(context.submitted_patch,root/'verification',evidence_dir,owned_root=root)
        result['status']='OFFICIAL_E2E_FIXTURE_PASS' if mode=='fixture_model' else 'GEMMA_E2E_TRUSTED_FIXTURE_PASS'
    except Exception as exc:
        result.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
    finally:
        try:
            if manager is not None: await asyncio.to_thread(manager.close)
            if sandbox_root is not None: require(not sandbox_root.exists(),'Official E2E sandbox cleanup failed')
            result['cleanup']='PASS'
        except Exception:
            result.update(status='FAIL',cleanup='FAIL',cleanup_traceback=traceback.format_exc())
        finally:
            try:
                owned.cleanup();require(not root.exists(),'Official E2E owned-root cleanup failed')
            except Exception:
                result.update(status='FAIL',cleanup='FAIL',owned_cleanup_traceback=traceback.format_exc())
    with (evidence_dir/'OFFICIAL_E2E_RESULT.json').open('x',encoding='utf-8') as handle:
        json.dump(clean_data(result),handle,indent=2,allow_nan=False);handle.write('\n')
    return clean_data(result)
