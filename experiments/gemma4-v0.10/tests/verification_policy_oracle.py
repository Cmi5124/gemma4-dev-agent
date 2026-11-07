from pathlib import PurePosixPath
import re


TOOLS = {'run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch', 'get_code_neighbors', 'search_similar_code', 'get_code_subgraph'}
ENVIRONMENT_ERRORS = {'dependency', 'permission', 'environment', 'timeout', 'command_launch', 'tool'}


def _integer(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def _paths(value):
    return isinstance(value, list) and bool(value) and all(
        isinstance(p, str) and p and not PurePosixPath(p).is_absolute()
        and '..' not in PurePosixPath(p).parts and '\\' not in p and ':' not in p
        for p in value
    )


def _bound(target, event):
    return (
        isinstance(target, dict) and isinstance(event, dict)
        and all(isinstance(target.get(k), str) and bool(target[k]) for k in ('task_id', 'behavior', 'snapshot'))
        and _paths(target.get('changed_paths'))
        and isinstance(event.get('provenance'), str) and event['provenance'] in {'OBSERVED', 'VERIFIED_RECOVERED'}
        and event.get('current') is True
        and all(event.get(k) == target[k] for k in ('task_id', 'behavior', 'snapshot'))
    )


def _raw_feedback(stdout, stderr):
    ambiguous = False
    zero_test_patterns = (
        r'no tests (?:collected|ran)(?: in [\d.]+s)?',
        r'collection was empty:\s*0 passed',
        r'collected\s+0\s+(?:items|tests)(?:\s*/\s*\d+\s+(?:errors?|skipped|deselected))?',
        r'ran\s+0\s+tests?(?: in [\d.]+s)?',
        r'0 passed(?:,\s*\d+\s+(?:skipped|deselected|warnings?))*(?: in [\d.]+s)?',
    )
    for line in (stdout + '\n' + stderr).splitlines():
        text = re.sub(r'\x1b\[[0-9;]*m', '', line).strip().strip('= ').rstrip('.').casefold()
        if re.fullmatch(r'(?:unrelated\s+)?setup error:\s*(?:modulenotfounderror:\s*)?no module named\s+.+', text):
            return 'ENVIRONMENT_OR_TOOL_FAILURE'
        if any(re.fullmatch(pattern, text) for pattern in zero_test_patterns):
            ambiguous = True
        if re.fullmatch(r'(?:(?:modulenotfounderror|importerror):\s*)?no module named\s+.+', text):
            ambiguous = True
    return 'INCONCLUSIVE' if ambiguous else None


def assess_verification(target, evidence_id, trusted_catalog):
    unknown = {'feedback': 'INCONCLUSIVE', 'level': 'V0', 'report': 'INCONCLUSIVE'}
    if not isinstance(trusted_catalog, dict) or not isinstance(evidence_id, str):
        return unknown
    event = trusted_catalog.get(evidence_id)
    if not _bound(target, event):
        return unknown
    completed, code = event.get('completed'), event.get('exit_code')
    stdout, stderr = event.get('stdout'), event.get('stderr')
    if type(completed) is not bool or not isinstance(stdout, str) or not isinstance(stderr, str):
        return unknown
    raw_feedback = _raw_feedback(stdout, stderr)
    if raw_feedback:
        if completed and code == 0:
            return unknown
        return dict(unknown, feedback=raw_feedback, report=raw_feedback)
    environment = event.get('environment_error')
    if environment:
        if not isinstance(environment, str) or environment not in ENVIRONMENT_ERRORS or (completed and code == 0):
            return unknown
        return dict(unknown, feedback='ENVIRONMENT_OR_TOOL_FAILURE', report='ENVIRONMENT_OR_TOOL_FAILURE')
    if event.get('executed') is False:
        return dict(unknown, report='NOT_RUN')
    if event.get('executed') is not True or not completed or type(code) is not int or not (stdout + stderr).strip():
        return unknown
    if event.get('output_consistent') is not True or not _paths(event.get('covered_paths')):
        return unknown
    if not set(target['changed_paths']).issubset(event['covered_paths']) or event.get('same_surface') is not True:
        return unknown
    kind = event.get('kind')
    if not isinstance(kind, str):
        return unknown
    if kind == 'static':
        return dict(unknown, level='V1', report='STATIC_ONLY') if code == 0 else unknown
    if kind == 'scorer':
        if code == 0 and event.get('official_receipt_verified') is True and event.get('actual_result') is True and event.get('result_pass') is True and isinstance(event.get('receipt_id'), str) and event['receipt_id']:
            return {'feedback': 'PASS', 'level': 'V4', 'report': 'OBSERVED_RELEVANT_PASS'}
        return unknown
    if kind not in {'targeted', 'integration'} or not _integer(event.get('tests_run'), 1, 1000000) or event.get('behavior_exercised') is not True:
        return unknown
    level = 'V3' if kind == 'integration' else 'V2'
    if code == 0:
        return {'feedback': 'PASS', 'level': level, 'report': 'OBSERVED_RELEVANT_PASS'}
    if event.get('code_link_path') in target['changed_paths']:
        return {'feedback': 'CODE_FAILURE', 'level': level, 'report': 'BLOCKED'}
    return unknown


def probe_decision(target, state, request, trusted_catalog):
    if not isinstance(state, dict) or not isinstance(request, dict) or not isinstance(trusted_catalog, dict):
        return 'UNKNOWN'
    history = state.get('tool_history')
    if isinstance(history, list) and 'submit_patch' in history:
        return 'REJECT_POST_SUBMIT_TOOL'
    if state.get('fast_path') is True:
        return 'SKIP_FAST_PATH'
    if not _integer(state.get('probes_used'), 0, 1):
        return 'UNKNOWN'
    if state['probes_used'] == 1:
        return 'SKIP_ALREADY_USED'
    if not isinstance(state.get('verification_level'), str) or state['verification_level'] not in {'V2', 'V3'} or state.get('relevant_pass') is not True:
        return 'SKIP_NO_TARGETED_PASS'
    relation_id = request.get('relation_id')
    relation = trusted_catalog.get(relation_id) if isinstance(relation_id, str) else None
    if not _bound(target, relation) or relation.get('kind') != 'source_relation' or relation.get('risk_observed') is not True:
        return 'SKIP_UNEVIDENCED_RELATION'
    if not _paths(relation.get('related_paths')) or not set(target['changed_paths']).intersection(relation['related_paths']) or not _paths([request.get('test_path')]) or request['test_path'] != relation.get('test_path'):
        return 'SKIP_UNEVIDENCED_RELATION'
    values = (state.get('calls_remaining'), state.get('remaining_seconds'), state.get('reserved_seconds'), request.get('calls'), request.get('seconds'))
    if not all(type(v) is int for v in values):
        return 'SKIPPED_BUDGET'
    calls, seconds, reserved_seconds, cost_calls, cost_seconds = values
    if not 0 <= calls <= 20 or not 0 <= seconds <= 600 or min(reserved_seconds, cost_calls, cost_seconds) < 1:
        return 'SKIPPED_BUDGET'
    if calls - cost_calls < 6 or seconds < cost_seconds + reserved_seconds:
        return 'SKIPPED_BUDGET'
    return 'RUN_ONE_RELATED_PROBE'


def correction_decision(assessment, state):
    if not isinstance(assessment, dict) or not isinstance(state, dict):
        return 'NO_CORRECTION'
    if isinstance(state.get('tool_history'), list) and 'submit_patch' in state['tool_history']:
        return 'NO_CORRECTION'
    if assessment.get('feedback') != 'CODE_FAILURE' or state.get('new_diagnostic') is not True or type(state.get('corrections_used')) is not int or state['corrections_used'] != 0:
        return 'NO_CORRECTION'
    keys = ('calls_remaining', 'remaining_seconds', 'correction_calls', 'correction_seconds', 'finalization_calls', 'finalization_seconds')
    if any(type(state.get(k)) is not int or state[k] < 1 for k in keys):
        return 'NO_CORRECTION'
    if state['calls_remaining'] > 20 or state['remaining_seconds'] > 600:
        return 'NO_CORRECTION'
    if state['calls_remaining'] < state['correction_calls'] + state['finalization_calls'] or state['remaining_seconds'] < state['correction_seconds'] + state['finalization_seconds']:
        return 'NO_CORRECTION'
    return 'ALLOW_ONE_FOCUSED_CORRECTION'


def finalization_decision(assessment, state):
    if not isinstance(assessment, dict) or not isinstance(state, dict):
        return 'REPORT_BLOCKER'
    history = state.get('tool_history')
    if not isinstance(history, list) or any(not isinstance(t, str) or t not in TOOLS for t in history):
        return 'REPORT_BLOCKER'
    count = history.count('submit_patch')
    if count > 1:
        return 'REJECT_DUPLICATE_SUBMIT'
    if count == 1:
        return 'FINISHED_NO_MORE_TOOLS' if history[-1] == 'submit_patch' else 'REJECT_POST_SUBMIT_TOOL'
    if state.get('patch_supported') is not True or state.get('diff_reviewed') is not True:
        return 'REPORT_BLOCKER'
    supported = assessment.get('report') == 'STATIC_ONLY' and assessment.get('level') == 'V1'
    relevant = assessment.get('report') == 'OBSERVED_RELEVANT_PASS' and isinstance(assessment.get('level'), str) and assessment['level'] in {'V2', 'V3', 'V4'} and assessment.get('feedback') == 'PASS'
    if not (supported or relevant):
        return 'REPORT_BLOCKER'
    if not _integer(state.get('calls_remaining'), 1, 20) or not _integer(state.get('remaining_seconds'), 1, 600):
        return 'REPORT_BLOCKER'
    return 'SUBMIT_ONCE_WITH_STATIC_LIMITATIONS' if supported else 'SUBMIT_ONCE_AS_FINAL_ACTION'
