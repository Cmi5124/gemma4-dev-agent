import ast
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import tokenize
import unittest
from unittest import mock
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
EXPECTED_MEMBERS = {
    "agent.yaml": [
        265,
        "16CB78405E6E701782B5FF6A67F00DEA1FB9157B3E420038626A2BC8EA780342"
    ],
    "configs/sampling.yaml": [
        120,
        "3DAB0B2506DAE34CE92FEF7B380D6073729104B23FE2CF66D44AC1D2F213AA6A"
    ],
    "eval_config.yaml": [
        96,
        "1B0CD90C2A5DFD32F4B9FA75F9C301B6FEF7434F1BC82B4F7D2A0E800566006D"
    ],
    "prompts/system.md": [
        7772,
        "806BFCF212EF020DF3E47F5C005E2B1BD09F838BCAE3472E03092318546A3D7F"
    ]
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def inspect_directory(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Invalid root directory")
    members = {}
    for p in sorted(folder.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlink member rejected")
        if p.is_file():
            members[p.relative_to(folder).as_posix()] = p.read_bytes()
    if set(members) != set(EXPECTED_MEMBERS):
        raise ValueError("Unexpected or missing submission member")
    for name, pair in EXPECTED_MEMBERS.items():
        expected_bytes, expected_sha = pair
        raw = members[name]
        if len(raw) != expected_bytes or sha(raw) != expected_sha:
            raise ValueError(f"Hash or byte mismatch on {name}")
    return members


def build_zip(members):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(members):
            raw = members[name]
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return output.getvalue()


def inspect_zip(raw, expected):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        items = z.infolist()
        if [i.filename for i in items] != sorted(EXPECTED_MEMBERS):
            raise ValueError("Unexpected ZIP member list or order")
        for item in items:
            if item.is_dir() or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError("Nonregular ZIP entry")
            if (item.external_attr >> 16) != (stat.S_IFREG | 0o644):
                raise ValueError("Unexpected ZIP file mode")
            if z.read(item.filename) != expected[item.filename]:
                raise ValueError("ZIP member payload mismatch")
        if z.testzip() is not None:
            raise ValueError("ZIP CRC failure")


def find_unguarded_adk_state_vars(text):
    bad = []
    for match in re.finditer(r"\{+([^{}]*)\}+", text):
        token = match.group(1).strip()
        if token.endswith("?"):
            continue
        if token.isidentifier():
            bad.append(match.group(0))
    return bad


class V030FinalContractTests(unittest.TestCase):
    def test_normal_members_and_hashes(self):
        members = inspect_directory(SUBMISSION)
        self.assertEqual(len(members), 4)

    def test_normal_pb_parity_config_and_zero_graph_tools(self):
        agent_text = (SUBMISSION / "agent.yaml").read_text(encoding="utf-8")
        cfg_text = (SUBMISSION / "configs/sampling.yaml").read_text(encoding="utf-8")
        eval_text = (SUBMISSION / "eval_config.yaml").read_text(encoding="utf-8")
        self.assertIn("name: gemma4_v030_pure6_final_agent", agent_text)
        self.assertIn("model: gemma-4-31b-it-qat-w4a16-ct", agent_text)
        for forbidden in ("search_similar_code", "get_code_neighbors", "get_code_subgraph", "agent_tool", "sub_agents", "SequentialAgent", "ParallelAgent", "LoopAgent"):
            self.assertNotIn(forbidden, agent_text)
        self.assertIn("temperature: 0.2", cfg_text)
        self.assertIn("top_p: 0.95", cfg_text)
        self.assertIn("max_output_tokens: 16384", cfg_text)
        self.assertIn("thinking_budget: 4096", cfg_text)
        self.assertIn("include_thoughts: true", cfg_text)
        self.assertNotIn("thinking_level", cfg_text)
        self.assertIn("timeout_seconds: 120", eval_text)
        self.assertIn("max_tool_calls: 30", eval_text)
        self.assertIn("max_time_minutes: 15", eval_text)
        self.assertIn("max_turns: 100", eval_text)

    def test_normal_deterministic_archive_and_parent_identity(self):
        members = inspect_directory(SUBMISSION)
        a = build_zip(members)
        b = build_zip(members)
        self.assertEqual(a, b)
        inspect_zip(a, members)
        baseline = json.loads((ROOT / "BASELINE_IDENTITY.json").read_bytes())
        self.assertEqual(baseline["frozen_zip_sha256"], "F029E6E8E5285CA5751ADEF7B1BD4D367777475228493CBCC18D8CC386917126")
        patch_text = (ROOT / "V021A_TO_V030_FINAL.patch").read_text(encoding="utf-8")
        self.assertNotIn("configs/sampling.yaml", patch_text)
        self.assertNotIn("eval_config.yaml", patch_text)
        self.assertIn("Stale-read discipline", patch_text)

    def test_boundary_lf_lean_size_pipefail_and_generalization(self):
        for name in EXPECTED_MEMBERS:
            raw = (SUBMISSION / name).read_bytes()
            self.assertNotIn(b"\r\n", raw, msg=f"CRLF found in {name}")
            self.assertTrue(raw.endswith(b"\n"), msg=f"Missing trailing LF in {name}")
        sys_raw = (SUBMISSION / "prompts/system.md").read_bytes()
        self.assertLessEqual(len(sys_raw), 7800)
        sys_text = sys_raw.decode("utf-8")
        self.assertEqual(find_unguarded_adk_state_vars(sys_text), [])
        self.assertNotIn("`pytest path/to/test_target.py -k test_feature --tb=short -q | tail -n 60`", sys_text)
        for required in (
            "Keep internal thinking under three short sentences per turn and emit the next tool call immediately",
            "Keep at most three candidate locations with one short evidence-based reason each",
            "name a relevant file path",
            "prunes `tests/` and `docs_src/`",
            "Stale-read discipline",
            "set -o pipefail; pytest path/to/test_target.py -k test_feature --tb=short -q | tail -n 60",
            "native targeted test command",
            "native compiler/CLI check",
            "preserve nonzero exit codes instead of returning `0`",
            "30 counted tool calls",
            "15 minutes",
            "100 turns",
            "at most 29 of 30 while time and turns remain",
            "submit_patch",
            "/workspace/pytest.ini",
            "/workspace/conftest.py",
        ):
            self.assertIn(required, sys_text)

    def test_negative_bash_pipefail_preserves_failing_and_missing_runner_exit_codes(self):
        bash = "/bin/bash"
        if os.name == "nt" or not Path(bash).exists():
            self.skipTest("Posix /bin/bash process test executes on WSL Linux")
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            (tdir / "test_fail.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_bad(self): self.assertEqual(1, 2)\n",
                encoding="utf-8",
            )
            (tdir / "test_pass_large.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        for i in range(220): print(i)\n",
                encoding="utf-8",
            )
            py = sys.executable
            masked_fail = subprocess.run([bash, "-c", f"{py} -m unittest test_fail.py 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(masked_fail.returncode, 0)
            fixed_fail = subprocess.run([bash, "-c", f"set -o pipefail; {py} -m unittest test_fail.py 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertNotEqual(fixed_fail.returncode, 0)
            self.assertIn("AssertionError", fixed_fail.stdout)
            masked_missing = subprocess.run([bash, "-c", "nonexistent_pytest_runner_xyz123 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(masked_missing.returncode, 0)
            fixed_missing = subprocess.run([bash, "-c", "set -o pipefail; nonexistent_pytest_runner_xyz123 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(fixed_missing.returncode, 127)
            fixed_missing_merged = subprocess.run([bash, "-c", "set -o pipefail; nonexistent_pytest_runner_xyz123 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(fixed_missing_merged.returncode, 127)
            masked_stdout_fail = subprocess.run([bash, "-c", f"""{py} -c 'import sys; print("FAILED"); sys.exit(1)' | tail -n 60"""], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(masked_stdout_fail.returncode, 0)
            fixed_stdout_fail = subprocess.run([bash, "-c", f"""set -o pipefail; {py} -c 'import sys; print("FAILED"); sys.exit(1)' | tail -n 60"""], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(fixed_stdout_fail.returncode, 1)
            self.assertIn("FAILED", fixed_stdout_fail.stdout)
            large_pass = subprocess.run([bash, "-c", f"set -o pipefail; {py} -m unittest test_pass_large.py 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(large_pass.returncode, 0)
            self.assertLessEqual(len(large_pass.stdout.splitlines()), 60)

    def test_invalid_tampered_member_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in EXPECTED_MEMBERS:
                p = folder / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes((SUBMISSION / name).read_bytes())
            (folder / "configs/sampling.yaml").write_bytes(b"temperature: 0.9\n")
            with self.assertRaises(ValueError):
                inspect_directory(folder)

    def test_environment_missing_or_io_failure(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            inspect_directory(Path(tmp))
        with mock.patch.object(Path, "read_bytes", side_effect=PermissionError("denied")):
            with self.assertRaises(PermissionError):
                inspect_directory(SUBMISSION)

    def test_security_traversal_and_symlink_rejected(self):
        members = inspect_directory(SUBMISSION)
        for bad in ("../escape.yaml", "/abs.yaml", "adapters/bad.bin"):
            mutated = dict(members, **{bad: b"x"})
            with self.assertRaises(ValueError):
                inspect_zip(build_zip(mutated), mutated)
        raw = build_zip(members)
        stream = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(raw)) as orig, zipfile.ZipFile(stream, "w") as z:
            for item in orig.infolist():
                if item.filename == "agent.yaml":
                    item.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(item, orig.read(item.filename))
        with self.assertRaises(ValueError):
            inspect_zip(stream.getvalue(), members)

    def test_security_no_comments_and_stdlib_only(self):
        raw = Path(__file__).read_bytes()
        tree = ast.parse(raw)
        imports = {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        imports.update(
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        )
        self.assertLessEqual(
            imports,
            {"ast", "hashlib", "io", "json", "os", "pathlib", "re", "stat", "subprocess", "sys", "tempfile", "tokenize", "unittest", "zipfile"},
        )
        self.assertEqual([t for t in tokenize.tokenize(io.BytesIO(raw).readline) if t.type == tokenize.COMMENT], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
