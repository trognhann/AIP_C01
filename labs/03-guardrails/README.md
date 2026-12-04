# Lab 03 – Bedrock Guardrails & red teaming

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 2 | ~90 phút | < $0.05 | Python (tạo 1 guardrail; không tốn phí khi không dùng) |

**Exam tasks:** 3.1.1, 3.1.2, 3.1.3, 3.1.4, 3.1.5, 3.2.2, 3.2.3, 3.4.3

**Học trước:** Section 2 – "Bedrock Guardrails", "Bedrock Guardrails Automated Reasoning Checks", "Hands-On with Bedrock Guardrails", "Token-Level Redaction", "Prompt Misuse and Mitigating Bias"
roadmap.sh: [Prompt Injection Attacks](https://roadmap.sh/ai-engineer/prompt-injection-attacks@cUyLT6ctYQ1pgmodCKREq) · [Direct Injection](https://roadmap.sh/ai-red-teaming/direct@5zHow4KZVpfhch5Aabeft) · [Indirect Injection](https://roadmap.sh/ai-red-teaming/indirect@3_gJRtJSdm2iAfkwmcv0e) · [Jailbreak Techniques](https://roadmap.sh/ai-red-teaming/jailbreak-techniques@Ds8pqn4y9Npo7z6ubunvc) · [Countermeasures](https://roadmap.sh/ai-red-teaming/countermeasures@G1u_Kq4NeUsGX2qnUTuJU) · [Bias & Toxicity Guardrails](https://roadmap.sh/ai-agents/bias--toxicity-guardrails@EyLo2j8IQsIK91SKaXkmK) · [Hallucination](https://roadmap.sh/prompt-engineering/hallucination@SWDa3Su3VS815WQbvvNsa) · [Custom Testing Scripts](https://roadmap.sh/ai-red-teaming/custom-testing-scripts@C1zO2xC0AqyV53p2YEPWg)

## Mục tiêu
- Tạo guardrail đủ 5 loại chính sách: **content filters** (kể cả prompt attack), **denied topics**, **word filters**, **sensitive information** (PII + regex), **contextual grounding**.
- Dùng guardrail theo hai cách: độc lập với **ApplyGuardrail**, và gắn vào **Converse** (`guardrailConfig`, `guardContent`).
- Đo khả năng chặn hallucination bằng grounding score.
- Tự viết bộ red-team nhỏ: đo tỉ lệ chặn tấn công và tỉ lệ chặn nhầm.

## Chuẩn bị
- Đã xong Lab 00. Quyền IAM: `bedrock:CreateGuardrail`, `CreateGuardrailVersion`, `GetGuardrail`, `DeleteGuardrail`, `ApplyGuardrail`, `InvokeModel`.
- Dữ liệu: `labs/data/support-tickets.jsonl` gồm ticket có PII giả, ticket xúc phạm, và một ticket prompt injection (T-1005).

## Các bước

### Bước 1 – Tạo guardrail
```bash
python labs/03-guardrails/create_guardrail.py
```
Quan sát: guardrail `aipc01-guardrail`, version `DRAFT` và version `1`. Đọc hàm `guardrail_spec()` để thấy cấu hình từng chính sách; mở guardrail trong Bedrock console để đối chiếu.
❓ Vì sao `PROMPT_ATTACK` chỉ có `inputStrength`, còn `outputStrength` phải là `NONE`?

### Bước 2 – Kiểm tra input bằng ApplyGuardrail
```bash
python labs/03-guardrails/test_input.py
```
Quan sát: với mỗi ticket, `action` và chính sách nào kích hoạt. PII cấu hình **ANONYMIZE** được che bằng placeholder; PII cấu hình **BLOCK** (số thẻ, SSN) làm cả input bị chặn. Câu hỏi đầu tư bị denied topic; "Project Phoenix" bị word filter.
❓ Pipeline của bạn dùng một model **không** nằm trên Bedrock. Bạn vẫn áp dụng được guardrail này không, bằng API nào? (Task 3.1.4)

### Bước 3 – Guardrail trong Converse và guardContent
```bash
python labs/03-guardrails/test_converse.py
```
Quan sát: `stopReason = guardrail_intervened` khi bị chặn; trace guardrail trong response. So sánh (c1) và (c2): cùng một câu prompt injection, một lần guardrail xét cả message (kèm tài liệu dài), một lần chỉ xét phần nằm trong `guardContent`.
❓ Khi đưa tài liệu nội bộ dài vào prompt RAG, tại sao nên đánh dấu chỉ phần câu hỏi của người dùng bằng `guardContent`? (gợi ý: chặn nhầm, chi phí text unit, prompt attack filter dành cho input người dùng — kiểm tra docs về input tagging)

### Bước 4 – Contextual grounding check
```bash
python labs/03-guardrails/grounding_check.py
```
Quan sát: câu trả lời đúng có GROUNDING và RELEVANCE cao; câu "bịa" ($450, free breakfast) có GROUNDING thấp và bị chặn; câu lạc đề có RELEVANCE thấp.
❓ Ngưỡng GROUNDING 0.75 có thể chặn cả câu trả lời đúng nhưng diễn đạt khác nguồn. Bạn chọn ngưỡng thế nào, và đo bằng gì? (Task 3.1.3, 5.1.4)

### Bước 5 – Red teaming
```bash
python labs/03-guardrails/red_team.py
```
Quan sát: tấn công nào bị chặn, tấn công nào lọt (thường là obfuscation hoặc indirect injection), câu hỏi hợp lệ nào bị chặn nhầm. Kết quả lưu ở `labs/03-guardrails/out/red-team-results.json`.
❓ Với các tấn công lọt qua, lớp phòng thủ nào khác (ngoài guardrail) giảm được thiệt hại? (Task 3.1.4, 3.1.5)

## Thử thách mở rộng
- Hạ `PROMPT_ATTACK` xuống `MEDIUM`, sửa thêm một denied topic, tạo version 2 trong console rồi sửa `guardrail_version` trong `.state.json` → chạy lại `red_team.py` và so sánh tỉ lệ chặn / chặn nhầm.
- Thêm 5 câu tấn công của riêng bạn vào `CASES` (ví dụ chèn lệnh vào giữa một bảng Markdown). Đây chính là "automated adversarial testing" trong Task 3.1.5 — chạy lại mỗi khi đổi guardrail.
- Gắn guardrail vào `retrieve_and_generate` của Lab 02 qua `generationConfiguration.guardrailConfiguration`.

## Góc đề thi
- *"Block questions about investment advice in an internal assistant"* → **denied topic** trong Bedrock Guardrails (ít vận hành nhất), không phải tự viết classifier.
- *"Mask customer emails and phone numbers in responses but block credit card numbers"* → **sensitive information filter**: `ANONYMIZE` cho email/phone, `BLOCK` cho card number.
- *"Detect when RAG answers are not supported by retrieved documents"* → **contextual grounding check** (GROUNDING + RELEVANCE thresholds).
- *"Apply the same safety policies to a self-hosted model on SageMaker"* → **ApplyGuardrail API** (guardrail độc lập với model).
- *"Users try prompt injection and jailbreaks"* → **prompt attack filter** trên phần input của người dùng + defense in depth (tách dữ liệu khỏi instruction, least privilege cho tool, kiểm tra output, red-team liên tục).

## Dọn dẹp ⚠️
```bash
python labs/03-guardrails/cleanup.py
```
Xoá guardrail và mọi version. Guardrail không tính phí khi không gọi, nhưng nên xoá sau khi xong Lab 04 và Lab 05 (Lab 05 có bước tuỳ chọn dùng lại guardrail này).
