# Lab 09 – Tối ưu chi phí & hiệu năng

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 6 | ~75 phút | < $0.05 (vài chục lần gọi Nova Micro/Lite/Pro, embedding) | Chỉ gọi API Bedrock; bước 5 chạy local hoàn toàn |

**Exam tasks:** 4.1.1, 4.1.2, 4.1.3, 4.1.4, 4.2.1, 4.2.3, 2.2.3, 2.4.2, 2.4.3

**Học trước:**
- Khoá Udemy: Section 5 – "Token Efficiency", "Cost-Effective Model Selection", "Maximizing Resource Utilization and Throughput", "Intelligent Caching Systems for GenAI", "Building Responsive AI Systems", "Exponential Backoff and Connection Pooling", "Amazon Bedrock Cross-Region Inference"
- roadmap.sh: [Prompt Caching](https://roadmap.sh/ai-engineer/prompt-caching@bqqY0gsZkBpcHMZw1hcZ5) · [Cost & Latency Monitoring](https://roadmap.sh/ai-engineer/costlatency-monitoring@CG3XTMPug98s-EP0_rn1Y) · [Streaming Responses](https://roadmap.sh/ai-engineer/streaming-responses@MUDBYjR7uCUZQ-kQxi2K_) · [Model Size & Cost](https://roadmap.sh/prompt-engineering/model-size--cost@lPg8HxiQtLqBTYOqVsE7P) · [Context Budgeting](https://roadmap.sh/prompt-engineering/context-budgeting@T2Uk0A5y1Bd4hPeNDH7yq) · [Classification & Routing](https://roadmap.sh/prompt-engineering/classification--routing@Yj4bxqQ-HucNOPlMH9KPq) · [Token Based Pricing](https://roadmap.sh/ai-agents/token-based-pricing@1fiWPBV99E2YncqdCgUw2)

## Mục tiêu
- Đo được **latency, time-to-first-token, token và chi phí** của cùng một tác vụ trên model nhỏ/vừa/lớn.
- Cài **exact-match cache** và **semantic cache**, thấy rủi ro "hit sai" khi ngưỡng quá thấp.
- Thử **Bedrock prompt caching** cho prefix dài lặp lại.
- Dựng **router** theo độ khó và tính phần tiết kiệm.
- Hiểu **exponential backoff + jitter** và khi nào retry không đủ.
- Chuẩn bị dữ liệu cho **batch inference**.

## Chuẩn bị
- Đã làm Lab 00. Có quyền truy cập 3 model trong `labs/common/config.py` (`LAB_SMALL_MODEL_ID`, `LAB_MODEL_ID`, `LAB_LARGE_MODEL_ID`) và Titan Text Embeddings V2.
- Giá trong script là **giá tham khảo** trong `config.APPROX_PRICE_PER_MTOK` — đối chiếu trang Bedrock pricing hiện hành.

## Các bước

### Bước 1 – Model nhỏ, vừa, lớn và streaming
```bash
python labs/09-cost-performance/compare_models.py
```
Cùng một câu hỏi kiểm tra chi phí công tác (có đáp án đúng để tự chấm: khách sạn vượt $60 tổng, ăn uống hợp lệ, premium economy được phép). Bảng cuối so **TTFT**, tổng thời gian, token và chi phí ước tính.

❓ Model nhỏ có trả lời đúng không? Nếu đúng, chênh lệch giá × 1 triệu request/tháng là bao nhiêu? Streaming giảm TTFT hay giảm tổng thời gian?

### Bước 2 – Exact-match cache và semantic cache
```bash
python labs/09-cost-performance/caching.py
python labs/09-cost-performance/caching.py 0.75
```
Quan sát từng dòng ⚡ (exact hit), 🧠 (semantic hit), 💸 (miss — tốn tiền gọi model). Câu bẫy: *"…with **2** years of service?"* gần như giống hệt câu *"…with **6** years…"* nhưng đáp án khác (18 vs 22 ngày). Với ngưỡng thấp, nó có bị trả nhầm từ cache không?

❓ Bạn chọn ngưỡng nào cho chatbot HR? Có loại câu hỏi nào **không bao giờ** nên cache (gợi ý: câu phụ thuộc người hỏi, dữ liệu thay đổi theo thời gian)?

### Bước 3 – Bedrock prompt caching
```bash
python labs/09-cost-performance/prompt_caching.py
```
System prompt chứa toàn bộ 6 tài liệu, sau đó là một `cachePoint`. Lần gọi đầu **ghi** cache (`cacheWrite`), các lần sau **đọc** (`cacheRead`) — token đọc từ cache rẻ hơn nhiều và latency thường giảm.

Hỗ trợ tuỳ model/Region và prefix phải đủ dài (kiểm tra docs). Nếu bảng toàn số 0, script sẽ báo — thử model khác.

❓ Prompt caching (cache *prefix* phía Bedrock) khác semantic cache ở bước 2 (cache *câu trả lời* phía ứng dụng) thế nào? Có dùng cả hai cùng lúc được không?

### Bước 4 – Router theo độ khó
```bash
python labs/09-cost-performance/router.py
```
Model nhỏ phân loại câu hỏi SIMPLE/COMPLEX (chỉ 1 token output), rồi chuyển câu dễ cho model nhỏ, câu khó cho model lớn. Dòng 📊 so tổng chi phí với "luôn dùng model lớn".

❓ Router phân loại sai một câu khó thành SIMPLE thì hậu quả là gì? Bạn đo chất lượng của router bằng cách nào (gợi ý: Lab 13 – evaluation)?

### Bước 5 – Exponential backoff + jitter (local, không gọi AWS)
```bash
python labs/09-cost-performance/backoff.py
```
Phần 1: retry tới một dịch vụ giả lập bị throttle 60%. Phần 2: 30 client cùng bị throttle — không jitter thì tất cả retry **cùng một lúc** (thundering herd). Phần 3: boto3 đã có sẵn retry (`mode: "adaptive"`), xem `labs/common/bedrock.py`.

❓ Throttling kéo dài cả giờ (traffic cao đều) thì retry có giải quyết được không? Bạn chọn gì: SQS, Cross-Region Inference, tăng quota hay Provisioned Throughput — mỗi cái hợp với tình huống nào?

### Bước 6 – Chuẩn bị batch inference
```bash
python labs/09-cost-performance/batch_prep.py
```
Tạo `out/batch-input.jsonl` (mỗi dòng `recordId` + `modelInput`) để phân loại 8 ticket hỗ trợ, và in request `CreateModelInvocationJob` mẫu. Script **không** chạy job: job thật cần IAM service role, S3 bucket và số record tối thiểu mỗi job (kiểm tra docs).

❓ Vì sao batch inference rẻ hơn? Đổi lại bạn mất gì?

## Thử thách mở rộng
1. Đặt `maxTokens` nhỏ (vd. 30) trong `compare_models.py`: `stopReason` đổi thành gì? Đây là cách kiểm soát chi phí output nhưng có thể cắt cụt câu trả lời.
2. Thêm "cascade" vào `router.py`: luôn hỏi model nhỏ trước, yêu cầu nó trả `UNSURE` khi không chắc, chỉ khi đó mới gọi model lớn.
3. Lưu cache của bước 2 vào file JSON với TTL 1 giờ — mô phỏng DynamoDB TTL / ElastiCache expiry.
4. Nếu muốn chạy job batch thật: tạo S3 bucket `aipc01-batch-<account>`, IAM role cho Bedrock, nhân dữ liệu lên đủ số record tối thiểu, gửi job trong console Bedrock → Batch inference. Nhớ xoá bucket sau đó.

## Góc đề thi
- *Hàng triệu tài liệu cần tóm tắt mỗi đêm, không cần real-time, muốn chi phí thấp nhất* → **Bedrock batch inference** (Task 4.2.3).
- *System prompt dài vài nghìn token lặp lại ở mọi request* → **prompt caching** (Task 4.1.4); *người dùng hỏi lại những câu giống nhau/na ná* → **semantic cache** (ElastiCache/OpenSearch) kèm ngưỡng tương đồng hợp lý.
- *Đa số câu hỏi đơn giản, một phần nhỏ cần suy luận* → **định tuyến theo độ phức tạp** / model cascading, hoặc Bedrock **Intelligent Prompt Routing** (Task 4.1.2, 2.2.3).
- *Người dùng phàn nàn phải chờ lâu mới thấy chữ đầu tiên* → **streaming** (ConverseStream / InvokeModelWithResponseStream) — giảm TTFT, không giảm tổng thời gian (Task 4.2.1, 2.4.2).
- *Lỗi `ThrottlingException` lúc cao điểm* → SDK retry exponential backoff + jitter; kéo dài thì SQS làm buffer, **Cross-Region Inference**, tăng quota hoặc Provisioned Throughput (Task 2.4.3, 4.1.3).

## Dọn dẹp ⚠️
Lab này không tạo tài nguyên AWS. Có thể xoá `labs/09-cost-performance/out/` (file JSONL local). Nếu làm thử thách 4, xoá batch job output, S3 bucket và IAM role đã tạo.
