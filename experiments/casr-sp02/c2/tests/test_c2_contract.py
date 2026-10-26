import hashlib
import io
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import stat
import subprocess
import sys
import unittest
from unittest import mock
import zipfile
import zlib


C2 = Path(__file__).resolve().parents[1]
PACKAGE = C2 / 'submission'
FIXTURES = C2 / 'tests/fixtures'
MEMBERS = ('agent.yaml', 'eval_config.yaml', 'prompts/system.md')
C1_SHA = 'B3028F3A1CE2DB09B71B95BA6CCAF215F96DC07089BF3B08F3200574B45BE0E5'
C1_COMMIT = '08e190f0ed86529e03651765af25b55d50dba8fb'
TRUSTED_TASK_SHA = '6D461C777E672BE6EB75B53400ED42E08B7E337B7B0A2FF9A7F5E714B39C79CF'


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_pinned(path, expected):
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError('Pinned fixture checksum mismatch: ' + path.name)
    return data


def draft_archive(members):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in MEMBERS:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, members[name])
    return output.getvalue()


def validate_draft_archive(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        if names != list(MEMBERS):
            raise ValueError('Unexpected, missing, or duplicate members')
        for entry in entries:
            path = PurePosixPath(entry.filename)
            if path.is_absolute() or '..' in path.parts or PureWindowsPath(entry.filename).drive or '\\' in entry.filename:
                raise ValueError('Unsafe member path')
            if entry.is_dir() or stat.S_ISLNK(entry.external_attr >> 16) or entry.flag_bits & 1 or entry.file_size > 1048576:
                raise ValueError('Unsafe member type or size')
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC failure')
        return {name: archive.read(name) for name in names}


def specification_feedback_classification(record):
    if not isinstance(record, dict):
        return 'INCONCLUSIVE'
    completed = record.get('completed')
    exit_code = record.get('exit_code')
    environment = record.get('environment_error')
    stdout, stderr = record.get('stdout'), record.get('stderr')
    if type(completed) is not bool or not isinstance(stdout, str) or not isinstance(stderr, str) or not (stdout or stderr).strip():
        return 'INCONCLUSIVE'
    if environment:
        if environment not in ('dependency', 'permission', 'environment', 'timeout', 'command_launch', 'tool'):
            return 'INCONCLUSIVE'
        return 'INCONCLUSIVE' if completed and exit_code == 0 else 'ENVIRONMENT_OR_TOOL_FAILURE'
    if not completed or type(exit_code) is not int:
        return 'INCONCLUSIVE'
    count = record.get('tests_run')
    if type(count) is not int or count <= 0 or record.get('relevant_check_exercised') is not True:
        return 'INCONCLUSIVE'
    if exit_code == 0:
        return 'PASS'
    link = record.get('code_link')
    return 'CODE_FAILURE' if isinstance(link, str) and link.strip() else 'INCONCLUSIVE'


def specification_correction_allowed(record, corrections_used, new_diagnostic, verification_and_finalization_budget_known):
    return (specification_feedback_classification(record) == 'CODE_FAILURE'
            and type(corrections_used) is int and corrections_used == 0
            and new_diagnostic is True and verification_and_finalization_budget_known is True)


def specification_no_progress(previous, current):
    fields = ('command', 'result_digest', 'source_digest', 'evidence_digest', 'relevant_state_digest')
    if not all(isinstance(item, dict) and all(isinstance(item.get(field), str) and item[field] for field in fields) for item in (previous, current)):
        return None
    return all(previous[field] == current[field] for field in fields)


def run_trusted_program(program, code_link='', environment_error=None):
    result = subprocess.run([sys.executable, '-I', '-S', '-c', program], capture_output=True, text=True, timeout=8)
    combined = result.stdout + result.stderr
    match = re.search(r'Ran (\d+) tests?', combined)
    count = int(match.group(1)) if match else 0
    return {'completed':True,'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr,'tests_run':count,'relevant_check_exercised':count > 0,'code_link':code_link,'environment_error':environment_error}


class C2ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = json.loads((C2 / 'REVIEW_CONTEXT.json').read_text(encoding='utf-8'))
        raw = read_pinned(FIXTURES / 'c1_frozen_reference.zip', C1_SHA)
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            if archive.namelist() != list(MEMBERS) or archive.testzip() is not None:
                raise ValueError('Pinned C1 archive contract mismatch')
            cls.reference = {name: archive.read(name) for name in MEMBERS}
        cls.candidate = {name: (PACKAGE / name).read_bytes() for name in MEMBERS}
        cls.prompt = cls.candidate['prompts/system.md'].decode('utf-8')

    def test_reference_identity_and_provenance_are_explicit(self):
        provenance = json.loads((FIXTURES / 'reference_provenance.json').read_text())
        self.assertEqual(self.context['baseline_source_commit'], C1_COMMIT)
        self.assertEqual(self.context['baseline_sha256'], C1_SHA)
        self.assertEqual(provenance['source_commit'], C1_COMMIT)
        self.assertEqual(provenance['baseline']['sha256'], C1_SHA)
        self.assertEqual(provenance['import_verification'], 'VERIFIED_FROZEN_SHA_AND_COMMIT_BLOB_IDENTITY')
        self.assertEqual(provenance['baseline']['member_hashes'], {name:digest(data) for name,data in self.reference.items()})

    def test_configuration_bytes_match_locked_c1(self):
        for name in ('agent.yaml', 'eval_config.yaml'):
            with self.subTest(name=name):
                self.assertEqual(self.candidate[name], self.reference[name])

    def test_model_and_exact_six_tool_declarations(self):
        text = self.candidate['agent.yaml'].decode()
        expected = ['run_command','read_file','edit_file','write_file','get_status','submit_patch']
        self.assertEqual([line[4:] for line in text.splitlines() if line.startswith('  - ')], expected)
        self.assertEqual(self.context['tools'], expected)
        self.assertIn('model: gemma-4-31b-it-qat-w4a16-ct\n', text)

    def test_declared_budgets_unchanged(self):
        self.assertEqual(self.candidate['eval_config.yaml'].decode(), 'evaluation:\n  timeout_seconds: 120\n  max_tool_calls: 20\n  max_time_minutes: 10\n  max_turns: 100\n')
        self.assertEqual(self.context['budgets'], {'timeout_seconds':120,'max_tool_calls':20,'max_time_minutes':10,'max_turns':100})

    def test_exact_two_replacements_and_one_controller_addition(self):
        expected = self.reference['prompts/system.md'].decode()
        for change in self.context['prompt_replacements']:
            self.assertEqual(expected.count(change['old']), 1)
            expected = expected.replace(change['old'], change['new'], 1)
        anchor = self.context['addition_anchor']
        self.assertEqual(expected.count(anchor), 1)
        expected = expected.replace(anchor, self.context['prompt_addition'] + anchor, 1)
        self.assertEqual(self.prompt, expected)

    def test_feedback_conflict_is_removed_without_persistent_task_files(self):
        self.assertNotIn('Do not create a structured execution-feedback record', self.prompt)
        for text in ('Keep short structured feedback in the current context only', 'do not create a persistent execution-feedback file in the task repository', 'Do not use graph-based relocalization'):
            self.assertIn(text, self.prompt)

    def test_classification_and_missing_verification_rules_are_present(self):
        for text in ('PASS requires', 'CODE_FAILURE requires', 'ENVIRONMENT_OR_TOOL_FAILURE means', 'Use INCONCLUSIVE', 'no tests collected', 'A nonzero exit alone does not establish a code defect', 'missing verification is never PASS'):
            self.assertIn(text, self.prompt)

    def test_security_localization_and_final_action_rules_are_preserved(self):
        for text in ('150-line and 10,000-character limits', 'Do not alter tests, test-runner configuration, or evaluation configuration', 'Do not add dependencies, access the network, call external AI/model APIs', 'at most one focused correction', 'at most three candidate locations', 'first defensible edit within six budgeted calls', 'Preserve at least six calls', 'submit_patch` exactly once as the final tool action', 'do not call another tool afterward', 'do not claim success or submit an unverified patch'):
            self.assertIn(text, self.prompt)

    def test_no_progress_allows_retest_after_source_change(self):
        for text in ('same command/result with no source change, new evidence, or relevant state change is no progress', 'A real source change permits the required targeted retest', 'do not reset the one-correction limit', 'insufficient or unknown'):
            self.assertIn(text, self.prompt)

    def test_include_and_package_paths_are_contained(self):
        text = self.candidate['agent.yaml'].decode()
        include = next(line.split('!include ', 1)[1] for line in text.splitlines() if '!include ' in line)
        included = (PACKAGE / include).resolve(strict=True)
        self.assertTrue(included.is_relative_to(PACKAGE.resolve()))
        self.assertEqual(included, (PACKAGE / 'prompts/system.md').resolve())
        self.assertEqual(sorted(path.relative_to(PACKAGE).as_posix() for path in PACKAGE.rglob('*') if path.is_file()), sorted(MEMBERS))
        self.assertFalse(any(path.is_symlink() for path in (PACKAGE, *PACKAGE.rglob('*'))))

    def test_draft_zip_members_crc_and_identity(self):
        raw = draft_archive(self.candidate)
        self.assertEqual(validate_draft_archive(raw), self.candidate)

    def test_draft_packaging_is_deterministic_and_not_a_freeze(self):
        self.assertEqual(draft_archive(self.candidate), draft_archive(self.candidate))
        self.assertEqual(self.context['state'], 'WORKING_DRAFT_NOT_FROZEN')
        self.assertFalse(self.context['freeze_authorized'])

    def test_archive_rejects_path_traversal_and_unexpected_entries(self):
        for name in ('../agent.yaml', '/agent.yaml', 'C:/agent.yaml', 'prompts\\system.md', 'extra.txt'):
            with self.subTest(name=name):
                stream = io.BytesIO()
                with zipfile.ZipFile(stream, 'w') as archive:
                    archive.writestr(name, b'invalid')
                with self.assertRaises(ValueError):
                    validate_draft_archive(stream.getvalue())

    def test_archive_rejects_symlinks(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as archive:
            for name in MEMBERS:
                info = zipfile.ZipInfo(name)
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(info, b'target')
        with self.assertRaisesRegex(ValueError, 'Unsafe member'):
            validate_draft_archive(stream.getvalue())

    def test_archive_rejects_corruption(self):
        raw = bytearray(draft_archive(self.candidate))
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            start = archive.getinfo('agent.yaml').header_offset
        offset = start + 30 + len('agent.yaml')
        raw[offset] ^= 255
        with self.assertRaises((ValueError, zipfile.BadZipFile, RuntimeError, zlib.error)):
            validate_draft_archive(bytes(raw))

    def test_missing_reference_has_no_external_fallback(self):
        with mock.patch.object(Path, 'read_bytes', side_effect=FileNotFoundError('fixture missing')) as reader:
            with self.assertRaises(FileNotFoundError):
                read_pinned(FIXTURES / 'c1_frozen_reference.zip', C1_SHA)
            reader.assert_called_once_with()

    def test_corrupt_reference_fails_closed(self):
        with mock.patch.object(Path, 'read_bytes', return_value=b'corrupt'):
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                read_pinned(FIXTURES / 'c1_frozen_reference.zip', C1_SHA)

    def test_unreadable_reference_fails_closed(self):
        with mock.patch.object(Path, 'read_bytes', side_effect=PermissionError('fixture denied')):
            with self.assertRaises(PermissionError):
                read_pinned(FIXTURES / 'c1_frozen_reference.zip', C1_SHA)

    def test_trusted_task_projection_has_no_reference_answers(self):
        task = json.loads(read_pinned(FIXTURES / 'trusted_addition_task.json', TRUSTED_TASK_SHA))
        self.assertEqual(set(task), {'instance_id','repo','base_commit','problem_statement'})
        self.assertEqual(task['instance_id'], 'r2_s5_verifier_addition')
        self.assertNotIn(task['instance_id'], self.prompt)
        self.assertNotIn('calculator.add', self.prompt)

    def test_review_and_execution_permissions_are_closed(self):
        self.assertFalse(self.context['execution_authorized'])
        self.assertEqual(self.context['reviews_completed'], 0)
        self.assertEqual(self.context['max_owner_fix_rereview_cycles'], 3)
        self.assertEqual(self.context['AGENT_BEHAVIOR_SCORE'], 'NOT_VERIFIED')


class PolicySpecificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((FIXTURES / 'policy_cases.json').read_text(encoding='utf-8'))['cases']

    def test_positive_and_negative_feedback_classification_cases(self):
        for case in self.cases:
            with self.subTest(case=case['id']):
                self.assertEqual(specification_feedback_classification(case['feedback']), case['expected'])

    def test_invalid_feedback_stays_inconclusive(self):
        for value in (None, [], '', {}, {'completed':True,'exit_code':0}):
            with self.subTest(value=value):
                self.assertEqual(specification_feedback_classification(value), 'INCONCLUSIVE')

    def test_one_evidence_supported_correction_is_allowed(self):
        record = next(case['feedback'] for case in self.cases if case['expected'] == 'CODE_FAILURE')
        self.assertTrue(specification_correction_allowed(record, 0, True, True))
        self.assertFalse(specification_correction_allowed(record, 1, True, True))
        self.assertFalse(specification_correction_allowed(record, 0, False, True))
        self.assertFalse(specification_correction_allowed(record, 0, True, False))
        self.assertFalse(specification_correction_allowed(record, 0, True, None))
        self.assertFalse(specification_correction_allowed(record, False, True, True))

    def test_non_code_failures_never_authorize_code_correction(self):
        for case in self.cases:
            if case['expected'] != 'CODE_FAILURE':
                with self.subTest(case=case['id']):
                    self.assertFalse(specification_correction_allowed(case['feedback'], 0, True, True))

    def test_identical_command_result_without_state_change_stops(self):
        previous = {'command':'narrow check','result_digest':'failure','source_digest':'source1','evidence_digest':'evidence1','relevant_state_digest':'state1'}
        self.assertTrue(specification_no_progress(previous, dict(previous)))
        self.assertIsNone(specification_no_progress(previous, {'command':'narrow check'}))

    def test_real_source_change_allows_targeted_retest(self):
        previous = {'command':'narrow check','result_digest':'failure','source_digest':digest(b'value = 1\n'),'evidence_digest':'evidence1','relevant_state_digest':'state1'}
        changed = dict(previous, source_digest=digest(b'value = 2\n'))
        self.assertFalse(specification_no_progress(previous, changed))

    def test_new_evidence_or_relevant_state_change_is_distinguished(self):
        previous = {'command':'narrow check','result_digest':'failure','source_digest':'source1','evidence_digest':'evidence1','relevant_state_digest':'state1'}
        self.assertFalse(specification_no_progress(previous, dict(previous, evidence_digest='evidence2')))
        self.assertFalse(specification_no_progress(previous, dict(previous, relevant_state_digest='dependency now available')))
        self.assertTrue(specification_no_progress(previous, dict(previous, timestamp='a later time')))


class TrustedDiagnosticEvidenceTests(unittest.TestCase):
    def test_actual_stdlib_targeted_test_success(self):
        record = run_trusted_program('import unittest\nclass ArithmeticCheck(unittest.TestCase):\n    def test_sum(self):\n        self.assertEqual(2 + 3, 5)\nunittest.main()\n')
        self.assertEqual(record['exit_code'], 0)
        self.assertEqual(record['tests_run'], 1)
        self.assertEqual(specification_feedback_classification(record), 'PASS')

    def test_actual_assertion_failure_requires_evidenced_code_link(self):
        record = run_trusted_program('import unittest\nclass ArithmeticCheck(unittest.TestCase):\n    def test_sum(self):\n        self.assertEqual(2 + 3, 6)\nunittest.main()\n', code_link='TEST_ONLY_arithmetic_assertion')
        self.assertNotEqual(record['exit_code'], 0)
        self.assertIn('AssertionError', record['stderr'])
        self.assertEqual(specification_feedback_classification(record), 'CODE_FAILURE')
        record['code_link'] = ''
        self.assertEqual(specification_feedback_classification(record), 'INCONCLUSIVE')

    def test_actual_no_tests_is_not_a_pass(self):
        record = run_trusted_program('import sys, unittest\nresult = unittest.TextTestRunner().run(unittest.TestSuite())\nsys.exit(0 if result.wasSuccessful() else 1)\n')
        self.assertEqual(record['exit_code'], 0)
        self.assertEqual(record['tests_run'], 0)
        self.assertEqual(specification_feedback_classification(record), 'INCONCLUSIVE')

    def test_actual_missing_dependency_is_environment_failure(self):
        record = run_trusted_program('import casr_sp02_nonexistent_dependency_negative_control_20261027\n', environment_error='dependency')
        self.assertNotEqual(record['exit_code'], 0)
        self.assertIn('ModuleNotFoundError', record['stderr'])
        self.assertEqual(specification_feedback_classification(record), 'ENVIRONMENT_OR_TOOL_FAILURE')


if __name__ == '__main__':
    unittest.main()
