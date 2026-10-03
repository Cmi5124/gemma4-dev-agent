# Metrics Baseline

Date: 2026-10-03

## Primary metric
- Resolved Rate = resolved tasks / evaluated tasks.
- Competition score is the hidden-evaluation form of the same high-level objective.

## Secondary outcome metrics
- Patch produced rate.
- First-check success rate.
- Repair recovery rate: failed first check -> final successful local verification.
- Empty/no-op patch rate.
- Invalid/unsafe patch rate where detectable locally.
- Timeout/task-budget exhaustion rate.

## Localization/context metrics
- Relevant-file hit: whether the eventual changed/validated file was inspected before the first edit.
- Relevant-symbol hit where symbol identity is available.
- Number of file reads before first edit.
- Graph calls per task.
- Graph expansion size / number of candidate nodes inspected.
- Context proxy: characters/lines returned by read/retrieval tools when token accounting is unavailable.

## Efficiency metrics
- Wall-clock task duration.
- Tool-call count.
- Model-turn count if exposed by harness logs.
- Command/test count.
- Number of repair loops.
- `get_status` budget remaining at submission where available.

## Quality / process metrics
- Evidence-before-edit compliance.
- Minimal-change compliance.
- Test/check executed before submit when environment permits.
- Failure classification coverage.
- Fallback success when graph tools are absent/unhelpful.

## Threshold policy
No arbitrary pass-rate target is frozen tonight. Thresholds will be set after B0 establishes the empirical baseline. This avoids inventing a target without data.
