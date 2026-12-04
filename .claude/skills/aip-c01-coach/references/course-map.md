# Course map – Ultimate AWS Certified Generative AI Developer Professional

Frank Kane & Stéphane Maarek · 21 section · 312 bài · 25h08m video · 2 practice exam × 75 câu · ~120 câu quiz cuối section · cập nhật 12/2026.
Nguồn: trang Udemy công khai, đọc ngày 2026-12-04. Section 11–21 trên trang chỉ có tên và thời lượng (danh sách bài bị thu gọn). Khi người học mở khoá và cho biết tên bài, bổ sung vào đây.

Thời lượng có "≈" là ước tính (trang không hiện đủ thời lượng từng bài).

## Lưu ý từ chính khoá học
- Có bài báo **Bedrock Agents (classic) đang bị deprecate** và **SageMaker Ground Truth, Model Monitor, Clarify đang bị deprecate**. Exam guide vẫn liệt kê những dịch vụ này → vẫn học khái niệm và khi nào dùng.
- "S3 Vectors with Claude Code and Agent Toolkit for AWS" có nhãn **[BONUS – NOT ON EXAM]** → tuỳ chọn.
- Khoá cảnh báo nhiều lần: **xoá OpenSearch (Serverless)** ngay sau lab.
- Bài "Choose the correct signup experience in AWS" và "Setting Up an AWS Billing Alarm" ở Section 1 nên làm trước mọi lab.

## Bảng tổng
| # | Section | Bài | Thời lượng | Tuần | Domain chính |
|---|---|---|---|---|---|
| 1 | Introduction | 5 | 18m | 1 | — |
| 2 | Generative AI Fundamentals and Bedrock | 31 + quiz | 2h40m | 1–2 | D1, D3 |
| 3 | Managing Data for Generative AI | 60 + quiz | 5h12m | 2–4 | D1, D3 |
| 4 | Agentic AI | 29 + quiz | 3h09m | 4–5 | D2 |
| 5 | Operational Efficiency and Optimization | 11 + quiz | 49m | 6 | D4 |
| 6 | Managing Models with SageMaker AI | 15 + quiz | 1h04m | 6 | D1, D2 |
| 7 | More Tools for Building AI Applications | 36 + quiz | 2h54m | 7 | D1, D2 |
| 8 | Governance and QA | 20 + quiz | 1h23m | 8 | D3, D4, D5 |
| 9 | Security, Identity, and Compliance | 27 + quiz | 1h48m | 8 | D3 |
| 10 | Analytics Services You Should Know | 7 + quiz | 49m | 9 | D1 |
| 11 | Compute, Container, and Customer Engagement Services | ? | 52m | 9 | D2 |
| 12 | Database Services You Should Know | ? | 15m | 9 | D1 |
| 13 | Developer Tools Services You Should Know | ? | 53m | 9 | D2 |
| 14 | Machine Learning Services You Should Know | ? | 25m | 9 | D1, D3 |
| 15 | Management and Governance Services You Should Know | ? | 20m | 9 | D4 |
| 16 | Migration and Transfer Services You Should Know | ? | 6m | 9 | D1 |
| 17 | Networking and Content Delivery Services You Should Know | ? | 47m | 9 | D2, D3 |
| 18 | Storage Services You Should Know | ? | 30m | 9 | D1 |
| 19 | Notes on GenAI Architectural Tradeoffs | ? | 19m | 9 | Tất cả |
| 20 | Practice Exam | 2 đề | — | 10 | Tất cả |
| 21 | Wrapping Up | ? | 29m | 10 | — |

## Section 1 – Introduction (18m) · Tuần 1
Optimizing Your Learning Environment with Udemy · Course Overview · Get the Course Materials · Heads up! Choose the correct signup experience in AWS · Setting Up an AWS Billing Alarm

## Section 2 – Generative AI Fundamentals and Bedrock (2h40m)

**Phần 1 · Tuần 1 · ≈1h35m** — Task 1.2, 1.4, 1.5, 1.2.4, 5.1.6
1. Section Intro
2. Amazon Bedrock Overview (8:04)
3. A quick note on model access
4. Hands-On with the Bedrock Playground (12:42) — lab
5. More Depth on the Bedrock Converse API — Task 1.3.3, 2.4.1
6. Fine-Tuning Foundation Models in Bedrock (7:37) — Task 1.2.4
7. Low-Rank Adaptation (LoRA) – How Fine-Tuning Works (2:56)
8. Retrieval-Augmented Generation (RAG) (8:28)
9. Vector Stores and Semantic Search (8:03) — Task 1.4.1
10. Bedrock Knowledge Bases (5:01)
11. Hands-On with Knowledge Bases (16:06) — lab ⚠️ OpenSearch Serverless
12. Really, don't leave OpenSearch up and running for long! (0:28)
13. Pre-Retrieval and Chunking Strategies (4:48) — Task 1.5.1, 1.5.5
14. Managing Chunking Strategies with Bedrock (6:48)
15. Optimizing your Vector Store and Embeddings (8:12) — Task 1.5.2, 1.4.3
16. Evaluating RAG Performance (4:29) — Task 5.1.5, 5.1.6

**Phần 2 · Tuần 2 · ≈1h05m** — Task 1.6, 3.1, 3.3.4, 1.1.3
17. Multimodal Models and Pipelines with Bedrock (3:29) — Task 1.3.2
18. Bedrock Guardrails (3:45) — Task 3.1
19. Bedrock Guardrails Automated Reasoning Checks (1:51)
20. Hands-On with Bedrock Guardrails (9:42) — lab
21. Token-Level Redaction (2:10) — Task 3.3.4
22. Amazon Bedrock Prompt Management (5:06) — Task 1.6.1, 1.6.3
23. Bedrock Prompt Flows (4:55) — Task 1.6.6
24. Enforcing Use of Structured Data (3:35) — Task 3.1.3
25. Intro to Prompt Engineering (3:31) — Task 1.6.5
26. Anatomy of a Prompt (2:16)
27. Prompt Best Practices (4:13)
28. Types of Prompts (3:14)
29. Prompt Misuse and Mitigating Bias (8:39) — Task 3.1.5, 3.4
30. Enterprise Integration (3:25) — Task 2.3
31. AWS Well-Architected Tool Generative AI Lens (2:42) — Task 1.1.3
- Quiz: Bedrock and GenAI Fundamentals

## Section 3 – Managing Data for Generative AI (5h12m)

**Phần 1 · Tuần 2 · ≈1h20m — xử lý & chất lượng dữ liệu** — Task 1.3, 3.2.2
1. Section Intro
2. Dealing with Structured Data
3. Amazon Bedrock Data Automation — Task 2.5.3
4. SageMaker Data Wrangler
5. NOTICE: Data Wrangler can be hard to find
6. Demo: SageMaker Studio, Canvas, and Data Wrangler
7. AWS Glue
8. AWS Glue Studio
9. Glue Data Quality — Task 1.3.1
10. CloudWatch Metrics
11. AWS Transcribe — Task 1.3.2
12. AWS Transcribe – Hands On
13. Amazon Comprehend — Task 1.3.4, 3.2.2
14. Amazon Comprehend – Hands On
15. Using Comprehend, Lambda, and Bedrock together
16. Amazon Comprehend Medical

**Phần 2 · Tuần 3 · ≈2h50m — vector stores** — Task 1.4, 1.5.3, 1.5.4, 4.2.2
17. Intro to OpenSearch in GenAI
18. Introducing Amazon OpenSearch Service (part 1) (11:25)
19. Introducing Amazon OpenSearch Service (part 2) (7:23)
20. OpenSearch Index Management and Designing for Stability — Task 1.4.3
21. Amazon OpenSearch Service Performance
22. Amazon OpenSearch Serverless
23. Using and Tuning OpenSearch as a Vector Store
24. Amazon S3 Vectors
25. Amazon S3 Vectors – Hands On
26. Note on the following supplemental video
27. S3 Vectors with Claude Code and Agent Toolkit for AWS **[BONUS – NOT ON EXAM]**
28. Amazon RDS
29. Amazon RDS – Hands On
30. Amazon RDS with S3 Document Repositories — Task 1.4.1
31. Amazon Aurora
32. Amazon Aurora – Hands On
33. Amazon Aurora and the pgvector Extension — Task 1.5.3
34. Amazon DynamoDB
35. Amazon DynamoDB – Hands On
36. Amazon DynamoDB – WCU & RCU
37. Amazon DynamoDB – WCU & RCU – Hands On
38. Amazon DynamoDB – Basic APIs
39. Amazon DynamoDB – Basic APIs – Hands On
40. Amazon DynamoDB DAX
41. Amazon DynamoDB DAX – Hands On
42. Amazon DynamoDB – TTL
43. DynamoDB and Generative AI — Task 1.6.2
44. Keeping your Vector Store Up to Date — Task 1.4.5
45. Re-Ranker Modules in Bedrock — Task 1.5.4

**Phần 3 · Tuần 4 · ≈1h — S3** — Task 3.2.2, 3.2.1
46. Amazon S3 – Storage Classes
47. Amazon S3 – Storage Classes – Hands On
48. Amazon S3 – Lifecycle Rules
49. Amazon S3 – Lifecycle Rules – Hands On
50. A note about S3 regional namespaces
51. Amazon S3 – Replication
52. Amazon S3 – Replication – Notes
53. Amazon S3 – Replication – Hands On
54. S3 Encryption
55. About DSSE-KMS
56. S3 Encryption – Hands On
57. S3 Default Encryption
58. S3 Access Logs
59. S3 Access Logs – Hands On
60. S3 Access Points
- Quiz: Managing Data for Generative AI

## Section 4 – Agentic AI (3h09m)

**Phần 1 · Tuần 4 · ≈1h** — Task 2.1.1, 2.1.4, 2.1.6
1. Section Intro
2. NOTE: Amazon is deprecating Bedrock Agents
3. LLM Agents in Bedrock
4. Hands On: Amazon Bedrock Agents Classic — lab
5. WARNING: Remember to delete your OpenSearch serverless resources!
6. Multi-Agent Workflows
7. Short and Long-Term Agent Memory
8. Strands Agents — Task 2.1.1, 2.5.5
9. Agent Squad

**Phần 2 · Tuần 5 · ≈2h10m** — Task 2.1, 2.5.5, 3.4.1, 5.1.7
10. Amazon AgentCore Introduction
11. AgentCore Memory and Tools
12. AgentCore Bedrock Import, Gateway, and Identity — Task 2.3.3
13. AgentCore Policies — Task 2.1.3
14. AgentCore Evaluators — Task 5.1.7
15. Note on the following lab for EU users
16. Lab: Strands Agents, Amazon Bedrock AgentCore, Agent Squad — lab
17. Lab: Amazon Bedrock AgentCore Harnesses — lab
18. Model Context Protocol (MCP) — Task 2.1.7, 1.5.6
19. OpenAPI and Tool Usage — Task 2.1.6, 2.5.2
20. Humans in the Loop — Task 2.1.5
21. Amazon Q Apps
22. Amazon Q Apps – Hands On
23. Introducing Amazon Quick
24. How Amazon Quick Works: Chat and Agents
25. Grounding Amazon Quick in Your Data (Spaces, Knowledge, Index, Connectors)
26. Automating Work with Amazon Quick Flows and Quick Automate
27. Producing Deliverables with Amazon Quick: Research and Apps
28. Running Amazon Quick: Security, Pricing, and Limits
29. Amazon Quick – Hands-On
- Quiz: Agentic AI

## Section 5 – Operational Efficiency and Optimization (49m) · Tuần 6
Task 4.1, 4.2, 1.2.3, 2.4.3
1. Section Intro
2. Token Efficiency — Task 4.1.1
3. Cost-Effective Model Selection — Task 4.1.2
4. Maximizing Resource Utilization and Throughput — Task 4.1.3, 4.2.3
5. Intelligent Caching Systems for GenAI — Task 4.1.4
6. Building Responsive AI Systems — Task 4.2.1
7. Optimizing Retrieval Performance — Task 4.2.2
8. Optimizing for Specific Use Cases — Task 4.2.4
9. Optimizing Foundation Model System Performance — Task 4.2.6
10. Exponential Backoff and Connection Pooling — Task 2.4.3
11. Amazon Bedrock Cross-Region Inference — Task 1.2.3
- Quiz: Operational Efficiency and Optimization

## Section 6 – Managing Models with SageMaker AI (1h04m) · Tuần 6
Task 1.2.4, 2.2, 3.3.1
1. Section Intro
2. Intro to Amazon SageMaker AI
3. Data Processing, Training, and Deployment with SageMaker
4. SageMaker Deployment Safeguards — Task 1.2.4
5. Optimizing Foundation Model Deployments — Task 2.2.2
6. NOTE: Amazon is deprecating SageMaker Ground Truth, Model Monitor, and Clarify
7. SageMaker Ground Truth
8. SageMaker Model Monitor and Clarify — Task 3.3.4, 3.4.2
9. SageMaker Model Registry — Task 1.2.4
10. SageMaker Lineage Tracking — Task 3.3.1
11. Cross-Account Lineage Tracking
12. SageMaker on the Edge (Neo)
13. SageMaker Unified Studio
14. SageMaker Pipelines
15. Hands On: SageMaker JumpStart — lab ⚠️ xoá endpoint
- Quiz: Managing Models with SageMaker AI

## Section 7 – More Tools for Building AI Applications (2h54m) · Tuần 7
Task 1.2.2, 1.2.3, 2.3, 2.4, 2.5
1. Section Intro
2. AWS Lambda
3. Lambda Integration Patterns, Part 1
4. Lambda Integration Patterns, Part 2
5. Lambda with Bedrock
6. Amazon API Gateway
7. Amazon API Gateway – Hands On
8. Amazon API Gateway and Generative AI Applications — Task 2.4.2, 2.5.1
9. AWS AppConfig
10. Dynamic FM Selection with AppConfig — Task 1.2.2
11. AWS Step Functions
12. Step Function States
13. Step Functions Circuit Breaker Pattern, and AI Integration — Task 1.2.3, 2.1.3
14. Lab: Prompt Chaining with Step Functions and Bedrock — lab
15. AWS CodePipeline — Task 2.3.5
16. AWS CodePipeline – Hands On – Prerequisites
17. AWS CodePipeline – Hands On
18. AWS CodeBuild
19. AWS CodeBuild – Hands On – Part 1
20. AWS CodeBuild – Hands On – Part 2
21. AWS CodeDeploy
22. AWS CodeDeploy – Hands On
23. MLFlow for LLM Experimentation
24. AWS AppSync and GenAI
25. AWS Outposts — Task 2.3.4
26. AWS Outposts and GenAI
27. AWS Wavelength (1:56)
28. AWS Wavelength and GenAI (1:09)
29. Amazon SQS (10:33) — Task 2.4.1
30. Amazon SQS – Hands On (6:27)
31. AWS Amplify (1:59) — Task 2.5.2
32. Amazon EventBridge (6:59) — Task 2.3.2
33. Amazon EventBridge – Hands On (6:51)
34. Amazon SNS (4:18)
35. Amazon SNS – Hands On (4:35)
36. Amazon AppFlow (1:23)
- Quiz: More Tools for Building AI Applications

## Section 8 – Governance and QA (1h23m) · Tuần 8
Task 5.1, 4.3, 3.3, 3.4, 2.5.6
1. Section Intro (2:04)
2. Bedrock Agent Tracing (2:23) — Task 3.4.1
3. Evaluation Techniques for Foundation Models (6:31) — Task 5.1.1
4. Evaluating LLM's with ROUGE, BLEU, and BERT scores (5:10)
5. Amazon Bedrock Model Evaluations (3:43) — Task 5.1.2
6. Deployment Validation Systems (2:39) — Task 5.1.9
7. Principles of Responsible AI (6:41) — Task 3.4
8. CloudWatch Logs (6:01)
9. CloudWatch Logs – Hands On (5:09)
10. CloudWatch Alarms (4:13)
11. CloudWatch Alarms – Hands On (4:38)
12. CloudWatch RUM (1:05)
13. CloudWatch and GenAI Monitoring (2:33) — Task 4.3.2
14. AWS CloudTrail (5:42) — Task 3.3.2
15. AWS CloudTrail – Hands On (1:30)
16. CloudTrail and GenAI (0:47)
17. Clarification on CloudTrail + Bedrock (0:21)
18. AWS X-Ray (7:07) — Task 2.4.3, 2.5.6
19. AWS X-Ray – Hands On (8:13)
20. AWS Lake Formation (6:34) — Task 3.2.1
- Quiz: Governance and QA

## Section 9 – Security, Identity, and Compliance (1h48m) · Tuần 8
Task 3.2, 2.3.3. Đã có chứng chỉ Associate → xem 1.5x, bỏ hands-on.
1. Section Intro (1:56)
2. Principle of Least Privilege (2:06)
3. Data Masking and Key Salting (2:32) — Task 3.2.3
4. IAM Introduction: Users, Groups, Policies (3:22)
5. IAM Users & Groups – Hands On (6:23)
6. AWS Console Simultaneous Sign-in (1:48)
7. IAM Policies (2:50)
8. IAM Policies – Hands On (8:01)
9. IAM MFA (4:10)
10. IAM MFA – Hands On (4:01)
11. IAM Roles (1:39)
12. IAM Roles – Hands On (2:05)
13. AWS IAM Identity Center (6:45)
14. AWS Control Tower (2:48)
15. Encryption 101 (13:59)
16. AWS KMS (7:28)
17. AWS KMS – Hands On (9:31)
18. Amazon Macie (1:03) — Task 3.2.2
19. AWS Secrets Manager (2:10)
20. AWS Secrets Manager – Hands On (4:00)
21. Amazon Cognito (6:32)
22. AWS WAF (3:01)
23. VPC, Subnets, Internet Gateway, NAT Gateway (5:23)
24. NACL, Security Groups, VPC Flow Logs (4:39)
25. VPC Peering, Endpoints, VPN, Direct Connect (5:29) — Task 3.2.1
26. VPC Cheat Sheet & Closing Comments (2:34)
27. AWS PrivateLink (2:04) — Task 3.2.1
- Quiz: Security, Identity, and Compliance

## Section 10 – Analytics Services You Should Know (49m) · Tuần 9
Intro: Other Services You Should Know (1:42) · Amazon Athena (4:18) · Amazon EMR (8:38) · Amazon QuickSight (16:12) · Amazon Kinesis Data Streams (4:12) · Kinesis Data Streams – Hands On (9:38) · Amazon MSK (3:50) · Quiz: Analytics

## Section 11–18 – "Services You Should Know" · Tuần 9
Chưa có tên bài. Dựa trên danh sách in-scope của exam guide, nhiều khả năng bao gồm:
- 11 Compute/Container/Customer Engagement (52m): EC2, App Runner, Lambda@Edge, ECS, EKS, Fargate, ECR, Connect
- 12 Database (15m): DocumentDB, Neptune, ElastiCache
- 13 Developer Tools (53m): CDK, CloudFormation, CodeArtifact, Kiro, Q Developer
- 14 Machine Learning (25m): Kendra, Lex, Rekognition, Textract, A2I, Q Business
- 15 Management & Governance (20m): Systems Manager, Service Catalog, Managed Grafana, Cost Explorer, Cost Anomaly Detection, CloudWatch Synthetics
- 16 Migration & Transfer (6m): DataSync, Transfer Family
- 17 Networking (47m): CloudFront, Route 53, ELB, Global Accelerator
- 18 Storage (30m): EBS, EFS, S3 Intelligent-Tiering
(Đây là dự đoán, không phải danh sách bài thật — xác nhận với người học.)

## Section 19 – Notes on GenAI Architectural Tradeoffs (19m) · Tuần 9
Quan trọng cho tư duy chọn đáp án. Xem kỹ, không tua.

## Section 20 – Practice Exam · Tuần 10
2 đề × 75 câu. Làm trong điều kiện thi thật (180 phút, không tra cứu).

## Section 21 – Wrapping Up (29m) · Tuần 10
