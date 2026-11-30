import ast
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tokenize
import unittest


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
TARGET_PROMPT = "prompts/system.md"
OLD_SNIPPET = "(e.g., `pytest path/to/test_target.py -k test_feature --tb=short -q | tail -n 60` or `python3 -m unittest path/to/test_target.py`)"
NEW_SNIPPET = "(e.g., `set -o pipefail; pytest path/to/test_target.py -k test_feature --tb=short -q | tail -n 60` or `python3 -m unittest path/to/test_target.py`; whenever piping any verification command to `tail`, always prefix with `set -o pipefail;` so failing or missing test runners preserve their nonzero exit code instead of returning `0`)"


def read_members(folder):
    return {
        p.relative_to(folder).as_posix(): p.read_bytes()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


class PipefailVerificationContractTests(unittest.TestCase):
    def test_normal_exact_one_file_scope_and_parent_restoration(self):
        baseline = json.loads((ROOT / "BASELINE_IDENTITY.json").read_bytes())
        self.assertEqual(baseline["frozen_zip_sha256"], "166647A22C574325737BF9BCC5C13824F9580B403ABB431A249E277E4F079C91")
        members = read_members(SUBMISSION)
        self.assertEqual(set(members), set(baseline["members"]))
        changed = []
        for name, row in baseline["members"].items():
            raw = members[name]
            if hashlib.sha256(raw).hexdigest().upper() != row["sha256"]:
                changed.append(name)
            if name == TARGET_PROMPT:
                text = raw.decode("utf-8")
                self.assertIn(NEW_SNIPPET, text)
                self.assertNotIn(OLD_SNIPPET, text)
                restored = text.replace(NEW_SNIPPET, OLD_SNIPPET, 1).encode("utf-8")
                self.assertEqual(len(restored), row["bytes"])
                self.assertEqual(hashlib.sha256(restored).hexdigest().upper(), row["sha256"])
            else:
                self.assertEqual(len(raw), row["bytes"], name)
                self.assertEqual(hashlib.sha256(raw).hexdigest().upper(), row["sha256"], name)
        self.assertEqual(changed, [TARGET_PROMPT])

    def test_boundary_unguarded_pytest_tail_pipeline_absent(self):
        text = (SUBMISSION / TARGET_PROMPT).read_text(encoding="utf-8")
        self.assertIn("set -o pipefail; pytest path/to/test_target.py -k test_feature --tb=short -q | tail -n 60", text)
        self.assertIn("preserve their nonzero exit code instead of returning `0`", text)
        self.assertNotIn("`pytest path/to/test_target.py -k test_feature --tb=short -q | tail -n 60`", text)

    def test_negative_bash_pipefail_preserves_failing_and_missing_runner_exit_codes(self):
        bash = "/bin/bash"
        if os.name == "nt" or not Path(bash).exists():
            self.skipTest("Posix /bin/bash process test executes on WSL Linux")
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            fail_test = tdir / "test_fail.py"
            fail_test.write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_bad(self): self.assertEqual(1, 2)\n",
                encoding="utf-8",
            )
            pass_large = tdir / "test_pass_large.py"
            pass_large.write_text(
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self):\n        for i in range(220): print('line', i)\n",
                encoding="utf-8",
            )
            py = sys.executable

            masked_fail = subprocess.run([bash, "-c", f"{py} -m unittest test_fail.py 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(masked_fail.returncode, 0)

            fixed_fail = subprocess.run([bash, "-c", f"set -o pipefail; {py} -m unittest test_fail.py 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertNotEqual(fixed_fail.returncode, 0)
            self.assertIn("AssertionError", fixed_fail.stdout)

            masked_missing = subprocess.run([bash, "-c", "nonexistent_pytest_runner_xyz123 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(masked_missing.returncode, 0)

            fixed_missing = subprocess.run([bash, "-c", "set -o pipefail; nonexistent_pytest_runner_xyz123 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(fixed_missing.returncode, 127)

            large_pass = subprocess.run([bash, "-c", f"set -o pipefail; {py} -m unittest test_pass_large.py 2>&1 | tail -n 60"], cwd=tdir, capture_output=True, text=True)
            self.assertEqual(large_pass.returncode, 0)
            self.assertLessEqual(len(large_pass.stdout.splitlines()), 60)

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
            {"ast", "hashlib", "io", "json", "os", "pathlib", "shutil", "subprocess", "sys", "tempfile", "tokenize", "unittest"},
        )
        self.assertEqual([t for t in tokenize.tokenize(io.BytesIO(raw).readline) if t.type == tokenize.COMMENT], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
