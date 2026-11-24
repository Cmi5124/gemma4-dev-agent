import ast
import hashlib
import io
from pathlib import Path
import re
import stat
import tempfile
import tokenize
import unittest
from unittest import mock
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
EXPECTED_MEMBERS = {
    "agent.yaml": (298, "9146F8D6221CC272464CD46FF77030FA7DF2A0E4B18294433E8B89D2A803F6FC"),
    "configs/coder_sampling.yaml": (121, "BCB06B0CDDFC915DDB91F2CF65868D608493ACDCBF96D653D3BFC4707EC0A0B2"),
    "configs/reviewer_sampling.yaml": (119, "A4DA859BE4C61D544B61444EBB72A938B65B4A42F4C6CC442C2C5847D57CF52B"),
    "eval_config.yaml": (96, "1B0CD90C2A5DFD32F4B9FA75F9C301B6FEF7434F1BC82B4F7D2A0E800566006D"),
    "prompts/coder.md": (5895, "26C9AA19BA51E73299EFDD6DC41BBD5BB51FA3EE2076627641EF11FA7DEF98BD"),
    "prompts/reviewer.md": (4100, "3A493E711F395D4F0D51DB604E21F830973931A399DA562FFBB2206847DE91E5"),
    "sub_agents/coder.yaml": (514, "034D02B0436D4CB85097D15791B06A7845EFF3631AA521AF17D1213CCC3833AD"),
    "sub_agents/reviewer.yaml": (544, "F13DCFA080A4069215D5113349E57F7F2872A6C5C6880A0D1E7A890DC1CBCE97"),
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
    for name, (expected_bytes, expected_sha) in EXPECTED_MEMBERS.items():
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


class V024TwoStageContractTests(unittest.TestCase):
    def test_normal_members_and_hashes(self):
        members = inspect_directory(SUBMISSION)
        self.assertEqual(len(members), 8)

    def test_normal_sequential_two_stage_and_zero_graph_tools(self):
        root_yaml = (SUBMISSION / "agent.yaml").read_text(encoding="utf-8")
        coder_yaml = (SUBMISSION / "sub_agents/coder.yaml").read_text(encoding="utf-8")
        reviewer_yaml = (SUBMISSION / "sub_agents/reviewer.yaml").read_text(encoding="utf-8")
        coder_cfg = (SUBMISSION / "configs/coder_sampling.yaml").read_text(encoding="utf-8")
        reviewer_cfg = (SUBMISSION / "configs/reviewer_sampling.yaml").read_text(encoding="utf-8")
        eval_cfg = (SUBMISSION / "eval_config.yaml").read_text(encoding="utf-8")

        self.assertIn("agent_class: SequentialAgent", root_yaml)
        self.assertIn("name: gemma4_v024_twostage_agent", root_yaml)
        self.assertIn("config_path: sub_agents/coder.yaml", root_yaml)
        self.assertIn("config_path: sub_agents/reviewer.yaml", root_yaml)

        self.assertIn("output_key: coder_summary", coder_yaml)
        self.assertNotIn("submit_patch", coder_yaml)
        self.assertIn("disallow_transfer_to_parent: true", coder_yaml)
        self.assertIn("disallow_transfer_to_peers: true", coder_yaml)

        self.assertIn("include_contents: none", reviewer_yaml)
        self.assertIn("submit_patch", reviewer_yaml)
        self.assertIn("disallow_transfer_to_parent: true", reviewer_yaml)
        self.assertIn("disallow_transfer_to_peers: true", reviewer_yaml)

        combined_yaml = root_yaml + coder_yaml + reviewer_yaml
        for forbidden in ("search_similar_code", "get_code_neighbors", "get_code_subgraph", "agent_tool"):
            self.assertNotIn(forbidden, combined_yaml)

        self.assertIn("temperature: 0.15", coder_cfg)
        self.assertIn("thinking_budget: 4096", coder_cfg)
        self.assertIn("temperature: 0.1", reviewer_cfg)
        self.assertIn("thinking_budget: 2048", reviewer_cfg)
        self.assertIn("max_tool_calls: 30", eval_cfg)
        self.assertIn("max_time_minutes: 15", eval_cfg)
        self.assertIn("max_turns: 100", eval_cfg)

    def test_normal_deterministic_archive(self):
        members = inspect_directory(SUBMISSION)
        a = build_zip(members)
        b = build_zip(members)
        self.assertEqual(a, b)
        inspect_zip(a, members)

    def test_boundary_lf_template_safety_and_prompt_witnesses(self):
        for name in EXPECTED_MEMBERS:
            raw = (SUBMISSION / name).read_bytes()
            self.assertNotIn(b"\r\n", raw, msg=f"CRLF found in {name}")
            self.assertTrue(raw.endswith(b"\n"), msg=f"Missing trailing LF in {name}")
        coder_text = (SUBMISSION / "prompts/coder.md").read_text(encoding="utf-8")
        reviewer_text = (SUBMISSION / "prompts/reviewer.md").read_text(encoding="utf-8")
        self.assertEqual(find_unguarded_adk_state_vars(coder_text), [])
        self.assertEqual(find_unguarded_adk_state_vars(reviewer_text), [])
        self.assertIn("{problem_description?}", reviewer_text)
        self.assertIn("{hints?}", reviewer_text)
        for required in (
            "## Workspace Layout",
            "prunes `tests/`, `docs_src/`, `docs/`, `examples/`",
            "PYTHONSAFEPATH=1 PYTHONNOUSERSITE=1 python3 -s -m pytest",
            "INLINE_VERIFY_OK",
            "Do NOT attempt to call `submit_patch`",
        ):
            self.assertIn(required, coder_text)
        for required in (
            "include_contents: none",
            "git status -s && git diff",
            "Requirement-by-requirement completeness audit",
            "INLINE_VERIFY_OK",
            "count_tool_call=False",
            "submit_patch",
        ):
            self.assertIn(required, reviewer_text)

    def test_invalid_tampered_member_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in EXPECTED_MEMBERS:
                p = folder / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes((SUBMISSION / name).read_bytes())
            (folder / "sub_agents/reviewer.yaml").write_bytes(b"name: broken\n")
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
            {"ast", "hashlib", "io", "pathlib", "re", "stat", "tempfile", "tokenize", "unittest", "zipfile"},
        )
        self.assertEqual([t for t in tokenize.tokenize(io.BytesIO(raw).readline) if t.type == tokenize.COMMENT], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
