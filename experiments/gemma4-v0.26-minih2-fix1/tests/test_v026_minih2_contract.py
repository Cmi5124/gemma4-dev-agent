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
    "agent.yaml": (382, "6AA295B441915A8646C8EFB6DFE3ADD184C668CAC43B487CBD72E1D9CE6F4E49"),
    "configs/composer_sampling.yaml": (120, "B737211878D683D11429EF57A6622EE40AB685BAB052A30AD4D57A3E885D06DF"),
    "configs/proposer_boundary_sampling.yaml": (121, "C9486103A70383D4BA541A8EB7BF3469334A7B0AFB3AA39AE19E5B072F65456A"),
    "configs/proposer_direct_sampling.yaml": (121, "A6C22A7A2DF0BFA7E93A14574CEA8B6368E18CCB39957D20B0A5684DDBA63D8C"),
    "eval_config.yaml": (96, "06F674F5B5C913E064400B8FA5A5718E8755C7F40D31C990AD5C5B8ED7807D21"),
    "prompts/coder_composer.md": (5511, "73DBBEF386669A2BF20F29B275AB878D4CA6DF70E8B62FEB11F64BE97B734303"),
    "prompts/proposer_boundary.md": (2158, "71E206A892B8ECF29ACFE2FAA212FC4C863BAA706275F149FF677C49B9685E94"),
    "prompts/proposer_direct.md": (1925, "D8ABE4B3FF76F7DDE58EFA5B3919A2D8A73C5FC82E3F03A45DCDA871A10A49F5"),
    "sub_agents/coder_composer.yaml": (579, "A593690E73D96BD1337B7FFBE1E0AFD525F6A89E8287E9C3679C4DB1B63A939C"),
    "sub_agents/propose_parallel.yaml": (296, "8F9408331068665F782B73A554DA778D0766DD697B61BD5602BD7B1FA9490336"),
    "sub_agents/proposer_boundary.yaml": (446, "23E4C7E6CCA288E0E6BF0FC9C14966ABDFF6C4CC89BB3AB6F24FDAE2B158EE31"),
    "sub_agents/proposer_direct.yaml": (452, "1DB9905D02DE84ED713DB2F67F1AF1E15982F7221D36D619AC7B1F971C3649B6"),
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


class V026MiniH2ContractTests(unittest.TestCase):
    def test_normal_members_and_hashes(self):
        members = inspect_directory(SUBMISSION)
        self.assertEqual(len(members), 12)

    def test_normal_hybrid_minih2_structure_and_read_only_proposers(self):
        root_yaml = (SUBMISSION / "agent.yaml").read_text(encoding="utf-8")
        par_yaml = (SUBMISSION / "sub_agents/propose_parallel.yaml").read_text(encoding="utf-8")
        pa_yaml = (SUBMISSION / "sub_agents/proposer_direct.yaml").read_text(encoding="utf-8")
        pb_yaml = (SUBMISSION / "sub_agents/proposer_boundary.yaml").read_text(encoding="utf-8")
        cc_yaml = (SUBMISSION / "sub_agents/coder_composer.yaml").read_text(encoding="utf-8")

        self.assertIn("agent_class: SequentialAgent", root_yaml)
        self.assertIn("config_path: sub_agents/propose_parallel.yaml", root_yaml)
        self.assertIn("config_path: sub_agents/coder_composer.yaml", root_yaml)
        self.assertIn("agent_class: ParallelAgent", par_yaml)
        self.assertIn("config_path: proposer_direct.yaml", par_yaml)
        self.assertIn("config_path: proposer_boundary.yaml", par_yaml)

        self.assertIn("output_key: proposal_a", pa_yaml)
        self.assertIn("output_key: proposal_b", pb_yaml)
        for write_tool in ("edit_file", "write_file", "submit_patch"):
            self.assertNotIn(write_tool, pa_yaml)
            self.assertNotIn(write_tool, pb_yaml)

        self.assertIn("include_contents: none", cc_yaml)
        self.assertIn("submit_patch", cc_yaml)

        all_yaml = root_yaml + par_yaml + pa_yaml + pb_yaml + cc_yaml
        for forbidden in ("search_similar_code", "get_code_neighbors", "get_code_subgraph", "agent_tool"):
            self.assertNotIn(forbidden, all_yaml)

    def test_normal_deterministic_archive(self):
        members = inspect_directory(SUBMISSION)
        a = build_zip(members)
        b = build_zip(members)
        self.assertEqual(a, b)
        inspect_zip(a, members)

    def test_boundary_lf_template_safety_and_contrastive_witnesses(self):
        for name in EXPECTED_MEMBERS:
            raw = (SUBMISSION / name).read_bytes()
            self.assertNotIn(b"\r\n", raw, msg=f"CRLF found in {name}")
            self.assertTrue(raw.endswith(b"\n"), msg=f"Missing trailing LF in {name}")
        for pname in ("prompts/proposer_direct.md", "prompts/proposer_boundary.md", "prompts/coder_composer.md"):
            text = (SUBMISSION / pname).read_text(encoding="utf-8")
            self.assertEqual(find_unguarded_adk_state_vars(text), [], msg=f"Unguarded state var in {pname}")
        cc_text = (SUBMISSION / "prompts/coder_composer.md").read_text(encoding="utf-8")
        for required in (
            "{problem_description?}",
            "{hints?}",
            "{proposal_a?}",
            "{proposal_b?}",
            "include_contents: none",
            "45 counted tool calls",
            "submit_patch",
            "/workspace/pytest.ini",
            "/workspace/conftest.py",
        ):
            self.assertIn(required, cc_text)

    def test_invalid_tampered_member_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in EXPECTED_MEMBERS:
                p = folder / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes((SUBMISSION / name).read_bytes())
            (folder / "sub_agents/proposer_boundary.yaml").write_bytes(b"name: broken\n")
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
