# R2-S4 gate review — 2026-10-19

## Decision

**R2-S4_GATE_REVIEW: LOCAL_DOCKER_TWO_CONTAINER_PASS_WITH_RESIDUALS.**
**STABLE_BASELINE_READY: NO.** Git checkpoint readiness is a separate decision.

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
| R2S4-005 / INFRA-WSL-001 | P1 environment blocker and overlapping P2 intermittency; root cause unresolved | Docker operation is proven for the accepted run, but reliable availability is not. Keep severity unchanged. Owner disposition of the residual P1, reconciled with the P2 entry, is required before declaring the stable gate. |
| R2S4-008 | P1 production/scorer verification gap, NOT_VERIFIED | R2-S4 documents contract/readiness and fails closed for untrusted execution. Actual hidden-scorer/production acceptance remains a release blocker for that claim, to be verified before R2-S5 release. It does not invalidate the trusted Docker PASS. |
| R2S4-009 | P2 genuine Gemma denial recovery, NOT_VERIFIED | Local/controller denial recovery is tested. Real Gemma v2 had zero denials; carry the explicit coverage gap forward. No roadmap requirement mandates a new denial-generating GPU run to close R2-S4. |
| R2S4-010 | P2 global pip-check advisory | Carry forward as nonblocking for the observed working paths; reassess only with evidence of impact. |

No P0 was observed in the reviewed run. Unknown root cause is not a confirmed
security defect or a claim of repair. No severity is silently downgraded.

## Minimum R2-S4 closeout

1. Obtain one explicit owner disposition for the residual infrastructure risk:
   retain P1 as blocking until targeted recurrence evidence resolves it, or accept
   a bounded carry-forward with live fail-closed preflight before execution,
   no automatic retry/restart, retained container ownership and evidence on error.
   Reconcile the duplicate entries without inventing a root cause. This proposal
   is not an accepted waiver and does not waive security/integrity.
2. Confirm mandatory regression coverage against the preserved candidate and
   documented skips; retain actual CPU runtime evidence already obtained.
3. Re-evaluate `STABLE_BASELINE_READY` against the unchanged roadmap contract.

No Docker rerun, build, pull or GPU execution is needed for this review.

## NOT_VERIFIED and next sprint

Hidden scorer endpoint, exact hidden image/settings and untrusted task acceptance
remain NOT_VERIFIED. Genuine Gemma plus this Docker transport has not been jointly
executed. A trusted deterministic Docker test and a separate genuine Gemma test
do not prove that combined path or production safety for arbitrary repositories.

R2-S5 is planning-only until the R2-S4 gate decision. See
[R2-S5 handoff](R2_S5_HANDOFF_PLAN.md). No new implementation or execution
permission follows from the handoff or from the Git checkpoint.

## Evidence labels

VERIFIED statements above are backed by saved execution records and this review's
hash checks. Sprint allocation and risk treatment proposals are INFERRED from
the adopted acceptance contract. No ASSUMED result is used for PASS. The explicit
NOT_VERIFIED items remain open.
