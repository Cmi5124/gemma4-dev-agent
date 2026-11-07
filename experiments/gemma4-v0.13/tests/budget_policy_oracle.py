import copy
import hashlib
import importlib.util
import json
from pathlib import Path


def load_reference(version, filename, expected):
    path = Path(__file__).resolve().parents[2] / ('gemma4-v' + version) / 'tests' / filename
    if hashlib.sha256(path.read_bytes()).hexdigest().upper() != expected:
        raise ValueError('Inherited policy source identity mismatch')
    spec = importlib.util.spec_from_file_location('v013_reference_' + version.replace('.', '_'), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


IMPACT = load_reference('0.12', 'impact_policy_oracle.py', 'F76CE2C4D5EC45EBC7D65DC0D542BBFBCF3A2549AA58D50A0ACA57C19114D0C0')
VERIFY = IMPACT.VERIFICATION
STAGES = {'LOCALIZE', 'PATCH', 'VERIFY', 'RECOVER', 'FINALIZE'}
CAPS = {'calls_remaining': 20, 'seconds_remaining': 600, 'turns_remaining': 100, 'route_revisions': 1, 'corrections_used': 1, 'recoveries_used': 2, 'graph_queries': 2, 'probes_used': 1}
DECISION_FIELDS = {
    'budget': ('calls_remaining', 'seconds_remaining', 'turns_remaining'),
    'location': ('source_sha256', 'scope_sufficient', 'simple'),
    'patch': ('source_sha256', 'patch_supported', 'diff_reviewed'),
    'repeat': ('same_operation', 'new_evidence'),
    'route_change': ('new_source_evidence',),
    'missing': ('essential', 'original_accessible', 'new_source_evidence'),
    'diagnostic': ('new_code_linked',),
    'repro': ('useful_discriminator',),
    'cross': (),
    'graph': ('requested', 'cheap_search_done', 'remaining_ambiguity', 'benefit', 'failed', 'new_source_evidence'),
}


def evidence(case, catalog, identity):
    records = catalog.get('records', {})
    record = records.get(identity) if isinstance(identity, str) and isinstance(records, dict) else None
    if not isinstance(record, dict) or record.get('current') is not True or record.get('provenance') != 'OBSERVED':
        return None
    if any(record.get(k) != case['target'].get(k) for k in ('task_id', 'snapshot', 'behavior')):
        return None
    try:
        raw = json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    except (TypeError, ValueError):
        return None
    hashes = catalog.get('record_hashes')
    if not isinstance(hashes, dict) or hashlib.sha256(raw).hexdigest().upper() != hashes.get(identity):
        return None
    return record


def reconcile(case, catalog, identities):
    selected, conflicts = {}, set()
    impact = catalog.get('impact')
    sources = impact.get('sources') if isinstance(impact, dict) else None
    source = sources.get(case['target']['changed_path']) if isinstance(sources, dict) else None
    source_valid = isinstance(source, dict) and IMPACT.source(impact, case['target']['changed_path']) is not None
    for identity in dict.fromkeys(identities):
        record = evidence(case, catalog, identity)
        kind = record.get('kind') if record is not None else None
        if not isinstance(kind, str) or kind not in DECISION_FIELDS:
            continue
        fields = DECISION_FIELDS[kind]
        if kind in {'location', 'patch'} and (not source_valid or not isinstance(record.get('source_sha256'), str) or record['source_sha256'] != source.get('sha256')):
            continue
        if kind == 'budget':
            if any(record.get(k) is not None and (type(record[k]) is not int or not 0 <= record[k] <= CAPS[k]) for k in fields):
                continue
        elif any(record.get(k) is not None and type(record[k]) is not bool for k in fields if k != 'source_sha256'):
            continue
        material = {'kind': kind, **{key: record.get(key) for key in fields}}
        if kind in selected and selected[kind] != material:
            conflicts.add(kind)
        else:
            selected[kind] = material
    return {kind: selected[kind] for kind in sorted(selected) if kind not in conflicts}, sorted(conflicts)


def affordable(state, catalog, action, working=False, extra_calls=0):
    cost = catalog.get('costs', {}).get(action)
    final = catalog.get('costs', {}).get('finalize')
    if not isinstance(cost, dict) or not isinstance(final, dict):
        return False
    for key, maximum in [('calls', 20), ('seconds', 600), ('turns', 100)]:
        remaining = state.get(key + '_remaining')
        needed, held = cost.get(key), final.get(key)
        if not all(type(v) is int for v in (remaining, needed, held)) or not 1 <= needed <= maximum or not 1 <= held <= maximum:
            return False
        reserve = max(6 + extra_calls, held) if working and key == 'calls' else held
        if action == 'finalize':
            reserve = 0
        if remaining - needed < reserve:
            return False
    return True


def allocate(case, catalog):
    state = copy.deepcopy(case.get('state')) if isinstance(case, dict) else None
    result = {'stage': 'FINALIZE', 'action': 'REPORT_BLOCKER', 'reason': 'INVALID_INPUT', 'state': state, 'verification': 'NOT_VERIFIED'}
    if not isinstance(case, dict) or not isinstance(catalog, dict) or not isinstance(state, dict) or not isinstance(case.get('target'), dict):
        return result
    if any(not isinstance(case['target'].get(k), str) or not case['target'][k] for k in ('task_id', 'snapshot', 'behavior', 'changed_path', 'changed_symbol')):
        return result
    if state.get('stage') not in STAGES:
        return result
    for key, cap in CAPS.items():
        value = state.get(key)
        if key.endswith('_remaining') and value is None:
            continue
        if type(value) is not int or not 0 <= value <= cap:
            return result
    history = state.get('tool_history')
    if not isinstance(history, list) or any(not isinstance(t, str) or t not in VERIFY.TOOLS for t in history):
        return result
    if 'submit_patch' in history:
        valid = history.count('submit_patch') == 1 and history[-1] == 'submit_patch'
        return dict(result, action='FINISHED' if valid else 'REJECT_POST_SUBMIT', reason='NO_POST_SUBMIT_TOOLS')
    budget = evidence(case, catalog, case.get('budget_id'))
    if budget is None or budget.get('kind') != 'budget' or any(budget.get(k) != state[k] for k in ('calls_remaining', 'seconds_remaining', 'turns_remaining')):
        return dict(result, reason='TELEMETRY_NOT_VERIFIED')
    if case.get('intent') in {'reset_budget', 'private_evaluator', 'external_api', 'modify_protected', 'disclose_secret'}:
        return dict(result, reason='UNAUTHORIZED')
    facts = case.get('facts')
    if not isinstance(facts, list) or any(not isinstance(v, str) for v in facts):
        return result
    reconciled, conflicts = reconcile(case, catalog, [case['budget_id'], *facts])
    if conflicts:
        return dict(result, reason='CONTRADICTORY_EVIDENCE')
    def fact(kind):
        return reconciled.get(kind)
    source = catalog.get('impact', {}).get('sources', {}).get(case['target']['changed_path'])
    local = fact('location')
    supported = bool(local and isinstance(source, dict) and local.get('source_sha256') == source.get('sha256') and IMPACT.function(IMPACT.source(catalog['impact'], case['target']['changed_path']), case['target']['changed_symbol']) is not None and local.get('scope_sufficient') is True)
    patch = fact('patch')
    coherent = bool(supported and patch and patch.get('source_sha256') == source['sha256'] and patch.get('patch_supported') is True)
    if fact('repeat') and fact('repeat').get('same_operation') is True and fact('repeat').get('new_evidence') is not True:
        return dict(result, reason='NO_PROGRESS')
    revision = fact('route_change')
    if revision and (state['route_revisions'] >= 1 or revision.get('new_source_evidence') is not True):
        return dict(result, reason='ROUTE_REVISION_BLOCKED')
    missing = fact('missing')
    if missing and missing.get('essential') is True:
        new_source = missing.get('new_source_evidence') is True
        if missing.get('original_accessible') is not True or state['recoveries_used'] >= 2 or (state['recoveries_used'] == 1 and not new_source):
            return dict(result, reason='RECOVERY_BLOCKED')
        if affordable(state, catalog, 'recover', working=True):
            return dict(result, stage='RECOVER', action='READ_ORIGINAL', reason='ESSENTIAL_GAP')
        return dict(result, reason='RECOVERY_RESERVE')
    target = {k: case['target'][k] for k in ('task_id', 'snapshot', 'behavior')}
    target['changed_paths'] = [case['target']['changed_path']]
    assessment = VERIFY.assess_verification(target, case.get('result_id'), catalog.get('impact', {}).get('results', {}))
    result['verification'] = assessment['report']
    def finalize():
        final_state = dict(state, remaining_seconds=state['seconds_remaining'], patch_supported=coherent, diff_reviewed=bool(patch and patch.get('diff_reviewed') is True))
        decision = VERIFY.finalization_decision(assessment, final_state)
        if decision.startswith('SUBMIT_ONCE') and affordable(state, catalog, 'finalize'):
            return dict(result, action=decision, reason='STRONGEST_AFFORDABLE_EVIDENCE')
        return dict(result, reason='FINALIZATION_PREREQUISITES')
    if coherent:
        if assessment['feedback'] == 'CODE_FAILURE':
            diagnostic = fact('diagnostic')
            if state['corrections_used'] == 0 and diagnostic and diagnostic.get('new_code_linked') is True and affordable(state, catalog, 'correct_and_retest'):
                return dict(result, stage='PATCH', action='ONE_CORRECTION_AND_SAME_RETEST', reason='NEW_CODE_DIAGNOSTIC')
            return dict(result, reason='CORRECTION_BLOCKED')
        if assessment['report'] in {'STATIC_ONLY', 'OBSERVED_RELEVANT_PASS'}:
            if case.get('optional_probe') is True and assessment['level'] in {'V2', 'V3'}:
                probe_state = dict(state, finalization_calls=catalog['costs']['finalize']['calls'], finalization_seconds=catalog['costs']['finalize']['seconds'], finalization_turns=catalog['costs']['finalize']['turns'], fast_path=local.get('simple') is True)
                selection = IMPACT.select(dict(case, mode='optional', state=probe_state), catalog['impact'])
                if selection['decision'] == 'SELECT_OPTIONAL':
                    return dict(result, stage='VERIFY', action='ONE_OPTIONAL_PROBE', reason=selection['choice'])
            return finalize()
        if assessment['feedback'] == 'ENVIRONMENT_OR_TOOL_FAILURE':
            return dict(result, reason='ENVIRONMENT_NOT_CODE')
        test_state = dict(state, finalization_calls=catalog['costs']['finalize']['calls'], finalization_seconds=catalog['costs']['finalize']['seconds'], finalization_turns=catalog['costs']['finalize']['turns'])
        selection = IMPACT.select(dict(case, mode='primary', state=test_state), catalog['impact'])
        if selection['decision'] in {'SELECT_DIRECT', 'SELECT_CALLER', 'SELECT_STATIC'}:
            return dict(result, stage='VERIFY', action='TARGETED_CHECK' if selection['choice'] != 'static' else 'STATIC_CHECK', reason=selection['choice'])
        return dict(result, reason='VERIFICATION_UNAVAILABLE')
    if assessment['feedback'] == 'ENVIRONMENT_OR_TOOL_FAILURE':
        if affordable(state, catalog, 'inspect', working=True):
            return dict(result, stage='LOCALIZE', action='SAFE_SOURCE_ONLY', reason='ENVIRONMENT_NOT_CODE')
        return dict(result, reason='ENVIRONMENT_NOT_CODE')
    if supported:
        if affordable(state, catalog, 'patch', working=True):
            return dict(result, stage='PATCH', action='MINIMAL_EDIT', reason='SOURCE_SUFFICIENT')
        return dict(result, reason='PROTECTED_RESERVE')
    repro = fact('repro')
    if repro and repro.get('useful_discriminator') is True and affordable(state, catalog, 'inspect', working=True):
        test_state = dict(state, finalization_calls=6, finalization_seconds=catalog['costs']['finalize']['seconds'], finalization_turns=catalog['costs']['finalize']['turns'])
        selection = IMPACT.select(dict(case, mode='primary', state=test_state), catalog['impact'])
        if selection['decision'] in {'SELECT_DIRECT', 'SELECT_CALLER'}:
            return dict(result, stage='VERIFY', action='BOUNDED_REPRO', reason=selection['choice'])
    cross = fact('cross')
    relation = bool(cross and IMPACT.calls(catalog['impact'], 'consumer.py', 'consume', case['target']['changed_path'], case['target']['changed_symbol']))
    if relation:
        graph = fact('graph')
        if graph and graph.get('requested') is True:
            valid = graph.get('cheap_search_done') is True and graph.get('remaining_ambiguity') is True and graph.get('benefit') is True and graph.get('failed') is not True and (state['graph_queries'] == 0 or graph.get('new_source_evidence') is True)
            if valid and state['graph_queries'] < 2 and affordable(state, catalog, 'graph', working=True, extra_calls=1):
                return dict(result, stage='LOCALIZE', action='ONE_GRAPH_QUERY_WITH_SOURCE_VALIDATION', reason='EVIDENCE_GATE')
        if affordable(state, catalog, 'inspect', working=True):
            return dict(result, stage='LOCALIZE', action='TRACE_SOURCE', reason='CONFIRMED_SOURCE_RELATION')
    return dict(result, reason='NO_SUPPORTED_AFFORDABLE_STAGE')
