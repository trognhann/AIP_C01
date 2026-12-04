# Lab 04 – Prompt Management & structured output

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 2 | ~75 phút | < $0.03 | Python (tạo 1 prompt trong Bedrock Prompt Management) |

**Exam tasks:** 1.6.1, 1.6.3, 1.6.4, 1.6.5, 3.1.2, 3.1.3, 5.2.3

**Học trước:** Section 2 – "Amazon Bedrock Prompt Management", "Bedrock Prompt Flows", "Enforcing Use of Structured Data", "Intro to Prompt Engineering", "Anatomy of a Prompt", "Prompt Best Practices", "Types of Prompts"
roadmap.sh: [Prompt Templates](https://roadmap.sh/prompt-engineering/prompt-templates@RwNcPMQMLrkFLMGCS_99d) · [Prompt Versioning](https://roadmap.sh/prompt-engineering/prompt-versioning@azppUBJJKGLyU1Ouk2C8P) · [Prompt Management](https://roadmap.sh/prompt-engineering/prompt-management@ZaWegXOqmhmRTvwN3q5Ev) · [Structured Outputs](https://roadmap.sh/prompt-engineering/structured-outputs@j-PWO-ZmF9Oi9A5bwMRto) · [JSON Schema](https://roadmap.sh/prompt-engineering/json-schema@AJ9eomfgXsA1k-I55AnZ_) · [Output Validation](https://roadmap.sh/prompt-engineering/output-validation@DtR3CR0cRi2QUlmD7-g-a) · [One-Shot / Few-Shot](https://roadmap.sh/prompt-engineering/one-shot--few-shot@Iufv_LsgUNls-Alx_Btlh) · [Chain of Thought (CoT)](https://roadmap.sh/prompt-engineering/chain-of-thought-cot@weRaJxEplhKDyFWSMeoyI)

## Mục tiêu
- Đưa prompt ra khỏi code: template có biến, model và tham số nằm trong **Bedrock Prompt Management**, có **version** bất biến.
- Gọi prompt đã quản lý bằng Converse (`modelId` = ARN version, `promptVariables`).
- Ép output theo **JSON Schema** bằng tool use, validate phía code và cho model tự sửa khi sai.
- Đo zero-shot / few-shot / chain-of-thought: độ chính xác so với chi phí token.

## Chuẩn bị
- Đã xong Lab 00. Quyền IAM: `bedrock:CreatePrompt`, `UpdatePrompt`, `CreatePromptVersion`, `GetPrompt`, `DeletePrompt`, `InvokeModel` (và quyền gọi prompt — kiểm tra docs nếu gặp AccessDenied khi Converse với prompt ARN).
- `jsonschema` đã có trong `labs/requirements.txt`.

## Các bước

### Bước 1 – Tạo prompt và 2 version
```bash
python labs/04-prompt-management/create_prompt.py
```
Quan sát: prompt `aipc01-policy-answer`; version 1 (concise) và version 2 (detailed) có ARN kết thúc bằng `:1` và `:2`. Mở Bedrock console → **Prompt management** để xem template, biến `{{context}}` / `{{question}}`, và thử so sánh biến thể ngay trong console.
❓ Đội của bạn muốn mọi thay đổi prompt được review trước khi lên production. Version giúp gì, và bạn ghi lại ai đổi prompt bằng dịch vụ nào? (Task 1.6.3 — gợi ý: CloudTrail)

### Bước 2 – Gọi prompt theo version
```bash
python labs/04-prompt-management/use_prompt.py
```
Quan sát: cùng code và cùng biến, v1 trả lời ngắn, v2 trả lời có bullet — chỉ vì khác ARN.
❓ Phát hiện v2 làm tăng chi phí token 3 lần. Cách rollback nhanh nhất mà không deploy lại ứng dụng là gì?

### Bước 3 – Output có cấu trúc
```bash
python labs/04-prompt-management/structured_output.py
```
Quan sát: mỗi ticket thành một JSON đúng schema (`category`, `urgency`, `contains_pii`…) lưu ở `labs/04-prompt-management/out/tickets-structured.jsonl`; nếu lần đầu sai schema, script gửi lỗi về cho model qua `toolResult` (`status=error`) và model sửa lại. Xem T-1005 (prompt injection) được phân loại thế nào: model chỉ có thể điền các trường của schema.
❓ Vì sao vẫn phải validate JSON phía code dù đã khai báo schema cho model? (Task 1.6.4, 3.1.3)

### Bước 4 – Zero-shot vs few-shot vs chain-of-thought
```bash
python labs/04-prompt-management/techniques.py
```
Quan sát: số câu đúng trên 8 ticket, tổng token vào/ra, chi phí ước lượng của từng kỹ thuật; các ticket bị phân loại sai.
❓ Với bài toán phân loại khối lượng lớn, kỹ thuật nào bạn chọn khi cân nhắc độ chính xác và chi phí? (Task 1.6.5, 4.1.1)

## Thử thách mở rộng
- Thêm biến `{{language}}` vào template, tạo version 3 trong console, gọi với `promptVariables={"language": {"text": "Vietnamese"}, …}`.
- Dựng một **Prompt Flow** trong console: input → prompt node (phân loại ticket) → condition node (security?) → hai nhánh prompt khác nhau. So sánh với cách viết bằng code (Task 1.6.6).
- Thêm vào `structured_output.py` một kiểm tra nghiệp vụ ngoài schema: nếu `contains_pii=true` thì `suggested_team` không được là `Support`. Đây là kiểu kiểm tra Lambda post-processing trong Task 3.1.4.

## Góc đề thi
- *"Manage prompt templates centrally, version them, and change them without redeploying the application"* → **Bedrock Prompt Management** (parameterized templates + versions), gọi bằng ARN version.
- *"Need an approval workflow and audit trail for prompt changes"* → version bất biến + quy trình duyệt + **CloudTrail** ghi API thay đổi prompt.
- *"Downstream system requires valid JSON every time"* → **tool use với JSON schema** (structured output) + **validate phía code** + retry; hạ temperature.
- *"Improve classification consistency without fine-tuning"* → **few-shot prompting** với ví dụ đại diện; chain-of-thought tốn token hơn và không phải lúc nào cũng cần.
- *"Build a multi-step prompt workflow with branching and minimal code"* → **Bedrock Prompt Flows**.

## Dọn dẹp ⚠️
```bash
python labs/04-prompt-management/cleanup.py
```
Xoá prompt và mọi version. Nếu bạn tạo Prompt Flow ở phần Thử thách, xoá nó trong console.
