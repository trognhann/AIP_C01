# Khi nào dùng gì – cheat sheet AIP-C01

Tổng hợp từ exam guide và kiến thức chung về AWS. AWS thay đổi nhanh: nếu mâu thuẫn với AWS docs hoặc khoá học, tin docs. Dòng có **(kiểm tra docs)** là chi tiết dễ thay đổi; đừng dựng câu quiz dựa trên chúng.

## Mục lục
0. Đọc đề: từ khoá → hướng đáp án
1. Chọn cách tuỳ biến model
2. Gọi model trên Bedrock
3. RAG & Knowledge Bases
4. Prompt engineering & quản lý prompt
5. Agentic AI
6. Triển khai model
7. Tích hợp & resilience
8. An toàn: Guardrails & các lớp bảo vệ
9. Bảo mật dữ liệu & governance
10. Tối ưu chi phí & hiệu năng
11. Monitoring & troubleshooting
12. Evaluation
13. Dịch vụ AI dễ nhầm nhau

---

## 0. Đọc đề: từ khoá → hướng đáp án

| Từ khoá trong đề | Thường nghiêng về |
|---|---|
| LEAST operational overhead / fully managed | Dịch vụ managed có sẵn tính năng (Bedrock Knowledge Bases, Guardrails, AgentCore, Prompt Management) thay vì tự dựng trên EC2/ECS/Lambda |
| MOST cost-effective | Model nhỏ hơn mà vẫn đủ tốt; batch inference cho việc không cần real-time; prompt caching / semantic caching; giảm token; S3 Vectors cho kho vector lớn ít truy vấn; on-demand thay vì Provisioned Throughput khi tải thấp hoặc thất thường |
| LOWEST latency / real-time | Streaming response; model nhỏ hoặc latency-optimized; caching; Provisioned Throughput khi tải cao ổn định; chạy song song thay vì tuần tự |
| without code changes / switch models dynamically | AWS AppConfig, Bedrock Prompt Management (versions), inference profile, cấu hình nằm ngoài code |
| hallucination / grounded / cite sources | RAG với Knowledge Bases, Guardrails contextual grounding check, trả về citations, hạ temperature, reranking, sửa chunking |
| PII / sensitive data | Guardrails sensitive information filter (block hoặc mask) cho input/output của model; Comprehend PII trong pipeline text; Macie cho dữ liệu đang nằm trong S3; mask trước khi ingest |
| traffic must not traverse the internet | VPC interface endpoint (AWS PrivateLink) cho Bedrock / SageMaker |
| audit who called what | CloudTrail. Còn nội dung prompt/response → Bedrock Model Invocation Logging |
| ThrottlingException / quota | SDK retry exponential backoff + jitter; SQS làm buffer; Cross-Region Inference; xin tăng quota; Provisioned Throughput |
| human approval / review | Step Functions `.waitForTaskToken`; Amazon Augmented AI (A2I); Bedrock Agents user confirmation / return of control |
| data residency / on-premises | Chọn đúng Region; inference profile theo vùng địa lý; AWS Outposts (on-prem); AWS Wavelength (edge 5G) |
| decoupled / event-driven | EventBridge, SQS, SNS |

Mẹo loại trừ: đáp án nào dựa vào dịch vụ **ngoài phạm vi** (Redshift, AWS Budgets, Direct Connect, Forecast…) thì nhiều khả năng là nhiễu (xem exam-guide.md mục 9).

## 1. Chọn cách tuỳ biến model

Thứ tự tăng dần về chi phí và công sức: prompt engineering → RAG → fine-tuning → continued pre-training.

| Nhu cầu | Chọn |
|---|---|
| Dữ liệu riêng, thay đổi thường xuyên, cần trích nguồn | RAG (Bedrock Knowledge Bases) |
| Đổi giọng văn, định dạng, hành vi cho một tác vụ; có dữ liệu có nhãn (prompt–completion) | Fine-tuning; LoRA/adapters để rẻ hơn |
| Làm model quen một domain (thuật ngữ y khoa, pháp lý) bằng nhiều dữ liệu không nhãn | Continued pre-training |
| Muốn model nhỏ, rẻ, nhanh mà gần chất lượng model lớn cho một use case hẹp | Model distillation |
| Có model open-weight đã tự fine-tune | Bedrock Custom Model Import hoặc SageMaker AI endpoint |

Bẫy: fine-tuning **không** phải cách để model biết dữ liệu cập nhật hằng ngày → dùng RAG.

## 2. Gọi model trên Bedrock

- **InvokeModel**: request body theo định dạng riêng của từng model.
- **Converse API**: một interface chung cho mọi model (multi-turn, system prompt, tool use, guardrail, tài liệu/ảnh) → đổi model dễ, ít sửa code.
- Streaming: `InvokeModelWithResponseStream` / `ConverseStream`.

| Kiểu inference | Khi nào |
|---|---|
| On-demand | Trả theo token, không cam kết. Tải thấp hoặc thất thường. Có quota nên có thể bị throttle |
| Batch inference | Job bất đồng bộ, input/output trên S3, rẻ hơn on-demand (khoảng 50% với model hỗ trợ — kiểm tra docs). Việc không cần real-time: tóm tắt hàng loạt, phân loại tài liệu ban đêm |
| Provisioned Throughput | Mua model unit theo giờ, có cam kết. Throughput ổn định cho tải cao đều. Thường cần cho model custom (kiểm tra docs với từng model) |
| Cross-Region Inference (inference profile) | Tự phân tán request sang Region khác trong cùng vùng địa lý → throughput cao hơn, chịu lỗi tốt hơn |
| Application inference profile | Gắn tag để theo dõi chi phí/usage theo ứng dụng hoặc team |
| Intelligent Prompt Routing | Bedrock tự chọn giữa các model cùng họ theo độ khó của prompt → giảm chi phí |
| Prompt caching | Cache phần prefix lặp lại (system prompt dài, tài liệu dài) → giảm chi phí và latency |

Tham số suy luận:
- `temperature`: thấp → ổn định, đúng sự thật; cao → sáng tạo.
- `top_p` / `top_k`: giới hạn tập token được lấy mẫu.
- `maxTokens`: chặn độ dài output → kiểm soát chi phí và latency.
- `stopSequences`: dừng khi gặp chuỗi nhất định.

Output có cấu trúc: định nghĩa JSON schema (qua tool use), hạ temperature, validate bằng Lambda và retry nếu sai schema.

## 3. RAG & Knowledge Bases

```
INGEST: nguồn (S3, web crawler, Confluence, SharePoint, Salesforce…)
        → parse → chunk → embed → vector store (+ metadata)
QUERY:  câu hỏi → (query reformulation / decomposition) → embed
        → vector search (+ metadata filter, hybrid) → rerank
        → prompt + context → FM → câu trả lời + citations
```

- **Retrieve** (chỉ lấy chunk, bạn tự gọi model) vs **RetrieveAndGenerate** (managed trọn gói).
- **Sync**: `StartIngestionJob` chỉ xử lý tài liệu thay đổi (incremental). Tự động hoá: EventBridge schedule hoặc S3 event → Lambda gọi ingestion job.

| Chunking | Khi nào |
|---|---|
| Fixed-size (+ overlap) | Đơn giản, tài liệu đồng nhất |
| Hierarchical (parent/child) | Tìm chính xác bằng chunk con nhỏ, trả về chunk cha lớn để đủ ngữ cảnh. Tài liệu dài, có cấu trúc |
| Semantic | Cắt theo ý nghĩa (dùng FM) → chất lượng tốt hơn, tốn chi phí ingest hơn |
| No chunking | Tài liệu đã chia sẵn (mỗi file một FAQ) |
| Custom (Lambda) | Logic riêng |

- **Parsing**: tài liệu có bảng, biểu đồ, hình → dùng FM parser hoặc Bedrock Data Automation parser thay vì parser mặc định.
- **Embedding**: Titan Text Embeddings V2 cho chọn số chiều (256/512/1024). Ít chiều → rẻ và nhanh hơn, độ chính xác giảm nhẹ. Đổi embedding model ⇒ phải embed lại toàn bộ (vector không tương thích).
- **Metadata filtering** (file `.metadata.json` đi kèm tài liệu trong S3): lọc theo phòng ban, ngày, tenant, quyền → chính xác hơn, hỗ trợ multi-tenant.
- **Hybrid search** (keyword + semantic): tốt khi truy vấn chứa mã sản phẩm, tên riêng, thuật ngữ chính xác.
- **Reranker** (Bedrock rerank models): xếp lại top-K để chunk liên quan nhất lên đầu.
- **Query decomposition**: tách câu hỏi phức tạp thành nhiều câu con.

| Vector store | Khi nào |
|---|---|
| OpenSearch Service / Serverless | Quy mô lớn, hybrid search, tuỳ chỉnh nhiều (k-NN, neural plugin, sharding). Serverless: không quản cluster nhưng có chi phí nền tối thiểu |
| Aurora PostgreSQL + pgvector | Đã dùng PostgreSQL; cần SQL quan hệ + vector trong cùng DB |
| Amazon S3 Vectors | Rất nhiều vector, truy vấn không thường xuyên, ưu tiên chi phí thấp; latency cao hơn OpenSearch |
| Neptune Analytics | GraphRAG – khai thác quan hệ giữa các thực thể |
| DynamoDB | Metadata, lịch sử hội thoại, session state (không phải công cụ vector search chính) |
| ElastiCache | Cache / semantic cache, latency rất thấp |
| Amazon Kendra | Enterprise search managed, nhiều connector, tôn trọng ACL; dùng làm retriever |
| Amazon Q Business | Trợ lý doanh nghiệp đóng gói sẵn, gần như không cần code |

## 4. Prompt engineering & quản lý prompt

- Kỹ thuật: zero-shot, few-shot, chain-of-thought, role/system prompt, chỉ định định dạng output, tách instruction khỏi dữ liệu (delimiter / XML tag) để chống prompt injection.
- **Bedrock Prompt Management**: template có biến, version, variant (A/B), tái sử dụng giữa ứng dụng.
- **Bedrock Prompt Flows**: workflow nhiều bước low-code (prompt node, knowledge base node, Lambda node, condition, iterator…).
- Governance: lưu template tập trung (Prompt Management/S3), CloudTrail theo dõi thay đổi, regression test trước khi đổi version.

## 5. Agentic AI

| Công cụ | Khi nào |
|---|---|
| Bedrock Agents (classic) | Agent managed: action group (OpenAPI schema hoặc function details + Lambda, hoặc return of control), gắn Knowledge Base, session memory, trace, multi-agent collaboration (supervisor). Khoá học ghi chú đang bị deprecate → AgentCore, nhưng vẫn có thể xuất hiện trong đề |
| Amazon Bedrock AgentCore | Chạy agent của bất kỳ framework nào ở production: Runtime (serverless, cô lập session), Memory (ngắn/dài hạn), Gateway (biến API/Lambda thành tool MCP), Identity (xác thực inbound/outbound), Code Interpreter, Browser, Observability, Policy, Evaluations |
| Strands Agents | SDK open-source để viết agent bằng code (model-driven); chạy trên AgentCore, Lambda, ECS… |
| AWS Agent Squad | Điều phối nhiều agent chuyên biệt; classifier định tuyến câu hỏi đến agent phù hợp |
| Step Functions | Workflow xác định: prompt chaining, ReAct có kiểm soát, giới hạn số vòng, retry/catch, human approval, circuit breaker |
| MCP | Chuẩn giao tiếp agent ↔ tool. MCP server nhẹ, stateless → Lambda. Phức tạp, stateful, chạy lâu → ECS/Fargate |

Rào chắn cho agent: giới hạn số vòng lặp và timeout, IAM least privilege cho từng tool, human-in-the-loop cho hành động rủi ro, Guardrails, trace để audit.

## 6. Triển khai model

| Lựa chọn | Khi nào |
|---|---|
| Amazon Bedrock | Model có sẵn qua API serverless, không quản hạ tầng |
| SageMaker real-time endpoint | Tự host model (open-weight / fine-tuned), cần GPU, latency thấp, toàn quyền chọn instance |
| SageMaker serverless inference | Tải gián đoạn, chấp nhận cold start; không có GPU → không hợp LLM lớn |
| SageMaker asynchronous inference | Payload lớn, xử lý lâu, có thể scale về 0 |
| SageMaker batch transform | Suy luận offline trên cả dataset |

- **Deployment guardrails**: blue/green (all-at-once / canary / linear) + auto-rollback theo CloudWatch alarm; shadow testing.
- **Model Registry**: version + trạng thái approval → kích hoạt CI/CD. **JumpStart**: model dựng sẵn. **Neo**: tối ưu cho edge. **Inference components**: nhiều model trên một endpoint.
- **Model cascading**: model nhỏ trả lời câu thường gặp, chỉ chuyển sang model lớn khi cần.

## 7. Tích hợp & resilience

- **API Gateway**: timeout tích hợp REST mặc định 29 giây → LLM chậm cần streaming (WebSocket API hoặc response streaming — kiểm tra docs) hoặc xử lý bất đồng bộ (SQS + polling/callback). Có throttling, usage plan, request validation.
- **Lambda**: tối đa 15 phút; response streaming qua function URL.
- **Bất đồng bộ & tách rời**: SQS (buffer, hấp thụ throttling), SNS (fan-out), EventBridge (event-driven, lịch chạy).
- **Resilience**: exponential backoff + jitter; circuit breaker (Step Functions); fallback sang model hoặc Region khác; graceful degradation (trả lời từ cache, thông báo thân thiện).
- **Chọn model động**: AppConfig (feature flag, config có validator, triển khai dần + rollback).
- **CI/CD**: CodePipeline + CodeBuild (test, security scan, evaluation) + CodeDeploy.
- **AppSync**: GraphQL real-time (subscription). **Amplify**: dựng frontend nhanh.
- **Step Functions**: Standard (chạy lâu, exactly-once, có audit) vs Express (khối lượng lớn, ngắn).

## 8. An toàn: Guardrails & các lớp bảo vệ

| Guardrails policy | Tác dụng |
|---|---|
| Content filters | Hate, insults, sexual, violence, misconduct, prompt attack; chỉnh độ mạnh; có cho ảnh |
| Denied topics | Chặn chủ đề cụ thể (vd. tư vấn đầu tư) |
| Word filters | Từ cấm, profanity |
| Sensitive information filters | PII (block hoặc mask) + regex tuỳ chỉnh |
| Contextual grounding check | Chấm mức bám nguồn (grounding) và liên quan (relevance) → giảm hallucination trong RAG |
| Automated Reasoning checks | Kiểm tra logic câu trả lời theo một policy đã chuẩn hoá (vd. chính sách nghỉ phép) |

- Áp cho cả input và output. **ApplyGuardrail API** dùng guardrail độc lập, kể cả với model ngoài Bedrock.
- Prompt attack filter áp cho input của người dùng → dùng input tags để đánh dấu phần nào là nội dung người dùng.
- Bắt buộc dùng guardrail: IAM condition key `bedrock:GuardrailIdentifier` (kiểm tra docs).
- **Defense in depth**: Comprehend lọc trước → Guardrails → Lambda kiểm tra sau → API Gateway/WAF.
- **Comprehend**: PII, toxicity, prompt safety classification, entity, custom classification (intent). **Macie**: quét PII trong S3.

## 9. Bảo mật dữ liệu & governance

- Bedrock không dùng prompt/response của bạn để train model gốc và không chia sẻ với nhà cung cấp model. Dùng KMS customer managed key cho custom model, Knowledge Base…
- Mạng: VPC interface endpoint (PrivateLink) cho Bedrock và SageMaker.
- Danh tính: IAM least privilege, giới hạn model được gọi bằng ARN; Lake Formation cho quyền chi tiết trên data lake; Cognito cho người dùng ứng dụng; IAM Identity Center cho nhân viên; Secrets Manager cho API key.
- Audit & lineage: CloudTrail (API call), Model Invocation Logging (nội dung), Glue Data Catalog & lineage, SageMaker Model Cards, ML Lineage Tracking, tag nguồn dữ liệu.
- Retention: S3 Lifecycle. Mã hoá: SSE-KMS.

## 10. Tối ưu chi phí & hiệu năng

- **Token**: prompt gọn, tóm tắt hoặc cắt lịch sử hội thoại (sliding window), giới hạn `maxTokens`, chỉ đưa top-K chunk thật sự liên quan.
- **Caching**: prompt caching (prefix); semantic cache (embed câu hỏi → tìm câu tương tự trong ElastiCache/OpenSearch); exact-match cache (hash request → DynamoDB/ElastiCache); CloudFront cho nội dung tĩnh.
- **Phân tầng model**: model nhỏ cho câu dễ, model lớn cho câu khó (router tự viết hoặc Intelligent Prompt Routing).
- **Throughput**: batch inference, song song hoá, Cross-Region Inference, Provisioned Throughput khi tải cao ổn định.
- **Latency**: streaming, latency-optimized inference (một số model — kiểm tra docs), pre-compute cho câu hỏi đoán trước.

## 11. Monitoring & troubleshooting

- **CloudWatch metrics của Bedrock**: Invocations, InvocationLatency, InputTokenCount / OutputTokenCount, InvocationThrottles, lỗi client/server. Anomaly detection cho token burst. Dashboard.
- **Model Invocation Logging**: tắt mặc định, phải bật. Ghi prompt/response vào CloudWatch Logs và/hoặc S3 → phân tích bằng Logs Insights.
- **X-Ray**: trace API Gateway → Lambda → Bedrock. Agent trace / AgentCore Observability cho reasoning của agent.
- **Chi phí**: Cost Explorer, Cost Anomaly Detection, tag + application inference profile.

| Triệu chứng | Nguyên nhân hay gặp → cách sửa |
|---|---|
| Câu trả lời thiếu ngữ cảnh hoặc sai | Chunk quá nhỏ, top-K thấp, embedding kém, thiếu metadata filter → chỉnh chunking, hybrid search, rerank |
| Lỗi vượt context window / quá số token | Prompt + context quá dài → giảm top-K, tóm tắt lịch sử, chunk nhỏ hơn |
| Model bịa | Thiếu grounding → RAG, contextual grounding check, hạ temperature, yêu cầu trích nguồn |
| ThrottlingException | Xem mục 0 |
| Kết quả dao động giữa các lần chạy | Temperature cao, prompt mơ hồ → chỉnh tham số, dùng prompt template có version |
| Retrieval kém dần theo thời gian | Dữ liệu chưa sync, drift → lịch ingestion, giám sát chất lượng retrieval |
| API Gateway trả 504 | LLM chạy quá timeout tích hợp → streaming hoặc xử lý bất đồng bộ |

## 12. Evaluation

- **Bedrock Evaluations**: automatic (metric có sẵn như accuracy, robustness, toxicity); human (team của bạn hoặc AWS-managed); LLM-as-a-judge (correctness, completeness, faithfulness, harmfulness…); RAG evaluation cho Knowledge Bases (retrieve-only: context relevance/coverage; retrieve-and-generate: correctness, faithfulness…).
- **Metric cổ điển**: ROUGE (tóm tắt, recall n-gram), BLEU (dịch máy, precision n-gram), BERTScore (tương đồng ngữ nghĩa bằng embedding), perplexity.
- **Quy trình**: golden dataset → regression test mỗi lần đổi prompt/model → quality gate trong CI/CD → A/B hoặc canary → feedback người dùng (thumbs up/down qua API Gateway → DynamoDB).
- **Agent**: task completion rate, độ chính xác khi gọi tool, AgentCore Evaluations.
- **SageMaker Clarify**: bias và đánh giá FM. **Model Monitor**: drift.

## 13. Dịch vụ AI dễ nhầm nhau

| Dịch vụ | Dùng cho |
|---|---|
| Textract | OCR form, bảng từ tài liệu scan |
| Bedrock Data Automation | Trích xuất có cấu trúc từ tài liệu, ảnh, audio, video bằng GenAI (blueprint) |
| Transcribe | Speech-to-text (có PII redaction, custom vocabulary) |
| Comprehend | NLP: entity, sentiment, PII, toxicity, phân loại |
| Rekognition | Phân tích ảnh/video (moderation, label, khuôn mặt) |
| Lex | Chatbot giọng nói/văn bản theo intent (kết hợp Connect cho contact center) |
| Kendra | Enterprise search |
| Q Business / Amazon Quick | Trợ lý doanh nghiệp / không gian làm việc agentic managed |
| Q Developer / Kiro | Hỗ trợ lập trình |
| SageMaker Ground Truth / A2I | Gán nhãn dữ liệu / human review cho kết quả model |
