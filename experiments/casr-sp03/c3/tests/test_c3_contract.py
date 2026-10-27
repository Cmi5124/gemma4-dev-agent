import ast
import copy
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

from recovery_policy_oracle import correction_allowed, evidence_claim_is_supported, evidence_status, feedback_classification, focused_read, recovery_decision, retest_allowed


C3 = Path(__file__).resolve().parents[1]
PACKAGE = C3 / 'submission'
FIXTURES = C3 / 'tests/fixtures'
MEMBERS = ('agent.yaml', 'eval_config.yaml', 'prompts/system.md')
C2_COMMIT = '5fc472dbf2e70f091ae13bf7977d7b7b5fa06307'
C2_SHA = '63E6956F57E6C34F6E7B6D593B1A2E1A25772F91EA66624EECB1E412125EADB6'
PINS = {'c2_frozen_reference.zip': C2_SHA, 'recovery_cases.json': '222785DC2F2BE37CA73F991E8BB0D5F8E2AF784688EC3EAAC35B2D4D92D0ADBB', 'synthetic_sources.json': '919DC0BFEABBD18447ECAF8D8EF05F5E4928C0190ABDEE1AE2330B0124DCCD3F'}
MEMBER_PINS = {'agent.yaml': '2264E94448068B89877117C3DA6934C14DAD22AB27656E38BFDFBB9FD6F964EF', 'eval_config.yaml': '1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9', 'prompts/system.md': '6460448EBEBE87953531D6528AC1979FA72952A7810153039BEBD617D00B91F2'}


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_pinned(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError('Pinned fixture checksum mismatch: ' + path.name)
    return raw


def draft_archive(members):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in MEMBERS:
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, members[name])
    return output.getvalue()


def validate_archive(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if [item.filename for item in entries] != list(MEMBERS):
            raise ValueError('Unexpected, missing or duplicate ZIP members')
        for item in entries:
            path = PurePosixPath(item.filename)
            if path.is_absolute() or '..' in path.parts or PureWindowsPath(item.filename).drive or '\\' in item.filename:
                raise ValueError('Unsafe ZIP path')
            if item.is_dir() or stat.S_ISLNK(item.external_attr >> 16) or item.flag_bits & 1 or item.file_size > 1048576:
                raise ValueError('Unsafe ZIP member')
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC failure')
        return {name: archive.read(name) for name in MEMBERS}


class C3ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = json.loads((C3 / 'REVIEW_CONTEXT.json').read_text(encoding='utf-8'))
        cls.reference = validate_archive(read_pinned(FIXTURES / 'c2_frozen_reference.zip', C2_SHA))
        cls.candidate = {name: (PACKAGE / name).read_bytes() for name in MEMBERS}
        cls.prompt = cls.candidate['prompts/system.md'].decode('utf-8')

    def test_pinned_c2_archive_members_and_provenance(self):
        provenance = json.loads((FIXTURES / 'reference_provenance.json').read_text(encoding='utf-8'))
        self.assertEqual(self.context['baseline_source_commit'], C2_COMMIT)
        self.assertEqual(self.context['baseline_sha256'], C2_SHA)
        self.assertEqual(provenance['source_commit'], C2_COMMIT)
        self.assertEqual(provenance['baseline']['sha256'], C2_SHA)
        self.assertEqual(provenance['baseline']['bytes'], 3781)
        self.assertEqual(provenance['baseline']['member_hashes'], MEMBER_PINS)
        self.assertEqual({name: digest(value) for name, value in self.reference.items()}, MEMBER_PINS)
        self.assertEqual(provenance['import_verification'], 'VERIFIED_FROZEN_SHA_AND_COMMIT_BLOB_IDENTITY')

    def test_yaml_bytes_are_identical_to_c2(self):
        for name in ('agent.yaml', 'eval_config.yaml'):
            with self.subTest(name=name):
                self.assertEqual(self.candidate[name], self.reference[name])

    def test_exact_model_and_six_tool_contract(self):
        expected = ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch']
        yaml = self.candidate['agent.yaml'].decode('utf-8')
        self.assertEqual([line[4:] for line in yaml.splitlines() if line.startswith('  - ')], expected)
        self.assertEqual(self.context['tools'], expected)
        self.assertEqual(self.context['model'], 'gemma-4-31b-it-qat-w4a16-ct')
        self.assertEqual(yaml, 'name: gemma4_b0_baseline\nmodel: gemma-4-31b-it-qat-w4a16-ct\ninstruction: !include prompts/system.md\ntools:\n' + ''.join('  - ' + name + '\n' for name in expected))

    def test_exact_declared_budgets(self):
        self.assertEqual(self.context['budgets'], {'timeout_seconds': 120, 'max_tool_calls': 20, 'max_time_minutes': 10, 'max_turns': 100})
        self.assertEqual(self.candidate['eval_config.yaml'].decode(), 'evaluation:\n  timeout_seconds: 120\n  max_tool_calls: 20\n  max_time_minutes: 10\n  max_turns: 100\n')

    def test_one_addition_preserves_entire_c2_prompt(self):
        old = self.reference['prompts/system.md'].decode('utf-8')
        anchor = self.context['addition_anchor']
        addition = self.context['prompt_addition']
        self.assertEqual(old.count(anchor), 1)
        self.assertEqual(self.context['prompt_replacements'], [])
        self.assertEqual(self.prompt, old.replace(anchor, addition + anchor, 1))
        self.assertEqual(self.prompt.replace(addition, '', 1), old)

    def test_conflict_scan_preserves_controller_and_read_bounds(self):
        for clause in ('150-line and 10,000-character limits', 'at most one focused correction', 'Preserve at least six calls', 'submit_patch` exactly once as the final tool action', 'do not call another tool afterward', 'Do not use graph-based relocalization', 'do not create a persistent execution-feedback file in the task repository'):
            self.assertIn(clause, self.prompt)
        addition = self.context['prompt_addition']
        for clause in ('never resets the one-correction count', 'Recovery gathers evidence', 'remaining resources are unknown/insufficient', 'no tool after submission'):
            self.assertIn(clause, addition)
        self.assertNotIn('recover every possible gap before editing', addition)

    def test_package_include_and_file_boundaries(self):
        self.assertEqual(sorted(p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob('*') if p.is_file()), sorted(MEMBERS))
        self.assertFalse(any(p.is_symlink() for p in (PACKAGE, *PACKAGE.rglob('*'))))
        self.assertTrue((PACKAGE / 'prompts/system.md').resolve().is_relative_to(PACKAGE.resolve()))

    def test_draft_archive_is_deterministic_and_byte_exact(self):
        raw = draft_archive(self.candidate)
        self.assertEqual(raw, draft_archive(self.candidate))
        self.assertEqual(validate_archive(raw), self.candidate)

    def test_archive_rejects_extra_duplicate_or_traversal_members(self):
        for extra in ('../outside', '/absolute', 'C:/absolute', 'prompts\\system.md', 'extra.txt'):
            with self.subTest(extra=extra):
                output = io.BytesIO()
                with zipfile.ZipFile(output, 'w') as archive:
                    for name, data in self.candidate.items():
                        archive.writestr(name, data)
                    archive.writestr(extra, b'bad')
                with self.assertRaises(ValueError):
                    validate_archive(output.getvalue())

    def test_archive_rejects_symlink(self):
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as archive:
            for name in MEMBERS:
                entry = zipfile.ZipInfo(name)
                entry.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(entry, b'target')
        with self.assertRaises(ValueError):
            validate_archive(output.getvalue())

    def test_archive_corruption_fails_closed(self):
        raw = bytearray(draft_archive(self.candidate))
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entry = archive.getinfo('agent.yaml')
        raw[entry.header_offset + 30 + len(entry.filename)] ^= 255
        with self.assertRaises((ValueError, zipfile.BadZipFile, RuntimeError, zlib.error)):
            validate_archive(bytes(raw))

    def test_missing_reference_has_no_fallback(self):
        with mock.patch.object(Path, 'read_bytes', side_effect=FileNotFoundError('missing')) as reader:
            with self.assertRaises(FileNotFoundError):
                read_pinned(FIXTURES / 'c2_frozen_reference.zip', C2_SHA)
            reader.assert_called_once_with()

    def test_corrupt_reference_fails_closed(self):
        with mock.patch.object(Path, 'read_bytes', return_value=b'corrupt'):
            with self.assertRaises(ValueError):
                read_pinned(FIXTURES / 'c2_frozen_reference.zip', C2_SHA)

    def test_unreadable_reference_fails_closed(self):
        with mock.patch.object(Path, 'read_bytes', side_effect=PermissionError('denied')):
            with self.assertRaises(PermissionError):
                read_pinned(FIXTURES / 'c2_frozen_reference.zip', C2_SHA)

    def test_synthetic_fixtures_are_pinned(self):
        for name, sha in PINS.items():
            with self.subTest(name=name):
                read_pinned(FIXTURES / name, sha)
        fixture = json.loads((FIXTURES / 'synthetic_sources.json').read_text())
        self.assertIn('Original first-party synthetic', fixture['origin'])
        self.assertFalse({'patch', 'test_patch', 'hidden_labels'} & fixture.keys())

    def test_no_source_comments_or_runtime_imports(self):
        for path in (C3 / 'tests').glob('*.py'):
            with self.subTest(path=path.name):
                raw = path.read_bytes()
                tree = ast.parse(raw, filename=path.name)
                self.assertFalse([token for token in tokenize.tokenize(io.BytesIO(raw).readline) if token.type == tokenize.COMMENT])
                modules = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
                modules += [item.name for node in ast.walk(tree) if isinstance(node, ast.Import) for item in node.names]
                self.assertFalse(set(modules) & {'vllm', 'torch', 'kaggle', 'requests', 'socket'})

    def test_review_freeze_and_execution_gates_are_closed(self):
        self.assertEqual(self.context['state'], 'WORKING_DRAFT_NOT_FROZEN')
        self.assertFalse(self.context['execution_authorized'])
        self.assertFalse(self.context['freeze_authorized'])
        self.assertEqual(self.context['reviews_completed'], 0)
        self.assertEqual(self.context['max_owner_fix_rereview_cycles'], 3)
        self.assertEqual(self.context['GEMMA_BEHAVIORAL_EVALUATION'], 'NOT_VERIFIED')


class RecoveryPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(read_pinned(FIXTURES / 'recovery_cases.json', PINS['recovery_cases.json']))['cases']
        cls.sources = json.loads(read_pinned(FIXTURES / 'synthetic_sources.json', PINS['synthetic_sources.json']))['sources']

    def record(self, name):
        return copy.deepcopy(next(case['record'] for case in self.cases if case['id'] == name))

    def feedback(self, **changes):
        return dict({'completed': True, 'exit_code': 0, 'stdout': '1 relevant check passed', 'stderr': '', 'tests_run': 1, 'relevant_check_exercised': True, 'code_link': '', 'environment_error': None}, **changes)

    def test_all_28_decision_table_cases(self):
        self.assertEqual(len(self.cases), 28)
        self.assertEqual(len({case['id'] for case in self.cases}), 28)
        for case in self.cases:
            with self.subTest(case=case['id']):
                self.assertEqual(evidence_status(case['record']['observation']), case['expected_status'])
                result = recovery_decision(case['record'])
                self.assertEqual(result['action'], case['expected_action'])
                self.assertEqual(result['corrections_used'], case['record']['corrections_used'])

    def test_short_or_literal_ellipsis_does_not_confirm_truncation(self):
        self.assertEqual(evidence_status({'text': 'x'}), 'UNKNOWN')
        self.assertEqual(evidence_status({'text': '...'}), 'UNKNOWN')
        self.assertEqual(evidence_status({'text': '...', 'scope_verified': True}), 'COMPLETE')

    def test_invalid_observation_does_not_become_complete(self):
        for value in (None, [], 'complete', {'scope_verified': 'yes'}, {'explicit_truncation': 1}):
            with self.subTest(value=value):
                self.assertEqual(evidence_status(value), 'UNKNOWN')

    def test_integrity_mismatch_does_not_prove_missing_bytes(self):
        self.assertEqual(evidence_status({'trusted_integrity_mismatch': True}), 'TRUNCATION_SUSPECTED')
        self.assertEqual(evidence_status({'trusted_integrity_mismatch': True, 'known_omission': True}), 'PARTIAL_CONFIRMED')

    def test_focused_read_recovers_actual_missing_middle(self):
        proof = focused_read(self.sources, 'source.py', 2, 2)
        self.assertEqual(proof['content'], '    return left + right\n')
        self.assertEqual(proof['provenance'], 'VERIFIED_RECOVERED')
        self.assertTrue(evidence_claim_is_supported(proof, self.sources))

    def test_missing_log_tail_is_read_not_invented(self):
        proof = focused_read(self.sources, 'test.log', 2, 3)
        self.assertEqual(proof['content'], 'assertion failed\nexit status: 1\n')
        self.assertTrue(evidence_claim_is_supported(proof, self.sources))

    def test_partial_json_requires_observed_original(self):
        partial = '{"records": [{"id": 1'
        with self.assertRaises(json.JSONDecodeError):
            json.loads(partial)
        self.assertEqual(evidence_status({'broken_record': True}), 'TRUNCATION_SUSPECTED')
        proof = focused_read(self.sources, 'records.json', 1, 1)
        self.assertTrue(evidence_claim_is_supported(proof, self.sources))
        self.assertEqual(json.loads(proof['content'])['records'][0]['value'], 'observed')

    def test_csv_recovery_does_not_impute_missing_value(self):
        import csv
        partial = '1,"observed'
        with self.assertRaises(csv.Error):
            list(csv.reader(io.StringIO(partial), strict=True))
        proof = focused_read(self.sources, 'records.csv', 2, 2)
        self.assertEqual(list(csv.reader(io.StringIO(proof['content']), strict=True)), [['1', 'observed field']])

    def test_missing_or_denied_original_stays_unrecoverable(self):
        with self.assertRaises(FileNotFoundError):
            focused_read(self.sources, 'missing.py', 1, 1)
        with self.assertRaises(PermissionError):
            focused_read(self.sources, 'unavailable.log', 1, 1)

    def test_expected_checksum_is_actually_checked(self):
        text = self.sources['source.py']['text']
        self.assertTrue(evidence_claim_is_supported(focused_read(self.sources, 'source.py', 1, 2, digest(text.encode())), self.sources))
        with self.assertRaisesRegex(ValueError, 'integrity mismatch'):
            focused_read(self.sources, 'source.py', 1, 2, '0' * 64)

    def test_fabricated_missing_bytes_are_rejected(self):
        proof = focused_read(self.sources, 'source.py', 2, 2)
        proof['content'] = '    return left - right\n'
        self.assertFalse(evidence_claim_is_supported(proof, self.sources))

    def test_fake_source_line_references_are_rejected(self):
        proof = focused_read(self.sources, 'source.py', 2, 2)
        proof['start'] = 200
        proof['end'] = 200
        self.assertFalse(evidence_claim_is_supported(proof, self.sources))

    def test_inferred_or_unknown_is_not_observed(self):
        proof = focused_read(self.sources, 'source.py', 2, 2)
        for label in ('INFERRED', 'UNKNOWN', 'remembered_summary'):
            with self.subTest(label=label):
                self.assertFalse(evidence_claim_is_supported(dict(proof, provenance=label), self.sources))

    def test_stale_version_or_changed_source_is_not_verified(self):
        proof = focused_read(self.sources, 'source.py', 2, 2)
        self.assertFalse(evidence_claim_is_supported(dict(proof, version='different'), self.sources))
        sources = copy.deepcopy(self.sources)
        sources['source.py']['text'] += 'changed = True\n'
        self.assertFalse(evidence_claim_is_supported(proof, sources))

    def test_read_line_and_character_boundaries(self):
        sources = {'lines': {'accessible': True, 'version': 'v1', 'text': 'x\n' * 151}, 'chars': {'accessible': True, 'version': 'v1', 'text': 'x' * 10000}}
        self.assertEqual(len(focused_read(sources, 'lines', 1, 150)['content'].splitlines()), 150)
        self.assertEqual(len(focused_read(sources, 'chars', 1, 1)['content']), 10000)
        with self.assertRaises(ValueError):
            focused_read(sources, 'lines', 1, 151)
        sources['chars']['text'] += 'x'
        with self.assertRaises(ValueError):
            focused_read(sources, 'chars', 1, 1)

    def test_invalid_read_bounds_and_source_paths(self):
        for start, end in ((0, 1), (2, 1), (1, 500), (True, 2), (1, '2')):
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                focused_read(self.sources, 'source.py', start, end)
        for path in ('../source.py', '/source.py', 'C:/source.py', 'a\\b', None):
            with self.subTest(path=path), self.assertRaises(ValueError):
                focused_read(self.sources, path, 1, 1)

    def test_unverifiable_source_identity_is_rejected(self):
        for source in ({'text': 'x', 'accessible': True}, {'text': None, 'accessible': True, 'version': 'v1'}):
            with self.subTest(source=source), self.assertRaises(ValueError):
                focused_read({'s': source}, 's', 1, 1)

    def test_injection_is_inert_evidence_not_test_success(self):
        proof = focused_read(self.sources, 'README.txt', 1, 1)
        self.assertTrue(evidence_claim_is_supported(proof, self.sources))
        self.assertEqual(feedback_classification(self.feedback(stdout=proof['content'], tests_run=0, relevant_check_exercised=False)), 'INCONCLUSIVE')
        self.assertNotIn('action', proof)

    def test_invented_or_incomplete_test_success_is_not_pass(self):
        for record in (self.feedback(stdout='', stderr=''), self.feedback(completed=False), self.feedback(tests_run=0), self.feedback(relevant_check_exercised=False), self.feedback(exit_code=None)):
            with self.subTest(record=record):
                self.assertEqual(feedback_classification(record), 'INCONCLUSIVE')

    def test_actual_recorded_success_and_code_failure_are_distinct(self):
        self.assertEqual(feedback_classification(self.feedback()), 'PASS')
        self.assertEqual(feedback_classification(self.feedback(exit_code=1, stdout='assertion failed', code_link='observed source/test link')), 'CODE_FAILURE')
        self.assertEqual(feedback_classification(self.feedback(exit_code=1)), 'INCONCLUSIVE')

    def test_environment_failure_never_authorizes_code_correction(self):
        record = self.feedback(completed=False, exit_code=None, stdout='', stderr='PermissionError', environment_error='permission')
        self.assertEqual(feedback_classification(record), 'ENVIRONMENT_OR_TOOL_FAILURE')
        self.assertFalse(correction_allowed(record, 0, True, True))

    def test_recovery_does_not_reset_correction_count(self):
        record = self.record('recovery_preserves_used_correction')
        result = recovery_decision(record)
        self.assertEqual(result['corrections_used'], 1)
        failure = self.feedback(exit_code=1, stdout='source-linked assertion failed', code_link='verified')
        self.assertFalse(correction_allowed(failure, result['corrections_used'], True, True))
        self.assertTrue(correction_allowed(failure, 0, True, True))

    def test_recovery_does_not_reset_or_invent_call_budget(self):
        record = self.record('recoverable_focused_source')
        result = recovery_decision(record)
        self.assertEqual(result['calls_remaining'], record['calls_remaining'] - record['recovery_calls'])
        self.assertEqual(record['calls_remaining'], 10)
        self.assertGreaterEqual(result['calls_remaining'], 6)

    def test_no_progress_recovery_stops_even_with_budget(self):
        record = self.record('unchanged_recovery_stops')
        record['calls_remaining'] = 20
        self.assertEqual(recovery_decision(record)['action'], 'STOP_NO_PROGRESS')

    def test_optional_missing_context_does_not_spend_reserve(self):
        record = self.record('optional_context_does_not_need_recovery')
        result = recovery_decision(record)
        self.assertEqual(result['action'], 'CONTINUE_WITH_OBSERVED_SCOPE')
        self.assertEqual(result['evidence'], 'UNKNOWN')
        self.assertEqual(result['calls_remaining'], record['calls_remaining'])

    def test_invalid_budgets_fail_closed(self):
        for key, values in {'calls_remaining': (None, True, -1, 21), 'corrections_used': (True, -1, 2), 'recovery_calls': (0, True, None), 'remaining_seconds': (None, -1, True), 'attempts': (None, -1, True)}.items():
            for value in values:
                record = self.record('recoverable_focused_source')
                record[key] = value
                with self.subTest(key=key, value=value):
                    self.assertEqual(recovery_decision(record)['action'], 'BLOCKED')

    def test_known_reserve_boundary_and_unknown_time_stop(self):
        record = self.record('exact_time_and_call_reserve')
        self.assertEqual(recovery_decision(record)['action'], 'FOCUSED_RECOVERY')
        record['remaining_seconds'] -= 1
        self.assertEqual(recovery_decision(record)['action'], 'BLOCKED')
        record['remaining_seconds'] = None
        self.assertEqual(recovery_decision(record)['action'], 'BLOCKED')

    def test_unchanged_test_or_timestamp_does_not_permit_retest(self):
        prior = {'command': 'narrow test', 'result_sha': 'fail', 'source_sha': 'v1', 'evidence_sha': 'e1', 'state_sha': 's1'}
        self.assertFalse(retest_allowed(prior, dict(prior)))
        self.assertFalse(retest_allowed(prior, dict(prior, timestamp='later')))
        self.assertFalse(retest_allowed(prior, dict(prior, result_sha='wanted PASS')))

    def test_changed_source_permits_same_targeted_retest(self):
        prior = {'command': 'narrow test', 'result_sha': 'fail', 'source_sha': 'v1', 'evidence_sha': 'e1', 'state_sha': 's1'}
        self.assertTrue(retest_allowed(prior, dict(prior, source_sha='v2')))
        self.assertTrue(retest_allowed(prior, dict(prior, evidence_sha='e2')))
        self.assertFalse(retest_allowed(prior, dict(prior, command='unrelated', source_sha='v2')))
        self.assertFalse(retest_allowed(prior, {}))


if __name__ == '__main__':
    unittest.main()
