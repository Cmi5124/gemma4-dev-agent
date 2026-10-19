# Docker / scorer contract — bounded source verification

Current gate interpretation (2026-10-19): [Gate Review](GATE_REVIEW.md).
The dated source inspection below retains its historical environment state;
the final section records the later trusted Docker PASS. Hidden scorer
compatibility remains NOT_VERIFIED.

## VERIFIED sources and ownership

Existing HARNESS_README: docs/sprint0/HARNESS_README.md (historical capture, not
asserted latest). Executed package versions: swegemma0.2.11 and adk-eval-core0.1.0,
full wheel pins and extracted source hashes in OFFICIAL_SOURCE_IDENTITY.json.
Previously retrieved official Dockerfiles and receipts are rehashed, not redownloaded.

Evaluator.__init__ (swegemma/evaluate.py:58-80) chooses the manager from
EvalConfig.sandbox. Docker is the config/CLI default; subprocess is supported.
run_agent_sandbox (harness/agent_runner.py:491 onward) creates Container A, copies
snapshot and wheels, installs editable/test prerequisites, creates baseline, binds
context tools and compiles the participant YAML against host registries. ADK Runner
and VllmServer live on the host; tools call the explicit sandbox/container ID.
The participant B0 submission stays declarative and does not manage Docker.
verify_task (harness/verification.py:345 onward) creates fresh Container B and
finally stops it, applies agent patch, restores protected tests/config and performs
hermetic pytest/JUnit validation. This report reads harness code only; it does not
read any benchmark reference patch/test_patch or run those setup scripts.

Docker is not required to run inside a Kaggle GPU notebook. The selected Docker
backend needs a reachable approved Linux Engine API from the harness host.
docker.from_env(timeout=300) chooses its configured endpoint/TLS settings. Required
rights: info/image inspect, create/start, inspect, exec create/start/inspect, archive
transfer, stop/remove and filtered list. Do not mount its daemon socket into the
agent container. No evidence exposes the hidden scorer endpoint to participants.
Current local context: desktop-linux; npipe:////./pipe/dockerDesktopLinuxEngine.
Current API connection fails because the named pipe is absent. Historical engine
availability is not current availability. No service start/configuration performed.

## Image and operations

Official default swebench-sandbox:latest; fallback names are
gcr.io/kaggle-playground-170215/swebench-sandbox:v1 and :latest. These are source
identifiers, not verified immutable digests or proof of registry accessibility.
Both official recipes use mutable FROM python:3.13-slim and apt/pip network steps,
COPY imp.py/telnetlib.py; public recipe also COPY wheels/. Required inputs are
incomplete locally. No complete approved offline build or image is available.
The known-good GPU image37c64f... is the MODEL HOST image, not a sandbox image.
Sandbox Python3.13 from the recipe is distinct from model-host Python3.12.13.

ContainerConfig: network none,4GiB,2CPU (period100000/quota200000), working
directory/workspace, sleep infinity, TEST_TMPDIR=/tmp, reuse disabled. No host bind
mounts/devices/credentials. File transfer uses archives, not host workspace mounts.
exec uses /bin/bash and GNU timeout -k5s; context applies its command/budget limits.
Official stop/remove can suppress API errors; host must independently verify
absence. Source does not explicitly set pids_limit, read-only root filesystem,
non-root user, cap-drop or no-new-privileges: these are NOT attested from this code.
No container isolation claim is made without actual approved Docker execution.

SDK7.1.0 primary source confirms containers.run can implicitly pull; create does
not. Local DockerLease now creates exact already-local image ID, starts/inspects it,
then uses the unchanged official manager's explicit-ID exec/archive/stop operations.
No official wheel/source patched; no runtime monkeypatch, fallback or new backend.
Manager's internal default-container path is not used: SwegemmaContext/ManagedSandbox
forward explicit IDs. Cleanup keeps ownership until filtered all-container list
proves absence. Tests use API doubles and do not certify Docker operation.

Source: https://raw.githubusercontent.com/docker/docker-py/7.1.0/docker/models/containers.py
(create847-868, run811-817, list886-946). Requested config is not isolation proof;
actual inspect must match exact image/network/memory/CPU/namespace/mount/environment.

## NOT_VERIFIED scorer and security gates

The captured official Getting Started example explicitly uses subprocess; config
default Docker is not proof of the hidden scorer backend. No local hidden
scripts/inference.py or scripts/metric.py deployment was found to certify their
current backend, image digest or Docker proxy/endpoint. Organizer confirmation or
real authorized scorer-compatible evidence is required. No competition submission
is proposed merely to test the sandbox.

Trusted subprocess v2 proves genuine Gemma/compiler/tool/patch orchestration on
the fixed fixture. It provides no Docker OS/filesystem isolation. CPU Docker
candidate uses the real official tool/ADK path with a clearly deterministic model,
then a second Docker container for pristine verification. Its future PASS can
verify only that trusted Docker configuration. It cannot certify hidden scoring
or authorize arbitrary untrusted setup/test code by itself. Broader kernel/daemon
hardening and a real host topology review remain preconditions for untrusted tasks.

## Final creation/inspection review

Final R2-S4 review (2026-10-18): SDK APIClient.create_container records the created ID before inspect/start. Ambiguous create responses retain an unresolved creation state, block retry and cannot report cleanup PASS. Client proxy environment merging is explicitly disabled.24 Docker/candidate regressions included; final full suite251: 249 PASS/2 existing SKIP. Original248-test checkpoint and150-file manifest preserved. Latest immutable CPU candidate: `.local\artifacts\r2-s4\20261018T041008Z-stabilization\post-review-20261018T042040Z\sandbox-candidate`. Its config remains closed with no image/provenance pin; Docker/scorer NOT_VERIFIED. No GPU, container execution, package/image acquisition, publication or submission. Evidence: `.local/artifacts/r2-s4/20261018T041008Z-stabilization/post-review-20261018T042040Z`.

## Actual local CPU fixture execution (2026-10-19)

The owner-approved local image was inspected by exact immutable ID through the isolated Linux Python3.13 Docker SDK. One trusted deterministic CPU workflow passed: Container A performed the official read/edit/test/submit-patch tool flow, and a fresh Container B independently applied the patch and passed all3 fixture tests. Live inspect verified the configured image, `network_mode=none`, 4GiB memory, 2-CPU quota, no host mounts/devices, non-privileged operation and protected PID/IPC settings; cleanup removed both owned containers and independent listing/inspect checks confirmed absence. Evidence: `.local/artifacts/r2-s4/20261019T130248Z-two-container-smoke/smoke-run-01/`.

This proves only the bounded trusted fixture path. It is not real Gemma GPU execution, hidden scorer compatibility, or authorization to run untrusted benchmark payloads. Those remain `NOT_VERIFIED`; R2-S4 is not marked `STABLE_BASELINE_READY` by this smoke alone.
