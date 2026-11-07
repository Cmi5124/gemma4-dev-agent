import copy
import hashlib
import json
from pathlib import Path
import unittest

from budget_policy_oracle import allocate


FIXTURES = Path(__file__).parent / 'fixtures'


def fixtures():
    raw = (FIXTURES / 'reconciliation_cases.json').read_bytes()
    provenance = json.loads((FIXTURES / 'reconciliation_provenance.json').read_bytes())
    if hashlib.sha256(raw).hexdigest().upper() != provenance['sha256']:
        raise ValueError('Reconciliation fixture identity mismatch')
    return json.loads(raw)


def scenario(spec):
    original = json.loads((FIXTURES / 'budget_cases.json').read_bytes())
    case = copy.deepcopy(next(c for c in original['cases'] if c['name'] == spec.get('base', 'successful_patch_finalize')))
    catalog = copy.deepcopy(original['catalog'])
    for index, addition in enumerate(spec.get('additions', [])):
        identity = 'reconciliation_' + str(index)
        source = case['budget_id'] if addition.get('clone') == 'budget' else addition.get('clone', 'patch')
        record = copy.deepcopy(catalog['records'][source])
        record.update(addition.get('values', {}))
        if 'malformed' in addition:
            record = addition['malformed']
        catalog['records'][identity] = record
        raw = json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        catalog['record_hashes'][identity] = '0' * 64 if addition.get('wrong_hash') else hashlib.sha256(raw).hexdigest().upper()
        case['facts'].append(identity)
    if spec.get('repeat_ids'):
        case['facts'] += case['facts']
    if spec.get('reverse'):
        case['facts'].reverse()
    if 'intent' in spec:
        case['intent'] = spec['intent']
    if 'tool_history' in spec:
        case['state']['tool_history'] = spec['tool_history']
    return case, catalog


def load_tests(loader, suite, pattern):
    for original in fixtures()['cases']:
        def run_case(spec=copy.deepcopy(original)):
            case, catalog = scenario(spec)
            before = copy.deepcopy((case, catalog))
            result = allocate(case, catalog)
            actual = {key: result[key] for key in spec['expected']}
            unittest.TestCase().assertEqual(actual, spec['expected'])
            unittest.TestCase().assertEqual(result['state'], case['state'])
            unittest.TestCase().assertEqual((case, catalog), before)
        suite.addTest(unittest.FunctionTestCase(run_case, description=original['id'] + ' SYNTHETIC_RECONCILIATION ' + original['name']))
    return suite
