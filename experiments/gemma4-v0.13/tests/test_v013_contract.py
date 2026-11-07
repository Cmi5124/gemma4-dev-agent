import ast
import copy
import hashlib
import io
import json
from pathlib import Path
import stat
import tokenize
import unittest
import zipfile

from budget_case_runner import CONTROLS, evaluate
from budget_policy_oracle import allocate


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'tests/fixtures'


def data():
    return json.loads((FIXTURES / 'budget_cases.json').read_bytes())


class ContractTests(unittest.TestCase):
    def test_frozen_parent_archive_and_members(self):
        raw = (FIXTURES / 'v012_frozen_reference.zip').read_bytes()
        provenance = json.loads((FIXTURES / 'provenance.json').read_bytes())
        self.assertEqual(len(raw), 10937)
        self.assertEqual(hashlib.sha256(raw).hexdigest().upper(), '6A4CA87807C7B009188A883C3269A87597B0BDE50E7655DF3046C2E0AD6A6B56')
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()), {'agent.yaml', 'eval_config.yaml', 'prompts/system.md'})
            self.assertEqual(len(archive.infolist()), 3)
            for info in archive.infolist():
                self.assertFalse(info.is_dir())
                self.assertFalse(stat.S_ISLNK(info.external_attr >> 16))
                self.assertEqual(hashlib.sha256(archive.read(info.filename)).hexdigest().upper(), provenance['parent_members'][info.filename])

    def test_yaml_model_nine_tools_and_budgets_unchanged(self):
        with zipfile.ZipFile(FIXTURES / 'v012_frozen_reference.zip') as archive:
            for name in ('agent.yaml', 'eval_config.yaml'):
                self.assertEqual((ROOT / 'submission' / name).read_bytes(), archive.read(name))
        tools = [line[4:] for line in (ROOT / 'submission/agent.yaml').read_text().splitlines() if line.startswith('  - ')]
        self.assertEqual(tools, ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch', 'get_code_neighbors', 'search_similar_code', 'get_code_subgraph'])
        self.assertIn('model: gemma-4-31b-it-qat-w4a16-ct', (ROOT / 'submission/agent.yaml').read_text())
        self.assertEqual(hashlib.sha256((ROOT / 'submission/eval_config.yaml').read_bytes()).hexdigest().upper(), '1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9')
        self.assertEqual(sorted(p.relative_to(ROOT / 'submission').as_posix() for p in (ROOT / 'submission').rglob('*') if p.is_file()), ['agent.yaml', 'eval_config.yaml', 'prompts/system.md'])

    def test_exact_two_scoped_prompt_replacements(self):
        contract = json.loads((ROOT / 'PROMPT_CHANGE_CONTRACT.json').read_bytes())
        with zipfile.ZipFile(FIXTURES / 'v012_frozen_reference.zip') as archive:
            text = archive.read('prompts/system.md').decode()
        self.assertEqual(len(contract['replacements']), 2)
        for replacement in contract['replacements']:
            self.assertEqual(text.count(replacement['old']), 1)
            text = text.replace(replacement['old'], replacement['new'])
        self.assertEqual(text.encode(), (ROOT / 'submission/prompts/system.md').read_bytes())
        for name, row in contract['candidate_members'].items():
            raw = (ROOT / 'submission' / name).read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest().upper()), (row['bytes'], row['sha256']))

    def test_inherited_controller_sections_preserved(self):
        with zipfile.ZipFile(FIXTURES / 'v012_frozen_reference.zip') as archive:
            parent = archive.read('prompts/system.md').decode()
        child = (ROOT / 'submission/prompts/system.md').read_text()
        for start, end in [('Patch-Test-Repair feedback controller', 'Evidence-based context preservation'), ('Conditional code intelligence', 'Use only these nine registered tools')]:
            self.assertEqual(parent.split(start, 1)[1].split(end, 1)[0], child.split(start, 1)[1].split(end, 1)[0])
        for header in ('Localization and adaptive issue routing', 'Patch-Test-Repair feedback controller', 'Verification evidence and bounded regression', 'Evidence-based context preservation and recovery', 'Conditional graph retrieval'):
            self.assertEqual(child.count(header), 1)

    def test_fixture_identity_and_groups(self):
        provenance = json.loads((FIXTURES / 'provenance.json').read_bytes())
        self.assertEqual(hashlib.sha256((FIXTURES / 'budget_cases.json').read_bytes()).hexdigest().upper(), provenance['cases_sha256'])
        dataset = data()
        self.assertEqual(len(dataset['cases']), provenance['case_count'])
        self.assertEqual(len({c['id'] for c in dataset['cases']}), len(dataset['cases']))
        self.assertEqual({c['group'] for c in dataset['cases']}, {'NORMAL', 'BOUNDARY', 'INVALID', 'ENVIRONMENT', 'SECURITY', 'REGRESSION'})

    def test_syntax_and_no_explanatory_comments(self):
        for path in (ROOT / 'tests').glob('*.py'):
            raw = path.read_bytes()
            ast.parse(raw)
            self.assertEqual([t for t in tokenize.tokenize(io.BytesIO(raw).readline) if t.type == tokenize.COMMENT], [])

    def test_budget_plans_do_not_mutate_or_replenish_state(self):
        dataset = data()
        for case in dataset['cases']:
            before = copy.deepcopy((case, dataset['catalog']))
            result = evaluate(case, dataset['catalog'])
            self.assertEqual(result['state'], case['state'])
            self.assertEqual((case, dataset['catalog']), before)

    def test_eight_faulty_controls_have_semantic_witnesses(self):
        witnesses = {'reset_counters': 'stage_change_does_not_reset', 'always_localize': 'simple_fast_patch', 'ignore_reserve': 'reserve_equal_no_initial_patch', 'unknown_unlimited': 'unknown_calls_no_exploration', 'resubmit': 'no_post_submit', 'static_as_runtime': 'static_not_runtime', 'environment_is_code': 'dependency_not_code', 'force_graph': 'simple_fast_patch'}
        dataset = data()
        self.assertEqual(set(witnesses), CONTROLS)
        for control, name in witnesses.items():
            case = next(c for c in dataset['cases'] if c['name'] == name)
            expected = dict(case['expected'], state=case['state'])
            self.assertEqual(evaluate(case, dataset['catalog']), expected)
            self.assertNotEqual(evaluate(case, dataset['catalog'], control), expected)

    def test_malformed_inputs_fail_closed(self):
        dataset = data()
        self.assertEqual(allocate(None, dataset['catalog'])['action'], 'REPORT_BLOCKER')
        self.assertEqual(allocate(dataset['cases'][0], None)['action'], 'REPORT_BLOCKER')
        for value in (True, -1, 21, 1.5):
            case = copy.deepcopy(dataset['cases'][0])
            case['state']['calls_remaining'] = value
            self.assertEqual(allocate(case, dataset['catalog'])['reason'], 'INVALID_INPUT')

    def test_no_execution_or_extra_stage_tool(self):
        tree = ast.parse((ROOT / 'tests/budget_policy_oracle.py').read_bytes())
        imports = {n.names[0].name for n in ast.walk(tree) if isinstance(n, ast.Import)}
        self.assertEqual(imports, {'copy', 'hashlib', 'importlib.util', 'json'})
        self.assertFalse(any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in {'exec', 'eval', 'compile', '__import__'} for n in ast.walk(tree)))

    def test_stage_policy_keeps_reserve_and_finalization_wording(self):
        text = (ROOT / 'submission/prompts/system.md').read_text()
        for phrase in ('LOCALIZE', 'PATCH', 'VERIFY', 'RECOVER', 'FINALIZE', 'six-call verification/correction/final-review reserve', 'Unknown resources are not unlimited', 'A stage change consumes no extra tool call'):
            self.assertIn(phrase, text)
        self.assertNotIn('only for a defensible, verified patch;', text)
        self.assertIn('only for a defensible, evidence-supported patch with its observed verification level and limitations stated;', text)

    def test_source_provenance_records_are_not_runtime_telemetry(self):
        provenance = json.loads((FIXTURES / 'provenance.json').read_bytes())
        self.assertIn('synthetic assumptions', provenance['origin'])
        dataset = data()
        catalog = copy.deepcopy(dataset['catalog'])
        catalog['records'][dataset['cases'][0]['budget_id']]['calls_remaining'] = 20
        self.assertEqual(allocate(dataset['cases'][0], catalog)['reason'], 'TELEMETRY_NOT_VERIFIED')


def load_tests(loader, suite, pattern):
    dataset = data()
    provenance = json.loads((FIXTURES / 'provenance.json').read_bytes())
    if hashlib.sha256((FIXTURES / 'budget_cases.json').read_bytes()).hexdigest().upper() != provenance['cases_sha256']:
        raise ValueError('Fixture identity mismatch')
    for original in dataset['cases']:
        def run_case(case=copy.deepcopy(original)):
            expected = dict(case['expected'], state=case['state'])
            unittest.TestCase().assertEqual(evaluate(case, dataset['catalog']), expected)
        suite.addTest(unittest.FunctionTestCase(run_case, description=original['id'] + ' SYNTHETIC_STAGE_BUDGET ' + original['name']))
    return suite
