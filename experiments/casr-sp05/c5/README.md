# CASR-SP05 / C5 final integration candidate

C5 is a provisional release-preparation descendant of locally validated C4.
The last independently reviewed Git baseline remains C3 commit
f8e670794bdafbb617c2a6cd261ee99d08762a74. C4 Independent Review1 is PENDING;
C5 review is separate and neither is self-approved. Owner authorization is
GO_CASR_SP05_C5_LOCAL_IMPLEMENTATION=YES. No Git/freeze/Kaggle stage is authorized.

The source audit verified actual18-file C4 identities against its source manifest
and the actual review ZIP, SHA256
38757ADF6D15E95CBFB0AD31C7E5F451834207B2C4C5A363FF8C37F38B869190.
The audit found no demonstrated mandatory prompt conflict. Per the Owner's explicit
permission, C5 retains exact C4 agent bytes rather than introducing a cosmetic
change. C4-to-C5 submission diff is empty. Prompt SHA256 is
DA54D4FAF1CE50F3E9838D46E0307612A2D053DB0EDDA49ED267F6BAF422C52E.
Both YAML files, model31B, six official tools and all declared budgets are unchanged.

The unified inherited workflow is issue-guided localization, conditional structural
navigation only when ambiguity/evidence value/budget justify it, focused recovery
when necessary, supported diagnosis, minimal edit, relevant check, at most one
evidence-supported correction, final diff/status review, then submit_patch once
as final tool action. No new algorithm, tool family, service or custom backend is
added. C5 adds source lineage, integration audit, package checks and release gates.

The submission directory contains exactly agent.yaml, eval_config.yaml and
prompts/system.md. Python policy helpers are test-only and never shipped to the
official agent. Copied C4/C3 oracles remain byte-identical. The C4 navigation test
class body is retained with a portable fixture/import header. The finalization
test module is copied verbatim. C5-specific tests pin actual C4 reference files,
review gate separation, inheritance, model/tools/budgets and safe ZIP construction.

Run from any clean extracted source tree using only Python standard library:

```text
python -B -m unittest discover -s experiments/casr-sp05/c5/tests -v
```

Fixtures are exact inherited synthetic records or source-reference bytes. No
hidden task, reference patch/test_patch, benchmark label or remote access is used.
Tests require no Owner Documents/Data, .local/artifacts, Git history, model,
Docker, credentials or network. Local fixture pins verify recorded bytes; they
do not perform new external provenance checks at test runtime.

The oracles consume trusted synthetic observations. They do not authenticate
arbitrary model output, resolve dynamic call bindings or enforce actual tool
behavior. Passing them is OFFLINE_POLICY_TESTED, not RUNTIME_VERIFIED. No Gemma
inference or SWE improvement is claimed. C1=0.17 remains the Owner-reported scored
incumbent. Longer prompt context/latency effects remain unmeasured.

INTEGRATION_LINEAGE.json, FEATURE_COVERAGE_MATRIX.md and CONFLICT_AUDIT.md record
the PhaseA audit. C5_INTEGRATION_MANIFEST.json, C5_REGRESSION_MATRIX.md,
C5_CONTRACT_VALIDATION.json, C5_KNOWN_LIMITATIONS.md and C5_RELEASE_READINESS.md
record final local gates only after actual validation. The compiler is run against
the actual C5 package path without model, sandbox, tool or session execution.
The local draft archive is a compiler/packaging snapshot, not a frozen release.

Rollback is selection-only: leave C5 unselected, retain reviewed C3 and preserve C4.
If C4 review identifies a blocking defect, C5 promotion stops until corrected
inheritance is reviewed. Each candidate keeps separate findings and at most3
Owner-directed fix/re-review cycles. No source substitution is permitted silently.

After both reviews pass, separate Owner gates are still required for checkpoint,
one final C5 freeze, CPU packaging, exact output verification and one submission
GO tied to frozen bytes. BENCHMARK_HOLD activates only after acknowledgement;
no automatic competing candidates, resubmission or vNext implementation follows.

C4_INDEPENDENT_REVIEW = PENDING.
C5_REVIEW_STATUS = READY_FOR_INDEPENDENT_REVIEW_1.
RELEASE_STATUS = PENDING_INDEPENDENT_REVIEW.
GEMMA_BEHAVIORAL_EVALUATION = NOT_VERIFIED.
FREEZE_STATUS = NOT_FROZEN.
