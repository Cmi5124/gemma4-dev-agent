# CASR-SP03 / C3 working candidate

C3 inherits the exact prompt and configuration from C2 commit
`5fc472dbf2e70f091ae13bf7977d7b7b5fa06307`. The Owner authorization
`GO_WORK_CASR_SP03_C3_LOCAL=YES` permits local prompt implementation and bounded
validation. SP02 delivery remains BLOCKED_AT_SUBMISSION; its scoring state does
not gate this local increment. No Kaggle calls are made for SP03.

Only `submission/prompts/system.md` changes behavior. It inserts one 3393-byte
block before the existing tool declaration sentence; no C2 text is removed.
`agent.yaml` and `eval_config.yaml` are byte-identical to C2. The model alias,
six official tools, 20 calls, 10 minutes, 100 turns and 120-second command timeout
are preserved. No Python oracle, fixture or memory service is shipped in the
three-file submission directory.

The new policy distinguishes complete required scope, confirmed partial evidence,
suspected truncation, missing evidence and unknown availability. Bounded reads
and malformed records are interpreted in context; short text or literal ellipses
do not prove truncation. Observed, verified recovered, inferred and unknown
provenance stay distinct. Recovery uses accessible original sources, narrow
ranges/searches and trusted integrity metadata when available. It forbids
inventing missing bytes, measurements, labels, source references or test results.

One short in-context summary preserves objective, source evidence, hypotheses,
patch/check state, correction count, uncertainty and actually observed budgets.
It cannot supply vanished source content. No persistent task-repository memory
file is introduced. Recovery gathers evidence without resetting C2's correction
limit or budgets; no-progress recovery stops. Required recovery that would spend
the verification/finalization reserve remains UNKNOWN/BLOCKED. C2's verified
patch and exactly-once final submit rule still apply.

The test-only `tests/recovery_policy_oracle.py` is an executable specification,
not the agent's runtime. Its availability inputs are explicit fixture observations;
it does not detect arbitrary truncation or classify actual tool output for Gemma.
Its in-memory focused reader checks synthetic source identity, ranges and hashes;
the synthetic sources are not actual SWE tasks. This boundary is deliberate:
passing oracle tests establishes consistency of the intended decisions, not
model compliance, causal performance gains or hidden-scorer compatibility.

Run the portable standard-library-only tests from a clean source tree:

```text
python -B -m unittest discover -s experiments/casr-sp03/c3/tests -v
```

The 3,781-byte reference fixture is the existing frozen C2 ZIP, SHA-256
`63E6956F57E6C34F6E7B6D593B1A2E1A25772F91EA66624EECB1E412125EADB6`.
At import, its exact three members were compared against the pinned Git commit.
`reference_provenance.json` records that operation. Portable tests verify local
hash pins; they do not invent fresh Git/remote verification. Missing, corrupt or
unreadable fixtures fail without external fallback. They need no Owner Data,
`.local/artifacts`, Git history, network, credentials, model or Docker.

`recovery_cases.json` and `synthetic_sources.json` are original first-party
synthetic data. They include incomplete JSON/CSV, missing source/log segments and
an inert instruction-injection string. They contain no hidden tasks, reference
patches, test patches or benchmark labels. Oracle tests reject fabricated spans,
fake line references, unsupported evidence claims and false test completion,
and verify correction/budget/no-progress boundaries. Prompt contract assertions
complement those tests and do not substitute for them.

Evidence under `evidence/local-validation-v1/` records the exact diff, input hashes,
official structural compiler/schema result, targeted Windows/Linux tests,
isolated clean-source reproduction and preservation. In-memory ZIP checks are
draft contract checks only; no official C3 artifact is frozen.

Limitations: longer instructions may consume context or change behavior; no
Gemma inference, SWE benchmark, timing or score is measured. Instructions do
not independently enforce tool selection, recovery count or budgets. Hosted
runtime parity and release readiness remain unverified. The existing official
compiler environment is qualified structurally only.

Rollback is selection-only: leave C3 unused and retain the prior selected frozen
candidate. No existing code, package, task repository or candidate is replaced.
Keep all historical evidence. Stop at READY_FOR_REVIEW_1; independent Review 1 is
required. Only Owner-returned issue IDs permit subsequent fixes, with at most
three fix/re-review cycles. No self-review, freeze, Git checkpoint, SP04 or
remote execution is authorized.

GEMMA_BEHAVIORAL_EVALUATION = NOT_VERIFIED.
REVIEW_STATUS = READY_FOR_REVIEW_1.
FREEZE_STATUS = NOT_FROZEN.
OFFICIAL_SUBMISSION = NOT_SUBMITTED.
