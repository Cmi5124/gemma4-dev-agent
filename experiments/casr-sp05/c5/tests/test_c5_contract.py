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


C5 = Path(__file__).resolve().parents[1]
FIX = C5 / 'tests/fixtures'
MEMBERS = ('agent.yaml', 'eval_config.yaml', 'prompts/system.md')
C3_COMMIT = 'f8e670794bdafbb617c2a6cd261ee99d08762a74'
C4_BUNDLE_SHA = '38757ADF6D15E95CBFB0AD31C7E5F451834207B2C4C5A363FF8C37F38B869190'
C4_MANIFEST_SHA = '952662C826DC01F4EA31C218D0D68E6F732C959A1BB8A343CE56DEB2C435C090'
PINS = {'agent.yaml': '2264E94448068B89877117C3DA6934C14DAD22AB27656E38BFDFBB9FD6F964EF', 'eval_config.yaml': '1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9', 'prompts/system.md': 'DA54D4FAF1CE50F3E9838D46E0307612A2D053DB0EDDA49ED267F6BAF422C52E'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def pinned(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError('Pinned local reference mismatch: ' + path.name)
    return raw


def draft_archive(members):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in MEMBERS:
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, members[name])
    return stream.getvalue()


def validate_archive(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist() != list(MEMBERS):
            raise ValueError('Wrong submission members')
        for info in archive.infolist():
            path = PurePosixPath(info.filename)
            if path.is_absolute() or '..' in path.parts or PureWindowsPath(info.filename).drive or '\\' in info.filename:
                raise ValueError('Unsafe archive path')
            if info.is_dir() or stat.S_ISLNK(info.external_attr >> 16) or info.flag_bits & 1 or info.file_size > 1048576:
                raise ValueError('Unsafe archive member')
        if archive.testzip() is not None:
            raise ValueError('CRC failure')
        return {name: archive.read(name) for name in MEMBERS}


class C5ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = json.loads((C5 / 'REVIEW_CONTEXT.json').read_text(encoding='utf-8'))
        cls.manifest = json.loads(pinned(FIX / 'c4_source_manifest.json', C4_MANIFEST_SHA))
        cls.provenance = json.loads((FIX / 'reference_provenance.json').read_text(encoding='utf-8'))
        cls.reference = {name: pinned(FIX / 'c4_submission_reference' / name, expected) for name, expected in PINS.items()}
        cls.candidate = {name: (C5 / 'submission' / name).read_bytes() for name in MEMBERS}

    def test_actual_c4_source_manifest_and_reference_provenance(self):
        self.assertEqual(len(self.manifest['files']), 18)
        self.assertEqual(self.manifest['baseline_commit'], C3_COMMIT)
        self.assertEqual(self.provenance['C4_source_manifest_sha256'], C4_MANIFEST_SHA)
        self.assertEqual(self.provenance['C4_bundle_sha256'], C4_BUNDLE_SHA)
        self.assertEqual(self.provenance['C4_source_verified'], '18/18_LOCAL_BYTES_AND_BUNDLE_BYTES_MATCH')
        self.assertEqual(self.provenance['C4_review'], 'PENDING')
        self.assertEqual(self.provenance['import_verification'], 'ACTUAL_SOURCE_AND_FIXTURE_HASHES_MATCH_PINNED_C4_REVIEW_EXPORT')

    def test_c5_submission_is_exactly_c4_without_artificial_changes(self):
        self.assertEqual(self.candidate, self.reference)
        self.assertEqual(self.context['agent_prompt_delta_bytes'], 0)
        self.assertEqual(self.context['prompt_sha256'], PINS['prompts/system.md'])

    def test_yaml_byte_parity_and_exact_model_tools(self):
        expected = ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch']
        for name in ('agent.yaml', 'eval_config.yaml'):
            self.assertEqual(self.candidate[name], self.reference[name])
        self.assertEqual(self.context['tools'], expected)
        self.assertEqual(self.context['model'], 'gemma-4-31b-it-qat-w4a16-ct')
        self.assertEqual(self.candidate['agent.yaml'].decode(), 'name: gemma4_b0_baseline\nmodel: gemma-4-31b-it-qat-w4a16-ct\ninstruction: !include prompts/system.md\ntools:\n' + ''.join('  - ' + name + '\n' for name in expected))

    def test_independent_budget_caps_are_unchanged(self):
        self.assertEqual(self.context['budgets'], {'timeout_seconds': 120, 'max_tool_calls': 20, 'max_time_minutes': 10, 'max_turns': 100})
        self.assertEqual(self.candidate['eval_config.yaml'].decode(), 'evaluation:\n  timeout_seconds: 120\n  max_tool_calls: 20\n  max_time_minutes: 10\n  max_turns: 100\n')

    def test_entire_reviewed_c3_prompt_is_preserved_under_c4_insertion(self):
        c3 = pinned(FIX / 'c3_prompt_reference.md', 'BEDE99E0AA5D594C27580D509C87B5513DBBC0C567085AB894394C599651E834').decode()
        c4_context = json.loads(pinned(FIX / 'c4_review_context.json', self.manifest['files']['REVIEW_CONTEXT.json']['sha256']))
        self.assertEqual(c4_context['prompt_replacements'], [])
        self.assertEqual(len(c4_context['prompt_addition'].encode()), 2675)
        self.assertEqual(self.candidate['prompts/system.md'].decode(), c3.replace(c4_context['addition_anchor'], c4_context['prompt_addition'] + c4_context['addition_anchor'], 1))

    def test_inherited_policy_oracles_are_byte_identical_to_c4(self):
        for name in ('c3_policy_reference.py', 'conditional_policy_oracle.py', 'integrated_policy_oracle.py'):
            with self.subTest(name=name):
                expected = self.manifest['files']['tests/' + name]['sha256']
                self.assertEqual(digest((C5 / 'tests' / name).read_bytes()), expected)
                self.assertEqual(self.provenance['copied_oracles'][name], expected)

    def test_inherited_finalization_tests_are_unmodified(self):
        expected = self.manifest['files']['tests/test_c4_integrated_policy.py']['sha256']
        self.assertEqual(digest((C5 / 'tests/test_inherited_finalization.py').read_bytes()), expected)
        self.assertEqual(self.provenance['copied_finalization_tests_sha256'], expected)

    def test_navigation_class_body_is_preserved(self):
        text = (C5 / 'tests/test_inherited_navigation.py').read_text(encoding='utf-8')
        tree = ast.parse(text)
        node = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'ConditionalNavigationTests')
        self.assertEqual(digest(ast.get_source_segment(text, node).encode()), self.provenance['navigation_class']['extracted_class_sha256'])
        self.assertEqual(self.provenance['navigation_class']['source_file_sha256'], self.manifest['files']['tests/test_c4_contract.py']['sha256'])

    def test_synthetic_fixtures_match_actual_c4_manifest(self):
        for name in ('navigation_cases.json', 'synthetic_sources.json', 'integrated_finalization_cases.json'):
            with self.subTest(name=name):
                raw = pinned(FIX / name, self.manifest['files']['tests/fixtures/' + name]['sha256'])
                self.assertEqual(json.loads(raw)['scope'], 'OFFLINE_POLICY_EVIDENCE')

    def test_package_contains_only_three_regular_files(self):
        package = C5 / 'submission'
        self.assertEqual(sorted(p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()), sorted(MEMBERS))
        self.assertFalse(any(p.is_symlink() for p in (package, *package.rglob('*'))))
        self.assertTrue((package / 'prompts/system.md').resolve().is_relative_to(package.resolve()))

    def test_deterministic_draft_archive_crc_and_exact_member_bytes(self):
        raw = draft_archive(self.candidate)
        self.assertEqual(raw, draft_archive(self.candidate))
        self.assertEqual(validate_archive(raw), self.candidate)

    def test_archive_rejects_unexpected_and_traversal_members(self):
        for name in ('../escape', '/absolute', 'C:/absolute', 'extra.txt'):
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, 'w') as archive:
                archive.writestr(name, b'bad')
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_archive(stream.getvalue())

    def test_archive_rejects_symlinks_and_corruption(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as archive:
            for name in MEMBERS:
                info = zipfile.ZipInfo(name)
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(info, b'target')
        with self.assertRaises(ValueError):
            validate_archive(stream.getvalue())
        raw = bytearray(draft_archive(self.candidate))
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entry = archive.getinfo('agent.yaml')
        raw[entry.header_offset + 30 + len(entry.filename)] ^= 255
        with self.assertRaises((ValueError, zipfile.BadZipFile, RuntimeError, zlib.error)):
            validate_archive(bytes(raw))

    def test_missing_denied_and_corrupt_reference_fails_without_fallback(self):
        for error in (FileNotFoundError('missing'), PermissionError('denied')):
            with self.subTest(error=type(error).__name__), mock.patch.object(Path, 'read_bytes', side_effect=error) as reader:
                with self.assertRaises(type(error)):
                    pinned(FIX / 'c4_submission_reference/agent.yaml', PINS['agent.yaml'])
                reader.assert_called_once_with()
        with mock.patch.object(Path, 'read_bytes', return_value=b'wrong'):
            with self.assertRaises(ValueError):
                pinned(FIX / 'c4_submission_reference/agent.yaml', PINS['agent.yaml'])

    def test_both_independent_review_gates_remain_pending(self):
        self.assertEqual(self.context['C4_independent_review'], 'PENDING')
        self.assertEqual(self.context['C5_review_status'], 'READY_FOR_INDEPENDENT_REVIEW_1')
        self.assertEqual(self.context['reviews_completed'], 0)
        self.assertEqual(self.context['fix_cycles_used'], 0)
        self.assertEqual(self.context['release_status'], 'PENDING_INDEPENDENT_REVIEW')
        self.assertFalse(self.context['execution_authorized'])
        self.assertFalse(self.context['freeze_authorized'])

    def test_benchmark_hold_and_performance_are_not_predeclared(self):
        self.assertEqual(self.context['benchmark_hold'], 'NOT_ACTIVE_NO_C5_SUBMISSION')
        self.assertEqual(self.context['GEMMA_BEHAVIORAL_EVALUATION'], 'NOT_VERIFIED')
        self.assertEqual(self.context['scored_incumbent']['candidate'], 'C1')
        self.assertEqual(self.context['scored_incumbent']['score'], '0.17')

    def test_no_explanatory_comments_or_unauthorized_imports(self):
        forbidden = {'requests', 'socket', 'subprocess', 'kaggle', 'torch', 'vllm'}
        for path in (C5 / 'tests').glob('*.py'):
            raw = path.read_bytes()
            tree = ast.parse(raw)
            self.assertFalse([token for token in tokenize.tokenize(io.BytesIO(raw).readline) if token.type == tokenize.COMMENT])
            imports = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
            imports |= {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
            self.assertFalse(imports & forbidden)


if __name__ == '__main__':
    unittest.main()
