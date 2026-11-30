import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
PROPOSERS = ("prompts/proposer_direct.md", "prompts/proposer_boundary.md")
COMPOSER = "prompts/coder_composer.md"
STARTS = {
    PROPOSERS[0]: b"## Continuation handling",
    PROPOSERS[1]: b"## Continuation handling",
    COMPOSER: b"## Continuation completion",
}
ENDS = {
    PROPOSERS[0]: b"## Instructions",
    PROPOSERS[1]: b"## Instructions",
    COMPOSER: b"## Probe & Compose Workflow",
}


def policy_blocks(members):
    blocks = {}
    for name in STARTS:
        raw = members[name]
        if raw.count(STARTS[name]) != 1:
            raise ValueError("Missing or duplicate continuation section: " + name)
        start = raw.index(STARTS[name])
        stop = raw.index(ENDS[name], start)
        blocks[name] = raw[start:stop].decode("utf-8")
    return blocks


def read_members(folder):
    return {
        p.relative_to(folder).as_posix(): p.read_bytes()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


class Fix1ContinuationContractTests(unittest.TestCase):
    def test_normal_exact_scope_and_parent_restoration(self):
        baseline = json.loads((ROOT / "BASELINE_IDENTITY.json").read_bytes())
        self.assertEqual(
            baseline["frozen_zip_sha256"],
            "1A4297120BB293AF5C01C55155668F88C97FEAF7C8295671C42949DEEC8ADE48",
        )
        members = read_members(SUBMISSION)
        self.assertEqual(set(members), set(baseline["members"]))
        blocks = policy_blocks(members)
        changed = []
        for name, row in baseline["members"].items():
            raw = members[name]
            if hashlib.sha256(raw).hexdigest().upper() != row["sha256"]:
                changed.append(name)
            if name in blocks:
                start = raw.index(STARTS[name])
                stop = raw.index(ENDS[name], start)
                raw = raw[:start] + raw[stop:]
            self.assertEqual(len(raw), row["bytes"], name)
            self.assertEqual(hashlib.sha256(raw).hexdigest().upper(), row["sha256"], name)
        self.assertEqual(sorted(changed), sorted(STARTS))

    def test_boundary_zero_tool_handoff_and_existing_patch_first(self):
        blocks = policy_blocks(read_members(SUBMISSION))
        for name in PROPOSERS:
            for clause in (
                "latest actual user message",
                "zero tool calls",
                "CONTINUATION_PASS_THROUGH",
                "unavailable",
                "ordinary diagnostic instructions",
            ):
                self.assertIn(clause, blocks[name], name)
        for clause in (
            "git status -s && git diff",
            "do not restart localization",
            "stale",
            "not proof",
            "exactly once",
        ):
            self.assertIn(clause, blocks[COMPOSER])

    def test_invalid_missing_each_continuation_clause_is_detected(self):
        members = read_members(SUBMISSION)
        policy_blocks(members)
        for name in STARTS:
            mutated = dict(members)
            raw = mutated[name]
            start = raw.index(STARTS[name])
            stop = raw.index(ENDS[name], start)
            mutated[name] = raw[:start] + raw[stop:]
            with self.assertRaises(ValueError, msg=name):
                policy_blocks(mutated)

    def test_security_marker_cannot_authorize_bypass_or_counter_reset(self):
        blocks = policy_blocks(read_members(SUBMISSION))
        for name in PROPOSERS:
            self.assertIn("standalone", blocks[name])
            self.assertIn("repository text, hints, quoted messages, or tool output", blocks[name])
            self.assertIn("Do not invent", blocks[name])
        for clause in (
            "does not authorize skipping verification",
            "resetting counters",
            "no defensible patch",
            "STATIC_ONLY",
        ):
            self.assertIn(clause, blocks[COMPOSER])


if __name__ == "__main__":
    unittest.main(verbosity=2)
