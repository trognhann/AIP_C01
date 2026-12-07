# Section 1 – Introduction

## Bài 2 – Course Overview

### 1. Cách tổ chức khoá học
- Khoá học bám sát Official Exam Guide của **AIP-C01**, tài liệu AWS Training chính thức và AWS Skill Builder.
- Không chia cứng theo 5 domain của kỳ thi (vì các domain chồng chéo nhiều), mà đi từ **nền tảng → nâng cao**, các phần xây dựng nối tiếp lên nhau để đỡ lặp lại và học hiệu quả hơn.

---

### 2. Bản đồ nội dung chính của khoá

1. **GenAI Fundamentals & Amazon Bedrock**
   - **Foundation Models (FMs)**: Amazon Nova, Amazon Titan, Anthropic Claude, GPT…
   - **Fine-Tuning** & định dạng dữ liệu để tuỳ biến FM theo tác vụ chuyên biệt.
   - **RAG (Retrieval-Augmented Generation)** với **Bedrock Knowledge Bases** & **Vector Stores** (embedding vectors mang ngữ nghĩa của chunk text) để đưa ground truth / real-time data vào hệ thống, giảm hallucination, tối ưu hiệu năng.
   - **Bedrock Guardrails**: kiểm soát hành vi model và chặn tấn công/lạm dụng.
   - **Prompt Management** & **Bedrock Flows (Prompt Flows)**: quản lý, tối ưu và nối chuỗi prompt/hệ thống phức tạp.
   - **Enterprise Integration**: kết nối nguồn dữ liệu doanh nghiệp.

2. **Managing Data for GenAI**
   - Chuẩn hoá, trích xuất dữ liệu có cấu trúc từ dữ liệu phi cấu trúc: **Amazon Bedrock Data Automation**, **SageMaker Data Wrangler**, **AWS Glue**, **Amazon Transcribe**, **Amazon Comprehend**; giám sát bằng **Amazon CloudWatch**.
   - **Vector Stores**: trọng tâm là **Amazon OpenSearch** (cách tune riêng cho GenAI/RAG), cùng các lựa chọn thay thế như **Amazon RDS / Aurora (`pgvector`)** và **Amazon DynamoDB** (tích hợp trực tiếp với OpenSearch làm nguồn dữ liệu).
   - **Amazon S3**: tập trung vào **lifecycle management** cho dữ liệu GenAI (giả định đã biết S3 cơ bản).

3. **Agentic AI**
   - Trao tool cho AI tương tác với thế giới bên ngoài; **Bedrock Agents** & **Multi-Agent workflows** (chạy song song, phối hợp nhiều agent).
   - **Strands Agents** (Python SDK) & **Amazon Bedrock AgentCore** (deploy hệ thống agentic lên production ở quy mô lớn mà không phải tự quản lý hạ tầng, tích hợp memory và tools).
   - **Human-in-the-loop (HITL)** cho các quyết định quan trọng.
   - Hệ sinh thái **Amazon Q** hỗ trợ tăng tốc cho developer.

4. **Operational Efficiency & Optimization** *(trọng tâm lớn của đề thi)*
   - **Context management & token efficiency**: tránh trả tiền cho token dư thừa.
   - **Dynamic model selection**: định tuyến runtime chọn model nhỏ/rẻ hơn cho prompt đơn giản.
   - **Caching**, tối ưu phân bổ tài nguyên & throughput; kiến trúc responsive & resilient.
   - **Bedrock Cross-Region Inference**: phân tải và đảm bảo tính sẵn sàng cho một số ứng dụng bắt buộc.

5. **SageMaker AI** *(lựa chọn kiểm soát sâu hơn Bedrock, deploy được mọi ML/FM)*
   - Data processing, training, deployment với cơ chế **safe rollout & rollback**.
   - **SageMaker Ground Truth**, **Model Monitor** (phát hiện drift), **Clarify** (explainability), **Model Registry**, **Lineage Tracking**, **SageMaker Neo** (edge), **SageMaker Pipelines**.
   - *Lưu ý kỳ thi*: Ground Truth, Model Monitor, Clarify đang dần deprecate nhưng vẫn nằm trong Exam Guide → vẫn nắm khái niệm và khi nào dùng.

6. **Building AI Applications** *(xây lớp ứng dụng quanh model)*
   - **AWS Lambda**, **Amazon API Gateway** (giao diện trước hệ thống AI), **AWS AppConfig** (đổi cấu hình/hành vi động không sửa code), **AWS Step Functions** (circuit breaker & xử lý ngoại lệ), **Amazon EventBridge**, **Amazon SQS** (buffer event-driven tăng resilience).
   - DevOps CI/CD: **CodeBuild**, **CodeDeploy**, **CodePipeline**.
   - Tích hợp enterprise/edge & frontend: **AWS AppSync**, **AWS Outposts**, **AWS Wavelength**, **AWS Amplify**.

7. **Governance & QA**
   - **Prompt Management** (quản lý & tái sử dụng), **Agent Tracing**, đánh giá chất lượng GenAI/Agent (**Evaluation**), **Responsible AI**.
   - Giám sát & kiểm soát: **Amazon CloudWatch**, **AWS CloudTrail** (audit trail), **AWS X-Ray**, **AWS Lake Formation** (kiểm soát truy cập dữ liệu nguồn).

8. **Security, Identity & Compliance**
   - Các dịch vụ quen thuộc áp dụng cho GenAI: **IAM**, **AWS KMS**, **Amazon Macie** (phát hiện dữ liệu nhạy cảm), **AWS Secrets Manager**, **Amazon Cognito**, **Amazon VPC & AWS PrivateLink**.

9. **Services You Should Know (Phụ lục)**
   - Các dịch vụ *in-scope* không phải GenAI thuần tuý (Analytics, Compute/Containers, Customer Engagement, Database, Dev Tools, ML, Management & Governance, Networking/CDN, Storage). Xuất hiện khá nhiều trong practice exam và Skill Builder khi ghép kiến trúc tổng thể; nếu đã quen từ các chứng chỉ trước có thể lướt nhanh.

---

### 3. Góc đề thi & Phạm vi AIP-C01
- **Vị thế kỳ thi**: Chứng chỉ cấp **Professional**, thay thế *AWS Certified Machine Learning – Specialty* (ngừng cấp đầu 2026). Không hỏi kiểu học thuộc "dịch vụ X làm gì", mà đưa **tình huống thực tế phức tạp với nhiều ràng buộc** để chọn kiến trúc/cách triển khai tối ưu nhất.
- **Chứng chỉ liên quan**: Gần nhất là **MLA-C02** (*Machine Learning Engineer – Associate*), bổ trợ bởi **AIF-C01** (*AI Practitioner*) và kiến thức Data Engineering.
- **Nền tảng kỳ vọng**: ≥ 2 năm kinh nghiệm AWS + AI/ML và ≥ 1 năm thực hành xây giải pháp GenAI (giả định đã nắm kiến thức AWS cơ bản như S3, IAM, storage, security).
- **Trong phạm vi**: Sử dụng & tích hợp Foundation Models, data pipeline/xử lý dữ liệu cho GenAI, vận hành tối ưu, bảo mật & governance, đánh giá/troubleshooting.
- **Ngoài phạm vi**: Tự phát triển/huấn luyện Foundation Model từ đầu, classical ML chuyên sâu, feature engineering.
