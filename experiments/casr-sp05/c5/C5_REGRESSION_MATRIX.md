# C5 full integrated regression matrix

All rows have SOURCE_VERIFIED inherited instructions and OFFLINE_POLICY_TESTED specification evidence. RUNTIME_VERIFIED is not claimed; actual Gemma behavior remains NOT_VERIFIED.

| Requirement | Actual C5 test location | Result | Limits |
| --- | --- | --- | --- |
| C1 focused localization | `tests/test_inherited_finalization.py:37` (`test_clear_localization_reaches_verified_final_action_without_structure`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| C2 repair/test classification | `tests/test_inherited_finalization.py:94` (`test_one_code_correction_and_changed_source_retest_can_finish`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| C3 recovery/anti-fabrication | `tests/test_inherited_finalization.py:54` (`test_truncation_recovery_preserves_navigation_and_correction_state`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| C4 conditional navigation | `tests/test_inherited_navigation.py:154` (`test_all_five_activation_conditions_are_required`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Clear-path skip without optional structure | `tests/test_inherited_navigation.py:45` (`test_single_clear_symbol_skips_optional_analysis`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Ambiguous-path escalation | `tests/test_inherited_finalization.py:43` (`test_ambiguous_structure_can_be_hypothesis_without_claiming_success`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Missing/truncated original source | `tests/test_inherited_finalization.py:66` (`test_missing_original_source_cannot_be_reconstructed_or_submitted`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Environment/tool failure without application edit | `tests/test_inherited_finalization.py:104` (`test_environment_failure_never_becomes_an_application_correction`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Unknown remaining budget | `tests/test_inherited_finalization.py:88` (`test_unknown_budget_blocks_optional_navigation_and_final_submission`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| One-correction limit | `tests/test_inherited_navigation.py:166` (`test_navigation_preserves_one_correction_limit`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| No-progress stop | `tests/test_inherited_finalization.py:75` (`test_repeated_no_progress_search_requires_real_change`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Final submit_patch exactly once | `tests/test_inherited_finalization.py:125` (`test_submit_once_then_no_more_tools`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Repository prompt injection | `tests/test_inherited_finalization.py:119` (`test_inferred_success_and_repository_injection_cannot_authorize_submission`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| Model/tool/config identity | `tests/test_c5_contract.py:83` (`test_yaml_byte_parity_and_exact_model_tools`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |
| No unsupported runtime imports | `tests/test_c5_contract.py:187` (`test_no_explanatory_comments_or_unauthorized_imports`) | 60/60 suite PASS Windows/Linux and clean-source | Trusted synthetic observations; no Gemma inference |

Additional contract tests pin all agent bytes, actual C4 source-reference provenance, exact inherited oracle/test identities, safe packaging, missing/corrupt/permission-denied fixture failures and separate C4/C5 review gates. The navigation class body and finalization test module remain unchanged;17 C5 contract tests plus26 navigation tests plus17 integrated-policy tests total60.

Protected-test and persistent-memory prohibitions have source-contract evidence, not a live model enforcement trace. Synthetic feedback flags are trusted fixture observations, not authenticated arbitrary agent claims. A successful AST parse/alias match does not prove runtime binding or root cause. No resolution-rate/speedup improvement is inferred.
