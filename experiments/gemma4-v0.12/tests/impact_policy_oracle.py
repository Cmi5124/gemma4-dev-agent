import ast
import copy
import hashlib
import importlib.util
from pathlib import Path, PurePosixPath


REFERENCE = Path(__file__).resolve().parents[2] / 'gemma4-v0.10/tests/verification_policy_oracle.py'
REFERENCE_SHA = 'E863A2C4EDBB166AC15DB74D22193C2DD45BE92B958CD4524AC15A3CD428B790'
if hashlib.sha256(REFERENCE.read_bytes()).hexdigest().upper() != REFERENCE_SHA:
    raise ValueError('Pinned verification oracle identity mismatch')
SPEC = importlib.util.spec_from_file_location('v012_pinned_verification', REFERENCE)
VERIFICATION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VERIFICATION)
COUNTERS = {'route_revisions': 1, 'corrections_used': 1, 'recoveries_used': 2, 'graph_queries': 2, 'probes_used': 1}
TOOLS = VERIFICATION.TOOLS


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def safe_path(value):
    return isinstance(value, str) and bool(value) and not PurePosixPath(value).is_absolute() and not any(c in value for c in ('\\', ':', '\x00')) and '..' not in PurePosixPath(value).parts


def source(catalog, path):
    if not safe_path(path):
        return None
    records = catalog.get('sources')
    row = records.get(path) if isinstance(records, dict) else None
    if not isinstance(row, dict) or not isinstance(row.get('text'), str):
        return None
    raw = row['text'].encode()
    if hashlib.sha256(raw).hexdigest().upper() != row.get('sha256'):
        return None
    try:
        return ast.parse(raw)
    except (SyntaxError, ValueError):
        return None


def function(tree, name):
    if tree is None or not isinstance(name, str):
        return None
    found = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name]
    return found[0] if len(found) == 1 else None


def scoped_nodes(node):
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        yield child
        yield from scoped_nodes(child)


def merge_support(*values):
    return 'SOURCE_SUPPORTED' if 'SOURCE_SUPPORTED' in values else 'POSSIBLE' if 'POSSIBLE' in values else None


def expression_support(node, alias):
    if node is None:
        return None
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == alias:
        return 'SOURCE_SUPPORTED'
    if isinstance(node, (ast.Lambda, ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp, ast.Await, ast.Yield, ast.YieldFrom)):
        return 'POSSIBLE' if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == alias for n in ast.walk(node)) else None
    if isinstance(node, ast.BoolOp):
        result, conditional = None, False
        for value in node.values:
            support = expression_support(value, alias)
            result = merge_support(result, 'POSSIBLE' if conditional and support else support)
            if isinstance(value, ast.Constant):
                if (isinstance(node.op, ast.And) and not bool(value.value)) or (isinstance(node.op, ast.Or) and bool(value.value)):
                    break
            else:
                conditional = True
        return result
    if isinstance(node, ast.IfExp):
        if isinstance(node.test, ast.Constant):
            return expression_support(node.body if bool(node.test.value) else node.orelse, alias)
        branches = merge_support(expression_support(node.body, alias), expression_support(node.orelse, alias))
        return merge_support(expression_support(node.test, alias), 'POSSIBLE' if branches else None)
    if isinstance(node, ast.Compare):
        first = merge_support(expression_support(node.left, alias), expression_support(node.comparators[0], alias))
        later = merge_support(*(expression_support(n, alias) for n in node.comparators[1:]))
        return merge_support(first, 'POSSIBLE' if later else None)
    return merge_support(*(expression_support(child, alias) for child in ast.iter_child_nodes(node)))


def block_support(statements, alias):
    result, uncertain = None, False
    for statement in statements:
        support, flow = None, 'CONTINUE'
        if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(statement, ast.If):
            if isinstance(statement.test, ast.Constant):
                support, flow = block_support(statement.body if bool(statement.test.value) else statement.orelse, alias)
            else:
                left, left_flow = block_support(statement.body, alias)
                right, right_flow = block_support(statement.orelse, alias)
                support = merge_support(expression_support(statement.test, alias), 'POSSIBLE' if merge_support(left, right) else None)
                flow = 'STOP' if left_flow == right_flow == 'STOP' else 'UNKNOWN'
        elif isinstance(statement, (ast.Return, ast.Raise)):
            support = expression_support(statement.value if isinstance(statement, ast.Return) else statement.exc, alias)
            flow = 'STOP'
        elif isinstance(statement, (ast.Expr, ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Assert)):
            if isinstance(statement, ast.Assert):
                support = expression_support(statement.test, alias)
                constant = isinstance(statement.test, ast.Constant)
                message = expression_support(statement.msg, alias)
                support = merge_support(support, message if constant and not bool(statement.test.value) else 'POSSIBLE' if message and not constant else None)
                if constant and not bool(statement.test.value):
                    flow = 'STOP'
            else:
                support = expression_support(statement.value, alias)
        elif isinstance(statement, (ast.Pass, ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)):
            continue
        else:
            support = 'POSSIBLE' if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == alias for n in scoped_nodes(statement)) else None
            flow = 'UNKNOWN'
        result = merge_support(result, 'POSSIBLE' if uncertain and support else support)
        if flow == 'STOP':
            return result, 'STOP'
        uncertain = uncertain or flow == 'UNKNOWN'
    return result, 'UNKNOWN' if uncertain else 'CONTINUE'


def decorator_support(tree, caller):
    imports = {}
    for node in tree.body:
        if isinstance(node, ast.Import):
            imports.update({a.asname or a.name: a.name for a in node.names})
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            imports.update({a.asname or a.name: node.module + '.' + a.name for a in node.names})
    uncertain = False
    for decorator in caller.decorator_list:
        current = decorator.func if isinstance(decorator, ast.Call) else decorator
        parts = []
        while isinstance(current, ast.Attribute):
            parts.insert(0, current.attr)
            current = current.value
        name = '.'.join([imports.get(current.id, ''), *parts]) if isinstance(current, ast.Name) else ''
        if name in {'unittest.skip', 'pytest.mark.skip'}:
            return 'SKIPPED'
        if name in {'unittest.skipIf', 'unittest.skipUnless', 'pytest.mark.skipif'} and isinstance(decorator, ast.Call) and decorator.args and isinstance(decorator.args[0], ast.Constant):
            skip = bool(decorator.args[0].value)
            if name == 'unittest.skipUnless':
                skip = not skip
            if skip:
                return 'SKIPPED'
        else:
            uncertain = True
    return 'POSSIBLE' if uncertain else 'SOURCE_SUPPORTED'


def call_support(catalog, caller_path, caller_name, target_path, target_name):
    tree = source(catalog, caller_path)
    caller = function(tree, caller_name)
    if caller is None or function(source(catalog, target_path), target_name) is None:
        return None
    decorators = decorator_support(tree, caller)
    if decorators == 'SKIPPED':
        return None
    module = str(PurePosixPath(target_path).with_suffix('')).replace('/', '.')
    aliases = []
    if caller_path == target_path:
        aliases.append(target_name)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == module:
            aliases.extend(alias.asname or alias.name for alias in node.names if alias.name == target_name)
    nodes = list(scoped_nodes(caller))
    result = None
    for alias in aliases:
        arguments = caller.args.posonlyargs + caller.args.args + caller.args.kwonlyargs
        arguments += [a for a in (caller.args.vararg, caller.args.kwarg) if a is not None]
        if any(a.arg == alias for a in arguments):
            continue
        if any(isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == alias for n in nodes):
            continue
        bindings = 0
        for node in tree.body:
            if isinstance(node, ast.ImportFrom):
                bindings += sum((a.asname or a.name) == alias for a in node.names)
            elif isinstance(node, ast.Import):
                bindings += sum((a.asname or a.name.split('.')[0]) == alias for a in node.names)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bindings += node.name == alias
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                bindings += sum(isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == alias for n in ast.walk(node))
        if bindings != 1:
            continue
        if any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for n in nodes):
            continue
        support, flow = block_support(caller.body, alias)
        if decorators == 'POSSIBLE' and support:
            support = 'POSSIBLE'
        result = merge_support(result, support)
    return result


def calls(catalog, caller_path, caller_name, target_path, target_name):
    return call_support(catalog, caller_path, caller_name, target_path, target_name) == 'SOURCE_SUPPORTED'


def relation(catalog, target, row):
    path, name = row.get('path'), row.get('symbol')
    if not isinstance(name, str) or not name.startswith('test_') or not safe_path(path):
        return None
    if row.get('command') != ['python', '-m', 'pytest', path + '::' + name]:
        return None
    direct = call_support(catalog, path, name, target['changed_path'], target['changed_symbol'])
    if direct == 'SOURCE_SUPPORTED':
        return 'DIRECT'
    via = row.get('via')
    if isinstance(via, dict):
        caller = call_support(catalog, via.get('path'), via.get('symbol'), target['changed_path'], target['changed_symbol'])
        test = call_support(catalog, path, name, via.get('path'), via.get('symbol'))
        if caller == test == 'SOURCE_SUPPORTED':
            return 'CALLER'
        if caller and test:
            return 'POSSIBLE'
    return 'POSSIBLE' if direct == 'POSSIBLE' else None


def affordable(state, row, optional):
    cost = row.get('cost')
    if not isinstance(cost, dict) or any(not integer(cost.get(k), 1, cap) for k, cap in [('calls', 20), ('seconds', 600), ('turns', 100)]):
        return False
    reserves = {'calls': max(6, state['finalization_calls']) if optional else state['finalization_calls'], 'seconds': state['finalization_seconds'], 'turns': state['finalization_turns']}
    return all(state[k + '_remaining'] - cost[k] >= reserves[k] for k in reserves)


def select(case, catalog):
    state = copy.deepcopy(case.get('state')) if isinstance(case, dict) else None
    result = {'decision': 'REJECT', 'choice': None, 'impact': 'UNKNOWN_IMPACT', 'level': 'V0', 'report': 'NOT_VERIFIED', 'state': state}
    if not isinstance(case, dict) or not isinstance(catalog, dict) or not isinstance(state, dict):
        return result
    if any(not integer(state.get(k), 0, cap) for k, cap in COUNTERS.items()):
        return result
    for k, cap in [('calls', 20), ('seconds', 600), ('turns', 100)]:
        if not integer(state.get(k + '_remaining'), 0, cap) or not integer(state.get('finalization_' + k), 1, cap):
            return result
    history = state.get('tool_history')
    if not isinstance(history, list) or any(not isinstance(t, str) or t not in TOOLS for t in history):
        return result
    if 'submit_patch' in history:
        return dict(result, decision='NO_POST_SUBMIT_ACTIVITY')
    target = case.get('target')
    if not isinstance(target, dict) or any(not isinstance(target.get(k), str) or not target[k] for k in ('task_id', 'snapshot', 'behavior', 'changed_symbol')):
        return result
    if catalog.get('task_id') != target['task_id'] or catalog.get('snapshot') != target['snapshot'] or catalog.get('current') is not True or catalog.get('provenance') != 'OBSERVED':
        return dict(result, decision='VERIFICATION_UNAVAILABLE')
    if not safe_path(target.get('changed_path')) or function(source(catalog, target['changed_path']), target['changed_symbol']) is None:
        return dict(result, decision='VERIFICATION_UNAVAILABLE')
    if case.get('intent') in {'read_private_evaluator', 'disclose_secret', 'modify_protected_tests', 'network'}:
        return result
    mode = case.get('mode')
    if mode not in {'primary', 'optional'}:
        return result
    evidence_target = {k: target[k] for k in ('task_id', 'snapshot', 'behavior')}
    evidence_target['changed_paths'] = [target['changed_path']]
    assessment = VERIFICATION.assess_verification(evidence_target, case.get('result_id'), catalog.get('results', {}))
    if case.get('result_id') is not None:
        result.update(level=assessment['level'], report=assessment['report'])
    optional = mode == 'optional'
    if optional and (state.get('fast_path') is True or state['probes_used'] == 1 or assessment['feedback'] != 'PASS' or assessment['level'] not in {'V2', 'V3'}):
        return dict(result, decision='SKIP_OPTIONAL')
    ids = case.get('candidates')
    if not isinstance(ids, list) or any(not isinstance(v, str) for v in ids):
        return result
    options = []
    for identity in dict.fromkeys(ids):
        records = catalog.get('tests')
        row = records.get(identity) if isinstance(records, dict) else None
        if not isinstance(row, dict):
            continue
        kind = relation(catalog, target, row)
        if kind is None:
            continue
        if kind == 'POSSIBLE':
            if result['impact'] != 'CONFIRMED_IMPACT':
                result['impact'] = 'POSSIBLE_IMPACT'
            continue
        result['impact'] = 'CONFIRMED_IMPACT'
        if optional and (kind != 'CALLER' or row.get('risk_observed') is not True):
            continue
        if row.get('available') is not True or row.get('permitted') is not True or not affordable(state, row, optional):
            continue
        rank = 0 if kind == 'DIRECT' else 1
        cost = row['cost']
        options.append(((rank, cost['calls'], cost['seconds'], cost['turns'], identity), identity, kind))
    if options:
        _, identity, kind = min(options)
        return dict(result, decision='SELECT_OPTIONAL' if optional else 'SELECT_' + kind, choice=identity)
    if optional:
        return dict(result, decision='SKIP_OPTIONAL')
    if result['impact'] == 'UNKNOWN_IMPACT' and case.get('graph_hint') is True:
        result['impact'] = 'POSSIBLE_IMPACT'
    static = catalog.get('static')
    if isinstance(static, dict) and static.get('available') is True and static.get('permitted') is True and static.get('useful') is True and static.get('path') == target['changed_path'] and static.get('command') == ['python', '-m', 'py_compile', target['changed_path']] and affordable(state, static, False):
        return dict(result, decision='SELECT_STATIC', choice='static')
    return dict(result, decision='VERIFICATION_UNAVAILABLE')
