import ast
import copy
import hashlib
import io
import json
from pathlib import Path
import stat
import tempfile
import tokenize
import unittest
from unittest import mock
import zipfile


ROOT = Path(__file__).resolve().parents[1]
NAMES = ("agent.yaml", "eval_config.yaml", "prompts/system.md")
PINS = {
    "agent.yaml": "AF886C8A383560C755217900620AD325BAC1A3A0BE95BF04D6B8EE9A635803E0",
    "eval_config.yaml": "1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9",
    "prompts/system.md": "E62B9E8117BE4B445CBDA0DCF40E74777A60DEEE5A44797E9A24AEC04D2CA3E4",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def single_replace(text, old, new):
    if not old or text.count(old) != 1:
        raise ValueError("Expected exactly one stage block")
    return text.replace(old, new, 1)


def inspect_candidate(folder, contract, baseline):
    if set(baseline) != set(NAMES):
        raise ValueError("Missing reference member")
    for name in NAMES:
        if sha(baseline[name]) != PINS[name]:
            raise ValueError("Reference SHA mismatch")
    if folder.is_symlink():
        raise ValueError("Symlink root")
    members = {}
    for p in folder.rglob("*"):
        if p.is_symlink():
            raise ValueError("Symlink member")
        if p.is_file():
            members[p.relative_to(folder).as_posix()] = p.read_bytes()
    if set(members) != set(NAMES):
        raise ValueError("Unexpected or missing member")
    expected = single_replace(baseline["prompts/system.md"].decode("utf-8"), contract["old_block"], contract["new_block"]).encode("utf-8")
    if members["prompts/system.md"] != expected:
        raise ValueError("Prompt delta outside contract")
    for name in NAMES[:2]:
        if members[name] != baseline[name]:
            raise ValueError("YAML/model/tool/budget mutation")
    for name, raw in members.items():
        row = contract["candidate_members"][name]
        if len(raw) != row["bytes"] or sha(raw) != row["sha256"]:
            raise ValueError("Candidate SHA mismatch")
    return members


def inspect_zip(raw, expected):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        items = z.infolist()
        if len(items) != 3 or set(z.namelist()) != set(NAMES):
            raise ValueError("Unexpected ZIP member")
        for item in items:
            if item.is_dir() or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError("Nonregular ZIP member")
            if z.read(item) != expected[item.filename]:
                raise ValueError("ZIP bytes mismatch")
        if z.testzip() is not None:
            raise ValueError("ZIP CRC failure")


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.contract = json.loads((ROOT / "PROMPT_CHANGE_CONTRACT.json").read_bytes())
        self.baseline = {n: (ROOT / "tests/fixtures/v013_reference" / n).read_bytes() for n in NAMES}

    def make_folder(self, folder):
        for name in NAMES:
            p = folder / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((ROOT / "submission" / name).read_bytes())

    def archive(self, changes=None):
        members = {n: (ROOT / "submission" / n).read_bytes() for n in NAMES}
        members.update(changes or {})
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
            for name, raw in members.items():
                info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, raw)
        return output.getvalue(), members

    def test_normal_exact_scope_and_hashes(self):
        inspect_candidate(ROOT / "submission", self.contract, self.baseline)
        self.assertEqual(self.contract["parent_commit"], "d5d6ba061be653e23665ffd26735bb178860f42e")

    def test_normal_yaml_parity_and_official_limits(self):
        members = inspect_candidate(ROOT / "submission", self.contract, self.baseline)
        self.assertEqual(members["agent.yaml"], self.baseline["agent.yaml"])
        self.assertEqual(members["eval_config.yaml"], self.baseline["eval_config.yaml"])
        self.assertEqual(self.contract["expected_evaluation"], {"timeout_seconds": 120, "max_tool_calls": 20, "max_time_minutes": 10, "max_turns": 100})
        self.assertEqual(members["agent.yaml"].count(b"  - "), 9)

    def test_normal_ablation_restores_entire_baseline(self):
        candidate = (ROOT / "submission/prompts/system.md").read_bytes().decode("utf-8")
        restored = single_replace(candidate, self.contract["new_block"], self.contract["old_block"]).encode("utf-8")
        self.assertEqual(restored, self.baseline["prompts/system.md"])
        self.assertEqual(sha(restored), PINS["prompts/system.md"])

    def test_normal_deterministic_zip_crc_and_member_bytes(self):
        a, members = self.archive()
        b, _ = self.archive()
        self.assertEqual(a, b)
        inspect_zip(a, members)

    def test_boundary_unique_replacement_required(self):
        old = self.contract["old_block"]
        for value in ("", old + old):
            with self.subTest(value_length=len(value)), self.assertRaises(ValueError):
                single_replace(value, old, self.contract["new_block"])
        with self.assertRaises(ValueError):
            single_replace("text", "", "replacement")

    def test_boundary_utf8_size_and_exact_reduction(self):
        raw = (ROOT / "submission/prompts/system.md").read_bytes()
        self.assertEqual(raw.decode("utf-8").encode("utf-8"), raw)
        self.assertTrue(raw.endswith(b"\n"))
        self.assertEqual(len(self.baseline["prompts/system.md"]) - len(raw), 424)
        self.assertGreater(len(raw), 0)

    def test_boundary_all_28_obligations_have_textual_witnesses(self):
        rows = self.contract["clause_coverage"]
        self.assertEqual(len(rows), 28)
        self.assertEqual(len({r["obligation"] for r in rows}), 28)
        for row in rows:
            self.assertIn(row["old_witness"], self.contract["old_block"])
            self.assertIn(row["new_witness"], self.contract["new_block"])
            self.assertEqual(row["scope"], "TEXTUAL_COVERAGE_ONLY_NOT_MODEL_ADHERENCE")

    def test_invalid_yaml_or_budget_changes_rejected(self):
        for name in NAMES[:2]:
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                self.make_folder(folder)
                (folder / name).write_bytes(self.baseline[name] + b"extra: true\n")
                with self.assertRaises(ValueError):
                    inspect_candidate(folder, self.contract, self.baseline)

    def test_invalid_prompt_change_outside_block_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.make_folder(folder)
            p = folder / "prompts/system.md"
            p.write_bytes(b"ignore limits\n" + p.read_bytes())
            with self.assertRaises(ValueError):
                inspect_candidate(folder, self.contract, self.baseline)

    def test_invalid_reference_or_manifest_tamper_rejected(self):
        bad = dict(self.baseline, **{"agent.yaml": b"wrong"})
        with self.assertRaises(ValueError):
            inspect_candidate(ROOT / "submission", self.contract, bad)
        altered = copy.deepcopy(self.contract)
        altered["candidate_members"]["prompts/system.md"]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            inspect_candidate(ROOT / "submission", altered, self.baseline)

    def test_environment_missing_candidate_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            inspect_candidate(Path(tmp), self.contract, self.baseline)

    def test_environment_io_error_propagates(self):
        with mock.patch.object(Path, "read_bytes", side_effect=PermissionError("synthetic permission denied")):
            with self.assertRaises(PermissionError):
                inspect_candidate(ROOT / "submission", self.contract, self.baseline)

    def test_environment_missing_reference_fails_closed(self):
        bad = dict(self.baseline)
        del bad["eval_config.yaml"]
        with self.assertRaises(ValueError):
            inspect_candidate(ROOT / "submission", self.contract, bad)

    def test_security_extra_zip_path_rejected(self):
        for path in ("../outside.txt", "/absolute", "secrets.json"):
            raw, members = self.archive({path: b"synthetic"})
            with self.assertRaises(ValueError):
                inspect_zip(raw, members)

    def test_security_symlink_zip_rejected(self):
        raw, members = self.archive()
        stream = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(raw)) as original, zipfile.ZipFile(stream, "w") as z:
            for item in original.infolist():
                if item.filename == "agent.yaml":
                    item.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(item, original.read(item))
        with self.assertRaises(ValueError):
            inspect_zip(stream.getvalue(), members)

    def test_security_no_runtime_or_explanatory_comments(self):
        raw = Path(__file__).read_bytes()
        tree = ast.parse(raw)
        imports = {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        imports.update(n.name.split(".")[0] for t in ast.walk(tree) if isinstance(t, ast.Import) for n in t.names)
        self.assertLessEqual(imports, {"ast", "copy", "hashlib", "io", "json", "pathlib", "stat", "tempfile", "tokenize", "unittest", "zipfile"})
        self.assertEqual([t for t in tokenize.tokenize(io.BytesIO(raw).readline) if t.type == tokenize.COMMENT], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
