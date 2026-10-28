# C5 Phase A inherited feature coverage

This source audit precedes C5 package construction. SOURCE_VERIFIED means actual
source exists; OFFLINE_POLICY_TESTED refers only to retained C4 synthetic receipts.
No feature in this table is RUNTIME_VERIFIED for the integrated C5 agent.

| Feature | Existing source evidence | Current verification | Remaining boundary |
| --- | --- | --- | --- |
| C1 localization and evidence-first diagnosis | C4 system.md5-7,14-18 | SOURCE_VERIFIED; OFFLINE_POLICY_TESTED in C4 | Actual Gemma localization NOT_VERIFIED |
| C1 call/time reserve | system.md17,34,38,41,45 | SOURCE_VERIFIED; boundary/unknown-budget oracle tests | Model adherence NOT_VERIFIED |
| C2 check classification and one correction | system.md9-10,20-26 | SOURCE_VERIFIED; OFFLINE_POLICY_TESTED | No actual agent patch/retest trace |
| C2 no-progress/finalization | system.md25-26; integrated finalization oracle | SOURCE_VERIFIED; OFFLINE_POLICY_TESTED | Runtime exactly-once behavior NOT_VERIFIED |
| C3 truncation/provenance/recovery | system.md28-34 | SOURCE_VERIFIED; copied C3 oracle and integrated tests | Real missing-context recovery NOT_VERIFIED |
| C3 anti-fabrication and missing-data protection | system.md30-32 | SOURCE_VERIFIED; synthetic corruption/provenance negatives | Arbitrary model claims are not authenticated |
| C4 conditional code navigation | system.md36-41 | SOURCE_VERIFIED; OFFLINE_POLICY_TESTED | C4 independent review PENDING |
| C4 optional AST/text fallback | system.md39-40 | SOURCE_VERIFIED; actual tiny source parsing in test-only oracle | Dynamic bindings/root cause NOT_VERIFIED |
| C5 unified release preparation | Current Owner contract | PLANNED until local C5 validation receipts exist | C4/C5 reviews, checkpoint, freeze and submission remain separate |

The retained C4 suite has56/56 Windows/Linux and clean-source receipts. C5 will
exercise the same inherited policy oracles with its own package identity checks.
This table does not claim that a planned feature is implemented or runtime proven.
