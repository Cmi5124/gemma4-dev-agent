# Agent_v0.14 bounded optimization sprint

Status: local development, NOT_FROZEN, NOT_SUBMITTED, RELEASE_READY=NO.

Owner scope: select one measurable optimization from existing source/evidence. Parent is commit d5d6ba061be653e23665ffd26735bb178860f42e. The sole shipping change is compaction of the four stage-allocation bullets in v0.13. All other prompt bytes and both YAML files stay identical. No new agent feature, oracle, scheduler or runtime is added.

Hypothesis: reducing redundant instruction text lowers input size and may improve attention or usable context under the same budget. Only UTF-8 size reduction is directly measured here. Token reduction, model adherence, task resolution and latency require genuine matched runtime evaluation. C5 scored-task trajectories are not available in the inspected evidence, so this is not a confirmed regression fix. C5 also exposes six tools versus v0.13 nine, preventing a clean causal score comparison.

Plan: pin commit/frozen identities; write portable contract tests and observe the missing-candidate failure; copy unchanged YAMLs and replace only the stage block; run focused five-group contract controls, a byte-restoration ablation and clean-source Windows/WSL checks; invoke the existing pinned official compiler once; preserve source/Git/frozen identities; export raw evidence and a review ZIP. Do not rerun inherited 145 cases.

Tests check packaging, scope, constraints and provenance, not language-model policy adherence. They never import the agent, load a model, invoke official tools or inspect task answers. Baseline text fixtures come from the pinned Git tree and match the canonical frozen ZIP. Their provenance is explicit and portable. No binary reference fixture or new dependency is introduced.

Actual paired SWE evaluation remains gated by eligible source snapshots, supported 31B model plus isolated sandbox runtime, independent patch verification, telemetry and separate execution authorization. Existing unresolved task/runtime findings are referenced rather than re-audited. Baseline remains v0.13; no candidate promotion follows from synthetic PASS.

Rollback: continue using the immutable v0.13 baseline. Retain this candidate and evidence; do not overwrite a freeze or remove Owner files. Independent Review 1 is required by current governance before any later promotion. No automatic review cycle, freeze or remote operation is authorized.
