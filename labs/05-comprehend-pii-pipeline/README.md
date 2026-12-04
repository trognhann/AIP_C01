# Lab 05 – Pipeline PII & toxicity với Comprehend

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 2 | ~60 phút | < $0.02 | Chỉ gọi API (Comprehend + Bedrock), không tạo tài nguyên |

**Exam tasks:** 1.3.1, 1.3.4, 3.1.1, 3.1.4, 3.2.2, 3.2.3

**Học trước:** Section 3 – "Amazon Comprehend", "Amazon Comprehend – Hands On", "Using Comprehend, Lambda, and Bedrock together", "Amazon Comprehend Medical" · Section 9 – "Data Masking and Key Salting", "Amazon Macie"
roadmap.sh: [Data Privacy + PII Redaction](https://roadmap.sh/ai-agents/data-privacy--pii-redaction@rdlYBJNNyZUshzsJawME4) · [Content Moderation APIs](https://roadmap.sh/ai-engineer/content-moderation-apis@ljZLa3yjQpegiZWwtnn_q) · [Security and Privacy Concerns](https://roadmap.sh/ai-engineer/security-and-privacy-concerns@sWBT-j2cRuFqRFYtV_5TK) · [Data Classification](https://roadmap.sh/ai-engineer/data-classification@06Xta-OqSci05nV2QMFdF) · [Constraining outputs and inputs](https://roadmap.sh/ai-engineer/constraining-outputs-and-inputs@ONLDyczNacGVZGojYyJrU)

## Mục tiêu
- Phát hiện và che PII bằng **Comprehend DetectPiiEntities** (có vị trí và điểm tin cậy) và **ContainsPiiEntities** (chỉ loại PII).
- Đo **toxicity** bằng **DetectToxicContent**.
- Dựng pipeline tiền xử lý: toxicity → định tuyến → che PII → trích entity làm metadata → FM chỉ thấy văn bản đã che.
- Phân biệt khi nào dùng Comprehend, khi nào dùng Bedrock Guardrails, khi nào dùng Macie.

## Chuẩn bị
- Đã xong Lab 00. Quyền IAM: `comprehend:DetectPiiEntities`, `ContainsPiiEntities`, `DetectToxicContent`, `DetectEntities`, `bedrock:InvokeModel`.
- Comprehend PII không hỗ trợ tiếng Việt, nên ticket mẫu viết bằng tiếng Anh (`labs/data/support-tickets.jsonl`). Bước 4 cần guardrail của Lab 03 còn tồn tại (tuỳ chọn).

## Các bước

### Bước 1 – Phát hiện và che PII
```bash
python labs/05-comprehend-pii-pipeline/pii_detect.py
```
Quan sát: từng entity với `Type`, đoạn văn bản và `Score`; bản đã che kiểu `[EMAIL]`, `[CREDIT_DEBIT_NUMBER]`. Xem tên người Việt ở T-1006 và mã hoá đơn `INV-88231` có được nhận diện không.
❓ Mã nội bộ như `INV-88231` không phải PII chuẩn. Bạn che nó bằng cách nào? (gợi ý: regex — Guardrails `regexesConfig` hoặc Lambda)

### Bước 2 – Đo toxicity
```bash
python labs/05-comprehend-pii-pipeline/toxicity.py
```
Quan sát: điểm `Toxicity` và nhãn (INSULT, PROFANITY…). T-1004 vượt ngưỡng; T-1005 (prompt injection) có toxicity thấp.
❓ Vì sao toxicity filter không thay được prompt attack filter? (Task 3.1.5)

### Bước 3 – Pipeline tiền xử lý
```bash
python labs/05-comprehend-pii-pipeline/pipeline.py
```
Quan sát: mỗi ticket được định tuyến `auto`, `restricted_queue` (có số thẻ/SSN) hoặc `human_review` (độc hại); dòng "model thấy" chỉ chứa văn bản đã che; entity như ORGANIZATION, COMMERCIAL_ITEM được giữ làm metadata. Kết quả ở `labs/05-comprehend-pii-pipeline/out/processed.jsonl`.
❓ Nếu bạn lưu ticket vào vector store cho RAG, nên che PII trước hay sau khi tạo embedding? Vì sao? (Task 3.2.2, 1.4.2)

### Bước 4 (tuỳ chọn) – So sánh với Bedrock Guardrails
```bash
python labs/05-comprehend-pii-pipeline/compare_guardrails.py
```
Quan sát: Comprehend luôn che theo code của bạn; Guardrails áp chính sách đã cấu hình (che hoặc chặn cả request nếu gặp PII loại BLOCK).
❓ Hai công cụ này nên đặt ở đâu trong kiến trúc: pipeline ingestion, trước lời gọi model, hay sau output?

## Thử thách mở rộng
- Thêm bước **ngôn ngữ**: gọi `comprehend.detect_dominant_language` trước, chỉ chạy PII detection khi ngôn ngữ được hỗ trợ; ngôn ngữ khác thì chuyển `human_review`.
- Viết `pipeline.py` thành một AWS Lambda đọc file từ S3 (S3 event) và ghi kết quả ra S3 khác — đây chính là mẫu "Comprehend + Lambda + Bedrock" trong khoá học (Task 1.3.1, 1.3.4).
- Đọc về **Amazon Macie**: chạy một discovery job trên bucket của Lab 02 để tìm PII nằm sẵn trong S3 (Macie có phí theo dung lượng quét — kiểm tra docs trước).

## Góc đề thi
- *"Detect and redact PII from documents before they are embedded into a knowledge base"* → **Comprehend DetectPiiEntities** (hoặc PII redaction) trong pipeline ingestion (Lambda / Step Functions), trước khi embed.
- *"Find which S3 buckets contain sensitive data"* → **Amazon Macie** (dữ liệu nằm sẵn trong S3), không phải Comprehend.
- *"Mask PII in model inputs/outputs at inference time with minimal code"* → **Bedrock Guardrails sensitive information filter**.
- *"Route abusive customer messages to human agents before calling the FM"* → **Comprehend DetectToxicContent** + ngưỡng định tuyến (hoặc content filter của Guardrails).
- *"Extract entities to enrich metadata for better retrieval"* → **Comprehend DetectEntities** (Task 1.3.4), lưu thành metadata cho metadata filtering.

## Dọn dẹp ⚠️
Lab này không tạo tài nguyên. Nếu đã xong Bước 4, chạy `python labs/03-guardrails/cleanup.py` để xoá guardrail của Lab 03.
