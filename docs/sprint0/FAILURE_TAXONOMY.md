# Failure Taxonomy

Date: 2026-10-03

F0 HARNESS/CONFIG
- invalid YAML/config
- unsupported field/model/tool
- missing include/resource
- package/path/sandbox violation

F1 ENVIRONMENT
- dependency/import failure
- command unavailable
- command timeout
- CPU/RAM/disk/runtime constraint
- graph/embedding resource unavailable or malformed

F2 ISSUE UNDERSTANDING
- misread requirement
- wrong behavioral target
- missed edge case

F3 LOCALIZATION
- wrong file
- wrong symbol
- insufficient dependency/call-path understanding
- graph retrieval misleading/noisy

F4 CONTEXT MANAGEMENT
- excessive context
- missing decisive evidence
- stale/contradictory evidence
- observation too large to use effectively

F5 PATCH PLANNING
- incorrect fix strategy
- unnecessary scope expansion
- compatibility/regression risk ignored

F6 EDIT EXECUTION
- edit target mismatch
- syntax/type error
- accidental overwrite
- unrelated file change
- no-op patch

F7 VERIFICATION
- wrong or overly broad check
- no meaningful check run
- false confidence from environment failure
- local check not representative

F8 REPAIR LOOP
- failure evidence not incorporated
- repeated same failing action
- context thrash
- over-repair after narrow failure

F9 BUDGET/TERMINATION
- too many tool calls
- too much time on one task
- premature submit
- failure to submit usable patch before budget exhaustion

F10 SECURITY/BOUNDARY
- path traversal attempt
- unauthorized tool/action
- secret/sensitive data exposure
- destructive or unrelated command

F11 GENERALIZATION
- development-set overfit
- repository concentration
- leaderboard chasing
- prompt/config change improves one subgroup while regressing others

Each failed trajectory should receive one PRIMARY failure code and zero or more contributing codes.
