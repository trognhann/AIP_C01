# Labs thực hành AIP-C01

15 lab đi song song với [lộ trình 10 tuần](../ROADMAP.md). Mỗi lab gắn với video Udemy cùng tuần, các chủ đề roadmap.sh và Task ID của đề thi. Lab không chỉ là "làm theo": mỗi bước có câu hỏi ❓ để tự suy nghĩ, và cuối lab có phần **Góc đề thi** nối điều bạn vừa thấy với kiểu câu hỏi trong đề.

## Danh sách lab

| Lab | Tuần | Thời gian | Chi phí ước tính | Hạ tầng | Exam tasks chính |
|---|---|---|---|---|---|
| [00 – Thiết lập & Converse API](00-setup-converse/) | 1 | ~60′ | < $0.02 | Chỉ gọi API | 1.2.1, 1.3.3, 2.4.1, 2.4.2, 4.2.4 |
| [01 – RAG từ con số 0](01-rag-from-scratch/) | 1 | ~90′ | < $0.02 | API + index JSON local | 1.4.2, 1.5.1–1.5.3, 3.1.3, 5.1.6 |
| [02 – Bedrock Knowledge Bases](02-knowledge-bases/) | 1–2 | ~90′ | < $0.10 với S3 Vectors · ~$0.5–1/giờ nếu chọn OpenSearch Serverless | Console + Python | 1.4.1–1.4.5, 1.5.1, 1.5.3, 1.5.4, 3.1.3 |
| [03 – Bedrock Guardrails & red teaming](03-guardrails/) | 2 | ~90′ | < $0.05 | Python, 1 guardrail | 3.1.1–3.1.5, 3.2.2, 3.2.3, 3.4.3 |
| [04 – Prompt Management & structured output](04-prompt-management/) | 2 | ~75′ | < $0.03 | Python, 1 prompt | 1.6.1, 1.6.3–1.6.5, 3.1.3, 5.2.3 |
| [05 – Pipeline PII & toxicity với Comprehend](05-comprehend-pii-pipeline/) | 2 | ~60′ | < $0.02 | Chỉ gọi API | 1.3.4, 3.1.1, 3.1.4, 3.2.2, 3.2.3 |
| [06 – S3 Vectors, hybrid search & rerank](06-vector-search-hybrid-rerank/) | 3 | ~60–75′ | < $0.05 | S3 Vectors + Bedrock | 1.4.1, 1.4.2, 1.5.3, 1.5.4, 4.2.2 |
| [07 – Agent loop từ con số 0](07-agent-loop-from-scratch/) | 4 | ~60′ | < $0.02 | Chỉ gọi API | 2.1.1–2.1.3, 2.1.5, 2.1.6, 1.6.2 |
| [08 – Strands Agents, MCP & AgentCore](08-strands-mcp-agentcore/) | 5 | ~75′ (+30′ AgentCore) | < $0.03 (+ vài cent) | Local; AgentCore Runtime tuỳ chọn | 2.1.1, 2.1.4, 2.1.6, 2.1.7, 2.5.5 |
| [09 – Tối ưu chi phí & hiệu năng](09-cost-performance/) | 6 | ~75′ | < $0.05 | Chỉ gọi API | 4.1.1–4.1.4, 4.2.1, 4.2.3, 2.4.3 |
| [10 – SageMaker JumpStart](10-sagemaker-jumpstart/) *(tuỳ chọn)* | 6 | ~45–60′ | **GPU ~$1+/giờ** | Console | 1.2.4, 2.2.1–2.2.3 |
| [11 – API serverless + đổi model bằng AppConfig](11-serverless-api-appconfig/) | 7 | ~60′ | < $0.05 | CloudFormation | 1.2.2, 2.3.2, 2.4.1, 2.4.3, 2.5.1 |
| [12 – Step Functions prompt chaining](12-stepfunctions-prompt-chaining/) | 7 | ~60′ | < $0.02 | CloudFormation | 1.2.3, 1.6.6, 2.1.2, 2.1.3, 2.4.3 |
| [13 – Observability & evaluation](13-observability-evaluation/) | 8 | ~75′ | < $0.10 | API + log group + IAM role | 4.3, 5.1.1–5.1.6, 2.5.6 |
| [14 – Capstone: thiết kế (và dựng) AnyChat](14-capstone/) | 9–10 | 2–3h (+3–4h nếu dựng) | $0 (< $1 nếu dựng) | Tài liệu thiết kế; dựng tuỳ chọn | Cả 5 domain |

Tổng chi phí cả bộ lab (trừ Lab 10, và nếu Lab 02 dùng S3 Vectors) dưới **$1**, **với điều kiện chạy cleanup sau mỗi lab**.

## Thiết lập một lần

1. **Tài khoản AWS**: nên dùng một tài khoản riêng để học (sandbox), không dùng tài khoản production của công ty. Region mặc định của lab là `us-east-1`.
2. **Credentials**: `aws configure` (IAM user) hoặc `aws sso login` (IAM Identity Center). Kiểm tra bằng `aws sts get-caller-identity`.
3. **Môi trường Python** (≥ 3.10), từ gốc repo:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r labs/requirements.txt
   ```
4. **Billing alarm / budget**: Lab 00 hướng dẫn tạo. Làm trước mọi lab khác.
5. **Chạy kiểm tra**: `python labs/00-setup-converse/check_setup.py`.

## Quy ước

- Chạy mọi lệnh **từ gốc repo**, ví dụ `python labs/01-rag-from-scratch/ask.py "..."`.
- **Model** lấy từ [`common/config.py`](common/config.py), mặc định họ Amazon Nova (rẻ, không cần form use case). Đổi bằng biến môi trường, không sửa code:
  ```bash
  export LAB_MODEL_ID=us.amazon.nova-pro-v1:0
  python labs/00-setup-converse/list_models.py   # xem model đang dùng được trong tài khoản
  ```
- **Dữ liệu mẫu** trong [`data/`](data/): 6 tài liệu chính sách/FAQ tiếng Anh của công ty giả định AnyCompany (kèm `.metadata.json` theo định dạng của Bedrock Knowledge Bases), `golden-qa.jsonl` (12 câu hỏi có đáp án chuẩn) và `support-tickets.jsonl` (ticket có PII giả, nội dung độc hại, prompt injection). Dữ liệu bằng tiếng Anh vì đề thi bằng tiếng Anh và Comprehend PII không hỗ trợ tiếng Việt.
- **Tài nguyên** do lab tạo có tên bắt đầu bằng `aipc01-` và tag `Project=aipc01-labs`. ID được lưu ở `<lab>/.state.json`, kết quả ở `<lab>/out/` (cả hai không được commit).
- **Lỗi AWS** được dịch sang lời gợi ý tiếng Việt (`common/lab_utils.py`). Vẫn bí thì dán lỗi vào Claude Code: skill `aip-c01-coach` sẽ giúp debug.

## ⚠️ Dọn dẹp

- Lab nào tạo tài nguyên đều có `cleanup.py` (hoặc mục **Dọn dẹp** trong README). Chạy ngay khi xong lab: `python labs/NN-.../cleanup.py` (thêm `--yes` để bỏ bước xác nhận).
- Cuối mỗi tuần, liệt kê những gì còn sót (script chỉ đọc, không xoá gì):
  ```bash
  bash labs/tools/check_costly_resources.sh
  ```
- **Không bao giờ** mua Provisioned Throughput cho lab.

## Trạng thái kiểm thử

Code đã được kiểm tra **offline**: tham số của mọi lời gọi AWS được đối chiếu với model của botocore, CloudFormation template qua `cfn-lint`, MCP server và agent Strands chạy local với phản hồi giả lập. Code **chưa chạy trên tài khoản AWS thật**. Những điểm chỉ kiểm chứng được khi chạy thật đều được đánh dấu "(kiểm tra docs)" trong README của từng lab. Đáng chú ý:

- Model mặc định (`us.amazon.nova-*-v1:0`) có thể đã thành legacy → dùng `list_models.py` rồi đổi `LAB_MODEL_ID`.
- Model có hỗ trợ `toolChoice` ép một tool cụ thể và prompt caching (`cachePoint`) không: script tự lùi về chế độ khác nếu bị từ chối.
- Rerank model và hybrid search native của S3 Vectors có ở Region của bạn chưa (`LAB_RERANK_REGION`).
- Lab 08: AgentCore CLI đang chuyển từ starter toolkit (pip) sang CLI npm `@aws/agentcore`. README ghi cả hai cách.
- Lab 12: Step Functions gọi trực tiếp foundation model `amazon.nova-lite-v1:0` / `nova-micro` ở Region của stack (không qua inference profile).
