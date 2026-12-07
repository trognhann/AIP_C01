# AIP-C01 Exam Guide (tóm tắt)

Nguồn: https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html (đọc ngày 2026-12-04). Nếu guide được cập nhật, guide thắng file này.

## Mục lục
1. Format thi
2. Ứng viên mục tiêu
3. Domain 1 – Foundation Model Integration, Data Management, and Compliance (31%)
4. Domain 2 – Implementation and Integration (26%)
5. Domain 3 – AI Safety, Security, and Governance (20%)
6. Domain 4 – Operational Efficiency and Optimization (12%)
7. Domain 5 – Testing, Validation, and Troubleshooting (11%)
8. Dịch vụ trong phạm vi
9. Dịch vụ ngoài phạm vi

## 1. Format thi
- 75 câu: 65 tính điểm + 10 không tính điểm (không biết câu nào). 180 phút.
- Multiple choice (1 đúng / 3 nhiễu) và multiple response (≥ 2 đúng trong ≥ 5 lựa chọn; phải chọn đủ mới có điểm).
- Bỏ trống = sai; đoán sai không bị trừ.
- Thang điểm 100–1000, **đậu ≥ 750**. Chấm bù trừ (không cần đậu từng domain).
- 300 USD. Pearson VUE (tại trung tâm hoặc online). Tiếng Anh, Nhật, Hàn, Trung giản thể.

## 2. Ứng viên mục tiêu
- ≥ 2 năm xây ứng dụng production trên AWS hoặc công nghệ open-source; kinh nghiệm AI/ML hoặc data engineering; ≥ 1 năm thực hành GenAI.
- Nên biết: compute/storage/networking AWS, bảo mật & IAM, IaC/deployment, monitoring/observability, tối ưu chi phí.
- **Ngoài phạm vi ứng viên**: phát triển & huấn luyện model, kỹ thuật ML nâng cao, data/feature engineering.

## 3. Domain 1 – Foundation Model Integration, Data Management, and Compliance (31%)

**Task 1.1 – Phân tích yêu cầu & thiết kế giải pháp GenAI**
- 1.1.1 Kiến trúc theo nhu cầu kinh doanh & ràng buộc kỹ thuật (chọn FM, integration pattern, deployment strategy)
- 1.1.2 PoC để kiểm chứng tính khả thi, hiệu năng, giá trị (Amazon Bedrock)
- 1.1.3 Thành phần chuẩn hoá (AWS Well-Architected Framework, WA Tool Generative AI Lens)

**Task 1.2 – Chọn & cấu hình FM**
- 1.2.1 Đánh giá & chọn FM (benchmark, năng lực, giới hạn)
- 1.2.2 Kiến trúc đổi model/provider động không sửa code (Lambda, API Gateway, AWS AppConfig)
- 1.2.3 Hệ thống chịu lỗi khi dịch vụ gián đoạn (Step Functions circuit breaker, Bedrock Cross-Region Inference, triển khai đa Region, graceful degradation)
- 1.2.4 Triển khai & vòng đời model tuỳ biến (SageMaker AI cho model fine-tuned, LoRA/adapters, SageMaker Model Registry, pipeline tự động, rollback, thay thế/khai tử model)

**Task 1.3 – Pipeline kiểm tra & xử lý dữ liệu cho FM**
- 1.3.1 Kiểm tra chất lượng dữ liệu (AWS Glue Data Quality, SageMaker Data Wrangler, Lambda tuỳ chỉnh, CloudWatch metrics)
- 1.3.2 Xử lý text, ảnh, audio, dữ liệu bảng (Bedrock multimodal, SageMaker Processing, Amazon Transcribe, pipeline đa phương thức)
- 1.3.3 Định dạng input theo yêu cầu model (JSON cho Bedrock API, structured data cho SageMaker endpoint, định dạng hội thoại)
- 1.3.4 Nâng chất lượng input (Bedrock để chuẩn hoá text, Amazon Comprehend trích entity, Lambda normalize)

**Task 1.4 – Thiết kế & triển khai vector store**
- 1.4.1 Kiến trúc vector DB cho semantic retrieval (Bedrock Knowledge Bases phân cấp, OpenSearch Service + Neural plugin, RDS + S3 document repository, DynamoDB cho metadata & embeddings)
- 1.4.2 Metadata để tăng độ chính xác tìm kiếm (S3 object metadata cho timestamp, custom attribute cho tác giả, tag phân loại domain)
- 1.4.3 Vector DB hiệu năng cao ở quy mô lớn (OpenSearch sharding, multi-index, hierarchical indexing)
- 1.4.4 Kết nối nguồn dữ liệu (hệ thống quản lý tài liệu, knowledge base, wiki nội bộ)
- 1.4.5 Giữ vector store luôn mới (incremental update, phát hiện thay đổi real-time, đồng bộ tự động, refresh theo lịch)

**Task 1.5 – Cơ chế retrieval cho FM augmentation**
- 1.5.1 Chia tài liệu (Bedrock chunking, Lambda fixed-size, hierarchical tuỳ chỉnh)
- 1.5.2 Chọn & cấu hình embedding (Amazon Titan embeddings theo số chiều & domain, đánh giá embedding model Bedrock, Lambda batch embedding)
- 1.5.3 Vector search (OpenSearch Service, Aurora + pgvector, Bedrock Knowledge Bases managed vector store)
- 1.5.4 Kiến trúc tìm kiếm nâng cao (OpenSearch semantic search, hybrid keyword + vector, Bedrock reranker models)
- 1.5.5 Xử lý truy vấn (Bedrock query expansion, Lambda query decomposition, Step Functions query transformation)
- 1.5.6 Truy cập nhất quán cho FM (function calling cho vector search, MCP client cho vector query, API chuẩn)

**Task 1.6 – Prompt engineering & governance**
- 1.6.1 Khung hướng dẫn model (Bedrock Prompt Management cho role, Bedrock Guardrails, template định dạng output)
- 1.6.2 Hệ thống tương tác giữ ngữ cảnh (Step Functions clarification workflow, Comprehend intent recognition, DynamoDB lưu lịch sử hội thoại)
- 1.6.3 Quản lý & governance prompt (Prompt Management parameterized template + approval workflow, S3 template repository, CloudTrail theo dõi sử dụng, CloudWatch Logs ghi truy cập)
- 1.6.4 QA cho prompt (Lambda kiểm output, Step Functions test edge case, CloudWatch regression test)
- 1.6.5 Tinh chỉnh prompt lặp (structured input, output format spec, chain-of-thought, feedback loop)
- 1.6.6 Hệ prompt phức tạp (Bedrock Prompt Flows: chuỗi tuần tự, rẽ nhánh, component tái sử dụng, pre/post-processing)

## 4. Domain 2 – Implementation and Integration (26%)

**Task 2.1 – Agentic AI & tool integration**
- 2.1.1 Hệ tự hành có memory & state (Strands Agents, AWS Agent Squad cho multi-agent, MCP cho agent–tool)
- 2.1.2 Suy luận có cấu trúc (Step Functions cho ReAct & chain-of-thought)
- 2.1.3 Workflow có rào chắn (Step Functions stopping condition, Lambda timeout, IAM giới hạn tài nguyên, circuit breaker)
- 2.1.4 Điều phối nhiều model (FM chuyên biệt, ensemble aggregation, model selection framework)
- 2.1.5 Cộng tác với con người (Step Functions review & approval, API Gateway thu feedback, human augmentation)
- 2.1.6 Tool integration thông minh (Strands API custom behavior, function definition chuẩn, Lambda xử lý lỗi & validate tham số)
- 2.1.7 Mở rộng model (MCP server stateless trên Lambda cho tool nhẹ, ECS cho tool phức tạp, MCP client library)

**Task 2.2 – Chiến lược triển khai model**
- 2.2.1 Triển khai theo nhu cầu (Lambda on-demand, Bedrock provisioned throughput, SageMaker AI endpoint cho giải pháp hybrid)
- 2.2.2 Thách thức riêng của LLM (container tối ưu memory, GPU, token processing; chiến lược load model)
- 2.2.3 Tối ưu hiệu năng & tài nguyên (chọn model phù hợp, model nhỏ cho tác vụ cụ thể, model cascading qua API)

**Task 2.3 – Kiến trúc tích hợp doanh nghiệp**
- 2.3.1 Kết nối doanh nghiệp (API với hệ thống legacy, event-driven loose coupling, đồng bộ dữ liệu)
- 2.3.2 Thêm GenAI vào ứng dụng có sẵn (API Gateway microservice, Lambda webhook, EventBridge)
- 2.3.3 Truy cập an toàn (identity federation, RBAC cho model & data, least-privilege API)
- 2.3.4 Tuân thủ dữ liệu xuyên vùng (AWS Outposts on-prem, AWS Wavelength edge, định tuyến cloud ↔ on-prem an toàn)
- 2.3.5 CI/CD & GenAI gateway (CodePipeline, CodeBuild, test tự động + security scan + rollback, lớp trừu tượng tập trung, observability & control)

**Task 2.4 – Tích hợp FM API**
- 2.4.1 Tương tác linh hoạt (Bedrock API đồng bộ, AWS SDK + Amazon SQS cho bất đồng bộ, API Gateway request validation)
- 2.4.2 Real-time (Bedrock streaming API, WebSocket hoặc server-sent events, API Gateway chunked transfer encoding)
- 2.4.3 Chịu lỗi (SDK exponential backoff, API Gateway rate limiting, fallback/graceful degradation, AWS X-Ray)
- 2.4.4 Định tuyến model thông minh (static routing trong code, Step Functions content-based routing, metrics-based routing, API Gateway request transformation)

**Task 2.5 – Pattern tích hợp & công cụ phát triển**
- 2.5.1 Giao diện FM API (API Gateway streaming response, quản lý token limit, retry khi model timeout)
- 2.5.2 Giao diện dễ dùng (AWS Amplify UI component, OpenAPI spec cho API-first, Bedrock Prompt Flows no-code)
- 2.5.3 Nâng cấp hệ thống nghiệp vụ (Lambda cho CRM, Step Functions xử lý tài liệu, Amazon Bedrock Data Automation)
- 2.5.4 Năng suất lập trình (Amazon Q Developer: sinh code, refactor, test, tối ưu)
- 2.5.5 Ứng dụng GenAI nâng cao (Strands Agents, AWS Agent Squad, Step Functions agent pattern, Bedrock prompt chaining)
- 2.5.6 Troubleshoot hiệu quả (CloudWatch Logs Insights cho prompt/response, X-Ray trace FM API call, Q Developer nhận diện lỗi GenAI)

## 5. Domain 3 – AI Safety, Security, and Governance (20%)

**Task 3.1 – Kiểm soát an toàn input & output**
- 3.1.1 Chặn input độc hại (Bedrock Guardrails, Step Functions + Lambda moderation tuỳ chỉnh, validate real-time)
- 3.1.2 Chặn output độc hại (Guardrails trên response, FM chuyên đánh giá toxicity, text-to-SQL cho kết quả xác định)
- 3.1.3 Giảm hallucination (Bedrock Knowledge Bases để grounding, confidence scoring & semantic similarity, JSON Schema cho output có cấu trúc)
- 3.1.4 Defense-in-depth (Comprehend lọc trước, Guardrails, Lambda kiểm sau, API Gateway lọc response)
- 3.1.5 Phát hiện tấn công (prompt injection, jailbreak, sanitize input, safety classifier, adversarial testing tự động)

**Task 3.2 – Bảo mật & quyền riêng tư dữ liệu**
- 3.2.1 Môi trường AI được bảo vệ (VPC endpoint, IAM, AWS Lake Formation, CloudWatch giám sát truy cập dữ liệu)
- 3.2.2 Bảo vệ quyền riêng tư (Comprehend & Amazon Macie phát hiện PII, tính năng privacy của Bedrock, Guardrails lọc output, S3 Lifecycle cho retention)
- 3.2.3 Hệ thống ưu tiên privacy (data masking, Comprehend PII, ẩn danh hoá, Guardrails)

**Task 3.3 – Governance & compliance**
- 3.3.1 Khung compliance (SageMaker AI model cards, AWS Glue data lineage tự động, metadata tagging nguồn, CloudWatch Logs decision log)
- 3.3.2 Theo dõi nguồn dữ liệu (Glue Data Catalog, tagging, CloudTrail audit)
- 3.3.3 Governance tổ chức (theo chính sách nội bộ, quy định, responsible AI)
- 3.3.4 Giám sát liên tục (phát hiện lạm dụng, drift, vi phạm policy; bias drift; cảnh báo & khắc phục tự động; token-level redaction; log response; policy filter cho output)

**Task 3.4 – Responsible AI**
- 3.4.1 Minh bạch (hiển thị lý luận, CloudWatch cho confidence & uncertainty, trích dẫn nguồn, Bedrock agent tracing)
- 3.4.2 Đánh giá công bằng (fairness metric trên CloudWatch, Prompt Management & Prompt Flows cho A/B test, Bedrock LLM-as-a-judge)
- 3.4.3 Tuân thủ policy (Guardrails theo policy, model cards ghi giới hạn FM, Lambda kiểm tra compliance tự động)

## 6. Domain 4 – Operational Efficiency and Optimization (12%)

**Task 4.1 – Tối ưu chi phí & tài nguyên**
- 4.1.1 Hiệu quả token (ước lượng & theo dõi token, tối ưu context window, giới hạn độ dài response, nén prompt, cắt context)
- 4.1.2 Chọn model tiết kiệm (cân bằng chi phí–năng lực, dùng FM theo tầng độ phức tạp, đo price/performance)
- 4.1.3 Hiệu năng cao (batching, capacity planning, giám sát utilization, auto-scaling, tối ưu provisioned throughput)
- 4.1.4 Caching thông minh (semantic caching, result fingerprinting, edge caching, deterministic request hashing, prompt caching)

**Task 4.2 – Tối ưu hiệu năng ứng dụng**
- 4.2.1 Phản hồi nhanh (pre-compute cho truy vấn đoán trước, Bedrock latency-optimized model, request song song, streaming, benchmark)
- 4.2.2 Retrieval nhanh (tối ưu index, tiền xử lý truy vấn, hybrid search với custom scoring)
- 4.2.3 Throughput (tối ưu xử lý token, batch inference, quản lý concurrent invocation)
- 4.2.4 Hiệu năng theo use case (tham số riêng của model, A/B test, chọn temperature & top-k/top-p)
- 4.2.5 Phân bổ tài nguyên (capacity planning theo token, giám sát pattern prompt/completion, auto-scaling)
- 4.2.6 Tối ưu hệ thống (profiling API call, tối ưu query vector DB, giảm latency inference, giao tiếp dịch vụ hiệu quả)

**Task 4.3 – Monitoring cho ứng dụng GenAI**
- 4.3.1 Observability toàn diện (metric vận hành, tracing, trace tương tác FM, metric kinh doanh, dashboard)
- 4.3.2 Monitoring GenAI (CloudWatch cho token usage, hiệu quả prompt, tỉ lệ hallucination, chất lượng response; anomaly detection cho token burst & response drift; Bedrock Model Invocation Logs; cost anomaly detection)
- 4.3.3 Observability tích hợp (dashboard, compliance monitoring, audit log & truy vết, theo dõi tương tác người dùng & hành vi model)
- 4.3.4 Đo hiệu năng tool (call pattern, metric, observability cho tool-calling & multi-agent, baseline để phát hiện bất thường)
- 4.3.5 Vận hành vector store (giám sát hiệu năng, tối ưu index tự động, kiểm tra chất lượng dữ liệu)
- 4.3.6 Troubleshoot riêng cho FM (golden dataset phát hiện hallucination, output diffing, trace reasoning path, observability pipeline chuyên biệt)

## 7. Domain 5 – Testing, Validation, and Troubleshooting (11%)

**Task 5.1 – Hệ thống đánh giá GenAI**
- 5.1.1 Khung đánh giá vượt ngoài ML truyền thống (relevance, factual accuracy, consistency, fluency)
- 5.1.2 Đánh giá model (Bedrock Model Evaluations, A/B & canary, so sánh nhiều model, chi phí–hiệu năng, latency–chất lượng)
- 5.1.3 Đánh giá lấy người dùng làm trung tâm (giao diện feedback, rating, annotation workflow)
- 5.1.4 QA (đánh giá liên tục, regression test output, quality gate tự động trước deploy)
- 5.1.5 Đánh giá đa góc nhìn (RAG evaluation, LLM-as-a-Judge, human feedback)
- 5.1.6 Test chất lượng retrieval (relevance scoring, context matching, đo latency retrieval)
- 5.1.7 Đánh giá agent (task completion rate, hiệu quả dùng tool, Bedrock Agent evaluations, chất lượng suy luận nhiều bước)
- 5.1.8 Báo cáo (visualization, báo cáo tự động, so sánh model)
- 5.1.9 Validate khi deploy (synthetic user workflow, kiểm tra hallucination rate & semantic drift, kiểm tra tính nhất quán response)

**Task 5.2 – Troubleshoot ứng dụng GenAI**
- 5.2.1 Xử lý nội dung (chẩn đoán tràn context window, dynamic chunking, tối ưu prompt, phân tích lỗi truncation)
- 5.2.2 Lỗi tích hợp FM (error logging, request validation, phân tích response)
- 5.2.3 Lỗi prompt engineering (framework test prompt, so sánh version, tinh chỉnh có hệ thống)
- 5.2.4 Lỗi retrieval (phân tích relevance, chất lượng embedding, drift, sửa vectorization, sửa chunking, tối ưu vector search)
- 5.2.5 Bảo trì prompt (test template, CloudWatch Logs chẩn đoán prompt gây nhầm, X-Ray observability pipeline, schema validation, quy trình tinh chỉnh)

## 8. Dịch vụ trong phạm vi (không đầy đủ)
- **Analytics**: Athena, EMR, Glue, Kinesis, OpenSearch Service, Quick Sight, MSK
- **Application Integration**: AppFlow, AppConfig, EventBridge, SNS, SQS, Step Functions
- **Compute**: App Runner, EC2, Lambda, Lambda@Edge, Outposts, Wavelength
- **Containers**: ECR, ECS, EKS, Fargate
- **Customer Engagement**: Connect
- **Database**: Aurora, DocumentDB, DynamoDB, DynamoDB Streams, ElastiCache, Neptune, RDS
- **Developer Tools**: Amplify, CDK, CLI, CloudFormation, CodeArtifact, CodeBuild, CodeDeploy, CodePipeline, Kiro, Tools & SDKs, X-Ray
- **Machine Learning**: Augmented AI (A2I), Bedrock, Bedrock AgentCore, Bedrock Knowledge Bases, Bedrock Prompt Management, Bedrock Prompt Flows, Comprehend, Kendra, Lex, Q Business, Q Business Apps, Q Developer, Quick, Rekognition, SageMaker AI, SageMaker Clarify, SageMaker Data Wrangler, SageMaker Ground Truth, SageMaker JumpStart, SageMaker Model Monitor, SageMaker Model Registry, SageMaker Neo, SageMaker Processing, SageMaker Unified Studio, Textract, Titan, Transcribe
- **Management & Governance**: Auto Scaling, Chatbot, CloudTrail, CloudWatch, CloudWatch Logs, CloudWatch Synthetics, Cost Anomaly Detection, Cost Explorer, Managed Grafana, Service Catalog, Systems Manager, Well-Architected Tool
- **Migration & Transfer**: DataSync, Transfer Family
- **Networking**: API Gateway, AppSync, CloudFront, ELB, Global Accelerator, PrivateLink, Route 53, VPC
- **Security**: Cognito, Encryption SDK, IAM, IAM Access Analyzer, IAM Identity Center, KMS, Macie, Secrets Manager, WAF
- **Storage**: EBS, EFS, S3, S3 Intelligent-Tiering, S3 Lifecycle, S3 Cross-Region Replication

## 9. Dịch vụ ngoài phạm vi (đáng chú ý)
Dùng để loại đáp án nhanh — nếu một đáp án dựa vào các dịch vụ này, nhiều khả năng nó là nhiễu:
- Amazon Redshift, Timestream, Keyspaces, QLDB
- AWS Budgets, Cost and Usage Report, Savings Plans
- AWS Batch, Elastic Beanstalk, Lightsail, Local Zones
- Direct Connect, Transit Gateway, VPN, App Mesh, Cloud Map
- Amazon Forecast, Fraud Detector, Lookout for *, DevOps Guru, HealthLake, Panorama
- Amazon SES, Pinpoint, Kinesis Video Streams, AWS IoT *, Snow Family
- AWS Trusted Advisor, Proton, Health Dashboard
