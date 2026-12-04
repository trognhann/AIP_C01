# Lab 12 – Step Functions prompt chaining

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 7 | ~60 phút | < $0.02 (mỗi execution 4–8 lần gọi Nova; Step Functions Standard và X-Ray ở mức lab gần như miễn phí) | CloudFormation: Step Functions state machine + IAM role |

**Exam tasks:** 1.2.3, 1.6.6, 2.1.2, 2.1.3, 2.4.3, 2.5.5 (thử thách: 2.1.5)

**Học trước:** Section 7 – "AWS Step Functions", "Step Function States", "Step Functions Circuit Breaker Pattern, and AI Integration", "Lab: Prompt Chaining with Step Functions and Bedrock" · Section 2 – "Bedrock Prompt Flows" · Section 5 – "Amazon Bedrock Cross-Region Inference"
roadmap.sh: [Prompt Chaining](https://roadmap.sh/prompt-engineering/prompt-chaining@IjVFEJNvVbJXe1sDE02xU) · [Self-Evaluation](https://roadmap.sh/prompt-engineering/self-evaluation@Ja2L_GlyVd8L0zSBsPRxm) · [DAG Agents](https://roadmap.sh/ai-agents/dag-agents@Ep8RoZSy_Iq_zWXlGQLZo) · [Self-Critique Agents](https://roadmap.sh/ai-agents/self-critique-agents@hBW8-z72NcETDn_cearYc) · [Stopping Criteria](https://roadmap.sh/ai-agents/stopping-criteria@K0G-Lw069jXUJwZqHtybd) · [Structured Logging & Tracing](https://roadmap.sh/ai-agents/structured-logging--tracing@zs6LM8WEnb0ERWpiaQCgc)

```
Init ─▶ Outline ──(lỗi sau 2 retry)──▶ OutlineFallback ─┐
           │                                             │   (cả hai lỗi → Fail: AllModelsUnavailable)
           ▼                                             ▼
         Draft ───(lỗi sau 2 retry)──▶ DraftFallback ──▶ Critique ──(lỗi)──▶ Done  (graceful degradation)
                                                           │
                                                         Decide ── APPROVED ─────────▶ Done
                                                           │  └─ đã sửa 1 lần ───────▶ Done  (stopping criteria)
                                                           └─ REVISE ─▶ Revise ─▶ Critique
```

## Mục tiêu
- Chia một tác vụ viết bài thành chuỗi prompt nhỏ (outline → draft → critique → revise) và điều phối bằng Step Functions.
- Thiết kế độ bền: Retry có exponential backoff + jitter cho lỗi tạm thời, Catch chuyển sang model dự phòng, bỏ qua bước không thiết yếu khi nó lỗi.
- Đặt giới hạn số vòng sửa để chặn vòng lặp vô hạn và chi phí không kiểm soát.
- Đọc execution history và X-Ray trace để biết workflow đã đi đường nào.

### Vì sao thiết kế như vậy
- **Optimized integration `arn:aws:states:::bedrock:invokeModel` + JSONata.** Step Functions gọi thẳng Bedrock, không cần Lambda trung gian (ít code, ít vận hành hơn). JSONata cho phép ghép chuỗi prompt và lưu kết quả vào biến (`Assign`), nên mỗi state chỉ giữ thứ cần thiết thay vì truyền cả response qua lại. `cfn-lint` kiểm tra được cấu trúc định nghĩa ASL ở chế độ JSONata ngay khi viết.
- **Retry trước, Catch sau.** Lỗi tạm thời (throttling, model quá tải) thường tự hết sau vài giây, nên thử lại 2 lần với khoảng chờ tăng dần + jitter (tránh mọi execution cùng thử lại một lúc). Nếu vẫn lỗi thì đó là sự cố kéo dài (model không khả dụng ở Region, hết quota, bị cấm quyền): tiếp tục gọi model đó chỉ tốn thời gian, nên Catch chuyển sang model dự phòng. Đây là tinh thần của circuit breaker ở mức một execution.
- **Graceful degradation.** Bước Critique/Revise là "có thì tốt"; nếu chúng lỗi, workflow vẫn trả bản nháp thay vì thất bại toàn bộ. Chỉ khi cả model chính lẫn dự phòng đều lỗi ở bước bắt buộc thì mới vào state `Fail`.
- **Giới hạn trung thực:** `Retry` ở đây bắt `States.ALL` cho đơn giản, nên cả lỗi không tạm thời (vd. AccessDenied) cũng bị thử lại vô ích. Production nên thu hẹp `ErrorEquals` về đúng tên lỗi tạm thời (bước 5 chỉ cách đọc tên lỗi thật). Circuit breaker "thật" như trong bài giảng còn lưu trạng thái mạch (vd. trong DynamoDB) để các execution sau bỏ qua model lỗi trong một khoảng thời gian.

## Chuẩn bị
- Đã làm Lab 00; tài khoản gọi được Nova Lite và Nova Micro **on-demand trong Region của bạn** (lab gọi foundation model trực tiếp, không qua cross-Region inference profile — kiểm tra docs nếu Region của bạn không hỗ trợ on-demand cho model này).
- Quyền: CloudFormation, IAM (tạo role), Step Functions.

## Các bước

### Bước 1 – Đọc định nghĩa workflow (10 phút)
Mở `template.yaml`, tìm `QueryLanguage: JSONata`, các `Assign`, `Retry`, `Catch` và state `Decide`.

❓ Vì sao `Critique` có `Catch → Done` còn `Outline` lại có `Catch → OutlineFallback`?

### Bước 2 – Deploy
```bash
python labs/12-stepfunctions-prompt-chaining/deploy.py
```
Mở console **Step Functions → aipc01-prompt-chain → Edit** để xem sơ đồ trong Workflow Studio.

❓ Script chuyển `us.amazon.nova-lite-v1:0` thành `amazon.nova-lite-v1:0`. Nếu muốn dùng inference profile thì IAM policy phải đổi thế nào?

### Bước 3 – Chạy bình thường
```bash
python labs/12-stepfunctions-prompt-chaining/run.py
```
Quan sát outline, bản nháp, kết quả critique, `revisions`, và timeline các state. Mở execution trong console (Graph view) để xem input/output từng bước.

❓ So với một prompt duy nhất "viết bài 200 chữ về X", chuỗi nhiều bước được gì và mất gì (chất lượng, độ trễ, chi phí)?

### Bước 4 – Vòng sửa có giới hạn
Chạy vài lần với chủ đề khác nhau, cho đến khi gặp critique `REVISE: …`:
```bash
python labs/12-stepfunctions-prompt-chaining/run.py --topic "Our new travel expense rules for international flights" --audience "sales team"
```
Workflow sửa đúng 1 lần rồi dừng, kể cả khi critique lần hai vẫn chưa hài lòng.

❓ Nếu bỏ điều kiện `$revisions >= 1` trong `Decide`, chuyện gì có thể xảy ra với chi phí và thời gian chạy?

### Bước 5 – Giả lập sự cố model chính
```bash
python labs/12-stepfunctions-prompt-chaining/run.py --simulate-outage
```
Input `simulatePrimaryOutage: true` khiến `Init` trỏ model chính tới một ARN không tồn tại. Trong timeline bạn sẽ thấy mỗi bước bắt buộc: lỗi → retry → chuyển sang state `...Fallback`; bước Critique lỗi thì bị bỏ qua (`critique: SKIPPED`, `usedFallback: true`).

Ghi lại **tên lỗi** in trong timeline (cột `✗`). Đó là chuỗi bạn sẽ dùng trong `ErrorEquals` nếu muốn chỉ retry đúng loại lỗi đó.

❓ Lỗi này là tạm thời hay kéo dài? Retry nó có ích không?

### Bước 6 – Xem trace
Console **X-Ray → Traces** (hoặc **CloudWatch → Trace Map**), chọn trace của execution vừa chạy.

❓ Thời gian chủ yếu nằm ở đâu: Step Functions hay các lần gọi Bedrock? Bước nào chậm nhất?

## Thử thách mở rộng
- **Thu hẹp Retry:** thay `States.ALL` trong `Retry` bằng tên lỗi tạm thời bạn thấy trong timeline/history, deploy lại và chạy `--simulate-outage`: số lần retry vô ích phải giảm.
- **Human-in-the-loop (Task 2.1.5):** thêm state dùng `.waitForTaskToken` (vd. gửi token qua SNS email) trước `Done`; duyệt bằng `aws stepfunctions send-task-success`. Lưu ý chỉ Standard workflow hỗ trợ chờ lâu.
- **Circuit breaker thật:** lưu trạng thái mạch trong DynamoDB (đếm lỗi, thời điểm mở mạch), thêm Choice ở đầu để bỏ qua model chính khi mạch đang mở.
- **Song song:** dùng `Map` để viết nhiều đoạn của bài cùng lúc rồi ghép lại; so sánh độ trễ.
- **So sánh với Bedrock Prompt Flows:** dựng cùng chuỗi outline → draft bằng Prompt Flows (no-code). Khi nào chọn cái nào?

## Góc đề thi
- **"Multi-step generation with branching, retries and visual monitoring, LEAST operational overhead"** → Step Functions (optimized Bedrock integration) hoặc Bedrock Prompt Flows nếu muốn no-code; không tự viết vòng lặp trong một Lambda chạy lâu.
- **"Keep the application responding when the primary FM is throttled or unavailable"** → Retry với exponential backoff + jitter, rồi fallback sang model khác bằng Catch (circuit breaker); cross-Region inference để tăng capacity. Bước 5 đã cho thấy luồng này.
- **"Prevent runaway loops and unbounded cost in agentic/iterative workflows"** → stopping condition (giới hạn số vòng như `Decide`), `TimeoutSeconds`, IAM giới hạn model được gọi.
- **"A human must approve content before it is published"** → Step Functions Standard + callback `.waitForTaskToken`.
- **Standard vs Express:** chạy lâu, cần chờ con người, exactly-once, lịch sử audit → Standard; khối lượng rất lớn, ngắn (≤ 5 phút) → Express.

## Dọn dẹp ⚠️
```bash
python labs/12-stepfunctions-prompt-chaining/cleanup.py
```
Xoá stack `aipc01-prompt-chain` (state machine + IAM role). Kiểm tra lại bằng `bash labs/tools/check_costly_resources.sh`.
