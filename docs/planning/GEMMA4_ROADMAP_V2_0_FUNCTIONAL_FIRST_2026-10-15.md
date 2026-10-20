# GEMMA 4 DEVELOPER AGENT — EXECUTION ROADMAP v2.0

**Ngày lập:** 2026-10-15 (Asia/Ho_Chi_Minh)\
**Trạng thái:** OWNER-APPROVED FOR REPOSITORY ADOPTION; chưa xác nhận đã áp dụng vào repository Windows\
**Chế độ:** Functional First · Dependency-Aware Diagnostics · Evidence-Based Acceptance\
**Cấu trúc cố định:** **5 Phase = 5 Sprint**, mã duy nhất **R2-S1 → R2-S5** (không phát sinh Sprint/Phase phụ).\
**Phạm vi:** Kaggle Gemma 4 Developer Agent, Gemma 4 31B IT QAT W4A16, official submission/harness contract.

> **Owner decision:** Hoàn thiện Developer Agent **end-to-end trước**; sau đó mới bug sweep toàn diện, Research/codebase intelligence, tối ưu và đóng gói. Trong *mọi* lượt chạy, cố gắng thu thập nhiều lỗi **độc lập và an toàn** trước khi sửa. Dừng các thao tác không an toàn hoặc phụ thuộc vào thành phần bị lỗi; xuất một bug report hợp nhất theo mức độ ảnh hưởng.

## 0. Governance / chuyển tiếp roadmap

- Đóng băng lịch thực thi S0–S11 của roadmap cũ ở trạng thái **SUPERSEDED_FOR_EXECUTION / HISTORICAL**, **không xóa, không sửa lịch sử hoặc đánh dấu những gate cũ là DONE**. Lưu source và Decision Log tương ứng; chỉ cập nhật pointer trong `docs/CURRENT.md`/README nếu file thực có và phù hợp cấu trúc repo.
- Các script/artifact có tên `sprint7_*` là tên lịch sử của chiến dịch Gate A; **không tương đương `R2-S5`**, cũng không tự chứng minh official legacy S7 đã xong. Giữ nguyên các tên đó nếu đổi tên làm đứt import/evidence.
- Các bản B0–B3 frozen cùng checksum, mọi dataset/manifest được phê duyệt và evidence run trước đó là **immutable**.
- `LOCAL_VERIFIED`, `COMPILER_PASS`, `HARDWARE_PASS`, `MODEL_INFERENCE_PASS`, `TOOL_LOOP_PASS`, `PATCH_VERIFIED`, `DONE` là trạng thái **khác nhau**; tuyệt đối không suy diễn cái sau từ cái trước.
- Mỗi Sprint đóng theo **exit gate** chứ không đóng theo ngày. Ngày dưới đây là **target/forecast**, không phải bảo đảm đạt; gate trễ thì reforecast và giảm scope không thiết yếu, không gắn trạng thái DONE giả.
- Không phê duyệt ngầm bất kỳ Kaggle push/run/GPU job, dataset download/publication, contest submission, Git stage/commit/push hoặc thay đổi frozen baselines. Xin quyền riêng với phạm vi, chi phí/rủi ro và số lượt cụ thể.

## 1. Executive schedule — 5 Sprint / 5 Phase

| Phase / Sprint | Target (VN) | Mục tiêu sản phẩm | Exit gate | Priority |
|---|---|---|---|---|
| **Phase 1 / R2-S1** | **15–19/10** | Runtime recovery, genuine Gemma inference | `MODEL_INFERENCE_PASS` | P0 critical path |
| **Phase 2 / R2-S2** | **20–24/10** | ADK/harness agent + real tool loop | `AGENT_TOOL_LOOP_PASS` | P0 critical path |
| **Phase 3 / R2-S3** | **25–30/10** | Issue → repo → edit → tests → patch → verification | `E2E_PATCH_VERIFIED` | P0 critical path |
| **Phase 4 / R2-S4** | **31/10–05/11** | Multi-error bug sweep, stabilization, regression | `STABLE_BASELINE_READY` | P1 correctness |
| **Phase 5 / R2-S5** | **06/11–02/12** | Research/codebase intelligence, measured optimization, submission | `RELEASE_READY` | P1/P2 value-driven |

**Dependency graph:** R2-S1 → R2-S2 → R2-S3 → R2-S4 → R2-S5. Được phép chuẩn bị tác vụ độc lập ở Sprint sau trong thời gian chờ phê duyệt, nhưng không xác nhận gate sau khi các điều kiện trước còn thiếu.

### Baseline bằng chứng đã có khi lập roadmap (KHÔNG phải nghiệm thu mới)

- Kaggle **v7**: Python 3.12.13; Torch 2.10.0+cu128; CUDA 12.8; 4×NVIDIA L4; Triton 3.6.0; GPU hardware PASS; deterministic input discovery/SHA 53 wheel + 2 manifest PASS. **Offline resolver FAIL vì thiếu `lark==1.2.2`** trong nguồn find-links khả dụng. Installation, imports, VllmServer startup, model generation **NOT_ATTEMPTED**.
- Lark 1.2.2 wheel local 111,036 bytes, SHA-256 `C2276486B02F0F1B90BE155F2C8BA4A8E194D42775786DB622FACCD652D8E80C`; local Lark + Setuptools snapshot đã chuẩn bị **chưa publish**. Manifest/local checksum phải xác minh lại từ file thật trước khi sử dụng.
- Rà scope: **17 wheel acquisition CONDITIONAL**, **0 file chứng minh bắt buộc download thêm**; 22 GPU-base package versions chưa xác định, 2 version chỉ có evidence lịch sử; không suy ra tất cả package đều thiếu. BigQuery Storage không phải direct Gemma parser import, nhưng ADK 1.36.1 khai báo phụ thuộc; wrapper strict install vẫn phải giải quyết metadata hợp lệ.
- Local test report gần nhất: **187 chạy / 186 PASS / 1 SKIP / 0 FAIL** (Windows symlink limitation). Đây là **local evidence**, không phải `MODEL_INFERENCE_PASS`.
- B0–B3 compiler/local verified theo báo cáo, **chưa có official real agent/harness end-to-end evidence**. Người thực thi phải kiểm chứng các con số/trạng thái bằng evidence trong repo, không suy đoán đường dẫn Windows hiển thị trong chat là đã đọc được.

## 2. Phase 1 / R2-S1 — Runtime Recovery & Genuine Inference

**Target:** 15–19/10. **Entry:** Kế thừa bằng chứng Kaggle v7, Gate A resolver PARTIAL, publication deferred. **Goal:** một lần generation thật từ *chính xác* model bắt buộc trên 4×L4 và VllmServer/parser được phê duyệt.

**Work packages (không chia thành Phase phụ):**

1. Xác nhận exact pin GPU Docker image/model path/dataset versions; tái sử dụng evidence v7; không audit lại các thông tin bất biến đã PASS.
2. Chạy/chuẩn bị **bounded dependency-aware diagnostics**: kiểm tra độc lập image/toolchain, manifest SHA, wheels, path/materialization, installed metadata, Python/ABI/glibc/tags, missing resolver candidates. Thu nhiều lỗi có thể xác nhận; không install khi điều kiện P0/P1 chưa hợp lệ.
3. Thu metadata đúng GPU image cho những phiên bản/Requires-Dist còn thiếu bằng cách ít tốn kém nhất. Ưu tiên evidence sẵn có; CPU exact-image chỉ khi có bằng chứng khả dụng; GPU probe/run riêng nếu cần thì xin phép. Không dùng Python Windows/CPU image khác thay cho Kaggle GPU runtime.
4. Dựa trên exact inventory, giải dependency **cho current official VllmServer wrapper** và phân biệt core inference, wrapper/ADK và host-base packages. Chỉ acquisition những wheel đã chứng minh cần; version-lock, SHA, manifest, private immutable snapshot. Không tự download/publish.
5. Local tests: manifest/discovery/compatibility/integrity, offline resolver khả thi theo evidence, notebook entrypoint/image checks, multiple failure collector; tạo immutable v8-or-later candidate chỉ khi có căn cứ đủ; không lặp lại GPU run vô hạn.
6. Với approval riêng: tối đa đúng số lượt được duyệt, remote run `hardware/input → independent diagnostics → dependency resolution → install/import → VllmServer TP=4 → genuine generation → parser evidence`, dừng downstream nếu blocker; lưu raw logs/versions/hash. Không automatic retry.

**Deliverables:** `R2_S1_RUNTIME_READINESS.md`, `RUN_SUMMARY.md`, `FINDINGS.json`, `EXECUTION_TRACE.jsonl`, `ENVIRONMENT_INVENTORY.json`, resolver/install logs, checkpoint/model response evidence, versioned manifests/checksums, `REMEDIATION_PLAN.md` nếu FAIL.

**Exit `MODEL_INFERENCE_PASS` (AND):** đúng model checkpoint+version, môi trường được cấp quyền, vLLM TP=4 khởi động thành công, output do Gemma sinh thực tế và có model/server logs, runtime metadata & integrity, lỗi P0/P1 ảnh hưởng đường inference không còn mở. Compiler/local/GPU visibility alone **không đủ**. Nếu chưa đạt: Sprint **BLOCKED**, chuyển lỗi và evidence vào Bug Register, không đóng DONE.

**Out of scope:** B0 tools, web research, training/LoRA, graph optimization, generic refactor.

## 3. Phase 2 / R2-S2 — Official Agent Core & Tool Loop

**Target:** 20–24/10, sau R2-S1. **Goal:** nối đúng model với official harness/ADK và thực hiện vòng `model → tool → model` thật.

**Work packages:**

1. Đối chiếu frozen B0 YAML/package/agent entrypoint với **official tool registry (9 tool interfaces)**, current harness and runner; không đọc benchmark reference patches.
2. Kiểm tra lifecycle, request/response parsing, Gemma4 tool-call parser, ADK package import, session state, call arguments, budgets/timeouts, deterministic termination.
3. Chạy các tool thiết yếu (read/search repository, execute test, edit/write theo permissions) bằng **sandbox được official harness hỗ trợ**. Không coi `subprocess` bên ngoài sandbox tương đương Docker isolation.
4. Chẩn đoán độc lập nhiều lỗi trong từng vòng nhưng không chạy tool khi trust boundary hoặc state đã invalid; log trajectory/redaction.
5. Chạy một bounded official-compatible smoke task, lưu raw trajectory, invalid tool calls, exceptions, tool results và evidence.

**Deliverables:** `AGENT_TOOL_LOOP_REPORT.md`, official contract checklist, tool traces, sandbox/isolation evidence, targeted integration regressions, Bug Register entries.

**Exit `AGENT_TOOL_LOOP_PASS`:** LLM sinh tool call hợp lệ, official tool thực thi trong boundary đúng, result quay lại đúng agent session, agent tiếp tục và kết thúc có kiểm soát; không có unresolved P0/P1 trên đường công cụ cốt lõi. Không nhầm static/mock tool test với runtime evidence.

**Out of scope:** multi-agent, advanced Research, speed optimization.

## 4. Phase 3 / R2-S3 — Complete Developer Agent E2E

**Target:** 25–30/10, sau R2-S2. **Goal:** one genuine complete task, not a mocked demo.

**Work packages:**

1. Dùng một task smoke hợp lệ (ví dụ `requests_6629` nếu được phép/đúng harness), đọc issue và code repository; **không đọc `patch`/`test_patch` reference**.
2. Agent chọn file, xây giả thuyết lỗi, gọi công cụ sửa code, chạy test trong sandbox, xử lý failure theo bounded retry, tạo patch và structured termination.
3. Tách *syntax-valid patch*, *tests-executed*, *issue resolved* thành ba evidence/đánh giá khác nhau.
4. Có tối thiểu một failure-handling smoke độc lập, budget/timeouts, kiểm tra không phá workspace.
5. Freeze **Functional Baseline** bằng artifact pins, source hash, request/task identity, trace, test output và patch.

**Deliverables:** `E2E_FUNCTIONAL_BASELINE.md`, selected task trace, patch artifacts, test logs, failure handling trace, reproduction instructions.

**Exit `E2E_PATCH_VERIFIED`:** authentic issue→model→official tools→edit→tests→patch flow đạt với evidence, ít nhất một patch vượt qua kiểm tra phù hợp và có kết quả kiểm thử; không tuyên bố issue resolved nếu chưa có test/criteria chứng minh. Gate chỉ coi DONE khi đã có ít nhất một kết quả resolved/validated rõ ràng theo accepted smoke criteria, không dựa vào patch shape đơn thuần. No P0/P1 on E2E path.

**Out of scope:** broad hardening, paper, unmeasured intelligence features.

## 5. Phase 4 / R2-S4 — Comprehensive Bug Sweep & Stabilization

**Target:** 31/10–05/11, sau functional baseline. **Goal:** tìm lỗi trên nhiều tuyến độc lập, chữa theo nhóm nguyên nhân gốc; giữ E2E regression xanh.

**Work packages:**

1. Lập test matrix: startup/install, tools/session/parser, repository I/O, error/timeout/recovery, patch/checker, sandbox/security, provenance/reproducibility, task boundaries/context.
2. Chạy bounded diagnostic sweeps; **collect-first**: ghi lỗi độc lập, không sửa giữa lượt diagnostic; P0 dừng hoạt động nguy hiểm ngay, P1 chặn nhánh phụ thuộc; safe independent checks tiếp tục.
3. Deduplicate symptoms, lập `BUG_REGISTER.json` với evidence confidence, severity, root-cause group, dependency fanout, critical path impact, owner, fix/test/rollback.
4. Fix batches theo mức độ ưu tiên, targeted tests → regressions → E2E smoke; không cho regression xanh giả bằng mock nếu vấn đề thuộc runtime.
5. Mark `UNVERIFIED` cho các nhánh không thực thi; không tuyên bố đã tìm ra “tất cả bug”.

**Deliverables:** `BUG_SWEEP_REPORT.md`, `BUG_REGISTER.json`, severity matrix, regression results, reproducible stable candidate.

**Exit `STABLE_BASELINE_READY`:** chạy các test bắt buộc và E2E regression trên candidate, P0/P1 đã xác nhận trong release scope đóng hoặc risk disposition do owner quyết định (không waiver security/integrity), remaining P2/P3 được quản lý minh bạch, log/evidence đầy đủ.

## 6. Phase 5 / R2-S5 — Intelligence, Measured Optimization, Release

**Target:** 06/11–02/12. **Goal:** nâng khả năng giải issue với evidence, đóng gói và nộp đúng hạn.

**Value-prioritized work (không cam kết thực hiện mọi mục):**

1. **Repository Research:** symbol/call graph/dependency discovery, codebase navigation và dẫn chứng file; offline/official tools only. Web research chỉ cân nhắc nếu rules/runtime cho phép và owner chốt riêng.
2. **Reasoning + targeted repair:** hypothesis ranking, smallest-impact edit, validation loop, bounded retry.
3. **Self-debug/recovery + context:** root cause từ test failures, token/context budget, retrieval/context selection.
4. **Measurement:** cùng task splits/constraints trên B0–B3 và variations được lựa chọn; confidence/effect-size, ablation khi có thời gian; bảo vệ holdout, không dùng benchmark `patch`/`test_patch` để tune.
5. **Performance & release:** latency, memory, tokens, tool budget; giữ cải tiến khi không làm suy giảm correctness; reproducible frozen candidate và final submission thủ tục có owner approval.

**Paper Track:** Deadline tham chiếu từ baseline trước: **2026-11-12 23:59 UTC** (13/11 06:59 GMT+7). **GO/NO-GO 06–08/11**: nếu không có evidence thực nghiệm đủ mạnh/reproducible thì NO-GO Paper; không hy sinh Main submission để ép paper.

**Main:** Deadline tham chiếu **2026-12-02 23:59 UTC** (03/12 06:59 GMT+7). Target candidate freeze **30/11**, submission target **01/12**, **02/12 contingency**. Re-verify official rule/deadline before submission.

**Deliverables:** `RESEARCH_AND_BENCHMARK_REPORT.md`, ablation/failure breakdown as feasible, optimization before/after, release manifests, reproducibility instructions, frozen submission package and submission receipts **only after actually submitted**.

**Exit `RELEASE_READY`:** functional regression PASS, benchmark evidence in valid splits, official compiler+packaging verification, no unresolved release-blocking integrity/security defects, hash/version pinned, owner-approved final publication/submission. “Ready” khác “submitted”; report actual status.

## 7. Mandatory execution & bug policy — áp dụng từ R2-S1

### 7.1 Collect Before Fix (dependency-aware; NOT run through corrupted state)

- Thực hiện **tất cả chẩn đoán độc lập/an toàn** trong thời gian, kích thước log và quota được duyệt. Kết quả mỗi check: `PASS`, `FAIL`, `BLOCKED`, `NOT_ATTEMPTED`, `UNVERIFIED`, `NOT_APPLICABLE`; có `CONFIRMED`/`SUSPECTED` cho kết luận nguyên nhân.
- Khi phát hiện **P0** (security breach/secret leak/integrity corruption/unsafe writes): dừng ngay các operations nguy hiểm hoặc toàn run nếu mất trust boundary, bảo toàn evidence đã sanitize; không cố tiếp tục để “thu hết bug”.
- **P1** (resolver invalid, model import/start fail, official tool boundary broken): dừng dependent actions, **tiếp tục read-only checks độc lập** nếu an toàn và có trong run scope.
- **P2/P3**: thu log; chỉ tiếp tục nhánh không bị ảnh hưởng, không coi là PASS của nhánh lỗi.
- Tại end diagnostic: đóng evidence, tạo consolidated failure report **trước** chỉnh sửa. Không tự mutate source giữa phiên đo hay tự retry Kaggle. Không làm giả downstream outcomes.

### 7.2 Fix Priority (priority ≠ log order)

Sắp hạng theo: **safety/integrity (P0) > critical-path block (P1) > common root-cause fanout > evidence confidence > repair effort**, xử lý dependency ancestors trước symptom downstream, ghi quyết định. Nếu thiếu evidence, thu thêm bằng cheap targeted diagnostic trước sửa.

### 7.3 Finding contract

`RUN_SUMMARY.md`, `FINDINGS.json`, `EXECUTION_TRACE.jsonl`, `ENVIRONMENT_INVENTORY.json`, `RAW_LOGS/`, `REMEDIATION_PLAN.md` (tái dùng cấu trúc repo nếu có). Một finding tối thiểu: `finding_id`, `run_id`, `timestamp_utc`, `gate/stage`, `check_id`, `severity`, `observed_status`, `confidence`, `affected_components`, `blocking_scope`, `dependent_stages_skipped`, `error_message_sanitized`, `evidence_paths`, `root_cause_group`, `remediation_priority`, `verification_required`.

**Log safety:** redact credentials/tokens/secrets/private paths where sensitive; bounded log volume; không viết raw secrets vào artifact; lưu hashes/version identifiers. Số lỗi phải tính `confirmed_root_causes` riêng với `raw_error_events`.

### 7.4 Verification gates

- Local: relevant targeted tests, syntax/build, `git diff --check`, immutable SHA baseline, smoke contracts.
- Runtime: chứng minh đúng contract bằng execution thực, không coi mock/static pass thay thế.
- Regression: sau một batch fix phải chạy lại các case liên quan và critical-path smoke; dùng chính failed checks của trước đó, không tự reset baseline.
- Quyền: mọi external side effect (GPU run, Kaggle dataset publish/download, submission, Git stage/commit/push) cần explicit one-time owner approval; không gộp quyền qua các Sprint.

## 8. Quản lý scope & release gates

- Chỉ có **5 Sprint / 5 Phase**; không mở 'Sprint 0', 'Sprint 7' mới, 'Phase 1.1' phụ hoặc thêm hidden phase. Work packages/checklists không phải Phase mới.
- Feature ideas như multi-agent, long-term memory, general Internet research, optional LoRA, broad refactor, new training data are **POST-E2E BACKLOG** trừ khi chứng minh bắt buộc cho core loop.
- Khi blocker: ghi `BLOCKED_BY`, owner decision cần duyệt, evidence và next cheapest safe experiment. Không tự phát sinh đại tu kiến trúc.
- Owner product goal **full functional coding agent first**. Completion of Gate A alone is not agent completion.

## 9. Initial adoption checklist for Codex (local only)

1. Read real `AGENTS.md` and existing SSOT, docs/planning conventions, current git status, latest v7/closure report. Verify files exist before referring.
2. Add this v2.0 file under the repo's verified planning path, append one Decision Log entry `ROADMAP_V2_ADOPTED` and update pointers in README/`docs/CURRENT.md` **only if present**. Archive/retain v1.x; do not rewrite run evidence or baseline history.
3. Implement smallest useful bounded multi-error diagnostics and targeted tests **only** if not already adequately present; avoid duplicate frameworks.
4. Remain at **R2-S1 / Gate A** until true model generation evidence. Owner must separately authorize any Kaggle/download/publication/Git operation.
5. Report concise adoption diff, diagnostics change, tests and exact next blocker/approval. **Do not claim repo adopted until local files were actually changed.**

## 10. Acceptance checklist for roadmap v2.0

- [ ] Exactly 5 Phase / 5 Sprint in effective execution plan.
- [ ] Former 12-sprint plan marked historical, preserved.
- [ ] Gate statuses correspond to direct evidence.
- [ ] Bug collection handles multiple independent failures and fatal blocking correctly.
- [ ] R2-S1 through R2-S3 prove model, tool loop and patch respectively.
- [ ] R2-S4 provides documented, prioritized stabilization.
- [ ] R2-S5 uses evidence-led improvements and verifies competition packaging.
- [ ] No remote privilege implied by roadmap approval.

## 11. Execution milestone — 2026-10-18

R2-S3 closeout / R2-S4 local stabilization (2026-10-18): trusted functional E2E v2 is CLOSED and locked in docs/runtime/GEMMA_E2E_TRUSTED_V2_BASELINE.json. 711 historical manifest entries plus frozen B0–B3 verified unchanged. R2-S4 collected Docker image-selection, cleanup and incomplete-inspection defects before fixing; explicit create/start prevents manager fallback/implicit pull, cleanup verifies absence and retains failed handles, missing Mounts/Env fail closed; double start rejected.248 local tests:246 PASS/2 SKIP. Trusted local ADK/controller denial→repair→pristine tests PASS. These are not new Gemma or Docker execution results. Current Linux Docker named pipe unavailable, Docker SDK missing in local tested environment; immutable sandbox image/provenance unresolved. CPU two-container fixture candidate prepared with execution guard closed; Linux Python required. No image/package download/install, container creation, Kaggle run, publication or submission. R2-S4 remains LOCAL_VALIDATED_SANDBOX_BLOCKED; STABLE_BASELINE_READY is false. Gemma denial recovery and hidden scorer remain NOT_VERIFIED. Evidence: `.local/artifacts/r2-s4/20261018T041008Z-stabilization/`.

R2-S3 accepted scope is the owner-approved trusted synthetic issue, not hidden scoring or an untrusted benchmark task. R2-S4 now owns production sandbox/scorer readiness; the five-phase schedule and historical target dates remain unchanged. No R2-S5 work is started.

## Current gate disposition — 2026-10-20

The unchanged section 5 exit has been reviewed against the final regression and
accepted genuine Gemma E2E plus trusted Docker evidence. R2-S4 is DONE for that
accepted baseline; STABLE_BASELINE_READY is YES after explicit owner
ACCEPT_BOUNDED_CARRY_FORWARD for the single P1 Docker availability risk
R2S4-005 / historical INFRA-WSL-001. Severity remains P1 and root cause unresolved;
all seven execution conditions apply without security/integrity waiver.

Section 11 production/scorer readiness ownership is preserved. Public contract,
image/topology and actual trusted Docker lifecycle are documented; R2S4-008
production/hidden-scorer compatibility is still OPEN_NOT_VERIFIED and blocks those
release claims and untrusted execution. Genuine Gemma denial recovery and the
combined genuine Gemma + Docker path are separately NOT_VERIFIED.

R2-S5 ENTRY_READY is YES but NOT_STARTED. No new implementation or execution is
authorized. Final review: [R2-S4 Gate Review](../r2-s4/GATE_REVIEW.md).
Owner conditions: [Risk disposition](../r2-s4/OWNER_RISK_DISPOSITION.md).
