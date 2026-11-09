# Agent_v0.14 source checkpoint preparation

Status: PREPARED_FOR_OWNER_DECISION, 2026-11-09 Asia/Bangkok. This is a bounded engineering source checkpoint proposal. No Git staging, branch creation, commit or push is authorized or executed in this task.

## Accepted scope and actual states

The Owner accepts the demonstrated engineering scope: four stage-budget bullets compacted from 2,865 to 2,441 bytes. Entire prompt: 31,429 to 31,005 bytes, delta -424. Model 31B W4A16, nine tools, two YAMLs and 20-call / 10-minute / 100-turn / 120-second-command budgets are unchanged. No shipping source is edited by checkpoint preparation.

Existing contract tests: 16/16 PASS on working Windows, clean Windows and clean WSL, with 16 unique cases. Official compiler: PASS for exact current source, structural scope only. Technical assessment: PASS_WITH_RISKS. Independent formal acceptance: NOT_VERIFIED because the technical reviewer is the implementer. The historical review verdict remains V0.14_REVIEW1_NOT_VERIFIED. This task opens no review or Fix cycle.

Behavioral pilot: BLOCKED, zero inference executions. It is a DEFERRED_DEPENDENCY, never PASS. Missing dependencies are an exact pinned Gemma 4 31B checkpoint/qualified host, compatible inference/ADK/sandbox/verifier route, and two locked eligible issue snapshots plus independent verification. The current host is not preflighted again. No model substitution, protocol change or synthetic score is authorized.

PERFORMANCE_IMPROVEMENT=NOT_VERIFIED. Kaggle v0.14 score=NOT_AVAILABLE. RELEASE_READY=NO. No inference architecture or baseline changes.

## Exact source closure and allowlist

CHECKPOINT_ALLOWLIST.json contains exactly sixteen proposed paths: the twelve existing reviewed source/docs/plain-text-fixture files under experiments/gemma4-v0.14, these three new version records, and .gitattributes. Expected commit diff against the parent: fifteen additions, one modification, zero deletions. There is no new binary fixture exception.

The existing SOURCE_SHA256_MANIFEST.json, README, technical report and implementation ledger remain historical records and are preserved byte-for-byte. VERSION_RECORD.json is the new current checkpoint disposition; it does not rewrite old statuses or bind a nonexistent new source commit. Tests use portable plain-text parent fixtures, not Owner Documents/Data or .local paths. Runtime benchmark eligibility is separate from source/test portability.

The sole existing tracked-file edit is appending `experiments/gemma4-v0.14/** -text` to .gitattributes. Existing rules are retained verbatim. This is needed because core.autocrlf=true and the reviewed source is SHA-bound. Do not normalize the repository or add root README/.gitignore hunks. New version documentation follows the existing documentation line-ending policy; exact source bytes are protected by the scoped rule.

Exclude all .local files, local evidence directories/ZIPs, generated validation archives, credentials, model weights, datasets, hidden-answer data, cache files and every frozen submission ZIP. The twelve-file source manifest and all plaintext fixtures are included. Existing v0.13 frozen/reference artifacts are untouched.

## Git identity and proposed checkpoint

Current branch: checkpoint/r2-s4-gate-review-20261019. Expected parent HEAD: d5d6ba061be653e23665ffd26735bb178860f42e. The cached origin branch matches this SHA; no live remote query is made in this preparation.

Proposed separate branch: codex/agent-v0.14-source-checkpoint. Local namespace was checked absent before preparation. Live remote branch availability and push entitlement must be verified under the later Git GO; absence of a cached reference is not proof of remote absence. Do not create/change a branch now.

Proposed subject: `chore(casr): record Agent_v0.14 engineering source checkpoint`.

Proposed commit body must retain: engineering scope -424 prompt bytes; technical PASS_WITH_RISKS; 16/16 existing contract tests and compiler PASS, reused; benchmark BLOCKED with zero inference; performance NOT_VERIFIED; independent formal acceptance NOT_VERIFIED; v0.14 Kaggle score NOT_AVAILABLE; RELEASE_READY=NO. No remaining review/risk gate is closed.

## Next Owner GO and bounded future procedure

The current task permits preparation only. Request an explicit checkpoint-only Owner decision allowing a source snapshot with the actual unverified independent/performance states. This is not official release acceptance or a new technical review request. Historical v0.13 Path A and Git GO are not replayed for v0.14.

Owner can separately authorize: one isolated worktree/branch from the exact parent, explicit sixteen-path staging, one conventional commit, and one non-force push to origin/codex/agent-v0.14-source-checkpoint. Author identity and the repository/remote must be verified, not changed automatically. A combined GO must explicitly include those operations and limits; no rights arise from this proposed procedure.

After that GO only: verify unchanged parent/index/allowlist hashes and remote target; use an isolated worktree so Owner dirty changes remain untouched; copy only the approved sixteen source/metadata files, with scoped attributes in effect before staging; stage each explicit path without recursive add or force; compare staged blobs and exact fifteen-add/one-mod/no-delete scope; run cached whitespace, exclusion and provenance checks; reuse the same applicable receipts instead of rerunning tests/compiler. Changed inputs, missing mandatory evidence or unexpected staging must stop the operation rather than trigger a silent repair. Do not perform canonical packaging/freeze.

If all mandatory gates pass, create one commit with the approved subject/body and verify parent/tree/file scope and preserved Owner worktree. A push requires explicit scope and a verified target; use one non-force push only, then read back its exact commit SHA. Stop on conflict, permission failure or ambiguous outcome; no automatic retry/history rewrite.

No staging, commit or tree SHA is invented before those operations. No independent PASS, performance result or Kaggle score follows from a Git checkpoint.

## Reused evidence, checks and retention

VERSION_RECORD.json records path/size/SHA for existing Windows/clean Windows/WSL receipts, official compiler receipt, author-performed technical review and blocked pilot. The source hashes and raw receipt/log identities were rechecked. No 16-test suite, compiler, review, benchmark or 31B resource preflight reruns occur here.

Only the new JSON/status/allowlist/line-ending metadata is directly validated. Check expected states, missing or contradictory metadata, absent receipt references, excluded paths and secret/binary patterns. The original development, technical-review and blocked-pilot ZIPs are preserved; full raw proof is retained outside Git. A clean source checkout is self-contained for the unchanged contract tests, but full historical receipt verification still requires the separately retained evidence.

The isolated preparation session retains the exact docs/.gitattributes diff, path/hash matrix, metadata checks and preservation record. Any evidence ZIP keeps its original and creates one no-overwrite, SHA-matched Downloads copy.

Rollback is a proposal only: continue using frozen v0.13. Preserve v0.14 and every evidence artifact. No automatic deletion, reset, clean, stash or source rollback is authorized. R2S4-008, INFRA-WSL-001 and all existing release/risk dispositions remain unchanged.
