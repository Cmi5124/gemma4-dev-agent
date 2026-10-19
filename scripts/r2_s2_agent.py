"""Bounded frozen-B0 integration with the official ADK and Docker tool registry.

Imports are lazy so local contract checks require no model, Docker or new packages.
This module never starts VllmServer; the approved worker owns its lifecycle.
"""
from __future__ import annotations

import asyncio
import functools
import inspect
import json
import os
import platform
import re
import tempfile
import time
import traceback
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urlsplit

from sprint7_diagnostic_policy import sanitize_text
from sprint7_runtime_smoke import (
    EXPECTED_BUDGET,
    EXPECTED_MODEL,
    EXPECTED_TOOLS,
    extract_b0_archive,
    validate_b0_archive,
)

APP_NAME = "r2_s2_b0"
USER_ID = "smoke_owner"
SMOKE_OUTPUT_TOKENS = 512
SMOKE_THINKING_TOKENS = 128
MODEL_PATH = "/kaggle/input/models/google/gemma-4/other/gemma-4-31b-it-qat-w4a16-ct/2"
ISSUE_FIELDS = frozenset({"task_id", "repo", "problem_statement", "hints_text"})
IMAGE_ID = re.compile(r"sha256:[a-f0-9]{64}\Z")
FIXTURE_TEXT = "R2_S2_TOOL_RESULT_OK_v1\n"
FIXTURE_ISSUE = {
    "task_id": "r2_s2_trusted_fixture",
    "repo": "local/trusted-fixture",
    "problem_statement": "Read R2_S2_FIXTURE.txt with read_file. Use its exact marker in your next response. "
                         "This is a tool-routing smoke in a trusted empty workspace; no source edits or tests are needed.",
    "hints_text": "The fixture file is inside /workspace. Do not install packages or use the network.",
}


class AgentGateError(RuntimeError):
    """A contract, integrity or sandbox prerequisite is not satisfied."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AgentGateError(message)


def validate_issue(issue: Mapping[str, Any]) -> dict[str, str]:
    require(isinstance(issue, Mapping), "Issue must be a mapping")
    require(not set(issue) - ISSUE_FIELDS, "Issue contains unknown/reference fields")
    result = {key: issue.get(key, "") for key in ISSUE_FIELDS}
    for key, value in result.items():
        require(isinstance(value, str) and "\x00" not in value, "Invalid issue field: " + key)
        require(len(value) <= 32_768, "Issue field exceeds smoke limit: " + key)
    for key in ("task_id", "repo", "problem_statement"):
        require(bool(result[key].strip()), "Missing issue field: " + key)
    return result


def validate_endpoint(endpoint: str, served_model: str) -> None:
    parsed = urlsplit(endpoint)
    require(endpoint == "http://127.0.0.1:8000/v1", "Only the approved localhost endpoint is allowed")
    require(not parsed.username and not parsed.password and not parsed.query and not parsed.fragment,
            "Endpoint must not contain credentials or URL parameters")
    require(served_model == MODEL_PATH, "Served model differs from approved checkpoint /2")


@dataclass(frozen=True)
class SmokeLimits:
    session_seconds: float = 180
    model_calls: int = 4
    tool_calls: int = 4
    max_events: int = 100
    max_trace_bytes: int = 2_097_152

    def __post_init__(self) -> None:
        for name, low, high in (("session_seconds", 0, 180), ("model_calls", 0, 4),
                                ("tool_calls", 0, 4), ("max_events", 0, 1000),
                                ("max_trace_bytes", 1024, 8_388_608)):
            value = getattr(self, name)
            require(isinstance(value, (int, float)) and not isinstance(value, bool)
                    and low < value <= high, "Invalid smoke limit: " + name)
            if name != "session_seconds":
                require(isinstance(value, int), "Limit must be an integer: " + name)


def clean_data(value: Any, depth: int = 0) -> Any:
    require(depth <= 20, "Trace nesting limit exceeded")
    if isinstance(value, str):
        text = sanitize_text(value, limit=65_536)
        return re.sub(r'(?i)("(?:api[_-]?key|password|secret|credential|authorization|access_token|refresh_token)"\s*:\s*)("(?:[^"\\]|\\.)*"|[^,}\s]+)',
                      r'\1"[REDACTED]"', text)
    if isinstance(value, Mapping):
        return {str(k): ("[REDACTED]" if re.fullmatch(
            r"(?i)(?:authorization|api[_-]?key|password|secret|credential|access_token|refresh_token)", str(k))
            else clean_data(v, depth + 1)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean_data(v, depth + 1) for v in value]
    if value is None or isinstance(value, (int, float, bool)):
        return value
    return sanitize_text(value, limit=65_536)


class Trajectory:
    """Incremental, bounded, sanitized evidence; never overwrite an existing run."""

    def __init__(self, directory: Path, limits: SmokeLimits):
        directory.mkdir(parents=True, exist_ok=False)
        self.directory = directory
        self.limits = limits
        self.bytes = 0
        self.events = 0

    def record(self, kind: str, payload: Any) -> None:
        row = {"at_utc": datetime.now(timezone.utc).isoformat(), "kind": kind,
               "payload": clean_data(payload)}
        raw = (json.dumps(row, ensure_ascii=True, allow_nan=False) + "\n").encode()
        require(self.events < self.limits.max_events and self.bytes + len(raw) <= self.limits.max_trace_bytes,
                "Trajectory budget exceeded; stop dependent execution")
        with (self.directory / "trajectory.jsonl").open("ab") as handle:
            handle.write(raw)
        self.bytes += len(raw)
        self.events += 1

    def finish(self, result: Mapping[str, Any]) -> None:
        with (self.directory / "result.json").open("x", encoding="utf-8") as handle:
            json.dump(clean_data(result), handle, indent=2, ensure_ascii=True, allow_nan=False)
            handle.write("\n")


def validate_container_attributes(attrs: Mapping[str, Any], expected_image: str) -> dict[str, Any]:
    """Read live Docker inspection, not a caller's assertion of isolation."""
    require(isinstance(expected_image, str) and bool(IMAGE_ID.fullmatch(expected_image)),
            "Sandbox image must be a preapproved local image ID")
    require(isinstance(attrs, Mapping), "Malformed Docker inspection")
    require(attrs.get("Image") == expected_image, "Actual sandbox image differs")
    host = attrs.get("HostConfig", {})
    config = attrs.get("Config", {})
    require(isinstance(host, Mapping) and isinstance(config, Mapping)
            and isinstance(attrs.get("State"), Mapping), "Incomplete Docker inspection")
    require(attrs.get("State", {}).get("Running") is True, "Sandbox is not running")
    require(host.get("NetworkMode") == "none", "Sandbox networking must be disabled")
    require(host.get("Privileged") is False, "Privileged/missing privilege setting rejected")
    require(host.get("PidMode", "") in ("", "private") and host.get("IpcMode", "") in ("", "private", "none"),
            "Host/container PID/IPC sharing rejected")
    require(not host.get("CapAdd") and not host.get("SecurityOpt")
            and host.get("UsernsMode", "") != "host", "Additional sandbox privilege rejected")
    mounts = attrs.get("Mounts")
    require(isinstance(mounts, list), "Missing/malformed sandbox mount inspection")
    require(not mounts and not host.get("Binds") and not host.get("Devices")
            and not host.get("DeviceRequests") and not host.get("VolumesFrom"),
            "Sandbox must not expose host mounts/devices")
    require(config.get("WorkingDir") == "/workspace", "Unexpected sandbox working directory")
    memory = host.get("Memory", 0)
    require(isinstance(memory, int) and not isinstance(memory, bool) and 0 < memory <= 4 * 1024**3,
            "Missing/excessive sandbox memory limit")
    period, quota = host.get("CpuPeriod", 0), host.get("CpuQuota", 0)
    require(type(period) is int and type(quota) is int and period > 0 and 0 < quota <= period * 2,
            "Missing/excessive sandbox CPU quota")
    require(host.get("RestartPolicy", {}).get("Name", "no") in ("", "no"), "Restart policy rejected")
    variables = config.get("Env")
    require(isinstance(variables, list) and all(isinstance(v, str) for v in variables), "Malformed sandbox environment")
    for variable in variables:
        name = variable.partition("=")[0]
        require(not re.search(r"(?i)(TOKEN|PASSWORD|SECRET|CREDENTIAL|API_KEY|KAGGLE_KEY)", name),
                "Credential environment variable in sandbox")
    return {"status": "PASS", "image_id": expected_image, "network": "none",
            "mounts": 0, "privileged": False, "memory_bytes": host["Memory"], "cpu_quota": quota}


class DockerLease:
    """Own a real official ContainerManager; no subprocess or mock fallback."""

    def __init__(self, image_id: str):
        require(isinstance(image_id, str) and bool(IMAGE_ID.fullmatch(image_id)), "Approved sandbox image ID is missing")
        from swegemma.sandbox.docker import ContainerConfig, ContainerManager

        self.image_id = image_id
        self.manager = ContainerManager(ContainerConfig(image=image_id, network_mode="none",
            mem_limit="4g", cpu_period=100_000, cpu_quota=200_000, working_dir="/workspace",
            timeout_seconds=EXPECTED_BUDGET["timeout_seconds"], reuse_containers=False,
            environment={"TEST_TMPDIR": "/tmp"}))
        self.container_id: str | None = None
        self._creation_incomplete = False

    def start(self) -> dict[str, Any]:
        require(self.container_id is None and not getattr(self, "_creation_incomplete", False),
                "Sandbox lease is already started or creation outcome is unresolved")
        # Local-only lookup: never ask Docker to acquire a missing image.
        client = self.manager.client
        require(client.info().get("OSType") == "linux", "A Linux Docker daemon is required")
        require(client.images.get(self.image_id).id == self.image_id, "Approved sandbox image is unavailable")
        config = self.manager.config
        # Do not use run (implicit pull), manager.start (fallback tags), or the
        # high-level create (inspect may fail before it returns the created ID).
        host_config = client.api.create_host_config(
            network_mode=config.network_mode, mem_limit=config.mem_limit,
            cpu_period=config.cpu_period, cpu_quota=config.cpu_quota)
        self._creation_incomplete = True
        created = client.api.create_container(image=self.image_id,
            command="sleep infinity", detach=True, host_config=host_config,
            working_dir=config.working_dir, environment=config.environment,
            use_config_proxy=False)
        require(isinstance(created, Mapping) and isinstance(created.get("Id"), str)
                and re.fullmatch(r"[a-f0-9]{64}", created["Id"]), "Docker did not return a valid sandbox ID")
        self.container_id = created["Id"]
        self._creation_incomplete = False
        # Retain ownership even if start/inspection fails so finally can clean up.
        container = client.containers.get(self.container_id)
        container.start()
        return self.verify()

    def verify(self) -> dict[str, Any]:
        require(bool(self.container_id), "Sandbox lease is not started")
        container = self.manager.client.containers.get(self.container_id)
        container.reload()
        return validate_container_attributes(container.attrs, self.image_id)

    def close(self) -> None:
        require(not getattr(self, "_creation_incomplete", False),
                "Docker creation outcome is unresolved; cleanup cannot be verified")
        if self.container_id:
            self.manager.stop(self.container_id)
            # Official stop suppresses some API errors. Absence is independent
            # evidence; an unreadable daemon or remaining container is not PASS.
            remaining = self.manager.client.containers.list(
                all=True, filters={"id": self.container_id}, sparse=True)
            require(isinstance(remaining, list) and not remaining,
                    "Sandbox removal was not verified; retain lease ID for recovery")
            self.container_id = None


def async_tool_bindings(tools: Mapping[str, Callable[..., Any]]) -> dict[str, Callable[..., Any]]:
    """Preserve official schemas/results while keeping blocking I/O off the ADK loop."""
    bindings = {}
    for name in EXPECTED_TOOLS:
        original = tools[name]

        def bind(fn: Callable[..., Any]) -> Callable[..., Any]:
            @functools.wraps(fn)
            async def call(*args: Any, **kwargs: Any) -> Any:
                return await asyncio.to_thread(fn, *args, **kwargs)

            setattr(call, "__signature__", inspect.signature(fn))
            return call

        bindings[name] = bind(original)
    return bindings


def local_model(endpoint: str, served_model: str) -> Any:
    validate_endpoint(endpoint, served_model)
    from google.adk.models.lite_llm import LiteLlm

    return LiteLlm(model="openai/" + served_model, api_base=endpoint,
                   api_key="local-no-auth", num_retries=0, timeout=120)


async def drive_session(agent: Any, context: Any, issue: Mapping[str, Any], trajectory: Trajectory,
                        verify_boundary: Callable[[], Any], limits: SmokeLimits, *,
                        completion_check: Callable[[Any], bool] | None = None) -> dict[str, Any]:
    """Use real ADK session and tool routing. Test-model runs are not Gemma proof."""
    from google.adk.agents.run_config import RunConfig
    from google.adk.apps.app import App
    from google.adk.plugins.base_plugin import BasePlugin
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types

    task = validate_issue(issue)
    service = InMemorySessionService()
    progress: dict[str, Any] = {"model_calls": 0, "tool_calls": 0, "responses": {},
                                "forwarded_response_ids": [], "round_trip": False}

    class SmokePlugin(BasePlugin):
        def __init__(self) -> None:
            super().__init__(name="r2_s2_boundary_and_trace")

        async def before_tool_callback(self, *, tool: Any, tool_args: dict, tool_context: Any) -> None:
            await asyncio.to_thread(verify_boundary)
            require(tool.name in EXPECTED_TOOLS, "Undeclared tool requested")
            require(progress["tool_calls"] < limits.tool_calls, "Smoke tool-call ceiling reached")
            progress["tool_calls"] += 1
            trajectory.record("before_tool", {"name": tool.name, "arguments": tool_args})

        async def after_tool_callback(self, *, tool: Any, tool_args: dict, tool_context: Any,
                                      result: dict) -> None:
            trajectory.record("after_tool", {"name": tool.name, "result": result,
                                              "call_id": tool_context.function_call_id})
            # Metadata-only get_status does not prove an actual sandbox operation.
            if tool.name in {"read_file", "write_file", "edit_file", "run_command"} and result.get("status") == "ok":
                require(bool(tool_context.function_call_id), "Tool result is missing correlation ID")
                progress["responses"][tool_context.function_call_id] = tool.name

        async def before_model_callback(self, *, callback_context: Any, llm_request: Any) -> None:
            await asyncio.to_thread(verify_boundary)
            require(progress["model_calls"] < limits.model_calls, "Smoke model-call ceiling reached")
            progress["model_calls"] += 1
            contents = [c.model_dump(mode="json", exclude_none=True) for c in llm_request.contents]
            forwarded = []
            for content in llm_request.contents:
                for part in content.parts or []:
                    response = part.function_response
                    if response and response.id in progress["responses"]:
                        forwarded.append(response.id)
            progress["forwarded_response_ids"] = forwarded
            trajectory.record("model_request", {"number": progress["model_calls"], "contents": contents,
                                                 "successful_tool_result_ids": forwarded})

        async def after_model_callback(self, *, callback_context: Any, llm_response: Any) -> None:
            content = llm_response.content
            generated = bool(content and any(p.function_call or (p.text and not p.thought) for p in content.parts or []))
            if progress["forwarded_response_ids"] and generated and not llm_response.partial and not llm_response.error_code:
                progress["round_trip"] = True
            trajectory.record("model_response", llm_response.model_dump(mode="json", exclude_none=True))

    session = None
    runner = None
    result: dict[str, Any] = {"status": "FAIL", "task_id": task["task_id"], "session_id": None,
                             "real_gemma_runtime": "NOT_VERIFIED_BY_GENERIC_DRIVER", "retry_count": 0}
    stream = None
    started = time.monotonic()
    try:
        session = await service.create_session(app_name=APP_NAME, user_id=USER_ID,
            state={"problem_description": task["problem_statement"], "hints": task["hints_text"]})
        result["session_id"] = session.id
        trajectory.record("session_created", {"id": session.id})
        runner = Runner(app=App(name=APP_NAME, root_agent=agent, plugins=[SmokePlugin()]), session_service=service)
        context.start_agent_session()
        trajectory.record("session_started", {"id": session.id, "task": task})
        message = types.Content(role="user", parts=[types.Part(text=task["problem_statement"]
            + ("\nHints:\n" + task["hints_text"] if task["hints_text"] else ""))])
        async with asyncio.timeout(limits.session_seconds):
            stream = runner.run_async(user_id=USER_ID, session_id=session.id, new_message=message,
                                      run_config=RunConfig(max_llm_calls=EXPECTED_BUDGET["max_turns"]))
            async for event in stream:
                context.handle_adk_event(event, agent_name=agent.name)
                trajectory.record("adk_event", event.model_dump(mode="json", exclude_none=True))
                if progress["round_trip"] and (completion_check is None or completion_check(event)):
                    result["status"] = "TOOL_ROUND_TRIP_OBSERVED"
                    result["termination"] = "bounded smoke exit after model consumed successful tool result"
                    break
            result.setdefault("termination", "agent_ended_without_successful_sandbox_round_trip")
    except Exception as exc:
        result.update({"error_type": type(exc).__name__, "error": str(exc),
                       "traceback": traceback.format_exc(), "termination": "failure_no_retry"})
    finally:
        cleanup_errors = []

        async def cleanup(label: str, action: Callable[[], Any]) -> Any:
            try:
                value = action()
                return await value if inspect.isawaitable(value) else value
            except Exception:
                cleanup_errors.append({"stage": label, "traceback": traceback.format_exc()})
                return None

        if stream is not None:
            await cleanup("stream_close", stream.aclose)
        await cleanup("context_stop", context.stop_agent_session)
        saved = None
        if session is not None:
            saved = await cleanup("session_read", lambda: service.get_session(
                app_name=APP_NAME, user_id=USER_ID, session_id=session.id))
        result["session_event_count"] = len(saved.events) if saved else 0
        if runner is not None:
            await cleanup("runner_close", runner.close)
        remaining = None
        if session is not None:
            await cleanup("session_delete", lambda: service.delete_session(
                app_name=APP_NAME, user_id=USER_ID, session_id=session.id))
            remaining = await cleanup("session_delete_readback", lambda: service.get_session(
                app_name=APP_NAME, user_id=USER_ID, session_id=session.id))
        result["session_deleted"] = remaining is None and not any(
            row["stage"] in {"session_delete", "session_delete_readback"} for row in cleanup_errors)
        if cleanup_errors:
            result.update({"status": "FAIL_CLEANUP", "cleanup_errors": cleanup_errors})
        result.update({"duration_seconds": round(time.monotonic() - started, 3),
                       "progress": progress, "patch_submitted": context.patch_submitted,
                       "patch": context.submitted_patch, "frozen_budget": dict(EXPECTED_BUDGET)})
        trajectory.finish(result)
    return clean_data(result)


async def run_b0_task(*, archive: Path, issue: Mapping[str, Any], evidence_dir: Path,
                      sandbox_image_id: str, endpoint: str = "http://127.0.0.1:8000/v1",
                      served_model: str = MODEL_PATH, limits: SmokeLimits = SmokeLimits()) -> dict[str, Any]:
    """Production entry: real official tools, real Docker, real localhost LiteLlm."""
    validate_issue(issue)
    require(issue["task_id"] == FIXTURE_ISSUE["task_id"] and issue["repo"] == FIXTURE_ISSUE["repo"],
            "This execution entry accepts only the trusted Gate B fixture, not SWE repositories")
    validate_endpoint(endpoint, served_model)
    validate_b0_archive(archive)
    trajectory = Trajectory(evidence_dir, limits)
    lease = None
    result: dict[str, Any] = {"status": "BLOCKED", "retry_count": 0}
    try:
        require(os.name == "posix" and platform.machine() == "x86_64",
                "Official workspace tool execution requires a Linux x86_64 host")
        lease = DockerLease(sandbox_image_id)
        isolation = await asyncio.to_thread(lease.start)
        trajectory.record("docker_isolation_verified", isolation)
        from adk_submission import ModelRegistry, compile_submission
        from swegemma.config import build_submission_limits
        from swegemma.budget import EvaluationBudget
        from swegemma.context import SwegemmaContext

        model = local_model(endpoint, served_model)
        registry = ModelRegistry()
        registry.register(EXPECTED_MODEL, model)
        context = SwegemmaContext(docker_manager=lease.manager, container_id=lease.container_id,
            problem_statement=issue["problem_statement"], hints_text=issue.get("hints_text", ""),
            task_id=issue["task_id"], repo=issue["repo"], max_tool_calls=EXPECTED_BUDGET["max_tool_calls"],
            max_time_minutes=EXPECTED_BUDGET["max_time_minutes"], max_exec_seconds=EXPECTED_BUDGET["timeout_seconds"],
            budget=EvaluationBudget(time_minutes=EXPECTED_BUDGET["max_time_minutes"],
                tool_calls=EXPECTED_BUDGET["max_tool_calls"], turns=EXPECTED_BUDGET["max_turns"]))
        with tempfile.TemporaryDirectory(prefix="r2-s2-b0-") as directory:
            fixture = Path(directory) / "R2_S2_FIXTURE.txt"
            fixture.write_text(FIXTURE_TEXT, encoding="utf-8")
            await asyncio.to_thread(lease.manager.copy_to, lease.container_id, fixture, "/workspace/R2_S2_FIXTURE.txt")
            trajectory.record("trusted_fixture_initialized", {"path": "/workspace/R2_S2_FIXTURE.txt",
                                                              "fixture": FIXTURE_TEXT})
            extracted = Path(directory) / "b0"
            extract_b0_archive(archive, extracted)
            submission_limits, generation_constraints = build_submission_limits()
            # Harness-only smoke ceilings fit v8's 4096-token context. Frozen B0
            # YAML, time/tool budgets and official compiler code are unchanged.
            generation_constraints.defaults = {**generation_constraints.defaults,
                "max_output_tokens": SMOKE_OUTPUT_TOKENS,
                "thinking_config": {"thinking_budget": SMOKE_THINKING_TOKENS, "include_thoughts": True}}
            trajectory.record("smoke_generation_ceiling", generation_constraints.defaults)
            agent = compile_submission(extracted, tool_registry=async_tool_bindings(context.create_tools()),
                model_registry=registry, limits=submission_limits, generation_constraints=generation_constraints)
            require(tuple(tool.name if hasattr(tool, "name") else tool.__name__ for tool in agent.tools) == EXPECTED_TOOLS,
                    "Compiled B0 tool contract changed")
            result = await drive_session(agent, context, issue, trajectory, lease.verify, limits)
        result["real_gemma_runtime"] = "LOCAL_VLLM_REQUESTED; verify model/server evidence before accepting Gate B"
    except Exception as exc:
        result.update({"error_type": type(exc).__name__, "error": str(exc), "traceback": traceback.format_exc()})
        if not (evidence_dir / "result.json").exists():
            trajectory.finish(result)
    finally:
        if lease is not None:
            try:
                await asyncio.to_thread(lease.close)
            except Exception as exc:
                result["status"] = "FAIL_CLEANUP"
                result["cleanup_error"] = sanitize_text(traceback.format_exc())
    with (evidence_dir / "execution_result.json").open("x", encoding="utf-8") as handle:
        json.dump(clean_data(result), handle, indent=2, allow_nan=False)
        handle.write("\n")
    return clean_data(result)
