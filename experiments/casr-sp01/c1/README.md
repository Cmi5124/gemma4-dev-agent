# CASR-SP01 / C1 working draft

Status: Fix1 for CASR-SP01-R1-001 validated; pending independent Review2;
NOT_FROZEN. This is not an approved release or competition submission artifact.

Frozen B1 is the only source/control. agent.yaml and eval_config.yaml are copied
byte-exact from its archive; only prompts/system.md receives the documented
localization/execution-priority block. The six tools, model alias, generation
configuration and declared budgets are unchanged. No native harness feature,
graph tool, plugin, external service or dependency is added.

Master Plan CASR v1.1 was not found in the repository during preparation. The
inline owner CASR-SP01 Working Prompt governs this increment; no claim is made
that the separate Master Plan has been adopted or fully reconciled.

Targets for an early evidence-supported edit and a six-call verification reserve
are prompt priorities, not new enforced runtime counters, extra budget or
permission to skip verification. Existing protected-test, security, one-correction
and submit_patch instructions remain in place. Actual behavior needs separately
authorized Gemma execution. No hidden-task evidence or reference answer is used.

Contract tests use only repository-local references under tests/fixtures. The
2169-byte b1_frozen_reference.zip is pinned to frozen B1 SHA-256
A8B4B940F1253EC107003F2417AFDFE8A9E498D9848F255EB31FFC1FB6D28B57.
Missing, corrupt or unreadable reference bytes fail without external fallback,
automatic regeneration or downloads. This fixture pin is not a C1 freeze.

The trusted synthetic calculator input remains a field-allowlisted projection.
reference_provenance.json records actual source-hash/projection verification at
import. Contract tests verify the pinned local projection and recorded provenance;
they do not access or claim fresh verification of the external source at runtime.
Owner Documents/Data and .local/artifacts are not test dependencies. Passing these
checks is not a C1 agent evaluation or a SWE benchmark result.

Local checks: from the repository root, run:

```text
python -B -m unittest discover -s experiments/casr-sp01/c1/tests -v
```

The pinned official
compiler validation is an evidence-only process in the existing isolated Linux
harness environment, with model/tool execution and network denied. Its separate
log/report must be consulted for the actual schema/compiler result.

Review boundary: Fix1 addresses only CASR-SP01-R1-001 and stops at
READY_FOR_REVIEW_2. No independent review PASS, Review2/3/4 execution, promotion,
freeze, deployment, remote action or Git checkpoint is authorized. Apply later
fixes only for owner-specified ISSUE_IDs;
append events to ISSUE_LEDGER.jsonl and retain prior evidence. Maximum three
owner-directed fix/re-review cycles. No new changes after handoff without that
feedback.

Rollback: leave frozen B1/B2/B4 selected and do not use this draft. No existing
source/config is replaced. Do not delete or reset pre-existing worktree state.
Review-time hashes identify observed bytes only; they do not freeze this draft.
