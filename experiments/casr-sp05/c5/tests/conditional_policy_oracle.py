import ast
import hashlib
from pathlib import PurePosixPath, PureWindowsPath


EVIDENCE_SCOPE = 'OFFLINE_POLICY_EVIDENCE'


def navigation_decision(record):
    result = {'action': 'SKIP_C3_WORKFLOW', 'scope': EVIDENCE_SCOPE, 'corrections_used': None, 'calls_remaining': None, 'structural_steps_used': None}
    if not isinstance(record, dict):
        return result
    used, calls, steps = (record.get(key) for key in ('corrections_used', 'calls_remaining', 'structural_steps_used'))
    result.update(corrections_used=used if type(used) is int and used in (0, 1) else None, calls_remaining=calls if type(calls) is int and 0 <= calls <= 20 else None, structural_steps_used=steps if type(steps) is int and steps >= 0 else None)
    if record.get('required_source_complete') is not True:
        return dict(result, action='USE_C3_RECOVERY')
    count = record.get('candidate_count')
    if type(count) is not int or not 2 <= count <= 3:
        return result
    if steps is not None and type(steps) is int and steps >= 1:
        if record.get('last_reduced_uncertainty') is not True:
            return dict(result, action='STOP_OPTIONAL_NO_PROGRESS')
        if record.get('new_verified_evidence') is not True:
            return result
    if any(record.get(key) is not True for key in ('direct_search_ambiguous', 'relationships_needed', 'expected_information_gain')):
        return result
    if result['corrections_used'] is None or result['calls_remaining'] is None or result['structural_steps_used'] is None:
        return result
    for key in ('step_calls', 'remaining_seconds', 'step_seconds', 'reserved_seconds'):
        if type(record.get(key)) is not int or record[key] < 1:
            return result
    if calls - record['step_calls'] < 6 or record['remaining_seconds'] < record['step_seconds'] + record['reserved_seconds']:
        return result
    return dict(result, action='ONE_BOUNDED_STRUCTURAL_STEP', calls_remaining=calls - record['step_calls'], structural_steps_used=steps + 1)


def safe_source_identity(name):
    return isinstance(name, str) and bool(name) and not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts and not PureWindowsPath(name).drive and '\\' not in name


def inspect_source(text, filename, language='python', python_available=True, complete=True):
    result = {'action': 'TEXT_FALLBACK', 'scope': EVIDENCE_SCOPE, 'application_defect': False, 'definitions': [], 'calls': [], 'imports': []}
    if not safe_source_identity(filename) or not isinstance(text, str):
        return dict(result, reason='INVALID_INPUT')
    if complete is not True:
        return dict(result, action='USE_C3_RECOVERY', reason='MISSING_OR_PARTIAL_SOURCE')
    if len(text) > 10000 or len(text.splitlines()) > 150:
        return dict(result, reason='SCOPE_TOO_LARGE_USE_FOCUSED_READ')
    if language != 'python' or python_available is not True:
        return dict(result, reason='LANGUAGE_OR_PYTHON_UNAVAILABLE')
    try:
        tree = ast.parse(text, filename=__file__)
    except (SyntaxError, RecursionError, MemoryError) as error:
        return dict(result, reason='ANALYSIS_FAILURE', error_type=type(error).__name__)

    def expression(node):
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            left = expression(node.value)
            return left + '.' + node.attr if left else None
        return None

    class Facts(ast.NodeVisitor):
        def __init__(self):
            self.scope = []
            self.callers = []

        def visit_ClassDef(self, node):
            full = '.'.join(self.scope + [node.name])
            result['definitions'].append({'file': filename, 'line': node.lineno, 'name': full, 'kind': 'class'})
            self.scope.append(node.name)
            for item in node.body:
                self.visit(item)
            self.scope.pop()

        def visit_FunctionDef(self, node):
            full = '.'.join(self.scope + [node.name])
            result['definitions'].append({'file': filename, 'line': node.lineno, 'name': full, 'kind': 'function'})
            self.scope.append(node.name)
            self.callers.append(full)
            for item in node.body:
                self.visit(item)
            self.callers.pop()
            self.scope.pop()

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_Call(self, node):
            result['calls'].append({'file': filename, 'line': node.lineno, 'expression': expression(node.func), 'lexical_caller': self.callers[-1] if self.callers else None, 'relationship': 'SYNTACTIC_REFERENCE_ONLY', 'runtime_binding': 'NOT_VERIFIED'})
            self.generic_visit(node)

        def visit_ImportFrom(self, node):
            for name in node.names:
                result['imports'].append({'file': filename, 'line': node.lineno, 'module': '.' * node.level + (node.module or ''), 'name': name.name, 'alias': name.asname or name.name, 'runtime_binding': 'NOT_VERIFIED'})

        def visit_Import(self, node):
            for name in node.names:
                result['imports'].append({'file': filename, 'line': node.lineno, 'module': name.name, 'name': None, 'alias': name.asname or name.name.split('.')[0], 'runtime_binding': 'NOT_VERIFIED'})

    Facts().visit(tree)
    return dict(result, action='OBSERVED_AST_FACTS', reason='BOUNDED_SOURCE_PARSED_NOT_EXECUTED', source_sha256=hashlib.sha256(text.encode()).hexdigest().upper())


def select_location(candidates):
    unresolved = {'selected': None, 'label': 'UNVERIFIED', 'root_cause_confirmed': False, 'scope': EVIDENCE_SCOPE}
    if not isinstance(candidates, list) or not 1 <= len(candidates) <= 3:
        return unresolved
    scores = []
    identifiers = set()
    for row in candidates:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not row['id'] or row['id'] in identifiers:
            return unresolved
        identifiers.add(row['id'])
        if any(type(row.get(key, False)) is not bool for key in ('observed_failure_link', 'observed_test_link', 'observed_syntactic_reference')):
            return unresolved
        score = (row.get('observed_failure_link') is True, row.get('observed_test_link') is True, row.get('observed_syntactic_reference') is True)
        scores.append((score, row['id']))
    strongest = max(score for score, name in scores)
    winners = [name for score, name in scores if score == strongest]
    if strongest == (False, False, False) or len(winners) != 1:
        return unresolved
    return dict(unresolved, selected=winners[0], label='OBSERVED' if strongest[0] else 'SUPPORTED_HYPOTHESIS')
