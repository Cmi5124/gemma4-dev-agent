import hashlib
import io
import json
from pathlib import Path
import stat
import unittest
from unittest import mock
import zipfile


ROOT = Path(__file__).resolve().parents[4]
C1 = ROOT / "experiments/casr-sp01/c1"
PACKAGE = C1 / "submission"
CONTEXT = json.loads((C1 / "REVIEW_CONTEXT.json").read_text())
MEMBERS = ("agent.yaml", "eval_config.yaml", "prompts/system.md")
FIXTURES = C1 / "tests/fixtures"
B1_SHA256 = "A8B4B940F1253EC107003F2417AFDFE8A9E498D9848F255EB31FFC1FB6D28B57"
TRUSTED_TASK_SHA256 = "6D461C777E672BE6EB75B53400ED42E08B7E337B7B0A2FF9A7F5E714B39C79CF"
TRUSTED_SOURCE_SHA256 = "CCEC5AB983AE6338433D71E5ECB2F1FACEAD5E999C75E3A51B466D9D83E1992C"


def read_verified_bytes(path, expected_sha256):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest().upper() != expected_sha256:
        raise ValueError("Fixture SHA-256 mismatch: " + path.name)
    return raw


class C1ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if CONTEXT["baseline_sha256"] != B1_SHA256:
            raise ValueError("Frozen B1 identity mismatch")
        baseline = FIXTURES / "b1_frozen_reference.zip"
        raw = read_verified_bytes(baseline, B1_SHA256)
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            cls.baseline = {name: archive.read(name) for name in MEMBERS}
        cls.candidate = {name: (PACKAGE / name).read_bytes() for name in MEMBERS}

    def archive_bytes(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name in MEMBERS:
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(info, self.candidate[name])
        return stream.getvalue()

    def test_configuration_bytes_match_frozen_b1(self):
        for name in ("agent.yaml", "eval_config.yaml"):
            with self.subTest(name=name):
                self.assertEqual(self.candidate[name], self.baseline[name])

    def test_exact_six_official_tool_declarations(self):
        text = self.candidate["agent.yaml"].decode()
        self.assertEqual(
            [line.strip()[2:] for line in text.splitlines() if line.startswith("  - ")],
            CONTEXT["tools"],
        )
        self.assertEqual(len(CONTEXT["tools"]), 6)
        self.assertIn("model: gemma-4-31b-it-qat-w4a16-ct\n", text)

    def test_declared_budgets_unchanged(self):
        expected = (
            "evaluation:\n"
            "  timeout_seconds: 120\n"
            "  max_tool_calls: 20\n"
            "  max_time_minutes: 10\n"
            "  max_turns: 100\n"
        )
        self.assertEqual(self.candidate["eval_config.yaml"].decode(), expected)

    def test_exactly_one_added_prompt_block(self):
        addition = CONTEXT["prompt_addition"].encode()
        candidate = self.candidate["prompts/system.md"]
        self.assertEqual(candidate.count(addition), 1)
        self.assertEqual(candidate.replace(addition, b"", 1), self.baseline["prompts/system.md"])

    def test_existing_verification_and_security_rules_retained(self):
        text = self.candidate["prompts/system.md"].decode()
        for rule in (
            "150-line and 10,000-character limits",
            "Do not alter tests, test-runner configuration, or evaluation configuration",
            "at most one focused correction",
            "submit_patch` exactly once as the final tool action",
            "do not claim success or submit an unverified patch",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, text)

    def test_localization_priorities_do_not_override_evidence(self):
        text = CONTEXT["prompt_addition"]
        for rule in (
            "at most three candidate locations",
            "first defensible edit within six budgeted calls",
            "never a speculative edit",
            "Preserve at least six calls",
            "do not invent remaining budget",
            "Missing verification stays unknown",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, text)

    def test_include_resolves_inside_draft_package(self):
        text = self.candidate["agent.yaml"].decode()
        include = next(line.split("!include ", 1)[1] for line in text.splitlines() if "!include " in line)
        target = (PACKAGE / include).resolve(strict=True)
        self.assertTrue(target.is_relative_to(PACKAGE.resolve()))
        self.assertEqual(target, (PACKAGE / "prompts/system.md").resolve())

    def test_exact_package_files_and_no_symlinks(self):
        files = sorted(path.relative_to(PACKAGE).as_posix() for path in PACKAGE.rglob("*") if path.is_file())
        self.assertEqual(files, sorted(MEMBERS))
        for path in (PACKAGE, *PACKAGE.rglob("*")):
            self.assertFalse(path.is_symlink())

    def test_draft_zip_contract_and_crc(self):
        with zipfile.ZipFile(io.BytesIO(self.archive_bytes())) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.namelist(), list(MEMBERS))
            for info in archive.infolist():
                with self.subTest(name=info.filename):
                    self.assertFalse(info.is_dir())
                    self.assertFalse(stat.S_ISLNK(info.external_attr >> 16))
                    self.assertFalse(info.flag_bits & 1)
                    self.assertLess(info.file_size, 1024 * 1024)
                    self.assertEqual(archive.read(info), self.candidate[info.filename])

    def test_packaging_is_deterministic_without_freezing(self):
        self.assertEqual(self.archive_bytes(), self.archive_bytes())
        self.assertFalse(CONTEXT["freeze_authorized"])
        self.assertEqual(CONTEXT["state"], "WORKING_DRAFT_NOT_FROZEN")

    def test_trusted_fixture_matches_local_pin_and_import_provenance(self):
        projection = json.loads(read_verified_bytes(FIXTURES / "trusted_addition_task.json", TRUSTED_TASK_SHA256))
        provenance = json.loads((ROOT / CONTEXT["fixture_provenance"]).read_text())
        allowed = ("instance_id", "repo", "base_commit", "problem_statement")
        self.assertEqual(provenance["issue_id"], "CASR-SP01-R1-001")
        self.assertEqual(provenance["baseline"]["sha256"], B1_SHA256)
        self.assertEqual(provenance["trusted_task"]["sha256"], TRUSTED_TASK_SHA256)
        self.assertEqual(provenance["trusted_task"]["source_sha256"], TRUSTED_SOURCE_SHA256)
        self.assertEqual(provenance["trusted_task"]["allowed_fields"], list(allowed))
        self.assertEqual(provenance["trusted_task"]["source_verification"], "VERIFIED_SOURCE_HASH_AND_ALLOWLIST_PROJECTION_AT_IMPORT")
        self.assertEqual(provenance["trusted_task"]["external_source_revalidation"], "NOT_PERFORMED_BY_CONTRACT_TESTS")
        self.assertEqual(projection["instance_id"], "r2_s5_verifier_addition")
        self.assertEqual(set(projection), set(allowed))
        self.assertNotIn("patch", projection)
        self.assertNotIn("test_patch", projection)

    def test_missing_reference_fails_without_external_fallback(self):
        with mock.patch.object(Path, "read_bytes", side_effect=FileNotFoundError("Missing fixture")) as reader:
            with self.assertRaises(FileNotFoundError):
                read_verified_bytes(FIXTURES / "b1_frozen_reference.zip", B1_SHA256)
            reader.assert_called_once_with()

    def test_corrupt_reference_is_rejected(self):
        with mock.patch.object(Path, "read_bytes", return_value=b"corrupt reference") as reader:
            with self.assertRaisesRegex(ValueError, "Fixture SHA-256 mismatch"):
                read_verified_bytes(FIXTURES / "b1_frozen_reference.zip", B1_SHA256)
            reader.assert_called_once_with()

    def test_reference_permission_error_is_not_bypassed(self):
        with mock.patch.object(Path, "read_bytes", side_effect=PermissionError("Denied fixture")) as reader:
            with self.assertRaises(PermissionError):
                read_verified_bytes(FIXTURES / "b1_frozen_reference.zip", B1_SHA256)
            reader.assert_called_once_with()

    def test_fixture_answers_not_embedded_in_candidate(self):
        prompt = self.candidate["prompts/system.md"].decode()
        for task_specific_value in ("calculator.add", "r2_s5_verifier_addition", "dfa5fb35f58d87cde55c38ac2e9dc7a204c75df1"):
            self.assertNotIn(task_specific_value, prompt)

    def test_review_and_execution_boundaries_closed(self):
        self.assertFalse(CONTEXT["execution_authorized"])
        self.assertEqual(CONTEXT["reviews_completed"], 0)
        self.assertEqual(CONTEXT["max_owner_fix_rereview_cycles"], 3)


if __name__ == "__main__":
    unittest.main()
