# Lab 00 – Thiết lập & Converse API

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 1 | ~60 phút | < $0.02 | Chỉ gọi API (không tạo tài nguyên) |

**Exam tasks:** 1.2.1, 1.3.3, 2.4.1, 2.4.2, 4.2.1, 4.2.4

**Học trước:** Section 1 – "Heads up! Choose the correct signup experience in AWS", "Setting Up an AWS Billing Alarm" · Section 2 – "Amazon Bedrock Overview", "A quick note on model access", "Hands-On with the Bedrock Playground", "More Depth on the Bedrock Converse API"
roadmap.sh: [How LLMs Work](https://roadmap.sh/ai-engineer/how-llms-work@zdeuA4GbdBl2DwKgiOA4G) · [Tokens in Large Language Models](https://roadmap.sh/ai-engineer/tokens@2WbVpRLqwi3Oeqk1JPui4) · [Sampling Parameters](https://roadmap.sh/ai-engineer/sampling-parameters@LbB2PeytxRSuU07Bk0KlJ) · [Temperature](https://roadmap.sh/ai-engineer/temperature@_bPTciEA1GT1JwfXim19z) · [Top-K & Top-P](https://roadmap.sh/prompt-engineering/top-k--top-p@FF8ai1v5GDzxXLQhpwuPj) · [Max Tokens](https://roadmap.sh/prompt-engineering/max-tokens@vK9Gf8dGu2UvvJJhhuHG9) · [Stop Sequences](https://roadmap.sh/prompt-engineering/stop-sequences@v3CylRlojeltcwnE76j8Q) · [Streaming Responses](https://roadmap.sh/ai-engineer/streaming-responses@MUDBYjR7uCUZQ-kQxi2K_)

## Mục tiêu
- Có môi trường lab an toàn: credentials, Region, billing alarm, Python venv.
- Gọi model bằng **Converse API** và hiểu vì sao nó dễ đổi model hơn **InvokeModel**.
- Đo **time-to-first-token** khi streaming.
- Tự thấy tác động của `temperature`, `topP`, `maxTokens`, `stopSequences` và ngôn ngữ lên số token.

## Chuẩn bị

1. **Tài khoản AWS riêng để học** (không dùng tài khoản công ty). Không dùng root user cho lab: tạo một user trong IAM Identity Center (permission set `AdministratorAccess` trong tài khoản sandbox) rồi `aws configure sso`, hoặc một IAM user có access key rồi `aws configure`.
2. **Region**: các lab mặc định dùng `us-east-1` (nhiều model nhất).
   ```bash
   export AWS_REGION=us-east-1
   ```
3. **Budget cảnh báo chi phí** (làm một lần; đổi email của bạn):
   ```bash
   aws budgets create-budget \
     --account-id $(aws sts get-caller-identity --query Account --output text) \
     --budget '{"BudgetName":"aipc01-labs","BudgetLimit":{"Amount":"20","Unit":"USD"},"TimeUnit":"MONTHLY","BudgetType":"COST"}' \
     --notifications-with-subscribers '[{"Notification":{"NotificationType":"ACTUAL","ComparisonOperator":"GREATER_THAN","Threshold":50,"ThresholdType":"PERCENTAGE"},"Subscribers":[{"SubscriptionType":"EMAIL","Address":"ban@example.com"}]}]'
   ```
4. **Python venv** (từ gốc repo):
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r labs/requirements.txt
   ```
5. **Quyền truy cập model**: nhiều tài khoản đã được bật sẵn model serverless; nếu gặp `AccessDeniedException`, mở Bedrock console → Model catalog / Model access và bật Amazon Nova + Titan Text Embeddings V2 (giao diện thay đổi theo thời gian — kiểm tra docs).

## Các bước

### Bước 1 – Kiểm tra môi trường
```bash
python labs/00-setup-converse/check_setup.py
```
Quan sát: account ID, ARN identity, số model sinh text ở Region, và một câu trả lời "OK" từ model.
❓ Nếu script báo bạn đang dùng root user, vì sao đó là rủi ro bảo mật (liên hệ least privilege, Task 2.3.3)?

### Bước 2 – Xem model và inference profile dùng được
```bash
python labs/00-setup-converse/list_models.py
```
Quan sát: cột `inference types` (ON_DEMAND vs INFERENCE_PROFILE), cột lifecycle (ACTIVE vs LEGACY), và các profile `us.*` / `global.*`.
❓ Vì sao config mặc định dùng `us.amazon.nova-lite-v1:0` (một **cross-Region inference profile**) thay vì gọi model trực tiếp? Profile giúp gì khi Region bị throttle (Task 1.2.3)?

> Nếu một ID trong config báo ❌, chọn ID khác từ danh sách và `export LAB_MODEL_ID=<id>` (tương tự `LAB_SMALL_MODEL_ID`, `LAB_LARGE_MODEL_ID`).

### Bước 3 – Converse vs InvokeModel
```bash
python labs/00-setup-converse/hello_converse.py
```
Quan sát: cùng một câu hỏi, Converse dùng `messages` / `inferenceConfig.maxTokens`; body InvokeModel của Nova dùng `schemaVersion` / `max_new_tokens` và response có cấu trúc riêng.
❓ Công ty muốn thử 3 model của 3 nhà cung cấp mà sửa code ít nhất. Bạn chọn API nào? (Task 1.2.2, 2.4.1)

### Bước 4 – Streaming và time-to-first-token
```bash
python labs/00-setup-converse/streaming.py
```
Quan sát: tổng thời gian gần như không đổi, nhưng TTFT nhỏ hơn rất nhiều so với chờ toàn bộ câu trả lời.
❓ Một chatbot nội bộ bị phàn nàn "chậm" dù tổng latency chấp nhận được. Thay đổi nào cải thiện trải nghiệm mà không đổi model? (Task 2.4.2, 4.2.1)

### Bước 5 – Tham số suy luận
```bash
python labs/00-setup-converse/params_experiment.py
```
Quan sát:
- `temperature=0` cho kết quả lặp lại; `1.0` cho nhiều kết quả khác nhau.
- `maxTokens` nhỏ → `stopReason=max_tokens`, câu trả lời bị cụt.
- `stopSequences` → `stopReason=stop_sequence`.
- Cùng nội dung, tiếng Việt tốn nhiều token hơn tiếng Anh.

❓ Ứng dụng trích xuất dữ liệu từ hoá đơn trả kết quả khác nhau giữa các lần chạy. Tham số nào cần chỉnh trước tiên? (Task 4.2.4, 5.2.3)

## Thử thách mở rộng
- Đổi `LAB_MODEL_ID` sang một model hãng khác (từ `list_models.py`) và chạy lại `hello_converse.py`: phần Converse chạy ngay, phần InvokeModel thì không — vì sao?
- Trong `streaming.py`, thêm `performanceConfig={"latency": "optimized"}` vào `converse_stream` và so sánh TTFT. Chỉ một số model/Region hỗ trợ latency-optimized inference (kiểm tra docs); nếu không hỗ trợ bạn sẽ nhận `ValidationException`.
- Tính chi phí ước lượng cho 10.000 câu hỏi/ngày, mỗi câu ~800 token vào / 300 token ra, với Nova Micro, Lite và Pro (giá tham khảo trong `labs/common/config.py`).

## Góc đề thi
- *"Switch between FMs from different providers with minimal code changes"* → **Converse API** (định dạng chung) + model ID trong cấu hình (AppConfig — Lab 11), không phải InvokeModel với body riêng từng hãng.
- *"Users complain the chatbot feels slow; total generation time is acceptable"* → **streaming** (`ConverseStream`), vì người dùng cảm nhận qua time-to-first-token.
- *"Responses are inconsistent between runs for an extraction task"* → giảm **temperature** (và/hoặc topP); không phải tăng maxTokens.
- *"Responses are cut off mid-sentence"* → `stopReason = max_tokens` → tăng `maxTokens` hoặc yêu cầu output ngắn hơn.
- *"ThrottlingException during traffic spikes for a model in one Region"* → **cross-Region inference profile** + retry với exponential backoff (boto3 retry mode `adaptive` trong `labs/common/bedrock.py`).

## Dọn dẹp ⚠️
Lab này không tạo tài nguyên. Giữ lại budget `aipc01-labs` cho các lab sau.
