# R2-S4 stabilization closeout — 2026-10-20

**STABLE_BASELINE_READY: YES — R2-S4 DONE, accepted trusted baseline only.**
**OWNER_RISK_DISPOSITION: ACCEPTED_BOUNDED. R2-S5 ENTRY_READY: YES; NOT_STARTED.**

Acceptance: unchanged roadmap v2.0 sections 5 and 11. Final application of that
contract is recorded in [Gate Review](GATE_REVIEW.md); mandatory execution
conditions are in [Owner Risk Disposition](OWNER_RISK_DISPOSITION.md).

## Collect, group, fix and verify

The preserved before-fix diagnostics collected independent failures before local
remediation. Three confirmed local defect root groups were image selection,
incomplete isolation inspection and container lifecycle/cleanup. Multiple
lifecycle symptoms, including double start and the create/inspect failure window,
remain grouped rather than counted as independent root causes. No P0 was observed.

| Findings | Final disposition |
| --- | --- |
| R2S4-001/002/003/012 | P1 local cleanup, image/implicit-pull and inspection defects closed with targeted regressions and actual trusted Docker execution evidence. |
| R2S4-004 | P2 double-start ownership defect closed by local regressions; grouped under lifecycle. |
| R2S4-005 / INFRA-WSL-001 | One current P1 availability risk, owner ACCEPT_BOUNDED_CARRY_FORWARD; intermittent, ROOT_CAUSE_UNRESOLVED. Historical P2 alias and all evidence retained. No security/integrity waiver. |
| R2S4-006/007 | Exact local image provenance and isolated Linux SDK/harness prerequisites verified for the accepted trusted fixture. Future live preflight remains mandatory. |
| R2S4-008 | P1 production/scorer verification gap OPEN_NOT_VERIFIED. Public readiness assessment is documented; production/scorer claims and untrusted execution remain blocked pending their own evidence. |
| R2S4-009 | P2 genuine Gemma policy-denial recovery NOT_VERIFIED; deterministic local denial/recovery is separately verified. |
| R2S4-010 | P2 global metadata advisory, nonblocking only for observed working paths. |
| R2S4-011 | P3 status drift corrected. Historical helper EOF whitespace warning remains a documented P3 checkpoint finding; accepted bytes preserved. |

## Regression and execution matrix

Historical final regression: 251 tests, 249 PASS, two documented skips. The
recorded hashes of all 13 listed source/test files still match. No source changed
in this closeout, so this review verifies existing results rather than claiming a
new test-suite execution. The previous gate review also preserved 51 fresh
targeted PASS results; those are not counted as tests run today.

| Area | Accepted evidence |
| --- | --- |
| Startup/compiler/interface | Actual B0 ADK/compiler session and official factory/schema tests; accepted runtime resolver/install/import logs. |
| Session/tools/correlation | Actual local ADK round trip; FunctionCall/FunctionResponse correlation, invalid result and session cleanup regressions; accepted real Gemma v2 trajectory. |
| Parser/worker | Notebook/worker symbol and execution-order checks; accepted TP=4 Gemma parsers and real model response logs. |
| Repository/patch | Actual trusted file reads/edits/tests, allowed-file scope, protected tests, Git diff, patch check/apply and pristine tests. |
| Failure/timeout/recovery | Session/subprocess timeouts, denial-budget accounting, controller denial then actual repair, error preservation and cleanup regressions. |
| Sandbox/security | Missing/malformed inspection, mount/privilege/namespace/environment rejection, no implicit pull, ownership retention and ambiguous cleanup tests; actual Linux container A/B isolation inspection. |
| Provenance/task boundary | Frozen archive/manifest/input hashes, duplicate/missing/wrong providers and containment regressions; trusted fixtures only. |
| Runtime lifecycle | Actual official Docker tool execution, fresh-container verification, independent absence of both owned IDs; three pre-existing containers unchanged. |

The skipped tests concern an optional historical wheel input and Windows symlink
privilege. Other containment tests and Linux runtime inspection passed; no claim
is made for the skipped scenario or general untrusted-repository safety.

## E2E evidence and integrity

- Genuine Gemma: kernel `ngcngcmi/gemma4-r2s3-trusted-e2e`, ID 139183026, v2,
  COMPLETE; six model calls/five official tools, baseline two FAIL/one PASS,
  repaired/pristine 3/3 PASS, cleanup PASS. Official subprocess, trusted fixture.
- Docker: two real Linux containers with the pinned approved local image,
  network none, 4 GiB and two CPU; deterministic ADK controller and actual official
  tools; baseline two FAIL/one PASS, repaired/pristine 3/3 PASS, cleanup verified.
- Rehashed evidence: prior gate checkpoint 35 entries; CPU envelope 31; final
  regression bundle 36; accepted genuine Gemma v2 bundle 101. All PASS.
- Frozen B0–B3 and Gate A/B/Gemma E2E locks retain their pins. Historical raw
  records, patches, candidate payloads and earlier NO gate decisions are preserved.

Evidence roots (excluded from Git):
`.local/artifacts/r2-s4/20261018T041008Z-stabilization/post-review-20261018T042040Z/`,
`.local/artifacts/r2-s4/20261019T130248Z-two-container-smoke/`,
`.local/artifacts/r2-s3/20261017T125656Z-recovery-gpu-v2/` and
`.local/artifacts/r2-s4/20261019T155313Z-owner-risk-disposition/`.

## Release boundary

Actual Gemma plus this Docker transport, hidden scorer compatibility, untrusted
task acceptance and genuine model denial recovery remain NOT_VERIFIED. They are
not inferred from combining separate successful runs. Stable baseline acceptance
does not certify those paths or authorize their execution.

Only documentation was changed in this closeout. No Docker/GPU/compiler/agent
run, dependency acquisition, publication, submission or R2-S5 implementation
occurred. Existing mandatory security checks and frozen baselines were preserved.
