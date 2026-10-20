# R2-S3 closeout / R2-S4 stabilization milestone

Current acceptance review (2026-10-20): [Gate Review](GATE_REVIEW.md).
Trusted Docker execution passed. R2-S4 is DONE for the accepted baseline;
STABLE_BASELINE_READY is YES after the owner's ACCEPTED_BOUNDED infrastructure
risk disposition. Canonical P1 remains ROOT_CAUSE_UNRESOLVED. Genuine Gemma
denial coverage and hidden scorer results remain NOT_VERIFIED, scoped there.
Earlier dated environment descriptions below are retained as history.

Client date2026-10-18. R2-S3 CLOSED_TRUSTED_FUNCTIONAL_E2E.
The earlier R2-S4 IN_PROGRESS/NO readiness decision below is historical and
superseded only by the final 2026-10-20 review linked above.

## VERIFIED

- Original v2 COMPLETE, ID139183026,6 real model calls/5 official tools,16.269s;
  real patch, baseline2fail/1pass, repaired/pristine3/3pass, cleanup verified.
- 711 historical manifest entries rehashed unchanged, including all101 v2
  evidence files. B0–B3 ZIPs/source, Gate A v8, Gate B v1 and original E2E source/
  deployment/runtime support unchanged. New known-good lock and functional closeout
  document point to original artifacts; they do not rebuild or alter them.
- Official source0.2.11/0.1.0 exact wheel SHA and80 extracted-source/metadata hashes
  captured. Docker recipes previously obtained from competition file-specific API
  are present and rehashed; no new recipe download or benchmark solution reading.
- Three confirmed local defect root groups collected before fixes: cleanup,
  image-selection/no-acquisition, incomplete live inspection. Double-start ownership
  is grouped with lifecycle. No actual Docker breach or P0 observed.
- Only r2_s2_agent.py active adapter changed; new candidate/test modules added.
  Exact SDK create/start keeps approved image ID and official configuration without
  manager fallback or SDK run pull. Real official exec/archive/stop still used by
  explicit ID; no official package modified. Cleanup must prove absence; API error
  or leftover container preserves ID and fails. Missing Mounts/Env now reject.
- Before-fix tests captured16 failure events; final13 suites248 tests:246 PASS,
 2 existing SKIP.21 new Docker/candidate regression tests pass. Real local ADK/
 compiler/controller fixture reexecuted with actual file/process/diff/apply:
 denial→read→edit→test→submit→continuation,6 controller calls/5 attempts; local
 pristine3/3tests and cleanup PASS. This is LOCAL_E2E_FIXTURE_PASS, not Gemma or Docker.
- Python3.12 syntax of changed/support/test modules checked. Native tests use the
 existing Windows Python3.14.6 ADK environment, without installation. Actual B0
 compiler and ADK schemas/session/tool routing exercised by tests. No S6 Linux
 compiler gate repeated, no GPU inference repeated. No standalone lint/type/build
 tool configured/executed; syntax, interfaces, invariants, regressions and diff
 review are the actual local checks.

## Docker/scorer findings and exact blockers

Contract details: DOCKER_SCORER_CONTRACT.md. Evaluator owns two sandbox lifecycles;
participant YAML declares tools. DockerAPI needs Linux Engine and create/start/
inspect/exec/archive/stop/remove/list permissions. No daemon-in-Kaggle assumption.
Current endpoint npipe:////./pipe/dockerDesktopLinuxEngine is unavailable; present
Python lacks DockerSDK. Current images cannot be inspected, so historical absence
is not overstated as current knowledge. Approved immutable image/digest is absent.
Official recipes target Python3.13; approved GPU host remains3.12.13. No complete
offline build inputs: mutable python:3.13-slim, apt/pip dependencies, imp.py,
telnetlib.py and public wheels cache are not all locally approved/available.
Native Windows host cannot preserve official Linux /workspace path semantics;
candidate rejects it before SDK/filesystem calls. Use a reviewed Linux CPU runner.

Required host SDK from source: Docker>=7.0.0. Proposed Docker7.1.0 wheel147774bytes,
PyPI expected SHA C96B93B7F0A746F9E77D325BCFB87422A3D8BD4F03136AE8A85B37F1898D5FC0.
Metadata only inspected; no package acquisition. Actual Linux requests/urllib3 and
harness imports must be preflighted; Windows additionally requires pywin32>=304,
but no Windows wheel expansion is proposed. Source and exact proposal stored.

Consolidated register: BUG_REGISTER.json; no P0. P1 local adapter defects are
CLOSED_LOCAL_TESTED, not Docker-runtime-certified. P1 environment/image/SDK and
production scorer evidence remain open. P2 genuine Gemma denial coverage/global
pip warnings tracked. P3 stale roadmap/status corrected. No known-good GPU package
or budget changed to suppress warnings. Untrusted repository execution is blocked.

## Minimum execution plan and authorization

Immutable sandbox-candidate contains CPU-only trusted deterministic ADK Docker
fixture plus support, config guard FALSE, image/provenance null and file manifest.
It is NOT_EXECUTED and blocked, not advertised as ready for Docker runtime PASS.
After owner supplies daemon/Linux host and authoritative image ID/digest/provenance,
and separately approves missing SDK acquisition/isolated installation if needed:
one CPU fixture creates A, runs actual official tools/compiler/ADK, then fresh B
applies patch/pristine tests and verifies both containers removed.180s agent,
6 model/6 attempts,10s commands, no retry. Complete runbook,600s watchdog caveat
and exact command supplied. No GPU needed for this fixture. Later genuine
Gemma+Docker requires an approved co-located/approved-endpoint host topology;
current localhost-only model API and known-good VllmServer are not changed.

Image acquisition cannot be approved concretely until the organizer-provenance
digest/export is supplied or independently verified. No guessed hash or mutable
tag pull/build requested. Existing recipe sources are listed, including missing
inputs. Do not use the model-host GPU Docker image as a sandbox image.

## NOT_VERIFIED

Genuine Gemma denial recovery; actual Docker create/inspect/exec/archive/cleanup;
hidden scorer backend/daemon/image and scoring; untrusted task resolution; new
adapter's actual Docker transport behavior on the selected future Linux host.
Controller success/static API tests do not establish those outcomes.

## INFERRED / ASSUMED

The SDK-specific corrections remove demonstrated local paths to false readiness
and unapproved fallback/pull. This is locally verified logic, not runtime proof.
No assumption is used for a Docker/scorer PASS; both remain NOT_VERIFIED.

## Files and rollback

Active code: scripts/r2_s2_agent.py; new scripts/r2_s4_docker_smoke.py and
scripts/test_r2_s4_sandbox.py. Canonical roadmap, current/project status and E2E
closeout updated. New baseline lock and docs/r2-s4 register/contract added.
Original relevant files in before/, exact diff in STATUS_AND_CODE.diff, final
snapshots in after/. No broad refactor; adapter API unchanged; frozen originals
and prior model/runtime sources untouched. Manual rollback may use before/ copies
after reviewing any later changes; no Git reset or staging performed.

## Final creation/inspection review

Final R2-S4 review (2026-10-18): SDK APIClient.create_container records the created ID before inspect/start. Ambiguous create responses retain an unresolved creation state, block retry and cannot report cleanup PASS. Client proxy environment merging is explicitly disabled.24 Docker/candidate regressions included; final full suite251: 249 PASS/2 existing SKIP. Original248-test checkpoint and150-file manifest preserved. Latest immutable CPU candidate: `.local\artifacts\r2-s4\20261018T041008Z-stabilization\post-review-20261018T042040Z\sandbox-candidate`. Its config remains closed with no image/provenance pin; Docker/scorer NOT_VERIFIED. No GPU, container execution, package/image acquisition, publication or submission. Evidence: `.local/artifacts/r2-s4/20261018T041008Z-stabilization/post-review-20261018T042040Z`.

## WSL recovery and CPU two-container smoke (2026-10-19)

The previously blocked preflight had made zero container-create calls. After Windows restart and restoration of Ubuntu WSL integration, preflight passed in the isolated CPython3.13.16 venv with Docker SDK7.1.0 connected to Docker Engine29.6.1/API1.55 on Linux/amd64. The exact owner-approved local image ID and provenance, candidate file hashes, frozen B0 archive, fixture inputs, resource capacity, and execution guard were verified before execution.

Exactly one trusted CPU two-container workflow completed under a 600-second watchdog. Container A used the official tools against the synthetic calculator fixture: baseline2/3 failed as expected; after the patch all3/3 passed. A fresh Container B accepted the patch and independently passed3/3 tests. Both live inspections verified the exact pinned image, network none, 2 CPU, 4 GiB, no host mounts/devices, not privileged, and no credential-bearing environment. Both owned container IDs were absent after cleanup, independently verified; the three pre-existing container IDs were unchanged. Patch SHA-256: `96FB3D6026F825C3550F5531B919A5C2C5D5F637B4B1006ADE848C30D5428C0C`.

`LOCAL_DOCKER_TWO_CONTAINER_PASS = PASS` for this trusted deterministic fixture only. This does not establish Gemma GPU inference, genuine Gemma policy-denial recovery, production deployment, or hidden-scorer compatibility. `STABLE_BASELINE_READY = false` while those remaining gates are NOT_VERIFIED. `INFRA-WSL-001 = INTERMITTENT / ROOT_CAUSE_UNRESOLVED`: endpoint failure and later recovery are verified, but the cause is not. Full evidence: `.local/artifacts/r2-s4/20261019T130248Z-two-container-smoke/smoke-run-01/`.
