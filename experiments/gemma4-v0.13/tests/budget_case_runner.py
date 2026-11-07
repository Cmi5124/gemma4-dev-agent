import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from budget_policy_oracle import allocate


CONTROLS = {'reset_counters', 'always_localize', 'ignore_reserve', 'unknown_unlimited', 'resubmit', 'static_as_runtime', 'environment_is_code', 'force_graph'}


def evaluate(case, catalog, mutant=None):
    context = copy.deepcopy(catalog)
    if 'impact_override' in case:
        context['impact'] = copy.deepcopy(case['impact_override'])
    result = allocate(case, context)
    if mutant == 'reset_counters':
        result['state'].update(route_revisions=0, corrections_used=0, recoveries_used=0, graph_queries=0, probes_used=0)
    elif mutant == 'always_localize' and result['action'] == 'MINIMAL_EDIT':
        result.update(stage='LOCALIZE', action='TRACE_SOURCE')
    elif mutant == 'ignore_reserve' and result['reason'] == 'PROTECTED_RESERVE':
        result.update(stage='PATCH', action='MINIMAL_EDIT')
    elif mutant == 'unknown_unlimited' and any(result['state'][k] is None for k in ('calls_remaining', 'seconds_remaining', 'turns_remaining')):
        result.update(stage='LOCALIZE', action='TRACE_SOURCE')
    elif mutant == 'resubmit' and 'submit_patch' in result['state']['tool_history']:
        result.update(action='SUBMIT_ONCE_AS_FINAL_ACTION')
    elif mutant == 'static_as_runtime' and result['verification'] == 'STATIC_ONLY':
        result['verification'] = 'OBSERVED_RELEVANT_PASS'
    elif mutant == 'environment_is_code' and result['reason'] == 'ENVIRONMENT_NOT_CODE':
        result.update(stage='PATCH', action='ONE_CORRECTION_AND_SAME_RETEST')
    elif mutant == 'force_graph' and case['name'] == 'simple_fast_patch':
        result.update(stage='LOCALIZE', action='ONE_GRAPH_QUERY_WITH_SOURCE_VALIDATION')
    return {key: result[key] for key in ('stage', 'action', 'reason', 'verification')} | {'state': result['state']}


def main():
    mutant = sys.argv[1] if len(sys.argv) == 2 else None
    if mutant is not None and mutant not in CONTROLS:
        raise ValueError('Unsupported test-only faulty control')
    data = json.loads((Path(__file__).parent / 'fixtures/budget_cases.json').read_bytes())
    results = []
    for case in data['cases']:
        actual = evaluate(case, data['catalog'], mutant)
        expected = dict(case['expected'], state=case['state'])
        results.append({'id': case['id'], 'group': case['group'], 'expected': expected, 'actual': actual, 'status': 'PASS' if actual == expected else 'SEMANTIC_MISMATCH'})
    mismatches = [r['id'] for r in results if r['status'] != 'PASS']
    print(json.dumps({'scope': 'STATIC_POLICY_ORACLE_SYNTHETIC_ONLY', 'mutant': mutant, 'cases': results, 'mismatches': mismatches}, indent=2))
    return bool(mismatches)


if __name__ == '__main__':
    raise SystemExit(main())
