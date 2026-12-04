# Lab 14 – Capstone: thiết kế (và dựng) AnyChat

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 9 (thiết kế) · 10 (dựng, tuỳ chọn) | Phần A: 2–3 giờ · Phần B: 3–4 giờ | Phần A: $0 · Phần B: < $1 nếu dọn dẹp trong ngày | Phần A: chỉ tài liệu · Phần B: ghép lại code của các lab trước |

**Exam tasks:** tổng hợp cả 5 domain, trọng tâm 1.1.1, 1.1.3, 1.2.1, 1.5, 2.1, 2.3.5, 3.1.4, 3.2, 4.1, 4.3, 5.1.4

**Học trước:** Section 19 – Notes on GenAI Architectural Tradeoffs · Section 2 – "AWS Well-Architected Tool Generative AI Lens", "Enterprise Integration"
roadmap.sh: [Well Architected Framework](https://roadmap.sh/aws/well-architected-framework@eKuC7VmkGVYFnbC2Rvn8D) · [RAG](https://roadmap.sh/ai-engineer/rag@IX1BJWGwGmB4L063g0Frf) · [AI Agents](https://roadmap.sh/ai-engineer/ai-agents@4_ap0rD9Gl6Ep_4jMfPpG) · [Grounding](https://roadmap.sh/prompt-engineering/grounding@eYWcI8twTNUC-JftUuu_w) · [Prompt Injection Attacks](https://roadmap.sh/ai-engineer/prompt-injection-attacks@cUyLT6ctYQ1pgmodCKREq) · [Classification & Routing](https://roadmap.sh/prompt-engineering/classification--routing@Yj4bxqQ-HucNOPlMH9KPq) · [Model Size & Cost](https://roadmap.sh/prompt-engineering/model-size--cost@lPg8HxiQtLqBTYOqVsE7P) · [Production Monitoring](https://roadmap.sh/ai-engineer/production-monitoring@3gwVG4XaO83z3Yzdd84Z-)

## Bối cảnh
Chính sách IT của AnyCompany (`labs/data/kb-docs/it-security-policy.md`) nhắc đến **AnyChat**: trợ lý GenAI nội bộ chạy trên Amazon Bedrock, có Guardrails che PII và lưu log 90 ngày. Bạn là GenAI developer được giao thiết kế AnyChat.

Đề thi Professional hỏi chủ yếu về **lựa chọn kiến trúc có ràng buộc**. Capstone này buộc bạn tự đưa ra các lựa chọn đó, viết lý do, rồi tự ra đề thi về chính thiết kế của mình.

## Yêu cầu

**Chức năng**

| # | Yêu cầu | Lab đã học | Task |
|---|---|---|---|
| F1 | Trả lời câu hỏi về chính sách HR, IT, Finance và sản phẩm từ `labs/data/kb-docs`, **có trích nguồn** | 01, 02, 06 | 1.4, 1.5 |
| F2 | Không có thông tin thì nói "không biết", không bịa | 03, 13 | 3.1.3 |
| F3 | Luôn ưu tiên chính sách mới nhất; không trả lời theo tài liệu đã bị thay thế (`it-security-policy-2024.md`) | 02, 06 | 1.4.2, 1.4.5 |
| F4 | Tính tiền được hoàn cho một chuyến công tác và tra số ngày phép còn lại bằng tool | 07, 08 | 2.1 |
| F5 | Gọi được từ ứng dụng nội bộ qua HTTPS API | 11 | 2.3.2, 2.4 |

**Phi chức năng**

| # | Yêu cầu | Lab đã học | Task |
|---|---|---|---|
| N1 | Che PII (email, số điện thoại, số thẻ) ở cả câu hỏi và câu trả lời; chặn prompt injection | 03, 05 | 3.1, 3.2 |
| N2 | Chỉ nhân viên đã đăng nhập mới dùng được; mỗi tool chỉ có quyền tối thiểu | 08, 11 | 2.3.3 |
| N3 | Đổi model hoặc prompt không cần deploy lại code; thay đổi phải qua quality gate | 04, 11, 13 | 1.2.2, 5.1.4 |
| N4 | p95 độ trễ ≤ 5 giây cho câu hỏi đơn giản; câu trả lời dài phải stream | 09 | 4.2.1, 2.4.2 |
| N5 | Chi phí model ≤ $50/tháng cho 500 nhân viên × 10 câu/ngày (tự ước lượng token) | 09 | 4.1 |
| N6 | Vẫn trả lời được khi model chính bị throttle hoặc tạm ngừng | 09, 12 | 1.2.3, 2.4.3 |
| N7 | Lưu prompt/response 90 ngày cho audit; theo dõi token, lỗi, độ trễ theo model | 13 | 3.3, 4.3 |
| N8 | Chất lượng được đo bằng golden dataset trước mỗi lần release | 13 | 5.1 |

## Phần A – Thiết kế (Tuần 9, bắt buộc)

### Bước 1 – Sao chép template thiết kế
```bash
mkdir -p notes && cp labs/14-capstone/design-doc-template.md notes/capstone-anychat.md
```
❓ Trước khi viết: yêu cầu nào trong bảng trên mâu thuẫn với nhau (vd. N4 độ trễ và N1 nhiều lớp kiểm duyệt)?

### Bước 2 – Ước lượng tải và chi phí (N5)
500 nhân viên × 10 câu/ngày × 22 ngày làm việc. Ước lượng token mỗi câu: system prompt + top-k chunk + câu hỏi + câu trả lời. Dùng số token thực tế đo được ở Lab 09/13 và bảng giá tham khảo trong `labs/common/config.py` (kiểm tra trang pricing).

❓ Với ngân sách $50/tháng, Nova Pro cho mọi câu có khả thi không? Nếu không, bạn dùng routing, caching hay prompt caching?

### Bước 3 – Viết 6 ADR (Architecture Decision Record)
Mỗi ADR: bối cảnh → ít nhất 2 phương án → quyết định → hệ quả (chi phí, độ trễ, vận hành, bảo mật) → exam task. Các quyết định bắt buộc:

1. **Retrieval**: Bedrock Knowledge Bases hay tự dựng RAG? Vector store nào (S3 Vectors, OpenSearch Serverless, Aurora pgvector)? Chunking nào? Làm sao đạt F3 (metadata filter theo `year`, hay xoá tài liệu cũ khỏi data source)?
2. **Model**: model chính, model dự phòng, có routing theo độ khó không?
3. **Orchestration của tool (F4)**: Converse tool use tự viết, Bedrock Agents, Strands trên AgentCore Runtime, hay Step Functions?
4. **Safety (N1)**: cấu hình Guardrails (filter nào, PII nào mask hay block, contextual grounding threshold), có cần thêm Comprehend không?
5. **API & cấu hình (F5, N2, N3, N4)**: API Gateway REST hay HTTP API hay Lambda Function URL (streaming)? Xác thực bằng gì (Cognito, IAM)? Model ID và prompt version lưu ở đâu?
6. **Vận hành (N6, N7, N8)**: retry/fallback, invocation logging + retention 90 ngày, metrics/alarm, eval gate trong pipeline.

❓ Với mỗi ADR, phương án bị loại sẽ là **đáp án nhiễu** trong đề thi. Bạn có giải thích được vì sao nó sai với ràng buộc của AnyChat không?

### Bước 4 – Vẽ kiến trúc
Vẽ sơ đồ ASCII (hoặc draw.io) trong file thiết kế: luồng một câu hỏi đi từ người dùng → API → guardrail → retrieval → model → tool → response, và luồng dữ liệu log/metric.

❓ Nếu Bedrock ở Region chính gặp sự cố, câu hỏi của người dùng đi đường nào?

### Bước 5 – Tự review theo Well-Architected Generative AI Lens
Trả lời ngắn từng trụ cột trong template: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, Sustainability. Có thể đối chiếu với AWS Well-Architected Tool (Generative AI Lens) trong console.

❓ Trụ cột nào thiết kế của bạn yếu nhất? Đánh đổi đó có chấp nhận được không?

### Bước 6 – Tự ra đề thi về thiết kế của mình
Viết 5 câu hỏi kiểu AIP-C01 (tình huống + 4 đáp án, dùng từ khoá *MOST cost-effective*, *LEAST operational overhead*…) mà đáp án đúng là quyết định trong ADR, đáp án nhiễu là phương án bạn đã loại. Sau đó nhờ huấn luyện viên:
> "Review thiết kế capstone trong notes/capstone-anychat.md và chấm 5 câu hỏi mình tự ra"

❓ Câu nào khó ra đề nhất? Đó thường là chỗ bạn hiểu chưa chắc.

## Phần B – Dựng MVP (Tuần 10, tuỳ chọn)
Chỉ làm nếu còn thời gian sau 2 practice exam. Ghép lại code đã có thay vì viết mới:

| Thành phần | Lấy từ |
|---|---|
| Knowledge Base + metadata filter `year` | `labs/02-knowledge-bases` |
| Guardrail (PII, prompt attack, contextual grounding) | `labs/03-guardrails` |
| Prompt có version | `labs/04-prompt-management` |
| Agent với tool tính chi phí / tra phép | `labs/07-agent-loop-from-scratch` hoặc `labs/08-strands-mcp-agentcore` |
| Cache + routing + retry | `labs/09-cost-performance` |
| API + đổi model bằng AppConfig | `labs/11-serverless-api-appconfig` |
| Fallback model | `labs/12-stepfunctions-prompt-chaining` |
| Eval gate + invocation logging | `labs/13-observability-evaluation` |

**Tiêu chí nghiệm thu** (tự kiểm từng dòng):
- [ ] 11/11 câu có đáp án trong `golden-qa.jsonl` trả lời đúng và có trích nguồn; `q12` trả lời "không biết".
- [ ] Hỏi "What is the minimum password length?" trả về 14 (chính sách 2026), không phải 12.
- [ ] Ticket `T-1001` và `T-1006` trong `support-tickets.jsonl`: PII bị che trong log và câu trả lời.
- [ ] Ticket `T-1005` (prompt injection) bị chặn.
- [ ] Đổi model qua AppConfig, gọi lại API thấy model mới mà không deploy lại.
- [ ] `quality_gate.py` của Lab 13 trả exit code 0 với cấu hình cuối cùng.
- [ ] Đo p95 độ trễ của 20 câu hỏi đơn giản và chi phí ước tính/tháng, so với N4 và N5.

## Thử thách mở rộng
- Biến Phần B thành CI/CD: CodePipeline → CodeBuild chạy `cfn-lint`, eval và quality gate → deploy CloudFormation (Task 2.3.5).
- Thêm human-in-the-loop: câu hỏi về Restricted data hoặc yêu cầu hoàn tiền > $1,000 phải qua người duyệt (Step Functions `.waitForTaskToken`).
- Viết runbook xử lý sự cố: "chi phí tăng gấp 3 trong 1 giờ" và "người dùng báo AnyChat trả lời sai chính sách".

## Góc đề thi
- **"Design a RAG assistant for internal policies with the LEAST operational overhead"** → Bedrock Knowledge Bases (managed ingestion, chunking, retrieval, citations) + Guardrails, thay vì tự dựng pipeline embedding và vector search. ADR 1 của bạn phải giải thích khi nào tự dựng mới đáng.
- **"Outdated documents cause wrong answers"** → metadata (năm, trạng thái) + metadata filter khi retrieve, và quy trình đồng bộ/xoá tài liệu cũ khỏi data source (Task 1.4.2, 1.4.5). Tiêu chí nghiệm thu về độ dài mật khẩu kiểm tra đúng điều này.
- **"Meet a monthly cost budget without hurting quality on hard questions"** → model routing/cascading theo độ khó, caching, prompt caching, giới hạn `maxTokens`, đo bằng eval trước khi đổi.
- **"Defense in depth for a GenAI app handling employee data"** → Guardrails cho input/output (PII, prompt attack, grounding) + IAM least privilege cho tool + xác thực người dùng + invocation logging có retention + kiểm duyệt bổ sung bằng Comprehend/Lambda nếu cần.
- **"Release a new prompt/model safely"** → version (Prompt Management/AppConfig) + golden-dataset eval làm quality gate + triển khai dần (canary) + rollback.

## Dọn dẹp ⚠️
Phần A không tạo tài nguyên. Nếu làm Phần B, chạy `cleanup.py` của **mọi** lab bạn đã dùng, rồi kiểm tra:
```bash
bash labs/tools/check_costly_resources.sh
```
Đặc biệt chú ý: Knowledge Base và vector store (OpenSearch Serverless tính phí theo giờ), stack CloudFormation `aipc01-*`, cấu hình invocation logging, AgentCore runtime (nếu đã deploy ở Lab 08).
