# Agent_v0.13 change record

## 2026-11-03 — repository checkpoint preparation, awaiting outcome

- Record the existing canonical freeze and its artifact/member hashes; no new freeze, repackaging, compiler run, review or runtime execution.
- Preserve Owner-scoped closure and the explicit local-freeze assurance exception. Independent review verdicts remain `NOT_VERIFIED`; residual risks and original release gates remain open within their recorded scope.
- Record Owner-reported `Notebook Running` separately from official submission/scorer acknowledgment and leave scores unavailable.
- Add a root README pointer and exclude only generated v0.13 evidence from ordinary Git discovery; preserve its files and retained hash provenance.
- Preserve all existing product source, tests, fixtures, shipping configurations, historical evidence and unrelated Owner edits.
- Git checkpoint/push deferred until the verified Kaggle evaluation outcome is supplied. No tag or release is created.

Earlier development/Fix1 and freeze details are linked by `VERSION_RECORD.json`; this record does not rewrite their historical dates, verdicts or counts. v0.14 is outside scope.

## 2026-11-06 — Owner-approved Option A pre-commit preparation

- Apply scoped Git attributes and record the single pinned v0.12 test-fixture exception.
- Record the 0.13 Owner screenshot public score with unverified artifact mapping.
- Verify a fresh checkout of the 28-path source tree, 145 local tests and two in-memory ZIP builds.
- Keep the main repository index, canonical freeze and independent review gates as recorded.
