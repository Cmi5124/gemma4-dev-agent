# CASR-SP02 / C2 working candidate

C2 adds an Evidence-Guided Patch-Test-Repair policy to the pinned C1 prompt.
It is a local draft for independent Review 1, not a frozen or submitted candidate.
The owner authorization is GO_WORK_CASR_SP02_C2_LOCAL=YES. It grants local
implementation and mandatory validation only. C1's official score is not queried
or required by this increment; the owner-supplied starting state is pending.

C1 source is commit 08e190f0ed86529e03651765af25b55d50dba8fb. The included
2808-byte C1 reference archive is pinned to SHA-256
B3028F3A1CE2DB09B71B95BA6CCAF215F96DC07089BF3B08F3200574B45BE0E5.
At import, every reference member was compared to its locked Git blob, and the
archive hash was checked against the owner's frozen identity. Contract tests
validate those local pins; they do not freshly revalidate an external source.
Missing, corrupt, or unreadable fixtures fail without a fallback or download.

agent.yaml and eval_config.yaml are byte-identical to C1. Only system.md changes
agent behavior: two sentence-group replacements and one controller block. The
existing feedback-file prohibition is replaced with short in-context feedback,
with persistent execution-feedback files still prohibited in the task repository.
The graph relocalization restriction, protected tests/configuration, six official
tools, model alias, 120-second command timeout, 20-call/10-minute/100-turn caps,
localization priorities, one-correction bound and final submit_patch rule remain.

The controller distinguishes PASS, CODE_FAILURE, ENVIRONMENT_OR_TOOL_FAILURE and
INCONCLUSIVE. A correction needs a completed code-linked failure, new diagnostic
evidence and enough known verification/finalization budget. It stops repeated
unchanged command/result loops while allowing a targeted retest after a real
source change. A changed timestamp is not progress. Missing verification remains
UNKNOWN/BLOCKED, and a successful unrelated command is not a patch test.

This is a declarative prompt policy. No Python controller, new tool, enforcement
backend, graph component, model adapter or extra runtime file is shipped in the
submission directory. Existing harness controls still govern runtime budgets;
the prompt cannot independently enforce a correction count or tool selection.

Run the portable, standard-library-only targeted tests from any clean source tree:

```text
python -B -m unittest discover -s experiments/casr-sp02/c2/tests -v
```

Policy cases and the specification functions in test_c2_contract.py are test-only
reference oracles, not an implementation used by Gemma. They validate the intended
decision table and prompt contract, not model compliance. Four trusted diagnostic
checks run tiny isolated standard-library child programs for actual successful,
assertion-failing, empty-test and missing-dependency output. They are synthetic
diagnostic fixtures, not a replay of the historical task base_commit, an agent
patch or independent SWE issue-resolution evidence. The arithmetic negative
control is deliberately incorrect; no benchmark reference answer is accessed.

The existing trusted task fixture is a SHA-pinned four-field projection imported
from the locked C1 commit. It contains no reference patch/test_patch or hidden
task labels. Tests never need Owner Documents/Data, .local/artifacts, Git history,
Kaggle credentials, a network connection, Docker or a model installation.

evidence/local-validation-v1 contains the exact C1-to-C2 diff, import verification,
compiler diagnostics, targeted test receipts, clean-source reproduction and the
handoff report. draft_submission.zip is a deterministic review snapshot only;
it does not authorize or establish a candidate freeze. Review-time checksums
identify observed bytes and do not imply independent code review PASS.

Stop at READY_FOR_REVIEW_1. Only owner-returned ISSUE_ID feedback permits fixes
after handoff; append events to ISSUE_LEDGER.jsonl and preserve historical events.
At most three owner-directed fix/re-review cycles apply. No self-assigned Review
2/3/4, freeze, Git checkpoint, remote staging, submission or candidate promotion.

Rollback is selection-only: keep an existing frozen candidate selected and leave
C2 unused. No baseline, project source, package environment or Git history was
replaced. Preserve this draft and evidence for review; do not reset Owner files.

AGENT_BEHAVIOR_SCORE = NOT_VERIFIED. Actual Gemma behavior, performance, official
scorer compatibility and release readiness are not established by these checks.
