# Lab 13 – Observability & evaluation

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 8 | ~75 phút | < $0.10 cho vài lần chạy (mỗi lần eval ≈ 12 lời gọi Nova Lite + 12 lời gọi Nova Pro làm judge; CloudWatch Logs vài KB) | Gọi API + CloudWatch Logs + IAM role (tạo bằng script) |

**Exam tasks:** 4.3.1, 4.3.2, 4.3.3, 4.3.6, 2.5.6, 3.3.2, 5.1.1, 5.1.2, 5.1.4, 5.1.5, 5.1.6

**Học trước:** Section 8 – "Evaluation Techniques for Foundation Models", "Evaluating LLM's with ROUGE, BLEU, and BERT scores", "Amazon Bedrock Model Evaluations", "Deployment Validation Systems", "CloudWatch Logs", "CloudWatch and GenAI Monitoring", "AWS CloudTrail", "Clarification on CloudTrail + Bedrock" · Section 2 – "Evaluating RAG Performance"
roadmap.sh: [LLM Evaluations](https://roadmap.sh/ai-engineer/llm-evaluations@FJ3ZwbTdiFyebrFi96tnz) · [Deterministic Evals](https://roadmap.sh/ai-engineer/deterministic-evals@kSDTJK74Tq0KHBfIawJuT) · [Model-Based Evals](https://roadmap.sh/ai-engineer/model-based-evals@LJ6_U5lOdc0uRngutj7Ro) · [Regression Testing](https://roadmap.sh/ai-engineer/regression-testing@Bkzi3QyzKyHxcHE7sodRZ) · [LLM-as-Judge](https://roadmap.sh/prompt-engineering/llm-as-judge@KbudsXFeMu72RCblJ8SIe) · [Building Eval Sets](https://roadmap.sh/prompt-engineering/building-eval-sets@qmdlkbTNajQz-9q5WWU2y) · [LLM Observability](https://roadmap.sh/ai-engineer/llm-observability@1bBgMVISENC-XBwuZFlUk) · [Cost & Latency Monitoring](https://roadmap.sh/ai-engineer/costlatency-monitoring@CG3XTMPug98s-EP0_rn1Y)

```
golden-qa.jsonl (12 câu, có 1 câu "không có trong tài liệu")
      │
      ▼
retrieve top-k (Titan 512 chiều) ──▶ model sinh câu trả lời ──▶ judge (Nova Pro, tool use → JSON điểm)
      │                                   │                              │
 retrieval hit                      overlap F1 (xác định)        correctness, faithfulness (1–5)
      └──────────────────────────────┬────┴──────────────────────────────┘
                                summary-latest.json ──▶ quality_gate.py ──▶ exit 0 / 1 (CI/CD)

Mọi lời gọi model ──▶ CloudWatch metrics AWS/Bedrock (luôn có)
                  └─▶ Model Invocation Logging → log group aipc01-bedrock-invocations (phải bật)
```

## Mục tiêu
- Bật Bedrock Model Invocation Logging và hiểu nó khác CloudWatch metrics và CloudTrail thế nào.
- Đánh giá một ứng dụng RAG bằng golden dataset, kết hợp metric xác định (retrieval hit, overlap F1) với LLM-as-a-judge.
- Dựng một quality gate kiểu CI/CD và thấy nó chặn một thay đổi prompt làm chất lượng tụt.
- Đọc metrics và log để trả lời "tốn bao nhiêu, chậm ở đâu, ai gọi, prompt nào gây lỗi".

## Chuẩn bị
- Đã làm Lab 00; tài khoản gọi được Titan Text Embeddings V2, Nova Lite, Nova Micro và Nova Pro (judge).
- Quyền: Bedrock (cả `bedrock:PutModelInvocationLoggingConfiguration`), CloudWatch, CloudWatch Logs, IAM (tạo role).
- **Lưu ý:** invocation logging là thiết lập của cả tài khoản + Region. Nếu tài khoản đã có cấu hình logging (vd. do công ty bạn đặt), script sẽ dừng thay vì ghi đè; chỉ dùng `--force` trên tài khoản lab của riêng bạn. Khi đó cấu hình cũ được lưu lại và `cleanup.py` khôi phục nó.

## Các bước

### Bước 1 – Bật Model Invocation Logging
```bash
python labs/13-observability-evaluation/enable_invocation_logging.py
```
Script tạo log group `aipc01-bedrock-invocations` (retention 7 ngày), IAM role mà dịch vụ Bedrock assume để ghi log (có điều kiện `aws:SourceAccount` chống confused deputy), rồi gửi 3 request mẫu.

❓ Vì sao tính năng này mặc định tắt? Bật lên thì phải lo thêm những gì (PII trong prompt, ai được đọc log, giữ bao lâu)?

### Bước 2 – Chạy đánh giá với prompt "grounded"
```bash
python labs/13-observability-evaluation/eval_llm_judge.py
```
Mỗi dòng in: retrieval hit, correctness (C), faithfulness (F), overlap F1 và đầu câu trả lời. Kết quả chi tiết nằm trong `labs/13-observability-evaluation/out/`.

❓ Tìm một câu có F1 thấp nhưng judge cho điểm cao. Vì sao hai metric bất đồng? Khi nào nên tin metric xác định, khi nào cần judge?

### Bước 3 – Quality gate
```bash
python labs/13-observability-evaluation/quality_gate.py; echo "exit code = $?"
```
Gate kiểm tra điểm trung bình, retrieval hit rate và **số lỗi nghiêm trọng** (câu có correctness hoặc faithfulness ≤ 2).

❓ Trong CodePipeline, bước này nằm ở đâu: trước hay sau khi deploy lên môi trường thật?

### Bước 4 – Regression: đổi prompt và xem gate chặn lại
```bash
python labs/13-observability-evaluation/eval_llm_judge.py --variant loose
python labs/13-observability-evaluation/quality_gate.py; echo "exit code = $?"
```
Prompt "loose" cho phép model trả lời bằng kiến thức riêng. Hãy xem câu `q12` (chính sách làm việc từ nước ngoài, **không có** trong tài liệu): model rất dễ bịa ra một câu trả lời nghe hợp lý.

Một câu bịa trong 12 câu chỉ kéo điểm trung bình xuống chút ít, vẫn có thể qua ngưỡng trung bình. Gate bắt được lỗi nhờ chỉ số `severe_failures`.

❓ Vì sao chỉ nhìn trung bình là nguy hiểm với ứng dụng GenAI? Một câu trả lời bịa về chính sách công ty gây hại thế nào?

### Bước 5 – So sánh model: chất lượng vs chi phí vs độ trễ
```bash
python labs/13-observability-evaluation/eval_llm_judge.py --model us.amazon.nova-micro-v1:0
```
So sánh `mean_correctness`, `avg_latency_ms`, `approx_cost_usd` với lần chạy ở bước 2 (các file `summary-*.json` trong `out/`).

❓ Nếu Nova Micro qua được gate, có lý do gì để vẫn dùng Nova Lite?

### Bước 6 – CloudWatch metrics
Đợi ~5 phút sau các lần chạy rồi:
```bash
python labs/13-observability-evaluation/metrics.py --hours 3
```
Xem Invocations, InputTokenCount, OutputTokenCount, InvocationLatency, throttles, lỗi 4xx/5xx theo từng ModelId.

❓ Bạn sẽ đặt CloudWatch alarm trên metric nào để phát hiện (a) chi phí tăng đột biến, (b) người dùng bị lỗi do giới hạn tốc độ?

### Bước 7 – Logs Insights trên invocation logs
```bash
python labs/13-observability-evaluation/logs_insights.py --search password
```
Script in một log event mẫu (để bạn tự đối chiếu tên field), rồi chạy truy vấn: token theo model, ai đang gọi model, 10 lời gọi gần nhất, và tìm các prompt chứa một từ khoá.

❓ Một nhân viên báo "chatbot trả lời sai chính sách mật khẩu hôm qua". Bạn dùng CloudTrail, metrics hay invocation logs để điều tra? Vì sao?

### Bước 8 (tuỳ chọn) – Amazon Bedrock Evaluations
```bash
python labs/13-observability-evaluation/export_bedrock_eval_dataset.py --with-responses
```
File `out/bedrock-eval-dataset.jsonl` dùng cho job **LLM-as-a-judge** trong console Bedrock → Evaluations (chế độ "bring your own inference responses" để chấm câu trả lời của chính ứng dụng RAG). Upload lên một S3 bucket tên `aipc01-…`. Định dạng dataset có thể thay đổi — kiểm tra docs trước khi tạo job. So sánh metric Bedrock tính với điểm của `eval_llm_judge.py`.

❓ Khi nào dùng Bedrock Evaluations managed thay vì script tự viết?

## Thử thách mở rộng
- **Judge khác họ model:** chạy với `--judge-model <model Claude/Llama mà bạn có>` để giảm thiên lệch "tự chấm cho mình". Điểm thay đổi thế nào?
- **Human spot-check:** đọc 5 dòng trong file `eval-*.jsonl` và tự chấm. Bạn đồng ý với judge bao nhiêu phần trăm?
- **Alarm:** tạo CloudWatch alarm dùng anomaly detection trên `OutputTokenCount`, và alarm `InvocationThrottles > 0`.
- **CI/CD:** đặt eval + gate vào một CodeBuild project:
  ```yaml
  version: 0.2
  phases:
    install:
      commands: [pip install -r labs/requirements.txt]
    build:
      commands:
        - python labs/13-observability-evaluation/eval_llm_judge.py
        - python labs/13-observability-evaluation/quality_gate.py
  ```
- **RAG evaluation của Knowledge Base:** nếu còn Knowledge Base từ Lab 02, tạo job RAG evaluation (retrieve-only và retrieve-and-generate) trong Bedrock Evaluations.
- **Metric xác định mới:** thêm kiểm tra "câu trả lời có trích nguồn `[…md]` không" — rẻ, nhanh, không cần judge.

## Góc đề thi
- **"Automatically detect quality regressions or hallucinations before a new prompt/model reaches production"** → golden dataset + LLM-as-a-judge (hoặc Bedrock Evaluations) chạy trong CI/CD, quality gate làm pipeline dừng. Bước 4 đã cho thấy gate chặn prompt "loose".
- **"Troubleshoot why the assistant gave a specific wrong answer"** → Bedrock Model Invocation Logging (nội dung prompt/response) + CloudWatch Logs Insights. CloudTrail chỉ cho biết ai gọi API nào; metrics chỉ cho biết số lượng.
- **"Monitor token usage and detect cost spikes per model with least effort"** → CloudWatch metrics `InputTokenCount`/`OutputTokenCount` của namespace `AWS/Bedrock` + alarm anomaly detection; AWS Cost Anomaly Detection ở tầng hoá đơn.
- **"Evaluate open-ended answers at scale with minimal human effort"** → LLM-as-a-judge kèm human spot-check. ROUGE/BLEU chỉ đo trùng từ (hợp với tóm tắt/dịch có đáp án mẫu); BERTScore đo tương đồng ngữ nghĩa.
- **"Is the problem retrieval or generation?"** → đo riêng: metric retrieval (hit rate, context relevance) và metric generation (faithfulness, correctness). Trong lab, `retrieval_hit` tách bạch hai loại lỗi.

## Dọn dẹp ⚠️
```bash
python labs/13-observability-evaluation/cleanup.py
# thêm --purge-out nếu muốn xoá luôn kết quả eval trong out/
```
Script tắt invocation logging (hoặc khôi phục cấu hình cũ nếu bạn đã dùng `--force`), xoá log group `aipc01-bedrock-invocations` và IAM role `aipc01-bedrock-logging-role`. Nếu làm bước 8, xoá thêm S3 bucket `aipc01-…` đã tạo. Kiểm tra lại bằng `bash labs/tools/check_costly_resources.sh`.
