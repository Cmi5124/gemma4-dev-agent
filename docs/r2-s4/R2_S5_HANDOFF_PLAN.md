# R2-S5 handoff plan — not started

Entry condition: evidence-backed R2-S4 `STABLE_BASELINE_READY`; now YES following
the final 2026-10-20 gate review and bounded owner infrastructure risk disposition.
**R2-S5 ENTRY_READY: YES; NOT_STARTED.** This document is planning only and
authorizes no implementation or execution. See [final gate](GATE_REVIEW.md).

1. Preserve the existing model/tool/E2E and trusted Docker baselines. Carry the
   genuine-Gemma policy-denial coverage gap and scoped global metadata advisory.
   Carry the single canonical P1 `R2S4-005` (historical alias `INFRA-WSL-001`),
   still ROOT_CAUSE_UNRESOLVED, under all seven owner conditions in
   [risk disposition](OWNER_RISK_DISPOSITION.md). Live CLI plus SDK preflight,
   exact image/isolation/resources, fail-closed behavior, no automatic repair or
   retry, ownership/cleanup evidence and recurrence reassessment are mandatory.
2. Verify the intended release/scorer contract before any untrusted task: exact
   sandbox image provenance, supported daemon topology, task initialization,
   permissions, tool behavior, patch extraction and task validation. Hidden scorer
   compatibility is NOT_VERIFIED until actual authoritative evidence exists.
   `R2S4-008` remains an open P1 release verification gap. R2-S4 DONE does not
   authorize arbitrary repository execution or certify the combined real Gemma
   + Docker path. Genuine model denial recovery remains NOT_VERIFIED separately.
3. Propose only the smallest task/transport experiment that supplies missing
   release evidence. State trust boundary, immutable inputs, budgets, cleanup,
   stop conditions and separate owner authorization before running it.
4. Verify compiler, allowed submission tree, packaging and frozen hashes for the
   selected release candidate. Do not change B0–B3 to satisfy a check.
5. Measure any later improvement on valid tasks/splits without reference-solution
   leakage. Research/optimization is optional under roadmap v2.0 and is not started
   by this handoff.
6. Freeze a reproducible release only after functional regression, valid benchmark
   evidence, required compatibility evidence and owner-approved release actions.

No GPU run, Docker build/pull/smoke, dependency acquisition, dataset publication
or competition submission is requested by this plan. Each future side effect
requires its own concrete scope and owner authorization.
