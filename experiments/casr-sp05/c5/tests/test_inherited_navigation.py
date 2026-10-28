import ast
import hashlib
import json
from pathlib import Path
import unittest
from unittest import mock

from conditional_policy_oracle import EVIDENCE_SCOPE, inspect_source, navigation_decision, select_location
from c3_policy_reference import correction_allowed, evidence_claim_is_supported, feedback_classification, focused_read, recovery_decision

FIX = Path(__file__).resolve().parent / 'fixtures'
CASE_SHA = 'F6872471B40D0DB50DFF79BA57FBCF5F61301B48A0BA5618FCF09D604F8B8BDA'
SOURCES_SHA = 'A3DEB79AE96E25F65842F21DC1A7491477688C56A10132487F62D626DBF07014'


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def pinned(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError('Pinned fixture mismatch: ' + path.name)
    return raw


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
