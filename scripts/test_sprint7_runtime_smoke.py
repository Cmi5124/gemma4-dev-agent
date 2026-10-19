"""CPU-only local tests for Sprint 7 fail-closed preflight helpers."""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from sprint7_runtime_smoke import (
    EXPECTED_B0_SHA256,
    EXPECTED_BUDGET,
    EXPECTED_COMPETITION,
    EXPECTED_MEMBERS,
    EXPECTED_MODEL,
    EXPECTED_MODEL_SOURCE,
    EXPECTED_TASK_COMMIT,
    EXPECTED_TASK_ID,
    EXPECTED_TASK_REPO,
    EXPECTED_TOOLS,
    SmokePreflightError,
    build_eval_command,
    extract_b0_archive,
    inspect_agent_patch,
    parse_gpu_inventory,
    require_file,
    run_official_eval,
    sha256_file,
    validate_b0_archive,
    validate_gpu_inventory,
    validate_kernel_metadata,
    validate_model_checkpoint,
    validate_task_roster,
    verify_harness_cli,
    write_json_strict,
)


def make_b0_archive(path: Path, *, model: str = EXPECTED_MODEL, tools: tuple[str, ...] = EXPECTED_TOOLS) -> str:
    agent = f"name: test_agent\nmodel: {model}\ninstruction: !include prompts/system.md\ntools:\n"
    agent += "".join(f"  - {name}\n" for name in tools)
    evaluation = "evaluation:\n" + "".join(f"  {key}: {value}\n" for key, value in EXPECTED_BUDGET.items())
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("agent.yaml", agent)
        archive.writestr("eval_config.yaml", evaluation)
        archive.writestr("prompts/system.md", "Synthetic prompt fixture for local validation.\n")
    return sha256_file(path)


class Sprint7PreflightTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="s7-preflight-test-")
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_actual_frozen_b0_hash_contract_and_members(self) -> None:
        archive = Path(os.environ["S7_B0_ARCHIVE"])
        result = validate_b0_archive(archive)
        self.assertEqual(result["sha256"], EXPECTED_B0_SHA256)
        self.assertEqual(result["members"], list(EXPECTED_MEMBERS))
        self.assertEqual(result["model"], EXPECTED_MODEL)
        self.assertEqual(result["tools"], list(EXPECTED_TOOLS))
        self.assertEqual(result["evaluation"], EXPECTED_BUDGET)

    def test_wrong_archive_hash_is_rejected(self) -> None:
        path = self.root / "candidate.zip"
        digest = make_b0_archive(path)
        with self.assertRaisesRegex(SmokePreflightError, "SHA-256 mismatch"):
            validate_b0_archive(path, expected_sha256="0" * 64)
        self.assertEqual(len(digest), 64)

    def test_frozen_archive_extracts_without_changing_the_source(self) -> None:
        archive = Path(os.environ["S7_B0_ARCHIVE"])
        before = sha256_file(archive)
        extracted = extract_b0_archive(archive, self.root / "b0")
        self.assertEqual(extracted["archive_sha256"], EXPECTED_B0_SHA256)
        self.assertEqual(sha256_file(archive), before)
        self.assertEqual(sorted(p.relative_to(self.root / "b0").as_posix() for p in (self.root / "b0").rglob("*") if p.is_file()), sorted(EXPECTED_MEMBERS))

    def test_wrong_model_identifier_is_rejected(self) -> None:
        path = self.root / "wrong-model.zip"
        digest = make_b0_archive(path, model="different-model")
        with self.assertRaisesRegex(SmokePreflightError, "unexpected model"):
            validate_b0_archive(path, expected_sha256=digest)

    def test_missing_model_checkpoint_is_rejected(self) -> None:
        with self.assertRaisesRegex(SmokePreflightError, "found 0"):
            validate_model_checkpoint(self.root)

    def test_task_roster_hash_and_designated_task(self) -> None:
        roster = Path(os.environ["S7_TASK_ROSTER"])
        source = Path(os.environ["S7_TASK_SOURCE"])
        record = validate_task_roster(roster, source)
        self.assertEqual(record["task_id"], EXPECTED_TASK_ID)
        self.assertEqual(record["repo"], EXPECTED_TASK_REPO)
        self.assertEqual(record["base_commit"], EXPECTED_TASK_COMMIT)

    def test_missing_task_id_is_rejected_without_reading_task_records(self) -> None:
        source = self.root / "tasks.jsonl"
        source.write_bytes(b"safe metadata placeholder\n")
        digest = hashlib.sha256(source.read_bytes()).hexdigest().upper()
        roster = self.root / "roster.json"
        roster.write_text(json.dumps({"source_file_sha256": digest, "infrastructure_smoke": []}), encoding="utf-8")
        with self.assertRaisesRegex(SmokePreflightError, "exactly one approved smoke task"):
            validate_task_roster(roster, source)

    def test_invalid_dataset_file_path_is_rejected(self) -> None:
        with self.assertRaisesRegex(SmokePreflightError, "not an available file"):
            require_file(self.root / "missing.jsonl", description="tasks.jsonl")

    def test_gpu_csv_parser_and_four_l4_boundary(self) -> None:
        inventory = parse_gpu_inventory("NVIDIA L4, 23034\n" * 4)
        result = validate_gpu_inventory(inventory)
        self.assertEqual(result["gpu_count"], 4)
        self.assertEqual(len(result["devices"]), 4)

    def test_insufficient_gpu_count_is_rejected(self) -> None:
        with self.assertRaisesRegex(SmokePreflightError, "Expected 4 GPUs"):
            validate_gpu_inventory([("NVIDIA L4", 23034)] * 3)

    def test_wrong_gpu_or_low_memory_is_rejected(self) -> None:
        with self.assertRaisesRegex(SmokePreflightError, "All GPUs must be NVIDIA L4"):
            validate_gpu_inventory([("NVIDIA L4", 23034)] * 3 + [("Tesla T4", 15360)])
        with self.assertRaisesRegex(SmokePreflightError, "All GPUs must be NVIDIA L4"):
            validate_gpu_inventory([("NVIDIA L4", 21999)] * 4)

    def test_missing_sandbox_cli_is_rejected(self) -> None:
        with self.assertRaisesRegex(SmokePreflightError, "CLI is unavailable"):
            verify_harness_cli("swegemma", resolver=lambda _: None)

    def test_verified_cli_help_options(self) -> None:
        output = " ".join((
            "--tasks --snapshots-dir --results-dir --submission-dir --sandbox",
            "--max-tool-calls --max-turns --timeout-seconds --max-time-minutes --task-id",
        ))
        completed = subprocess.CompletedProcess(["swegemma"], 0, output, "")
        result = verify_harness_cli("swegemma", resolver=lambda _: "swegemma", runner=lambda *a, **k: completed)
        self.assertEqual(result["help_exit_code"], 0)

    def test_missing_tool_bindings_are_rejected(self) -> None:
        path = self.root / "missing-tool.zip"
        digest = make_b0_archive(path, tools=("read_file",))
        with self.assertRaisesRegex(SmokePreflightError, "tool bindings"):
            validate_b0_archive(path, expected_sha256=digest)

    def test_eval_command_preserves_task_and_budgets(self) -> None:
        tasks = self.root / "tasks.jsonl"
        tasks.write_text("", encoding="utf-8")
        snapshots = self.root / "input" / "snapshots"
        snapshots.mkdir(parents=True)
        (snapshots / "requests_6629.tgz").write_bytes(b"synthetic snapshot placeholder")
        submission = self.root / "submission"
        submission.mkdir()
        command = build_eval_command(
            "swegemma", tasks_path=tasks, snapshots_dir=snapshots,
            submission_dir=submission, results_dir=self.root / "results",
        )
        self.assertIn("requests_6629", command)
        self.assertEqual(command[command.index("--snapshots-dir") + 1], str(snapshots.resolve()))
        for key, value in EXPECTED_BUDGET.items():
            option = "--" + key.replace("_", "-")
            self.assertEqual(command[command.index(option) + 1], str(value))
        self.assertIn("docker", command)

    def test_unapproved_task_and_invalid_snapshot_directory_are_rejected(self) -> None:
        tasks = self.root / "tasks.jsonl"
        tasks.write_text("", encoding="utf-8")
        submission = self.root / "submission"
        submission.mkdir()
        with self.assertRaisesRegex(SmokePreflightError, "Only the designated"):
            build_eval_command("swegemma", tasks_path=tasks, snapshots_dir=self.root,
                               submission_dir=submission, results_dir=self.root / "results", task_id="other")
        input_root = self.root / "input"
        input_root.mkdir()
        with self.assertRaisesRegex(SmokePreflightError, "found 0"):
            build_eval_command("swegemma", tasks_path=tasks, snapshots_dir=input_root,
                               submission_dir=submission, results_dir=self.root / "results")

    def test_host_subprocess_sandbox_is_rejected_for_sprint7(self) -> None:
        tasks = self.root / "tasks.jsonl"
        tasks.write_text("", encoding="utf-8")
        snapshots = self.root / "snapshots"
        snapshots.mkdir()
        (snapshots / "requests_6629.tgz").write_bytes(b"synthetic snapshot placeholder")
        submission = self.root / "submission"
        submission.mkdir()
        with self.assertRaisesRegex(SmokePreflightError, "Docker sandbox"):
            build_eval_command("swegemma", tasks_path=tasks, snapshots_dir=snapshots,
                               submission_dir=submission, results_dir=self.root / "results", sandbox="subprocess")

    def test_metadata_accepts_only_private_offline_supported_four_l4_shape(self) -> None:
        metadata = {
            "is_private": True,
            "enable_gpu": True,
            "enable_tpu": False,
            "enable_internet": False,
            "kernel_type": "notebook",
            "competition_sources": [EXPECTED_COMPETITION],
            "model_sources": [EXPECTED_MODEL_SOURCE],
            "machine_shape": "NvidiaL4X4",
        }
        # Synthetic allowlist exercises the validator's positive branch; Kaggle's
        # current documented allowlist does not contain this shape.
        checked = validate_kernel_metadata(metadata, supported_machine_shapes={"NvidiaL4X4": 4})
        self.assertEqual(checked["gpu_count"], 4)
        for changed, message in (
            ({**metadata, "is_private": False}, "private visibility"),
            ({**metadata, "enable_internet": True}, "Internet disabled"),
            ({**metadata, "enable_tpu": True}, "must not enable TPU"),
            ({**metadata, "model_sources": [EXPECTED_MODEL_SOURCE, "other/model"]}, "exact model version"),
            ({**metadata, "machine_shape": "NvidiaL4"}, "does not provide L4 x4"),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(SmokePreflightError, message):
                validate_kernel_metadata(changed, supported_machine_shapes={"NvidiaL4": 1})

    def test_eval_is_not_invoked_when_preflight_fails(self) -> None:
        runner = mock.Mock()
        with self.assertRaisesRegex(SmokePreflightError, "preflight did not pass"):
            run_official_eval(["swegemma", "eval"], self.root / "results", preflight_passed=False,
                              timeout_seconds=60, runner=runner)
        runner.assert_not_called()

    def test_timeout_is_captured_once_and_credentials_are_filtered(self) -> None:
        process = mock.Mock()
        process.pid = 127
        process.returncode = -9
        process.communicate.side_effect = [
            subprocess.TimeoutExpired(["swegemma", "eval"], 1, output=b"partial", stderr=b"token=hidden"),
            ("partial", "token=hidden"),
        ]
        runner = mock.Mock(return_value=process)
        with mock.patch.dict(os.environ, {"KAGGLE_API_TOKEN": "never-forward-this", "SAFE_VALUE": "ok"}, clear=True):
            result = run_official_eval(["swegemma", "eval"], self.root / "results", preflight_passed=True,
                                       timeout_seconds=1, runner=runner)
        self.assertEqual(result["status"], "TIMEOUT")
        self.assertEqual(result["retry_count"], 0)
        kwargs = runner.call_args.kwargs
        self.assertNotIn("KAGGLE_API_TOKEN", kwargs["env"])
        runner.assert_called_once()
        process.kill.assert_called_once()
        self.assertEqual((self.root / "results" / "stdout.log").read_text(encoding="utf-8"), "partial")
        self.assertNotIn("hidden", (self.root / "results" / "stderr.log").read_text(encoding="utf-8"))

    def test_trace_result_json_is_strict(self) -> None:
        path = self.root / "trace.json"
        write_json_strict(path, {"status": "NOT_ATTEMPTED", "trace": None})
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["status"], "NOT_ATTEMPTED")
        with self.assertRaises(ValueError):
            write_json_strict(self.root / "bad.json", {"score": math.nan})
        with self.assertRaisesRegex(SmokePreflightError, "Refusing to overwrite"):
            write_json_strict(path, {"status": "changed"})

    def test_existing_run_evidence_is_not_overwritten(self) -> None:
        results = self.root / "existing"
        results.mkdir()
        marker = results / "stdout.log"
        marker.write_text("preserve", encoding="utf-8")
        with self.assertRaisesRegex(SmokePreflightError, "Refusing to overwrite existing run evidence"):
            run_official_eval(["swegemma", "eval"], results, preflight_passed=True, timeout_seconds=10)
        self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")

    def test_generated_patch_artifact_extraction_metadata(self) -> None:
        generated = self.root / "requests_6629.patch"
        generated.write_bytes(b"diff --git a/example.py b/example.py\n+synthetic\n")
        result = inspect_agent_patch(generated)
        self.assertEqual(result["status"], "PATCH_PRESENT")
        self.assertEqual(result["changed_files"], 1)
        self.assertEqual(result["sha256"], hashlib.sha256(generated.read_bytes()).hexdigest().upper())
        self.assertEqual(inspect_agent_patch(self.root / "no-patch" )["status"], "NO_PATCH")

    def test_missing_and_duplicate_input_paths_are_rejected(self) -> None:
        (self.root / "tasks.jsonl").write_text("", encoding="utf-8")
        from sprint7_runtime_smoke import find_unique_input
        self.assertEqual(find_unique_input(self.root, "tasks.jsonl").name, "tasks.jsonl")
        duplicate_dir = self.root / "other"
        duplicate_dir.mkdir()
        (duplicate_dir / "tasks.jsonl").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(SmokePreflightError, "found 2"):
            find_unique_input(self.root, "tasks.jsonl")


if __name__ == "__main__":
    unittest.main(verbosity=2)
