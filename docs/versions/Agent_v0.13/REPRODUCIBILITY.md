# Agent_v0.13 checkpoint reproducibility

Option A uses the 28-path checkpoint allowlist. Preserve exact reviewed input bytes.

Source archive SHA-256 F0C2904318F411C13077475CCE18EC8AFBB3452A98DC6FB9D7880D860C0C22A3

Source manifest SHA-256 60F40B258E0EFDAA3F211EDB23710640B8374786CCC31DF71FE2EA0B26FC18E2

Canonical ZIP SHA-256 5E5C36DDC73ABD8630008B4774C6DBC085D9AE2FCF94BC0B394E017D95ABDD34

The Owner authorized one Git test-fixture exception for `experiments/gemma4-v0.13/tests/fixtures/v012_frozen_reference.zip`. Verify 10,937 bytes and SHA-256 `6A4CA87807C7B009188A883C3269A87597B0BDE50E7655DF3046C2E0AD6A6B56` after checkout. The fixture comes from the pinned reviewed archive. The prepared main worktree remains unstaged.

Use CPython 3.14.6 and zlib 1.3.1.zlib-ng to verify the pinned packaging recipe in memory. Run the existing v0.13 unittest suite with bytecode disabled.

SCORE=0.13
SCORE_PROVENANCE=OWNER_SCREENSHOT
ARTIFACT_MAPPING=NOT_VERIFIED
