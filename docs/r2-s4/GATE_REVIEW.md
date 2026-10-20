# R2-S4 final gate review — 2026-10-20

## Decision

**OWNER_RISK_DISPOSITION: ACCEPTED_BOUNDED.**
**R2-S4_GATE_REVIEW: DONE — STABLE_BASELINE_READY: YES.**
**R2-S5 ENTRY_READY: YES; NOT_STARTED.**

This decision covers the accepted trusted functional baseline and its documented
Docker verification scope. It is not production, hidden-scorer, arbitrary
untrusted-task or combined real Gemma + Docker certification. The earlier review
with readiness NO remains preserved in commit
`cd52b57fb9bd30c28a0bef1f7e77b9176ec792b0` and its local evidence.

Acceptance authority: adopted roadmap v2.0, section 5, in
`docs/planning/GEMMA4_ROADMAP_V2_0_FUNCTIONAL_FIRST_2026-10-15.md`.
It requires mandatory tests and E2E regression, closure or explicit owner risk
disposition of confirmed P0/P1 in release scope, and transparent management of
P2/P3 with complete evidence. Security/integrity cannot be waived.

The section 11 assignment of production sandbox/scorer **readiness** to R2-S4
is retained. Its contract and remaining verification must be identified here;
it is not evidence that the hidden scorer has been replicated or passed.

## VERIFIED: accepted gates

| Gate | Evidence and scope |
| --- | --- |
| R2-S1 | Existing Gate A v8 model inference PASS; preserved baseline lock. |
| R2-S2 | Existing genuine Gemma trusted-fixture model/tool/model PASS; preserved Gate B v1 lock. |
| R2-S3 | Existing genuine Gemma trusted E2E v2 patch/pristine tests PASS; preserved lock. |
| Local Docker transport | Actual official tools/ADK/compiler path in two distinct Linux containers, trusted deterministic fixture only. |
| Boundary inspection | Both inspected with approved exact image, network none, 4 GiB, 2 CPU, no host mounts/devices or privileged mode. |
| Patch correctness | Baseline 2 expected failures / 1 pass; repaired and fresh-container verification 3/3 pass; patch check/apply exit 0. |
| Routing/lifecycle | Five deterministic controller calls, four official tool calls, correlated responses, session deletion. |
| Cleanup | Both owned container IDs absent on independent CLI inspection; three pre-existing containers unchanged. |
| Evidence integrity | Existing parent SHA manifest: 31/31 entries match on this review. New review freezes observed runtime evidence separately. |

Actual CPU result: `TRUSTED_DOCKER_E2E_FIXTURE_PASS`; this is not new Gemma
inference. Image:
`sha256:ca68d2db2291f0426d03a60f8fe5d48152c2a0c6a8dfec0dd02acb173d896965`.
Patch SHA-256:
`96FB3D6026F825C3550F5531B919A5C2C5D5F637B4B1006ADE848C30D5428C0C`.

Raw evidence, intentionally excluded from Git:
`.local/artifacts/r2-s4/20261019T130248Z-two-container-smoke/smoke-run-01/`.
Review evidence:
`.local/artifacts/r2-s4/20261019T153411Z-gate-review-checkpoint/`.
The existing 251-test result (249 PASS, two documented skips) is historical
regression evidence, not a new run in this review. Fresh targeted results and
their exact commands are recorded in the review evidence.

## Open findings and sprint allocation

| Finding | Existing severity/status | Gate disposition |
| --- | --- | --- |
| R2S4-005 / INFRA-WSL-001 | One current P1 risk; original P2 record retained as historical alias; root cause unresolved | Owner ACCEPT_BOUNDED_CARRY_FORWARD, subject to all seven mandatory conditions in OWNER_RISK_DISPOSITION.md. Not fixed or closed; invalid preflight/isolation still blocks execution. |
| R2S4-008 | P1 production/scorer verification gap, NOT_VERIFIED | R2-S4 documents contract/readiness and fails closed for untrusted execution. Actual hidden-scorer/production acceptance remains a release blocker for that claim, to be verified before R2-S5 release. It does not invalidate the trusted Docker PASS. |
| R2S4-009 | P2 genuine Gemma denial recovery, NOT_VERIFIED | Local/controller denial recovery is tested. Real Gemma v2 had zero denials; carry the explicit coverage gap forward. No roadmap requirement mandates a new denial-generating GPU run to close R2-S4. |
| R2S4-010 | P2 global pip-check advisory | Carry forward as nonblocking for the observed working paths; reassess only with evidence of impact. |

No P0 was observed in the reviewed run. Unknown root cause is not a confirmed
security defect or a claim of repair. No severity is silently downgraded.

## Final acceptance against roadmap sections 5 and 11

Section 5 states: "P0/P1 đã xác nhận trong release scope đóng hoặc risk disposition
do owner quyết định (không waiver security/integrity)" and requires mandatory tests,
E2E regression, transparent P2/P3 management and complete evidence. The complete
exit text and section 11 were read without changing either acceptance requirement.

| Exit obligation | Evidence-backed disposition |
| --- | --- |
| Mandatory regression on candidate | Historical final suite: 251 tests, 249 PASS, two documented skips. All 13 recorded source/test hashes still match. Coverage includes startup/import, session/correlation, timeout/recovery, patch, sandbox/security, provenance and parser/worker checks. |
| Skip disposition | Optional historical wheel test lacked its opt-in input; one Windows symlink test lacked host privilege. Other containment/boundary tests passed; Linux Docker runtime inspection and exact trusted-fixture scope are separately evidenced. These skips do not certify untested symlink scenarios or arbitrary repositories. |
| E2E regression | Actual local ADK/controller regression, accepted genuine Gemma v2 and later real two-container trusted Docker evidence retained. Gemma v2: 6 model calls / 5 tools, patch/pristine 3/3 PASS. Docker: actual official tools, fresh-container patch verification 3/3 PASS and independent cleanup. These distinct executions are not combined into an unobserved Gemma+Docker PASS. |
| Confirmed P0/P1 | No observed P0; local image-selection/inspection/cleanup defects runtime-verified closed in their tested scope. Residual availability P1 has the explicit bounded owner disposition, with no security/integrity exemption. |
| P2/P3 and verification gaps | Managed explicitly in BUG_REGISTER.json; genuine model denial recovery remains NOT_VERIFIED, global pip advisory remains nonblocking only for observed paths, historical helper EOF warning remains documented P3. |
| Logs/reproducible candidate | 35 prior gate-checkpoint, 31 CPU-envelope, 36 final regression and 101 Gemma-v2 manifest entries rehashed PASS; preserved candidate/source and seven frozen baseline items retain their pins. No run repeated. |
| Section 11 production sandbox/scorer readiness ownership | R2-S4 completed public contract/topology/image/lifecycle assessment and actual trusted Docker verification. R2S4-008 remains an OPEN_NOT_VERIFIED P1 verification gap for production/scorer claims, not a demonstrated defect of the accepted baseline. Release/untrusted operations remain blocked pending that evidence. Section 11 does not specify a hidden-scorer runtime PASS as a separate stable-baseline exit. |

Result: the unchanged section 5 exit is met for the accepted baseline after the
explicit owner disposition. R2-S4 is DONE in that scope. This does not close
R2S4-008, lower its severity or waive any production security requirement.

Full stabilization matrix: [Bug sweep report](BUG_SWEEP_REPORT.md).
Owner conditions: [Risk disposition](OWNER_RISK_DISPOSITION.md).
Final review evidence:
`.local/artifacts/r2-s4/20261019T155313Z-owner-risk-disposition/`.
No Docker rerun, build, pull, GPU execution or source edit occurred in this review.

## NOT_VERIFIED and next sprint

Hidden scorer endpoint, exact hidden image/settings and untrusted task acceptance
remain NOT_VERIFIED. Genuine Gemma plus this Docker transport has not been jointly
executed. A trusted deterministic Docker test and a separate genuine Gemma test
do not prove that combined path or production safety for arbitrary repositories.

R2-S5 entry is ready following this gate decision, but remains NOT_STARTED. See
[R2-S5 handoff](R2_S5_HANDOFF_PLAN.md). No new implementation or execution
permission follows from the handoff, disposition or documentation checkpoint.

## Evidence labels

VERIFIED facts above are backed by saved records, owner authorization and this
review's hash checks. The gate conclusion and allocation of the scoped release
verification gap are INFERRED by applying the unchanged roadmap to those facts.
No ASSUMED result is used for PASS. The explicit NOT_VERIFIED items remain open.
