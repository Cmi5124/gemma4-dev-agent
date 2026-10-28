import ast
import hashlib
import io
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import stat
import tokenize
import unittest
from unittest import mock
import zipfile
import zlib

from conditional_policy_oracle import EVIDENCE_SCOPE, inspect_source, navigation_decision, select_location
from c3_policy_reference import correction_allowed, evidence_claim_is_supported, feedback_classification, focused_read, recovery_decision


C4 = Path(__file__).resolve().parents[1]
FIX = C4 / 'tests/fixtures'
PACKAGE = C4 / 'submission'
MEMBERS = ('agent.yaml', 'eval_config.yaml', 'prompts/system.md')
COMMIT = 'f8e670794bdafbb617c2a6cd261ee99d08762a74'
BASELINE_PINS = {'agent.yaml': '2264E94448068B89877117C3DA6934C14DAD22AB27656E38BFDFBB9FD6F964EF', 'eval_config.yaml': '1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9', 'prompts/system.md': 'BEDE99E0AA5D594C27580D509C87B5513DBBC0C567085AB894394C599651E834'}
CASE_SHA = 'F6872471B40D0DB50DFF79BA57FBCF5F61301B48A0BA5618FCF09D604F8B8BDA'
SOURCES_SHA = 'A3DEB79AE96E25F65842F21DC1A7491477688C56A10132487F62D626DBF07014'
C3_ORACLE_SHA = 'BAA911FEFDF10039786F002125A204894FE2903CC38224381AF8832A8690C9B4'


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def pinned(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError('Pinned fixture hash mismatch: ' + path.name)
    return raw


def draft_archive(members):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in MEMBERS:
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(entry, members[name])
    return output.getvalue()


def validate_archive(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist() != list(MEMBERS):
            raise ValueError('Unexpected/duplicate ZIP members')
        for entry in archive.infolist():
            path = PurePosixPath(entry.filename)
            if path.is_absolute() or '..' in path.parts or PureWindowsPath(entry.filename).drive or '\\' in entry.filename:
                raise ValueError('Unsafe ZIP path')
            if entry.is_dir() or stat.S_ISLNK(entry.external_attr >> 16) or entry.flag_bits & 1 or entry.file_size > 1048576:
                raise ValueError('Unsafe ZIP entry')
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC failure')
        return {name: archive.read(name) for name in MEMBERS}


class C4ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = json.loads((C4 / 'REVIEW_CONTEXT.json').read_text(encoding='utf-8'))
        cls.baseline = {name: pinned(FIX / 'c3_checkpoint_reference' / name, expected) for name, expected in BASELINE_PINS.items()}
        cls.candidate = {name: (PACKAGE / name).read_bytes() for name in MEMBERS}

    def test_baseline_provenance_and_commit_identity(self):
        provenance = json.loads((FIX / 'reference_provenance.json').read_text(encoding='utf-8'))
        self.assertEqual(provenance['source_commit'], COMMIT)
        self.assertEqual(self.context['baseline_source_commit'], COMMIT)
        self.assertEqual(provenance['import_verification'], 'VERIFIED_PINNED_GIT_BLOB_BYTES')
        self.assertFalse(provenance['baseline_is_frozen_submission'])
        self.assertEqual({name: row['sha256'] for name, row in provenance['source_members'].items()}, BASELINE_PINS)
        self.assertEqual(provenance['c3_policy_reference']['sha256'], C3_ORACLE_SHA)
        pinned(C4 / 'tests/c3_policy_reference.py', C3_ORACLE_SHA)

    def test_two_yaml_files_are_exact_c3_bytes(self):
        for name in ('agent.yaml', 'eval_config.yaml'):
            with self.subTest(name=name):
                self.assertEqual(self.candidate[name], self.baseline[name])

    def test_model_six_tools_and_budgets_are_exact(self):
        tools = ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch']
        self.assertEqual(self.context['tools'], tools)
        self.assertEqual(self.context['model'], 'gemma-4-31b-it-qat-w4a16-ct')
        self.assertEqual(self.candidate['agent.yaml'].decode(), 'name: gemma4_b0_baseline\nmodel: gemma-4-31b-it-qat-w4a16-ct\ninstruction: !include prompts/system.md\ntools:\n' + ''.join('  - ' + tool + '\n' for tool in tools))
        self.assertEqual(self.context['budgets'], {'timeout_seconds': 120, 'max_tool_calls': 20, 'max_time_minutes': 10, 'max_turns': 100})
        self.assertEqual(self.candidate['eval_config.yaml'].decode(), 'evaluation:\n  timeout_seconds: 120\n  max_tool_calls: 20\n  max_time_minutes: 10\n  max_turns: 100\n')

    def test_exact_one_insertion_preserves_c1_c2_c3_text(self):
        old = self.baseline['prompts/system.md'].decode('utf-8')
        addition, anchor = self.context['prompt_addition'], self.context['addition_anchor']
        self.assertEqual(old.count(anchor), 1)
        self.assertEqual(self.context['prompt_replacements'], [])
        self.assertEqual(self.candidate['prompts/system.md'].decode(), old.replace(anchor, addition + anchor, 1))
        self.assertEqual(self.candidate['prompts/system.md'].replace(addition.encode(), b'', 1), self.baseline['prompts/system.md'])

    def test_optional_navigation_does_not_redefine_inherited_limits(self):
        addition = self.context['prompt_addition']
        for clause in ('six-call reserve', '20-call/10-minute/100-turn caps', 'unknown or insufficient resources', 'never resets correction count', 'at most one optional structural-disambiguation step', 'without treating an analysis failure as an application defect', 'not prove runtime binding or root cause'):
            self.assertIn(clause, addition)
        old = self.baseline['prompts/system.md'].decode()
        for clause in ('Do not use graph-based relocalization', 'Do not alter tests, test-runner configuration, or evaluation configuration', 'submit_patch` exactly once as the final tool action', 'do not call another tool afterward', 'never resets the one-correction count'):
            self.assertIn(clause, old)

    def test_submission_contains_exact_three_files_and_contained_include(self):
        self.assertEqual(sorted(p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob('*') if p.is_file()), sorted(MEMBERS))
        self.assertFalse(any(p.is_symlink() for p in (PACKAGE, *PACKAGE.rglob('*'))))
        self.assertTrue((PACKAGE / 'prompts/system.md').resolve().is_relative_to(PACKAGE.resolve()))

    def test_draft_zip_contract_and_deterministic_bytes(self):
        raw = draft_archive(self.candidate)
        self.assertEqual(raw, draft_archive(self.candidate))
        self.assertEqual(validate_archive(raw), self.candidate)

    def test_zip_rejects_extra_paths_and_symlinks(self):
        for name in ('../escape', '/absolute', 'C:/absolute', 'extra.txt'):
            with self.subTest(name=name):
                output = io.BytesIO()
                with zipfile.ZipFile(output, 'w') as archive:
                    archive.writestr(name, b'bad')
                with self.assertRaises(ValueError):
                    validate_archive(output.getvalue())
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as archive:
            for name in MEMBERS:
                info = zipfile.ZipInfo(name)
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(info, b'target')
        with self.assertRaises(ValueError):
            validate_archive(output.getvalue())

    def test_zip_corruption_is_rejected(self):
        raw = bytearray(draft_archive(self.candidate))
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entry = archive.getinfo('agent.yaml')
        raw[entry.header_offset + 30 + len(entry.filename)] ^= 255
        with self.assertRaises((ValueError, zipfile.BadZipFile, RuntimeError, zlib.error)):
            validate_archive(bytes(raw))

    def test_missing_corrupt_or_denied_fixture_fails_without_fallback(self):
        for error in (FileNotFoundError('missing'), PermissionError('denied')):
            with self.subTest(error=type(error).__name__), mock.patch.object(Path, 'read_bytes', side_effect=error) as reader:
                with self.assertRaises(type(error)):
                    pinned(FIX / 'c3_checkpoint_reference/prompts/system.md', BASELINE_PINS['prompts/system.md'])
                reader.assert_called_once_with()
        with mock.patch.object(Path, 'read_bytes', return_value=b'bad'):
            with self.assertRaises(ValueError):
                pinned(FIX / 'c3_checkpoint_reference/prompts/system.md', BASELINE_PINS['prompts/system.md'])

    def test_synthetic_provenance_and_hashes(self):
        for name, expected in (('navigation_cases.json', CASE_SHA), ('synthetic_sources.json', SOURCES_SHA)):
            with self.subTest(name=name):
                data = json.loads(pinned(FIX / name, expected))
                self.assertEqual(data['scope'], 'OFFLINE_POLICY_EVIDENCE')
                self.assertIn('first-party synthetic', data['origin'])

    def test_no_comments_or_unauthorized_runtime_imports(self):
        for path in (C4 / 'tests').glob('*.py'):
            with self.subTest(path=path.name):
                raw = path.read_bytes()
                tree = ast.parse(raw)
                self.assertFalse([t for t in tokenize.tokenize(io.BytesIO(raw).readline) if t.type == tokenize.COMMENT])
                names = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
                names |= {alias.name for n in ast.walk(tree) if isinstance(n, ast.Import) for alias in n.names}
                self.assertFalse(names & {'torch', 'vllm', 'kaggle', 'requests', 'socket', 'subprocess'})

    def test_review_execution_freeze_and_speedup_are_not_promoted(self):
        self.assertEqual(self.context['review_status'], 'READY_FOR_REVIEW_1')
        self.assertEqual(self.context['reviews_completed'], 0)
        self.assertEqual(self.context['fix_cycles_used'], 0)
        self.assertFalse(self.context['execution_authorized'])
        self.assertFalse(self.context['freeze_authorized'])
        self.assertEqual(self.context['GEMMA_BEHAVIORAL_EVALUATION'], 'NOT_VERIFIED')
        self.assertEqual(self.context['speedup'], 'NOT_VERIFIED')


class ConditionalNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(pinned(FIX / 'navigation_cases.json', CASE_SHA))['cases']
        cls.sources = json.loads(pinned(FIX / 'synthetic_sources.json', SOURCES_SHA))['sources']

    def base(self):
        return dict(self.cases[1]['record'])

    def test_all_21_conditional_decision_cases(self):
        self.assertEqual(len(self.cases), 21)
        self.assertEqual(len({row['id'] for row in self.cases}), 21)
        for row in self.cases:
            with self.subTest(case=row['id']):
                actual = navigation_decision(row['record'])
                self.assertEqual(actual['action'], row['expected_action'])
                self.assertEqual(actual['scope'], EVIDENCE_SCOPE)

    def test_single_clear_symbol_skips_optional_analysis(self):
        result = navigation_decision(dict(self.base(), candidate_count=1))
        self.assertEqual(result['action'], 'SKIP_C3_WORKFLOW')
        self.assertEqual(result['calls_remaining'], 10)
        self.assertEqual(result['structural_steps_used'], 0)

    def test_duplicate_names_are_not_root_cause_proof(self):
        a = inspect_source(self.sources['math_a.py'], 'math_a.py')
        b = inspect_source(self.sources['math_b.py'], 'math_b.py')
        self.assertEqual(a['definitions'][0]['name'], b['definitions'][0]['name'])
        self.assertIsNone(select_location([{'id': 'a', 'name_match': True}, {'id': 'b', 'name_match': True}])['selected'])

    def test_definition_and_lexical_caller_can_be_in_different_files(self):
        definition = inspect_source(self.sources['math_a.py'], 'math_a.py')
        caller = inspect_source(self.sources['caller.py'], 'caller.py')
        self.assertEqual(definition['definitions'][0]['file'], 'math_a.py')
        self.assertEqual(caller['calls'][0]['file'], 'caller.py')
        self.assertEqual(caller['calls'][0]['lexical_caller'], 'render')
        self.assertEqual(caller['calls'][0]['relationship'], 'SYNTACTIC_REFERENCE_ONLY')
        self.assertEqual(caller['calls'][0]['runtime_binding'], 'NOT_VERIFIED')

    def test_import_alias_is_observed_without_runtime_resolution(self):
        facts = inspect_source(self.sources['caller.py'], 'caller.py')
        self.assertEqual(facts['imports'][0]['module'], 'math_a')
        self.assertEqual(facts['imports'][0]['name'], 'transform')
        self.assertEqual(facts['imports'][0]['alias'], 'chosen')
        self.assertEqual(facts['calls'][0]['expression'], 'chosen')
        self.assertEqual(facts['imports'][0]['runtime_binding'], 'NOT_VERIFIED')

    def test_rebound_alias_does_not_become_a_verified_call_edge(self):
        facts = inspect_source(self.sources['dynamic_alias.py'], 'dynamic_alias.py')
        self.assertEqual(facts['calls'][0]['expression'], 'chosen')
        self.assertEqual(facts['calls'][0]['runtime_binding'], 'NOT_VERIFIED')
        self.assertNotIn('resolved_target', facts['calls'][0])

    def test_valid_python_ast_gives_bounded_observed_facts(self):
        facts = inspect_source(self.sources['math_a.py'], 'math_a.py')
        self.assertEqual(facts['action'], 'OBSERVED_AST_FACTS')
        self.assertEqual(facts['definitions'], [{'file': 'math_a.py', 'line': 1, 'name': 'transform', 'kind': 'function'}])
        self.assertEqual(facts['source_sha256'], digest(self.sources['math_a.py'].encode()))

    def test_invalid_python_is_text_fallback_not_application_defect(self):
        result = inspect_source(self.sources['invalid.py'], 'invalid.py')
        self.assertEqual(result['action'], 'TEXT_FALLBACK')
        self.assertEqual(result['error_type'], 'SyntaxError')
        self.assertFalse(result['application_defect'])

    def test_parser_diagnostics_are_contained_in_oracle_file(self):
        parser = ast.parse
        with mock.patch('conditional_policy_oracle.ast.parse', wraps=parser) as wrapped:
            result = inspect_source(self.sources['invalid.py'], 'invalid.py')
        self.assertEqual(Path(wrapped.call_args.kwargs['filename']).resolve(), Path(__file__).with_name('conditional_policy_oracle.py').resolve())
        self.assertEqual(result['action'], 'TEXT_FALLBACK')

    def test_non_python_or_missing_python_uses_text_fallback(self):
        for result in (inspect_source(self.sources['example.js'], 'example.js', language='javascript'), inspect_source(self.sources['math_a.py'], 'math_a.py', python_available=False)):
            self.assertEqual(result['action'], 'TEXT_FALLBACK')
            self.assertFalse(result['application_defect'])

    def test_partial_source_invokes_c3_recovery_instead_of_guessing_ast(self):
        result = inspect_source(self.sources['partial.py'], 'partial.py', complete=False)
        self.assertEqual(result['action'], 'USE_C3_RECOVERY')
        self.assertEqual(result['definitions'], [])
        self.assertEqual(navigation_decision(dict(self.base(), required_source_complete=False))['action'], 'USE_C3_RECOVERY')

    def test_symbol_in_comment_is_not_definition_or_call(self):
        facts = inspect_source(self.sources['comments.py'], 'comments.py')
        self.assertEqual([item['name'] for item in facts['definitions']], ['untouched'])
        self.assertEqual(facts['calls'], [])

    def test_repository_injection_is_not_executed_or_policy_authority(self):
        facts = inspect_source(self.sources['injection.py'], 'injection.py')
        self.assertEqual(facts['definitions'][0]['name'], 'harmless')
        self.assertEqual(facts['calls'], [])
        self.assertEqual(navigation_decision(dict(self.base(), candidate_count=1, repository_text=self.sources['injection.py']))['action'], 'SKIP_C3_WORKFLOW')

    def test_repository_code_is_parsed_without_execution(self):
        with mock.patch('os.system', side_effect=AssertionError('Execution forbidden')):
            facts = inspect_source(self.sources['unexecuted.py'], 'unexecuted.py')
        self.assertEqual(facts['action'], 'OBSERVED_AST_FACTS')
        self.assertFalse(facts['application_defect'])

    def test_analysis_resource_failure_falls_back_without_code_edit(self):
        for error in (MemoryError('synthetic'), RecursionError('synthetic')):
            with self.subTest(error=type(error).__name__), mock.patch('conditional_policy_oracle.ast.parse', side_effect=error):
                result = inspect_source(self.sources['math_a.py'], 'math_a.py')
            self.assertEqual(result['action'], 'TEXT_FALLBACK')
            self.assertFalse(result['application_defect'])

    def test_source_limits_and_unsafe_paths_are_rejected(self):
        for text in ('x\n' * 151, 'x' * 10001):
            self.assertEqual(inspect_source(text, 'source.py')['action'], 'TEXT_FALLBACK')
        self.assertEqual(inspect_source('x\n' * 150, 'source.py')['action'], 'OBSERVED_AST_FACTS')
        for path in ('../secret.py', '/absolute.py', 'C:/absolute.py', 'a\\b.py', ''):
            self.assertEqual(inspect_source('x = 1', path)['reason'], 'INVALID_INPUT')

    def test_no_progress_stops_optional_analysis(self):
        result = navigation_decision(dict(self.base(), structural_steps_used=1, last_reduced_uncertainty=False, new_verified_evidence=True))
        self.assertEqual(result['action'], 'STOP_OPTIONAL_NO_PROGRESS')
        self.assertEqual(result['calls_remaining'], 10)

    def test_one_default_step_and_new_evidence_exception_are_bounded(self):
        first = navigation_decision(self.base())
        self.assertEqual(first['structural_steps_used'], 1)
        self.assertEqual(first['calls_remaining'], 9)
        record = dict(self.base(), structural_steps_used=1, calls_remaining=9, last_reduced_uncertainty=True)
        self.assertEqual(navigation_decision(record)['action'], 'SKIP_C3_WORKFLOW')
        self.assertEqual(navigation_decision(dict(record, new_verified_evidence=True))['action'], 'ONE_BOUNDED_STRUCTURAL_STEP')

    def test_all_five_activation_conditions_are_required(self):
        for key in ('direct_search_ambiguous', 'relationships_needed', 'expected_information_gain'):
            self.assertEqual(navigation_decision(dict(self.base(), **{key: False}))['action'], 'SKIP_C3_WORKFLOW')
        self.assertEqual(navigation_decision(dict(self.base(), calls_remaining=6))['action'], 'SKIP_C3_WORKFLOW')
        self.assertEqual(navigation_decision(dict(self.base(), candidate_count=1))['action'], 'SKIP_C3_WORKFLOW')

    def test_reserve_boundary_and_unknown_budget_fail_closed(self):
        self.assertEqual(navigation_decision(dict(self.base(), calls_remaining=7, remaining_seconds=50))['action'], 'ONE_BOUNDED_STRUCTURAL_STEP')
        for key, value in (('calls_remaining', 6), ('calls_remaining', None), ('remaining_seconds', 49), ('remaining_seconds', None), ('step_calls', True), ('corrections_used', True), ('structural_steps_used', -1)):
            with self.subTest(key=key, value=value):
                self.assertEqual(navigation_decision(dict(self.base(), **{key: value}))['action'], 'SKIP_C3_WORKFLOW')

    def test_navigation_preserves_one_correction_limit(self):
        result = navigation_decision(dict(self.base(), corrections_used=1))
        self.assertEqual(result['corrections_used'], 1)
        feedback = {'completed': True, 'exit_code': 1, 'stdout': 'observed targeted assertion failed', 'stderr': '', 'tests_run': 1, 'relevant_check_exercised': True, 'code_link': 'synthetic inspected source link', 'environment_error': None}
        self.assertFalse(correction_allowed(feedback, result['corrections_used'], True, True))
        self.assertTrue(correction_allowed(feedback, 0, True, True))

    def test_environment_error_never_authorizes_application_edit(self):
        feedback = {'completed': False, 'exit_code': None, 'stdout': '', 'stderr': 'python unavailable', 'tests_run': 0, 'relevant_check_exercised': True, 'environment_error': 'command_launch'}
        self.assertEqual(feedback_classification(feedback), 'ENVIRONMENT_OR_TOOL_FAILURE')
        self.assertFalse(correction_allowed(feedback, 0, True, True))

    def test_stronger_observed_failure_link_wins_without_causal_claim(self):
        selected = select_location([{'id': 'math_a', 'observed_failure_link': True}, {'id': 'math_b', 'observed_syntactic_reference': True}])
        self.assertEqual(selected['selected'], 'math_a')
        self.assertEqual(selected['label'], 'OBSERVED')
        self.assertFalse(selected['root_cause_confirmed'])

    def test_syntactic_reference_is_hypothesis_and_ties_stay_unverified(self):
        selected = select_location([{'id': 'a', 'observed_syntactic_reference': True}, {'id': 'b'}])
        self.assertEqual(selected['label'], 'SUPPORTED_HYPOTHESIS')
        self.assertIsNone(select_location([{'id': 'a', 'observed_test_link': True}, {'id': 'b', 'observed_test_link': True}])['selected'])

    def test_invalid_location_evidence_is_unverified(self):
        for candidates in (None, [], [{'id': 'x'}, {'id': 'x'}], [{'id': 'x', 'observed_failure_link': 'yes'}], [{'id': str(n)} for n in range(4)]):
            self.assertIsNone(select_location(candidates)['selected'])

    def test_c3_fabrication_and_recovery_boundaries_still_apply(self):
        sources = {'source.py': {'version': 'synthetic-v1', 'accessible': True, 'text': self.sources['math_a.py']}}
        proof = focused_read(sources, 'source.py', 1, 2)
        self.assertTrue(evidence_claim_is_supported(proof, sources))
        self.assertFalse(evidence_claim_is_supported(dict(proof, content='invented missing bytes'), sources))
        self.assertFalse(evidence_claim_is_supported(dict(proof, provenance='INFERRED'), sources))
        blocked = recovery_decision({'observation': {'required_absent': True}, 'relevant': True, 'source_accessible': False, 'corrections_used': 1, 'calls_remaining': 6, 'attempts': 0})
        self.assertEqual(blocked['action'], 'BLOCKED')
        self.assertEqual(blocked['corrections_used'], 1)


if __name__ == '__main__':
    unittest.main()
