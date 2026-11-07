# Agent_v0.13 version checkpoint preparation

Status: **PREPARED_UNSTAGED**, recorded 2026-11-06 Asia/Bangkok. This is a version record, not a release or a new acceptance review. The [structured record](VERSION_RECORD.json) binds retained identities and evidence. [Current governance](../../governance/CASR_GOVERNANCE_CURRENT.md) remains authoritative for permissions; dated historical source READMEs/receipts are preserved.

## Canonical artifact and acceptance

The canonical ZIP is 11,840 bytes, SHA-256 `5E5C36DDC73ABD8630008B4774C6DBC085D9AE2FCF94BC0B394E017D95ABDD34`. It contains only `agent.yaml`, `eval_config.yaml` and `prompts/system.md`. Gemma 4 31B, nine official tools and 20-call / 10-minute / 100-turn / 120-second-command budgets remain unchanged.

The [freeze manifest](../../../.local/artifacts/gemma4-v0.13/frozen/Agent_v0.13/FREEZE_MANIFEST.json), [validation receipt](../../../.local/artifacts/gemma4-v0.13/frozen/Agent_v0.13/VALIDATION_RECEIPT.json) and [operational receipt](../../../.local/artifacts/gemma4-v0.13/helper-freeze-20261103T043946Z/FREEZE_RECEIPT.json) identify the one successful canonical local freeze. These are retained local artifacts, excluded from Git. A clean clone must obtain the approved retained evidence separately; link existence on this host does not imply that ignored files are committed.

Acceptance uses the explicit Owner task-specific independent-assurance exception for canonical local freeze. All independent review verdicts remain `NOT_VERIFIED`; the six findings have Owner-scoped technical closure, not independent acceptance. Conditional OC04-OC07 residual risks and stop conditions remain in force. `RELEASE_READY=NO` and `R2_ORIGINAL_EXIT_GATE=NOT_MET`.

## Engineering evidence

The [Fix1 summary](../../../experiments/gemma4-v0.13/evidence/fix1-review2/VALIDATION_SUMMARY.json) records 58 identical reproduction cases, four contract tests, and 145 clean-source tests each on Windows and WSL. Inherited counts are 81/36/85/119/101. The [compiler applicability receipt](../../../experiments/gemma4-v0.13/evidence/fix1-review2/COMPILER_APPLICABILITY.json) binds the exact unchanged shipping bytes to the existing official compiler receipt. This preparation reran the 145 local tests on a fresh Git tree checkout with the qualified fixture. The shipping bytes and tests are unchanged. The prior compiler receipt remains applicable.

The [source README](../../../experiments/gemma4-v0.13/README.md) and [Fix1 source manifest](../../../experiments/gemma4-v0.13/SOURCE_SHA256_MANIFEST.json) are historical records. The latter predates the later authorized append to [ISSUE_LEDGER](../../../experiments/gemma4-v0.13/ISSUE_LEDGER.jsonl); its old ledger hash must not be interpreted as the current ledger identity or rewritten to hide that history. The structured record pins the actual ledger and authorized append receipt separately.

## Kaggle evidence boundary

The Owner screenshot records public score **0.13** with `SCORE_PROVENANCE=OWNER_SCREENSHOT` and `ARTIFACT_MAPPING=NOT_VERIFIED`. Official submission ID, timestamp, uploaded SHA and private score are unavailable. The previous Owner report of Notebook Running is retained in the structured record.

Against the earlier Owner screenshot scores C5=0.17 and Agent_v0.10=0.06, the displayed deltas are -0.04 and +0.07, respectively. The captured [harness metric contract](../../sprint0/HARNESS_README.md) section 8.2 describes Resolution Rate. No task-level or causal result follows from these deltas.

## Scope, retention and next gate

The 28-path checkpoint scope includes three scoped `-text` rules, the pinned source and tests, and version metadata. The single Owner-approved fixture is documented in [reproducibility](REPRODUCIBILITY.md). The new ignore entry excludes generated v0.13 validation evidence; it neither deletes files nor untracks existing files. Immutable fixtures remain eligible for explicit provenance-checked inclusion; there is no blanket ZIP ignore. All other Owner changes, UNKNOWN paths, nested worktrees and historical evidence are preserved. No automatic moves or deletion are performed.

See the [change record](CHANGELOG.md) and [checkpoint continuation plan](CHECKPOINT_PLAN.md). Stage, commit and push each require explicit permission and applicable checkpoint gates.
