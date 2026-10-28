# CASR-SP04 / C4 Conditional Code Intelligence

C4 is one prompt-only working candidate descended from reviewed C3 checkpoint
f8e670794bdafbb617c2a6cd261ee99d08762a74. Owner authorization is
GO_WORK_CASR_SP04_C4_LOCAL=YES. It grants local implementation/validation only.
The selected development baseline remains C3 until separate promotion. Existing
Kaggle submission/scoring states were not refreshed and do not gate this work.

Only submission/prompts/system.md changes behavior: one 2,675-byte insertion
before the tool declaration sentence. The complete C3 prompt, including C1/C2/C3
policies, remains. agent.yaml and eval_config.yaml are byte-identical to the pinned
C3 Git blobs. Model31B, six tools,20calls/10minutes/100turns and120-second command
timeout remain fixed. No Python helper, index or runtime is shipped in submission.

Conditional activation requires multiple plausible locations, ambiguous direct
search, genuinely needed relationship evidence, expected information gain and
known calls/time covering the step plus mandatory edit/verification/finalization.
One clear supported location skips structural navigation. The six-call reserve
is preserved. Default is one optional disambiguation step; another needs new
verified evidence and reserve. No-progress analysis stops optional exploration.

The agent can use narrow symbol/import/reference searches, definition/caller reads
and test discovery through existing run_command/read_file. Python stdlib AST is
optional, bounded and conditional on actual availability/syntax. Repository code
must not be imported/executed for inspection. Unsupported languages, unavailable
Python or analysis failure use focused textual fallback; parser failure is not
automatically an application defect. Missing/partial evidence invokes C3 recovery.
AST names, aliases and syntactic calls do not prove runtime binding or root cause.

All synthetic results are OFFLINE_POLICY_EVIDENCE. tests/conditional_policy_oracle.py
is a test-only executable decision specification. It consumes trusted fixture
observations and parses tiny synthetic sources without executing them. It is not
used by Gemma or the official harness. Its AST facts record lexical call sites and
import declarations only, never a resolved dynamic call graph. Candidate-selection
flags are explicitly trusted synthetic observations; this oracle does not authenticate
arbitrary agent claims. A selected location never establishes a confirmed root cause.

tests/c3_policy_reference.py is byte-identical to the pinned C3 recovery oracle,
reused solely to test correction-count/failure/recovery boundaries. Reference
source files under tests/fixtures/c3_checkpoint_reference/ are exact pinned Git
blobs, not a frozen C3 submission. reference_provenance.json records import-time
Git identities. Portable tests validate local hash pins without Git history,
Owner Documents/Data, .local/artifacts, credentials, Docker, network or models.
No hidden task contents, benchmark labels, reference patches or test_patch are used.

Run only this focused, standard-library-only suite from a clean source root:

```text
python -B -m unittest discover -s experiments/casr-sp04/c4/tests -v
```

The decision table covers activation/skip/recovery/no-progress/budget boundaries.
Synthetic sources cover duplicate symbols, cross-file definitions and lexical
callers, aliases/rebinding, supported/invalid/non-Python source, missing context,
comment-only symbol matches and repository instruction injection. Negative cases
cover fake budgets, unverified location links, repeated no-progress navigation,
resource failures and invalid paths. Contract assertions additionally pin exact
configuration and inherited final submission/protected-test rules. No test claims
that Gemma obeys instructions, improves SWE resolution or runs faster.

evidence/local-validation/ retains exact diff, source identities, compiler/schema
diagnostics, Windows/Linux focused and clean-source receipts, syntax/security and
preservation checks. Draft ZIP validation is not an official artifact freeze.
The compiler is structural only and binds official factories without running tools,
sandbox, model or sessions. Runtime/parity and hidden-scorer compatibility remain
unverified; additional prompt context and latency effects are unmeasured.

Rollback is selection-only: leave C4 unused and retain pinned C3. Do not revert
Owner files or historical evidence. Stop at READY_FOR_REVIEW_1. Independent Review1
is required; do not self-approve. Owner-directed findings have at most3 fix/re-review
cycles. No source change after handoff without the review protocol. No Git push,
freeze, Kaggle operation, model inference, SP05 or release promotion is authorized.

GEMMA_BEHAVIORAL_EVALUATION = NOT_VERIFIED.
REVIEW_STATUS = READY_FOR_REVIEW_1.
FREEZE_STATUS = NOT_FROZEN.
