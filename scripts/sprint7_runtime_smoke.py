"""Fail-closed preparation helpers for one official Sprint 7 runtime smoke.

This module does not start a model or evaluator during import or validation.
Callers must pass every preflight gate explicitly before invoking the official
``swegemma eval`` command.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import signal
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Mapping, Sequence


EXPECTED_B0_SHA256 = "9A6D34DA34657A428F620CB63E9B6B78F23E5F139B9D7AB2C4F578F0FBBD8FEB"
EXPECTED_MEMBERS = ("agent.yaml", "eval_config.yaml", "prompts/system.md")
EXPECTED_MODEL = "gemma-4-31b-it-qat-w4a16-ct"
EXPECTED_MODEL_SOURCE = "google/gemma-4/Other/gemma-4-31b-it-qat-w4a16-ct/2"
EXPECTED_COMPETITION = "gemma-4-developer-agent"
EXPECTED_TASK_ID = "requests_6629"
EXPECTED_TASK_REPO = "psf/requests"
EXPECTED_TASK_COMMIT = "7a13c041dbef42f9f3feb14110f02626f6892e9a"
EXPECTED_TOOLS = (
    "run_command",
    "read_file",
    "edit_file",
    "write_file",
    "get_status",
    "submit_patch",
)
EXPECTED_BUDGET = {
    "timeout_seconds": 120,
    "max_tool_calls": 20,
    "max_time_minutes": 10,
    "max_turns": 100,
}
MIN_L4_MEMORY_MIB = 22_000
_SENSITIVE_ENV_NAME = re.compile(
    r"(?i)(TOKEN|API[_-]?KEY|PASSWORD|SECRET|CREDENTIAL|KAGGLE_(?:KEY|USERNAME))"
)
_SENSITIVE_LOG_VALUE = re.compile(
    r"(?i)(\b(?:api[_-]?key|token|password|secret|authorization)\b\s*[:=]\s*)([^\s,;]+)"
)


class SmokePreflightError(RuntimeError):
    """Raised when an input or runtime gate is missing or invalid."""


def sha256_file(path: str | Path) -> str:
    source = Path(path)
    if not source.is_file():
        raise SmokePreflightError(f"File is missing: {source}")
    digest = hashlib.sha256()
    with source.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _load_yaml(text: str) -> Any:
    try:
        import yaml
    except ImportError as exc:
        raise SmokePreflightError("PyYAML is unavailable; B0 YAML was not parsed") from exc

    class IncludeSafeLoader(yaml.SafeLoader):
        pass

    def include_as_path(loader: Any, node: Any) -> str:
        return loader.construct_scalar(node)

    IncludeSafeLoader.add_constructor("!include", include_as_path)
    try:
        return yaml.load(text, Loader=IncludeSafeLoader)
    except yaml.YAMLError as exc:
        raise SmokePreflightError(f"B0 YAML is invalid: {exc}") from exc


def validate_b0_archive(
    archive_path: str | Path,
    *,
    expected_sha256: str = EXPECTED_B0_SHA256,
) -> dict[str, Any]:
    archive = Path(archive_path)
    digest = sha256_file(archive)
    if digest != expected_sha256.upper():
        raise SmokePreflightError(f"B0 archive SHA-256 mismatch: {digest}")
    try:
        with zipfile.ZipFile(archive) as zipped:
            infos = zipped.infolist()
            names = [item.filename for item in infos]
            if len(names) != len(set(names)):
                raise SmokePreflightError("B0 archive contains duplicate members")
            if set(names) != set(EXPECTED_MEMBERS) or len(names) != len(EXPECTED_MEMBERS):
                raise SmokePreflightError(f"Unexpected B0 archive members: {names}")
            for item in infos:
                member = PurePosixPath(item.filename)
                if member.is_absolute() or ".." in member.parts or "\\" in item.filename:
                    raise SmokePreflightError(f"Unsafe B0 archive path: {item.filename}")
                if (item.external_attr >> 16) & 0o170000 == 0o120000:
                    raise SmokePreflightError(f"B0 archive contains a symlink: {item.filename}")
            corrupt_member = zipped.testzip()
            if corrupt_member is not None:
                raise SmokePreflightError(f"B0 archive CRC failure: {corrupt_member}")
            agent = _load_yaml(zipped.read("agent.yaml").decode("utf-8"))
            evaluation = _load_yaml(zipped.read("eval_config.yaml").decode("utf-8"))
            prompt = zipped.read("prompts/system.md")
    except (zipfile.BadZipFile, UnicodeDecodeError, OSError) as exc:
        raise SmokePreflightError(f"Cannot inspect B0 archive: {type(exc).__name__}: {exc}") from exc

    if not isinstance(agent, Mapping) or agent.get("model") != EXPECTED_MODEL:
        raise SmokePreflightError("B0 declares an unexpected model")
    if not isinstance(agent.get("tools"), list) or tuple(agent["tools"]) != EXPECTED_TOOLS:
        raise SmokePreflightError("B0 tool bindings differ from the frozen baseline")
    if agent.get("instruction") != "prompts/system.md":
        raise SmokePreflightError("B0 system prompt include is unexpected")
    if not isinstance(evaluation, Mapping) or evaluation.get("evaluation") != EXPECTED_BUDGET:
        raise SmokePreflightError("B0 evaluation budget differs from the frozen baseline")
    if not prompt.strip():
        raise SmokePreflightError("B0 system prompt is empty")

    return {
        "sha256": digest,
        "size_bytes": archive.stat().st_size,
        "members": list(EXPECTED_MEMBERS),
        "model": EXPECTED_MODEL,
        "tools": list(EXPECTED_TOOLS),
        "evaluation": dict(EXPECTED_BUDGET),
        "prompt_sha256": hashlib.sha256(prompt).hexdigest().upper(),
    }


def extract_b0_archive(archive_path: str | Path, destination: str | Path) -> dict[str, Any]:
    """Copy the frozen ZIP members into a new isolated directory without altering the ZIP."""
    archive = Path(archive_path)
    validation = validate_b0_archive(archive)
    target = Path(destination)
    if target.exists():
        raise SmokePreflightError(f"Refusing to overwrite an existing B0 extraction: {target}")
    target.mkdir(parents=True, exist_ok=False)
    extracted: dict[str, str] = {}
    with zipfile.ZipFile(archive) as zipped:
        for member_name in EXPECTED_MEMBERS:
            member = target.joinpath(*PurePosixPath(member_name).parts)
            member.parent.mkdir(parents=True, exist_ok=True)
            payload = zipped.read(member_name)
            member.write_bytes(payload)
            extracted[member_name] = hashlib.sha256(payload).hexdigest().upper()
    return {"directory": str(target.resolve()), "archive_sha256": validation["sha256"], "members_sha256": extracted}


def validate_task_roster(
    roster_path: str | Path,
    task_source_path: str | Path,
    *,
    task_id: str = EXPECTED_TASK_ID,
) -> dict[str, str]:
    roster_file = Path(roster_path)
    source_file = Path(task_source_path)
    if not roster_file.is_file() or not source_file.is_file():
        raise SmokePreflightError("Approved task roster or public source file is missing")
    try:
        roster = json.loads(roster_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SmokePreflightError(f"Task roster is invalid: {exc}") from exc
    if not isinstance(roster, Mapping):
        raise SmokePreflightError("Task roster must be a JSON object")
    source_hash = sha256_file(source_file)
    if source_hash != str(roster.get("source_file_sha256", "")).upper():
        raise SmokePreflightError("Public task source hash does not match the approved roster")
    smoke_rows = roster.get("infrastructure_smoke")
    if not isinstance(smoke_rows, list) or any(not isinstance(row, Mapping) for row in smoke_rows):
        raise SmokePreflightError("Task roster infrastructure_smoke must be a list of objects")
    rows = [row for row in smoke_rows if row.get("task_id") == task_id]
    if len(rows) != 1:
        raise SmokePreflightError(f"Expected exactly one approved smoke task {task_id}")
    row = rows[0]
    actual = {"task_id": row.get("task_id"), "repo": row.get("repo"), "base_commit": row.get("base_commit")}
    expected = {"task_id": task_id, "repo": EXPECTED_TASK_REPO, "base_commit": EXPECTED_TASK_COMMIT}
    if actual != expected:
        raise SmokePreflightError(f"Approved task identity differs: {actual}")
    if any(key in row for key in ("patch", "test_patch")):
        raise SmokePreflightError("Task roster unexpectedly serializes evaluator reference fields")
    return {**actual, "source_file_sha256": source_hash}


def require_file(path: str | Path, *, description: str) -> Path:
    result = Path(path)
    if not result.is_file():
        raise SmokePreflightError(f"{description} is not an available file: {result}")
    return result.resolve()


def find_unique_input(root: str | Path, relative_suffix: str) -> Path:
    input_root = Path(root).resolve()
    if not input_root.is_dir():
        raise SmokePreflightError(f"Kaggle input root is unavailable: {input_root}")
    suffix = PurePosixPath(relative_suffix)
    if suffix.is_absolute() or ".." in suffix.parts:
        raise SmokePreflightError(f"Unsafe input suffix: {relative_suffix}")
    matches = [
        item.resolve()
        for item in input_root.rglob(suffix.name)
        if item.is_file() and item.resolve().is_relative_to(input_root)
        and PurePosixPath(item.relative_to(input_root).as_posix()).parts[-len(suffix.parts):] == suffix.parts
    ]
    if len(matches) != 1:
        raise SmokePreflightError(f"Expected exactly one input ending in {relative_suffix}; found {len(matches)}")
    return matches[0]


def validate_model_checkpoint(model_input_root: str | Path) -> dict[str, Any]:
    checkpoint = find_unique_input(model_input_root, "model.safetensors")
    size = checkpoint.stat().st_size
    if size <= 0:
        raise SmokePreflightError("Attached model checkpoint file is empty")
    return {"checkpoint_path": str(checkpoint), "size_bytes": size, "loaded": False}


def parse_gpu_inventory(nvidia_smi_output: str) -> list[tuple[str, int]]:
    records: list[tuple[str, int]] = []
    for row in csv.reader(nvidia_smi_output.splitlines(), skipinitialspace=True):
        if not row or len(row) != 2:
            continue
        try:
            memory_mib = int(row[1].strip())
        except ValueError:
            continue
        records.append((row[0].strip(), memory_mib))
    return records


def validate_gpu_inventory(records: Sequence[tuple[str, int]]) -> dict[str, Any]:
    if len(records) != 4:
        raise SmokePreflightError(f"Expected 4 GPUs; detected {len(records)}")
    if any(not isinstance(record, (tuple, list)) or len(record) != 2 for record in records):
        raise SmokePreflightError("GPU inventory contains an invalid device record")
    if any(not isinstance(name, str) or not isinstance(memory, int) for name, memory in records):
        raise SmokePreflightError("GPU inventory contains an invalid device record")
    bad = [name for name, memory in records if "l4" not in name.casefold() or memory < MIN_L4_MEMORY_MIB]
    if bad:
        raise SmokePreflightError(f"All GPUs must be NVIDIA L4 with at least {MIN_L4_MEMORY_MIB} MiB: {bad}")
    return {"gpu_count": 4, "devices": [{"name": name, "memory_mib": memory} for name, memory in records]}


def query_gpu_inventory(*, runner: Any = subprocess.run) -> dict[str, Any]:
    command = [
        "nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits",
    ]
    try:
        result = runner(command, capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SmokePreflightError(f"GPU inventory query failed: {type(exc).__name__}: {exc}") from exc
    if result.returncode != 0:
        raise SmokePreflightError(f"nvidia-smi returned {result.returncode}: {(result.stderr or '').strip()}")
    return validate_gpu_inventory(parse_gpu_inventory(result.stdout or ""))


def validate_kernel_metadata(
    metadata: Mapping[str, Any],
    *,
    supported_machine_shapes: Mapping[str, int],
) -> dict[str, Any]:
    def truth(value: Any) -> bool:
        return value is True or (isinstance(value, str) and value.casefold() == "true")

    if not truth(metadata.get("is_private")):
        raise SmokePreflightError("Kernel metadata must request private visibility")
    if not truth(metadata.get("enable_gpu")):
        raise SmokePreflightError("Kernel metadata must explicitly enable GPU")
    if truth(metadata.get("enable_internet")):
        raise SmokePreflightError("Kernel metadata must keep Internet disabled")
    if truth(metadata.get("enable_tpu")):
        raise SmokePreflightError("Kernel metadata must not enable TPU")
    if metadata.get("kernel_type") != "notebook":
        raise SmokePreflightError("Kernel metadata must identify a notebook")
    competitions = metadata.get("competition_sources")
    if not isinstance(competitions, list) or EXPECTED_COMPETITION not in competitions:
        raise SmokePreflightError("Kernel metadata must attach the competition")
    models = metadata.get("model_sources")
    if not isinstance(models, list) or models != [EXPECTED_MODEL_SOURCE]:
        raise SmokePreflightError("Kernel metadata must attach the exact model version")
    shape = metadata.get("machine_shape")
    if not isinstance(shape, str) or shape not in supported_machine_shapes:
        raise SmokePreflightError(f"Machine shape is not in the verified Kaggle accelerator list: {shape}")
    count = supported_machine_shapes[shape]
    if count != 4 or "l4" not in str(shape).casefold():
        raise SmokePreflightError(f"Machine shape does not provide L4 x4: {shape} ({count} GPU(s))")
    return {"private": True, "gpu_enabled": True, "internet_enabled": False, "machine_shape": shape, "gpu_count": count}


def verify_harness_cli(
    executable: str,
    *,
    resolver: Any = shutil.which,
    runner: Any = subprocess.run,
) -> dict[str, Any]:
    resolved = resolver(executable)
    if not resolved:
        raise SmokePreflightError(f"Official swegemma CLI is unavailable: {executable}")
    command = [resolved, "eval", "--help"]
    try:
        result = runner(command, capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SmokePreflightError(f"Official swegemma CLI help failed: {type(exc).__name__}: {exc}") from exc
    output = (result.stdout or "") + "\n" + (result.stderr or "")
    required_options = (
        "--tasks", "--snapshots-dir", "--results-dir", "--submission-dir", "--sandbox",
        "--max-tool-calls", "--max-turns", "--timeout-seconds", "--max-time-minutes", "--task-id",
    )
    if result.returncode != 0 or any(option not in output for option in required_options):
        raise SmokePreflightError("Installed swegemma CLI does not expose the verified eval interface")
    return {"executable": resolved, "help_exit_code": result.returncode, "verified_options": list(required_options)}


def build_eval_command(
    executable: str,
    *,
    tasks_path: str | Path,
    snapshots_dir: str | Path,
    submission_dir: str | Path,
    results_dir: str | Path,
    task_id: str = EXPECTED_TASK_ID,
    sandbox: str = "docker",
) -> list[str]:
    if task_id != EXPECTED_TASK_ID:
        raise SmokePreflightError("Only the designated infrastructure smoke task is allowed")
    if sandbox != "docker":
        raise SmokePreflightError(
            "Sprint 7 requires the official Docker sandbox; subprocess isolation is not approved without a separate confinement proof"
        )
    tasks = require_file(tasks_path, description="tasks.jsonl")
    snapshot = find_unique_input(snapshots_dir, f"{EXPECTED_TASK_ID}.tgz")
    snapshots = snapshot.parent
    submission = Path(submission_dir)
    if not submission.is_dir():
        raise SmokePreflightError(f"Extracted B0 submission directory is missing: {submission}")
    output = Path(results_dir)
    return [
        executable, "eval",
        "--tasks", str(tasks),
        "--snapshots-dir", str(snapshots.resolve()),
        "--submission-dir", str(submission.resolve()),
        "--results-dir", str(output.resolve()),
        "--sandbox", sandbox,
        "--image", "swebench-sandbox:latest",
        "--max-tool-calls", str(EXPECTED_BUDGET["max_tool_calls"]),
        "--max-turns", str(EXPECTED_BUDGET["max_turns"]),
        "--timeout-seconds", str(EXPECTED_BUDGET["timeout_seconds"]),
        "--max-time-minutes", str(EXPECTED_BUDGET["max_time_minutes"]),
        "--task-id", task_id,
        "--concurrency", "1",
        "--display", "quiet",
    ]


def run_official_eval(
    command: Sequence[str],
    results_dir: str | Path,
    *,
    preflight_passed: bool,
    timeout_seconds: int,
    runner: Any = subprocess.run,
) -> dict[str, Any]:
    if not preflight_passed:
        raise SmokePreflightError("Refusing official evaluator invocation because preflight did not pass")
    if timeout_seconds <= 0:
        raise SmokePreflightError("Runtime timeout must be a positive number of seconds")
    output_dir = Path(results_dir)
    if output_dir.exists():
        raise SmokePreflightError(f"Refusing to overwrite existing run evidence: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=False)
    safe_env = {
        key: value for key, value in os.environ.items()
        if not _SENSITIVE_ENV_NAME.search(key)
        and key.casefold() not in {"home", "userprofile", "homedrive", "homepath"}
    }
    safe_env["HOME"] = str(output_dir.resolve())
    safe_env["HF_HUB_OFFLINE"] = "1"
    safe_env["TRANSFORMERS_OFFLINE"] = "1"
    started = datetime.now(timezone.utc)
    try:
        process = runner(
            list(command), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env=safe_env, start_new_session=(os.name == "posix"),
        )
    except OSError as exc:
        status = "LAUNCH_FAILED"
        stdout = ""
        stderr = f"{type(exc).__name__}: {exc}"
        return_code = None
    else:
        try:
            stdout, stderr = process.communicate(timeout=timeout_seconds)
            return_code = process.returncode
            status = "COMPLETE" if return_code == 0 else "FAILED"
        except subprocess.TimeoutExpired as exc:
            status = "TIMEOUT"
            if os.name == "posix":
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except (ProcessLookupError, PermissionError, OSError):
                    process.kill()
            else:
                process.kill()
            try:
                final_stdout, final_stderr = process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                if os.name == "posix":
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except (ProcessLookupError, PermissionError, OSError):
                        process.kill()
                else:
                    process.kill()
                final_stdout, final_stderr = process.communicate()
            stdout = final_stdout or exc.output or ""
            stderr = final_stderr or exc.stderr or ""
            return_code = process.returncode
    ended = datetime.now(timezone.utc)
    if isinstance(stdout, bytes):
        stdout = stdout.decode("utf-8", "replace")
    if isinstance(stderr, bytes):
        stderr = stderr.decode("utf-8", "replace")
    stdout = _SENSITIVE_LOG_VALUE.sub(r"\1[REDACTED]", str(stdout))
    stderr = _SENSITIVE_LOG_VALUE.sub(r"\1[REDACTED]", str(stderr))
    (output_dir / "stdout.log").write_text(stdout, encoding="utf-8")
    (output_dir / "stderr.log").write_text(stderr, encoding="utf-8")
    return {
        "status": status,
        "return_code": return_code,
        "started_at_utc": started.isoformat(),
        "ended_at_utc": ended.isoformat(),
        "duration_seconds": (ended - started).total_seconds(),
        "stdout_path": str((output_dir / "stdout.log").resolve()),
        "stderr_path": str((output_dir / "stderr.log").resolve()),
        "retry_count": 0,
    }


def inspect_agent_patch(patch_path: str | Path) -> dict[str, Any]:
    patch = Path(patch_path)
    if not patch.is_file():
        return {"status": "NO_PATCH", "sha256": None, "size_bytes": 0, "changed_files": None}
    content = patch.read_bytes()
    if not content:
        return {"status": "EMPTY_PATCH", "sha256": hashlib.sha256(content).hexdigest().upper(), "size_bytes": 0, "changed_files": 0}
    text = content.decode("utf-8", "replace")
    changed_files = sum(1 for line in text.splitlines() if line.startswith("diff --git "))
    return {
        "status": "PATCH_PRESENT",
        "sha256": hashlib.sha256(content).hexdigest().upper(),
        "size_bytes": len(content),
        "changed_files": changed_files,
    }


def write_json_strict(path: str | Path, value: Any) -> None:
    target = Path(path)
    if target.exists():
        raise SmokePreflightError(f"Refusing to overwrite existing JSON evidence: {target}")
    serialized = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    target.write_text(serialized, encoding="utf-8", newline="\n")
    json.loads(target.read_text(encoding="utf-8"))

