"""Bounded local diagnostic collection with dependency-aware safe stops."""

from __future__ import annotations

import hashlib
import json
import re
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Mapping


STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_ATTEMPTED", "UNVERIFIED", "NOT_APPLICABLE"}
SEVERITIES = {"P0", "P1", "P2", "P3"}
CONFIDENCES = {"CONFIRMED", "SUSPECTED", "UNVERIFIED", "NOT_ATTEMPTED"}
_SEVERITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "P3": 3, None: 4}
_CONFIDENCE_ORDER = {"CONFIRMED": 0, "SUSPECTED": 1, "UNVERIFIED": 2, "NOT_ATTEMPTED": 3}
_SECRET_ASSIGNMENT = re.compile(
    r"(?i)(\b(?:authorization|api[_-]?key|token|password|secret|credential|"
    r"kaggle[_-]?(?:key|username))\b\s*[:=]\s*)([^\s,;]+)"
)
_BEARER = re.compile(r"(?i)(\bbearer\s+)[A-Za-z0-9._~+/=-]+")
_URL_CREDENTIAL = re.compile(r"(?i)(https?://)[^/@\s]+:[^/@\s]+@")


@dataclass(frozen=True)
class Observation:
    status: str
    severity: str | None = None
    confidence: str = "CONFIRMED"
    message: str = ""
    raw_log: str = ""
    root_cause_group: str | None = None
    root_cause_confidence: str = "UNVERIFIED"
    affected_components: tuple[str, ...] = ()
    blocking_scope: tuple[str, ...] = ()
    evidence_paths: tuple[str, ...] = ()
    verification_plan: tuple[str, ...] = ()


@dataclass(frozen=True)
class Check:
    check_id: str
    run: Callable[[], Observation]
    dependencies: tuple[str, ...] = ()
    read_only: bool = True
    severity_on_exception: str = "P1"
    critical_path_impact: bool = False
    affected_components: tuple[str, ...] = ()
    verification_plan: tuple[str, ...] = ()


def sanitize_text(value: object, *, home: str | None = None, limit: int = 16_384) -> str:
    """Redact common credentials and the caller's home path before preserving evidence."""
    text = str(value)
    text = _SECRET_ASSIGNMENT.sub(r"\1[REDACTED]", text)
    text = _BEARER.sub(r"\1[REDACTED]", text)
    text = _URL_CREDENTIAL.sub(r"\1[REDACTED]@", text)
    home_path = home if home is not None else str(Path.home())
    if home_path:
        for variant in {home_path, home_path.replace("\\", "/"), home_path.replace("/", "\\")}:
            text = re.sub(re.escape(variant), "<LOCAL_HOME_REDACTED>", text, flags=re.IGNORECASE)
    return text[:limit]


def _validate_check_set(checks: tuple[Check, ...], max_checks: int) -> None:
    if not checks or len(checks) > max_checks:
        raise ValueError(f"check count must be between 1 and {max_checks}")
    seen: set[str] = set()
    for check in checks:
        if not check.check_id or check.check_id in seen:
            raise ValueError("check IDs must be nonempty and unique")
        if not check.read_only:
            raise ValueError("diagnostic checks must be read-only")
        if check.severity_on_exception not in SEVERITIES:
            raise ValueError(f"invalid exception severity for {check.check_id}")
        missing = set(check.dependencies) - seen
        if missing:
            raise ValueError(f"dependencies must precede {check.check_id}: {sorted(missing)}")
        seen.add(check.check_id)


def _finding_id(run_id: str, check_id: str, status: str, message: str) -> str:
    seed = "\0".join((run_id, check_id, status, message))
    return "F-" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12].upper()


def _sanitize_data(value: object) -> object:
    if isinstance(value, str):
        return sanitize_text(value)
    if isinstance(value, Mapping):
        return {sanitize_text(key): _sanitize_data(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize_data(item) for item in value]
    return value


def _skipped_descendants(checks: tuple[Check, ...], check_id: str, statuses: Mapping[str, str]) -> list[str]:
    blocked = {check_id}
    changed = True
    while changed:
        changed = False
        for check in checks:
            if check.check_id not in blocked and any(dep in blocked for dep in check.dependencies):
                blocked.add(check.check_id)
                changed = True
    return sorted(name for name in blocked - {check_id} if statuses.get(name) in {"BLOCKED", "NOT_ATTEMPTED"})


def run_checks(
    checks: Iterable[Check],
    *,
    run_id: str,
    timestamp_utc: str,
    home: str | None = None,
    max_checks: int = 64,
    max_findings: int = 128,
    message_limit: int = 2_048,
    log_limit: int = 16_384,
) -> dict[str, object]:
    """Run declared read-only checks; P1 blocks dependencies and P0 stops the run."""
    ordered = tuple(checks)
    _validate_check_set(ordered, max_checks)
    if not run_id or not timestamp_utc or message_limit <= 0 or log_limit <= 0:
        raise ValueError("run ID, timestamp, and positive output bounds are required")

    check_rows: list[dict[str, object]] = []
    findings: list[dict[str, object]] = []
    raw_logs: dict[str, dict[str, str]] = {}
    statuses: dict[str, str] = {}
    p0_seen = False
    p1_seen = False

    for check in ordered:
        dependency_rows = [(name, statuses[name]) for name in check.dependencies]
        failed_dependencies = [(name, status) for name, status in dependency_rows if status != "PASS"]
        if failed_dependencies:
            dep_statuses = {status for _, status in failed_dependencies}
            status = "UNVERIFIED" if "UNVERIFIED" in dep_statuses else "NOT_ATTEMPTED" if "NOT_ATTEMPTED" in dep_statuses else "BLOCKED"
            observation = Observation(
                status,
                confidence="NOT_ATTEMPTED",
                message="Dependency checks did not all pass: " + ", ".join(f"{name}={state}" for name, state in failed_dependencies),
            )
        elif p1_seen and not check.read_only:
            observation = Observation("NOT_ATTEMPTED", confidence="NOT_ATTEMPTED", message="P1 stop: only independent read-only diagnostics may continue")
        else:
            try:
                observation = check.run()
                if not isinstance(observation, Observation):
                    raise TypeError("check must return an Observation")
            except Exception as exc:
                message = sanitize_text(f"{type(exc).__name__}: {exc}", home=home, limit=message_limit)
                log = sanitize_text(traceback.format_exc(), home=home, limit=log_limit)
                observation = Observation(
                    "FAIL", check.severity_on_exception, "CONFIRMED", message, log,
                    affected_components=check.affected_components,
                    verification_plan=check.verification_plan,
                )

        if observation.status not in STATUSES:
            raise ValueError(f"invalid status from {check.check_id}: {observation.status}")
        if observation.severity is not None and observation.severity not in SEVERITIES:
            raise ValueError(f"invalid severity from {check.check_id}: {observation.severity}")
        if observation.confidence not in CONFIDENCES or observation.root_cause_confidence not in CONFIDENCES:
            raise ValueError(f"invalid confidence from {check.check_id}")

        message = sanitize_text(observation.message, home=home, limit=message_limit)
        log = sanitize_text(observation.raw_log, home=home, limit=log_limit)
        status = observation.status
        statuses[check.check_id] = status
        row: dict[str, object] = {
            "check_id": check.check_id,
            "dependencies": list(check.dependencies),
            "read_only": check.read_only,
            "status": status,
            "severity": observation.severity,
            "confidence": observation.confidence,
            "error_message_sanitized": message,
        }
        check_rows.append(row)

        if log:
            encoded = log.encode("utf-8")
            raw_logs[check.check_id] = {"text": log, "sha256": hashlib.sha256(encoded).hexdigest().upper()}

        if status != "PASS":
            if observation.severity == "P0":
                p0_seen = True
            if observation.severity == "P1":
                p1_seen = True
        if status == "PASS":
            continue
        if len(findings) >= max_findings:
            raise ValueError(f"finding count exceeds {max_findings}")

        finding_id = _finding_id(run_id, check.check_id, status, message)
        group = observation.root_cause_group or f"unclassified:{check.check_id}"
        log_ref = f"RAW_LOGS/{finding_id}.log" if log else None
        finding = {
            "finding_id": finding_id,
            "run_id": run_id,
            "timestamp_utc": timestamp_utc,
            "gate": "R2-S1 / Gate A local evidence review",
            "stage": check.check_id,
            "check_id": check.check_id,
            "severity": observation.severity,
            "observed_status": status,
            "confidence": observation.confidence,
            "affected_components": [sanitize_text(value, home=home, limit=message_limit) for value in (observation.affected_components or check.affected_components)],
            "blocking_scope": [sanitize_text(value, home=home, limit=message_limit) for value in observation.blocking_scope],
            "dependent_stages_skipped": [],
            "error_message_sanitized": message,
            "evidence_paths": [sanitize_text(value, home=home, limit=message_limit) for value in observation.evidence_paths] + ([log_ref] if log_ref else []),
            "raw_log_sha256": raw_logs.get(check.check_id, {}).get("sha256"),
            "root_cause_group": group,
            "root_cause_confidence": observation.root_cause_confidence,
            "critical_path_impact": check.critical_path_impact,
            "dependency_depth": len(check.dependencies),
            "remediation_priority": None,
            "verification_required": [sanitize_text(value, home=home, limit=message_limit) for value in (observation.verification_plan or check.verification_plan)],
        }
        findings.append(finding)

    for finding in findings:
        finding["dependent_stages_skipped"] = _skipped_descendants(ordered, str(finding["check_id"]), statuses)

    groups: dict[str, dict[str, object]] = {}
    for finding in findings:
        key = str(finding["root_cause_group"])
        group = groups.setdefault(key, {"root_cause_group": key, "finding_ids": [], "confidence": "UNVERIFIED"})
        group["finding_ids"].append(finding["finding_id"])
        if finding["root_cause_confidence"] == "CONFIRMED":
            group["confidence"] = "CONFIRMED"
        elif group["confidence"] != "CONFIRMED" and finding["root_cause_confidence"] == "SUSPECTED":
            group["confidence"] = "SUSPECTED"

    fanout = {key: len(value["finding_ids"]) for key, value in groups.items()}
    ranked = sorted(
        findings,
        key=lambda finding: (
            _SEVERITY_ORDER[finding["severity"]],
            not bool(finding["critical_path_impact"]),
            -fanout[str(finding["root_cause_group"])],
            _CONFIDENCE_ORDER[finding["confidence"]],
            int(finding["dependency_depth"]),
            str(finding["check_id"]),
        ),
    )
    for index, finding in enumerate(ranked, start=1):
        finding["remediation_priority"] = index
    findings.sort(key=lambda finding: int(finding["remediation_priority"]))

    raw_error_events = sum(1 for finding in findings if finding["observed_status"] == "FAIL")
    confirmed_root_causes = sum(1 for group in groups.values() if group["confidence"] == "CONFIRMED")
    if any(finding["severity"] in {"P0", "P1"} and finding["observed_status"] == "FAIL" for finding in findings):
        run_status = "FAIL"
    elif findings or any(row["status"] != "PASS" for row in check_rows):
        run_status = "PARTIAL"
    else:
        run_status = "PASS"

    return {
        "schema_version": 1,
        "run_id": run_id,
        "timestamp_utc": timestamp_utc,
        "status": run_status,
        "checks": check_rows,
        "findings": findings,
        "root_cause_groups": [groups[key] for key in sorted(groups)],
        "raw_error_events": raw_error_events,
        "confirmed_root_causes": confirmed_root_causes,
        "raw_logs": raw_logs,
        "p0_observed": p0_seen,
        "p1_seen": p1_seen,
    }


def write_reports(report_dir: str | Path, report: Mapping[str, object], environment: Mapping[str, object]) -> None:
    """Write a bounded, redacted report bundle; never overwrite existing evidence."""
    root = Path(report_dir)
    root.mkdir(parents=True, exist_ok=False)
    raw_dir = root / "RAW_LOGS"
    raw_dir.mkdir()
    findings = list(report["findings"])
    logs = dict(report["raw_logs"])

    for finding in findings:
        check_id = str(finding["check_id"])
        log_record = logs.get(check_id)
        if log_record:
            file_name = str(finding["finding_id"]) + ".log"
            (raw_dir / file_name).write_bytes(str(log_record["text"]).encode("utf-8"))

    finding_doc = {
        key: report[key]
        for key in ("schema_version", "run_id", "timestamp_utc", "status", "raw_error_events", "confirmed_root_causes", "findings", "root_cause_groups", "p0_observed", "p1_seen")
    }
    trace_lines = [json.dumps(row, sort_keys=True, ensure_ascii=False, allow_nan=False) for row in report["checks"]]
    environment_doc = {"schema_version": 1, "run_id": report["run_id"], "timestamp_utc": report["timestamp_utc"], **_sanitize_data(environment)}
    summary = [
        "# R2-S1 local diagnostic summary",
        "",
        f"- Run: `{report['run_id']}`",
        f"- Status: **{report['status']}**",
        f"- Raw error events: {report['raw_error_events']}",
        f"- Confirmed root causes: {report['confirmed_root_causes']}",
        f"- P0 observed: `{report['p0_observed']}`; P1 observed: `{report['p1_seen']}`",
        "- Scope: read-only local evidence review; this is not a GPU/runtime verification.",
        "",
        "## Checks",
        "",
    ]
    summary.extend(f"- `{row['check_id']}` — **{row['status']}**" for row in report["checks"])
    remediation = ["# Consolidated remediation plan", ""]
    if findings:
        for finding in findings:
            remediation.extend([
                f"## {finding['remediation_priority']}. {finding['finding_id']} — {finding['severity'] or 'UNVERIFIED'} {finding['check_id']}",
                "",
                f"- Root-cause group: `{finding['root_cause_group']}` ({finding['root_cause_confidence']})",
                f"- Evidence: {finding['error_message_sanitized'] or finding['observed_status']}",
                f"- Verify: {'; '.join(finding['verification_required']) or 'Collect exact target-image evidence before remediation.'}",
                "",
            ])
    else:
        remediation.append("No remediation finding was emitted by this local evidence review.")

    documents = {
        "RUN_SUMMARY.md": "\n".join(summary) + "\n",
        "FINDINGS.json": json.dumps(finding_doc, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n",
        "EXECUTION_TRACE.jsonl": "\n".join(trace_lines) + "\n",
        "ENVIRONMENT_INVENTORY.json": json.dumps(environment_doc, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n",
        "REMEDIATION_PLAN.md": "\n".join(remediation) + "\n",
    }
    for name, contents in documents.items():
        (root / name).write_text(contents, encoding="utf-8")
