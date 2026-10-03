# Risk Register

Date: 2026-10-03

| ID | Risk | Severity | Mitigation | Exit evidence |
|---|---|---:|---|---|
| R01 | Harness/config mismatch invalidates submission | HIGH | Build B0 before intelligence work; validate against official sample/HARNESS_README | Local/hosted smoke package accepted |
| R02 | Graph/embedding data absent, malformed, or misleading | HIGH | Graph-assisted architecture with ordinary file/command fallback | B3 graph-disabled ablation still completes tasks |
| R03 | Context overflow / oversized observations | HIGH | Bounded reads, bounded k, bounded graph expansion, compact failure records | No context-related termination in smoke panel |
| R04 | Global/per-task time budget wasted | HIGH | Narrow checks, budget checkpoints, bounded repair loop, early submit policy | Budget telemetry retained; no systematic exhaustion |
| R05 | Public development overfit | HIGH | Freeze holdout manifest before tuning; paired comparisons; per-repo reporting | Holdout remains untouched until evaluation |
| R06 | Invalid or unrelated patches | HIGH | Minimal-edit policy, diff/status sanity check, narrow regression checks | Patch-quality checks logged |
| R07 | Training work consumes time before failure mode is known | MEDIUM | No LoRA until B0-B3 gate passes | Written LoRA gate decision |
| R08 | Runtime depends on network/new packages | HIGH | No external API; prefer harness/standard tools; verify dependency before use | Offline smoke run |
| R09 | Paper deadline arrives before experiment evidence matures | HIGH | Finish core B0-B3 + ablations by end of October; reserve early November for paper | Results table frozen before paper submission |
| R10 | Experiment changes multiple variables at once | HIGH | One baseline delta per hypothesis; checksums/config IDs | Ablation matrix complete |
| R11 | Sub-agent increases cost without improving fixes | MEDIUM | Single-agent first; add delegation only after trace evidence | Paired sub-agent ablation before adoption |
| R12 | Rule/harness details change during competition | HIGH | Re-check official overview/HARNESS_README at each release gate | Rule snapshot date recorded |
