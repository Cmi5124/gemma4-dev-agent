# C3 feature and invariant matrix

INTEGRATION_STATUS = VERIFIED_SOURCE_INHERITANCE

All prompt locations below are relative to experiments/casr-sp03/c3/submission/prompts/system.md in this checkpoint. Tests are in tests/test_c3_contract.py. Verification is static inheritance and test-only policy specification; no row establishes real Gemma behavior or performance.

| FEATURE_ID | SOURCE_LOCATION | INHERITED_FROM | EXPECTED_BEHAVIOR | INVARIANT | TEST_COVERAGE | VERIFICATION_LEVEL | KNOWN_LIMITATIONS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1-LOC | system.md:14 | C1 | Ground paths/errors/symbols; at most three candidate locations | Evidence before location selection | test_one_addition_preserves_entire_c2_prompt; test_conflict_scan_preserves_controller_and_read_bounds | SOURCE_INHERITANCE_ONLY | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C1-READ | system.md:6,15 | C1/B1 | Focused search/read within150lines/10000characters | No repository dump | test_read_line_and_character_boundaries; test_invalid_read_bounds_and_source_paths | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C1-DIAG | system.md:5,7,14 | C1/B1 | Separate issue facts from hypotheses; diagnose from inspected evidence | No invented symbols or facts | test_inferred_or_unknown_is_not_observed; exact inherited prompt checks | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C1-BUDGET | system.md:16-18 | C1 | Early supported edit, reserve6calls, only observed budgets | Never invent remaining resources | test_known_reserve_boundary_and_unknown_time_stop; test_invalid_budgets_fail_closed | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C2-PTR | system.md:9-10,20-26 | C2 | Targeted check, evidence-linked correction and retest | No unbounded repair loop | test_actual_recorded_success_and_code_failure_are_distinct; test_changed_source_permits_same_targeted_retest | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C2-CLASS | system.md:22-23 | C2 | PASS/CODE_FAILURE/ENVIRONMENT_OR_TOOL_FAILURE/INCONCLUSIVE | Missing or irrelevant tests never PASS | test_invented_or_incomplete_test_success_is_not_pass; test_environment_failure_never_authorizes_code_correction | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C2-CORRECTION | system.md:10,24,33 | C2/C3 | One focused correction requires new code evidence and reserve | Recovery never resets correction count | test_recovery_does_not_reset_correction_count | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C2-PROGRESS | system.md:25,33 | C2/C3 | Stop unchanged command/recovery; source change permits retest | No repeated no-progress recovery | test_no_progress_recovery_stops_even_with_budget; test_unchanged_test_or_timestamp_does_not_permit_retest | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C2-FINAL | system.md:11,22,26,34 | C2/B1/C3 | Verify and review defensible patch; final submit_patch once | No tool after submit; no false completion | test_conflict_scan_preserves_controller_and_read_bounds; test_invented_or_incomplete_test_success_is_not_pass | STATIC_FINALIZATION_PLUS_OFFLINE_FEEDBACK_SPEC | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C3-TRUNCATION | system.md:29 | C3 | Separate complete/partial/suspected/missing/unknown | Short text or integrity mismatch alone does not confirm missing bytes | test_all_28_decision_table_cases; test_integrity_mismatch_does_not_prove_missing_bytes | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C3-PROVENANCE | system.md:30 | C3 | Separate OBSERVED/VERIFIED_RECOVERED/INFERRED/UNKNOWN | Do not promote inference to fact | test_inferred_or_unknown_is_not_observed; test_stale_version_or_changed_source_is_not_verified | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C3-RECOVERY | system.md:31,33-34 | C3 | Recover relevant original source with bounded reads and integrity checks | Unrecoverable evidence stays unknown/blocked; preserve reserve | test_focused_read_recovers_actual_missing_middle; test_missing_log_tail_is_read_not_invented; test_missing_or_denied_original_stays_unrecoverable | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C3-DATA | system.md:29-31 | C3 | Read partial JSON/CSV originals without imputing missing records | No invented missing bytes, measurements, labels or ground truth | test_partial_json_requires_observed_original; test_csv_recovery_does_not_impute_missing_value; test_fabricated_missing_bytes_are_rejected | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C3-CONTINUITY | system.md:32 | C3 | Concise in-context summary including uncertainty and observed budgets | No hidden state or persistent task-repository memory | test_one_addition_preserves_entire_c2_prompt; context-continuity clause in the reviewed addition | SOURCE_CONTRACT_ONLY_NO_MODEL_SUMMARY_EVALUATION | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |
| C3-ANTIFAB | system.md:30-32 | C3 | Reject unsupported spans/references/test results | No fabricated evidence or task-instruction override | test_fake_source_line_references_are_rejected; test_injection_is_inert_evidence_not_test_success; test_fabricated_missing_bytes_are_rejected | OFFLINE_SPEC_AND_SOURCE | Prompt instructions and trusted synthetic oracle do not enforce or demonstrate model compliance |

Cross-feature conflict assessment: no mandatory source-policy conflict identified in the exact reviewed composition. C2 actual verification, one correction and finalization still apply. C3 recovery gathers evidence without authorizing an extra edit or resetting budgets. Optional recovery cannot consume the existing reserve. Integrity mismatch is suspected rather than proof of truncation. The model can still fail to follow these instructions; runtime effectiveness remains NOT_VERIFIED.

Required invariant map:

| Invariant | Source | Evidence scope |
| --- | --- | --- |
| No invented missing bytes | system.md:30-31 | Synthetic span-integrity negatives |
| No fabricated test results | system.md:22,30,33 | Offline feedback specification; no live agent verification |
| No invented budget | system.md:17,32,34 | Unknown/boundary budget negatives |
| No correction-count reset | system.md:24,33 | Recovery retains used-correction state |
| No repeated no-progress recovery | system.md:25,33 | Repeated unchanged recovery returns STOP_NO_PROGRESS |
| No unauthorized persistent memory | system.md:10,21,32 | Explicit source contract only |
| No protected-test modifications | system.md:8,24,33 | Exact inherited source rule; no agent execution |
| submit_patch once as final action | system.md:11,26,34 | Source contract only; no runtime trace claimed |
| Model/tools/budgets unchanged | agent.yaml:1-10; eval_config.yaml:1-5 | Byte equality across B1/C1/C2/C3; retained compiler/schema receipts |
