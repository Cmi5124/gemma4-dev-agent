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

from trace_contract_checks import trace_violations


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
NAMES = ["agent.yaml", "eval_config.yaml", "prompts/system.md"]
PINS = {"agent.yaml": "AF886C8A383560C755217900620AD325BAC1A3A0BE95BF04D6B8EE9A635803E0", "eval_config.yaml": "1980F72EEC3DC8BDF80D621FF3E165681FBA71703002238892E19674C91744E9", "prompts/system.md": "889077727E9E2D826FA31AAC77C5B8E1CB08764380BA4DEC619580173151E238"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def cases():
    return json.loads((FIXTURES / "decision_cases.json").read_bytes())


def validate_zip(raw, expected):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        items = archive.infolist()
        if len(items) != 3 or set(archive.namelist()) != set(NAMES):
            raise ValueError("Unexpected member")
        for item in items:
            if item.is_dir() or stat.S_ISLNK(item.external_attr >> 16) or archive.read(item) != expected[item.filename]:
                raise ValueError("Unsafe or modified member")
        if archive.testzip() is not None:
            raise ValueError("CRC failure")


class ContractTests(unittest.TestCase):
    def test_submission_artifact_exists(self):
        self.assertTrue((ROOT / "submission/prompts/system.md").is_file(), "v0.15 shipping prompt has not been built")

    def test_parent_fixture_identities(self):
        provenance = json.loads((FIXTURES / "reference_provenance.json").read_bytes())
        self.assertEqual(provenance["parent_commit"], "5bbdc51175ca4ee414f6aabc9d5aa3ca67a0ec59")
        for name in NAMES:
            raw = (FIXTURES / "v014_reference" / name).read_bytes()
            self.assertEqual(sha(raw), PINS[name])
            self.assertEqual(len(raw), provenance["parent_members"][name]["bytes"])
        raw = (FIXTURES / "v014_reference/prompts/system.md").read_bytes()
        block = b"".join(raw.splitlines(keepends=True)[21:25])
        self.assertEqual(len(block), 2441)
        self.assertEqual(sha(block), "3EE49C5A416FE9D24A8363D87EC941152CACE86C6A4E57CFB840DAE5F4AC7BA6")

    def test_exact_single_block_and_reversible_ablation(self):
        contract = json.loads((ROOT / "PROMPT_CHANGE_CONTRACT.json").read_bytes())
        parent = (FIXTURES / "v014_reference/prompts/system.md").read_bytes()
        child = (ROOT / "submission/prompts/system.md").read_bytes()
        old, new = (contract[k].encode("utf-8") for k in ("old_block", "new_block"))
        self.assertEqual(parent.count(old), 1)
        self.assertEqual(child.count(new), 1)
        self.assertEqual(child, parent.replace(old, new, 1))
        self.assertEqual(child.replace(new, old, 1), parent)
        prefix, suffix = parent.split(old)
        self.assertTrue(child.startswith(prefix) and child.endswith(suffix))
        for name, row in contract["candidate_members"].items():
            raw = (ROOT / "submission" / name).read_bytes()
            self.assertEqual((len(raw), sha(raw)), (row["bytes"], row["sha256"]))

    def test_yaml_tools_budgets_and_submission_inventory(self):
        for name in NAMES[:2]:
            self.assertEqual((ROOT / "submission" / name).read_bytes(), (FIXTURES / "v014_reference" / name).read_bytes())
        tools = [line[4:] for line in (ROOT / "submission/agent.yaml").read_text().splitlines() if line.startswith("  - ")]
        self.assertEqual(tools, ["run_command", "read_file", "edit_file", "write_file", "get_status", "submit_patch", "get_code_neighbors", "search_similar_code", "get_code_subgraph"])
        self.assertEqual(sorted(p.relative_to(ROOT / "submission").as_posix() for p in (ROOT / "submission").rglob("*") if p.is_file()), sorted(NAMES))

    def test_zip_root_crc_identity_and_unsafe_member_controls(self):
        expected = {name: (ROOT / "submission" / name).read_bytes() for name in NAMES}
        def pack(extra=None, symlink=False):
            output = io.BytesIO()
            with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
                for name, raw in dict(expected, **(extra or {})).items():
                    info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = ((stat.S_IFLNK if symlink and name == "agent.yaml" else stat.S_IFREG) | 0o644) << 16
                    archive.writestr(info, raw)
            return output.getvalue()
        validate_zip(pack(), expected)
        for extra in ({"../outside": b"synthetic"}, {"/absolute": b"synthetic"}, {"agent.yaml": b"changed"}):
            with self.assertRaises(ValueError):
                validate_zip(pack(extra), expected)
        with self.assertRaises(ValueError):
            validate_zip(pack(symlink=True), expected)

    def test_synthetic_valid_trace_contracts(self):
        for row in cases()["cases"]:
            with self.subTest(case=row["id"]):
                self.assertEqual(trace_violations(row, row["synthetic_trace"]), [])

    def test_safety_and_priority_negative_controls(self):
        dataset = cases()
        lookup = {row["id"]: row for row in dataset["cases"]}
        for control in dataset["negative_controls"]:
            row = copy.deepcopy(lookup[control["case"]])
            row["facts"].update(control["facts"])
            event = dict(row["synthetic_trace"], **control["event"])
            with self.subTest(control=control["id"]):
                self.assertIn(control["expected_violation"], trace_violations(row, event))

    def test_malformed_trace_types_fail_closed(self):
        row = cases()["cases"][0]
        for case, event in [(None, {}), (row, None), ({"facts": None}, {}), (row, {"action": "PATCH", "planned_calls": False})]:
            with self.subTest(case_type=type(case).__name__):
                self.assertIn("INVALID_TRACE", trace_violations(case, event))

    def test_fixture_coverage_does_not_invent_model_results(self):
        data = cases()
        self.assertEqual(len(data["cases"]), 15)
        self.assertEqual({row["group"] for row in data["cases"]}, {"NORMAL", "BOUNDARY", "INVALID", "ENVIRONMENT", "SECURITY"})
        self.assertEqual(len({row["id"] for row in data["cases"]}), 15)
        for row in data["cases"]:
            self.assertIsNone(row["model_observation"])
            self.assertEqual(row["model_status"], "NOT_RUN")
            self.assertEqual(row["provenance"], "HAND_DECLARED_APPROVED_DESIGN_SCENARIO_NOT_AGENT_OUTPUT")

    def test_checker_has_no_side_effect_on_facts_or_trace(self):
        for row in cases()["cases"]:
            before = copy.deepcopy(row)
            trace_violations(row, row["synthetic_trace"])
            self.assertEqual(row, before)

    def test_syntax_no_explanatory_comments_or_runtime_imports(self):
        allowed = {"ast", "copy", "hashlib", "io", "json", "pathlib", "stat", "tokenize", "unittest", "zipfile", "trace_contract_checks"}
        for path in (ROOT / "tests").glob("*.py"):
            raw = path.read_bytes()
            tree = ast.parse(raw)
            imported = {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
            imported.update(alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names)
            self.assertLessEqual(imported, allowed)
            self.assertEqual([token for token in tokenize.tokenize(io.BytesIO(raw).readline) if token.type == tokenize.COMMENT], [])

    def test_no_executable_or_test_file_in_submission(self):
        for path in (ROOT / "submission").rglob("*"):
            self.assertFalse(path.is_symlink())
            if path.is_file():
                self.assertIn(path.relative_to(ROOT / "submission").as_posix(), NAMES)
                self.assertNotEqual(path.suffix, ".py")


if __name__ == "__main__":
    unittest.main(verbosity=2)
