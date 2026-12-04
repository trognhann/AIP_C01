# Lộ trình ôn thi AWS Certified Generative AI Developer – Professional (AIP-C01)

Khoá học: [Ultimate AWS Certified Generative AI Developer Professional](https://www.udemy.com/course/ultimate-aws-certified-generative-ai-developer-professional/) – Frank Kane & Stéphane Maarek
Exam guide chính thức: https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html

## Kỳ thi

| | |
|---|---|
| Số câu | 75 (65 tính điểm + 10 không tính điểm) |
| Thời gian | 180 phút |
| Điểm đậu | 750 / 1000 |
| Dạng câu | Multiple choice, multiple response |
| Lệ phí | 300 USD |

| Domain | Trọng số | Section chính trong khoá | Lab |
|---|---|---|---|
| D1 – Foundation Model Integration, Data Management & Compliance | **31%** | 2, 3, 6, 7 | 00, 01, 02, 04, 05, 06, 11 |
| D2 – Implementation & Integration | **26%** | 4, 7, 6, 11, 13 | 07, 08, 11, 12 |
| D3 – AI Safety, Security & Governance | **20%** | 2 (Guardrails, prompt misuse), 8, 9 | 03, 05, 13 |
| D4 – Operational Efficiency & Optimization | **12%** | 5, 8 (CloudWatch), 3 (OpenSearch performance) | 09, 13 |
| D5 – Testing, Validation & Troubleshooting | **11%** | 2 (Evaluating RAG), 4 (AgentCore Evaluators), 8 | 01, 13 |

## Ba nguồn học, một nhịp

| Nguồn | Vai trò | Khi nào |
|---|---|---|
| 🗺️ [roadmap.sh](https://roadmap.sh) | Nền tảng khái niệm **không phụ thuộc nhà cung cấp**: LLM, embeddings, RAG, agent, evaluation, prompt injection… Giúp hiểu *vì sao* trước khi học AWS làm *thế nào* | Đọc trước video, 5–10 phút mỗi chủ đề |
| 🎬 Khoá Udemy | Cách AWS hiện thực các khái niệm đó (Bedrock, AgentCore, SageMaker…) và góc nhìn đề thi | Phần chính của mỗi buổi |
| 🧪 [Labs](labs/README.md) | Tự tay làm trên tài khoản AWS của bạn, chi phí vài cent đến vài đô mỗi lab | Ngay sau video cùng chủ đề |

**Nhịp một buổi học:** đọc 1–3 chủ đề roadmap.sh → xem video → làm lab (hoặc một phần lab) → trả lời 3 câu nhớ lại với skill → đánh dấu tiến độ.

Roadmap.sh dùng 5 roadmap: [AI Engineer](https://roadmap.sh/ai-engineer), [AI Agents](https://roadmap.sh/ai-agents), [Prompt Engineering](https://roadmap.sh/prompt-engineering), [AI Red Teaming](https://roadmap.sh/ai-red-teaming), [AWS](https://roadmap.sh/aws). Bạn có thể đăng nhập roadmap.sh để đánh dấu "Done" từng chủ đề song song với `PROGRESS.md`. Chỉ đọc những chủ đề liệt kê dưới đây; phần còn lại của các roadmap đó (vd. OpenAI API, LangChain) nằm ngoài phạm vi thi.

## Khoá học

21 section · 312 bài · 25h08m video · 50+ lab trong khoá · 2 practice exam × 75 câu · ~120 câu quiz cuối section.

## Cách học

- **Nhịp mặc định: 10 tuần × 7–9 giờ/tuần** (video ≈ 2,5h + roadmap.sh ≈ 1h + lab ≈ 2–3h + ghi chú/quiz ≈ 1,5h).
- **Xem 1.25x** với phần lý thuyết; **1.5x** với dịch vụ đã quen (IAM, VPC, S3…). Không tua Section 19 (Architectural Tradeoffs).
- **Lab của repo thay cho phần lớn hands-on trong khoá** — cùng chủ đề nhưng có câu hỏi suy ngẫm, phần "Góc đề thi" và script dọn dẹp. Hands-on trong khoá chỉ cần xem.
- **Cuối mỗi section**: quiz của khoá + 5 câu quiz tình huống với skill, viết 5–10 dòng ghi chú bằng lời của bạn vào `notes/`.
- ⚠️ **Chi phí**: tạo billing alarm ở Tuần 1. Sau mỗi lab chạy `cleanup.py` của lab đó, cuối tuần chạy `bash labs/tools/check_costly_resources.sh`. Không mua Provisioned Throughput.

## Lộ trình 10 tuần

### Tuần 1 – Khởi động, Bedrock & RAG cơ bản
🎬 **Video (≈ 1h55m)**
- Đọc exam guide (30 phút)
- Section 1 – Introduction: tạo tài khoản, **billing alarm**
- Section 2 phần 1: *Section Intro → Evaluating RAG Performance* — Bedrock, Converse API, fine-tuning & LoRA, RAG, vector store, Knowledge Bases, chunking, embeddings

🗺️ **roadmap.sh**
- **AI Engineer**: [How LLMs Work](https://roadmap.sh/ai-engineer/how-llms-work@zdeuA4GbdBl2DwKgiOA4G) · [Tokens in Large Language Models](https://roadmap.sh/ai-engineer/tokens@2WbVpRLqwi3Oeqk1JPui4) · [Context Window](https://roadmap.sh/ai-engineer/context-window@SF07y6d-JcE1-pzXeBOU7) · [Sampling Parameters](https://roadmap.sh/ai-engineer/sampling-parameters@LbB2PeytxRSuU07Bk0KlJ) · [Streaming Responses](https://roadmap.sh/ai-engineer/streaming-responses@MUDBYjR7uCUZQ-kQxi2K_) · [Choosing the Right Model](https://roadmap.sh/ai-engineer/choosing-the-right-model@zeWoTtAFEpVXDQzWNsha4) · [RAG vs Fine-tuning](https://roadmap.sh/ai-engineer/rag-vs-fine-tuning@qlBEXrbV88e_wAGRwO9hW) · [What are Embeddings](https://roadmap.sh/ai-engineer/what-are-embeddings@--ig0Ume_BnXb9K2U7HJN) · [Chunking](https://roadmap.sh/ai-engineer/chunking@mX987wiZF7p3V_gExrPeX) · [RAG](https://roadmap.sh/ai-engineer/rag@IX1BJWGwGmB4L063g0Frf)
- **Prompt Engineering**: [Long-Context vs RAG](https://roadmap.sh/prompt-engineering/long-context-vs-rag@Hwvyt7mXkmXPIG_kckqbw)

🧪 **Lab**
- [Lab 00 – Thiết lập & Converse API](labs/00-setup-converse/)
- [Lab 01 – RAG từ con số 0](labs/01-rag-from-scratch/)
- [Lab 02 – Bedrock Knowledge Bases](labs/02-knowledge-bases/)

🎯 Task trọng tâm: 1.2, 1.3.3, 1.4, 1.5, 2.4.1, 2.4.2

### Tuần 2 – Guardrails, Prompt Engineering, xử lý dữ liệu
🎬 **Video (≈ 2h25m)**
- Section 2 phần 2: *Multimodal → Well-Architected GenAI Lens* + quiz section 2
- Section 3 phần 1: *Section Intro → Amazon Comprehend Medical* — Bedrock Data Automation, Data Wrangler, Glue Data Quality, Transcribe, Comprehend

🗺️ **roadmap.sh**
- **Prompt Engineering**: [Prompt Structure](https://roadmap.sh/prompt-engineering/prompt-structure@j4fhOFhzKXRfvidO82Ilz) · [System Prompting](https://roadmap.sh/prompt-engineering/system-prompting@fWo39-hehRgwmx7CF36mM) · [One-Shot / Few-Shot](https://roadmap.sh/prompt-engineering/one-shot--few-shot@Iufv_LsgUNls-Alx_Btlh) · [Chain of Thought (CoT)](https://roadmap.sh/prompt-engineering/chain-of-thought-cot@weRaJxEplhKDyFWSMeoyI) · [Delimiters & XML Tags](https://roadmap.sh/prompt-engineering/delimiters--xml-tags@orouYqmSjMdf19hMX8oLj) · [Structured Outputs](https://roadmap.sh/prompt-engineering/structured-outputs@j-PWO-ZmF9Oi9A5bwMRto) · [Prompt Versioning](https://roadmap.sh/prompt-engineering/prompt-versioning@azppUBJJKGLyU1Ouk2C8P) · [Grounding](https://roadmap.sh/prompt-engineering/context-grounding@eYWcI8twTNUC-JftUuu_w) · [Hallucination](https://roadmap.sh/prompt-engineering/hallucination@SWDa3Su3VS815WQbvvNsa)
- **AI Red Teaming**: [Prompt Injection](https://roadmap.sh/ai-red-teaming/prompt-injection@XOrAPDRhBvde9R-znEipH) · [Indirect Injection](https://roadmap.sh/ai-red-teaming/indirect@3_gJRtJSdm2iAfkwmcv0e) · [Jailbreak Techniques](https://roadmap.sh/ai-red-teaming/jailbreak-techniques@Ds8pqn4y9Npo7z6ubunvc)
- **AI Agents**: [Data Privacy + PII Redaction](https://roadmap.sh/ai-agents/data-privacy--pii-redaction@rdlYBJNNyZUshzsJawME4) · [Bias & Toxicity Guardrails](https://roadmap.sh/ai-agents/bias--toxicity-guardrails@EyLo2j8IQsIK91SKaXkmK)

🧪 **Lab**
- [Lab 03 – Bedrock Guardrails & red teaming](labs/03-guardrails/)
- [Lab 04 – Prompt Management & structured output](labs/04-prompt-management/)
- [Lab 05 – Pipeline PII & toxicity với Comprehend](labs/05-comprehend-pii-pipeline/)

🎯 Task trọng tâm: 1.3, 1.6, 3.1, 3.2

### Tuần 3 – Vector stores
🎬 **Video (≈ 2h50m)**
- Section 3 phần 2: *Intro to OpenSearch in GenAI → Re-Ranker Modules in Bedrock* — OpenSearch, S3 Vectors, RDS/Aurora pgvector, DynamoDB, giữ vector store luôn mới, reranker

🗺️ **roadmap.sh**
- **AI Engineer**: [Vector Databases](https://roadmap.sh/ai-engineer/vector-databases@tt9u3oFlsjEMfPyojuqpc) · [Indexing Embeddings](https://roadmap.sh/ai-engineer/indexing-embeddings@5TQnO9B4_LTHwqjI7iHB1) · [Performing Similarity Search](https://roadmap.sh/ai-engineer/performing-similarity-search@ZcbRPtgaptqKqWBgRrEBU) · [Semantic Search](https://roadmap.sh/ai-engineer/semantic-search@eMfcyBxnMY_l_5-8eg6sD) · [RAG and Dynamic Filters](https://roadmap.sh/ai-engineer/rag--dynamic-filters@LnQ2AatMWpExUHcZhDIPd) · [Embedding Models](https://roadmap.sh/ai-engineer/embedding-models@fr0UOXlVVctkk1K84Z8Of)
- **Prompt Engineering**: [Just-in-Time Retrieval](https://roadmap.sh/prompt-engineering/just-in-time-retrieval@VoJ6IV6itMRYZzty3HUYV)
- **AWS**: [DynamoDB](https://roadmap.sh/aws/dynamodb@wGb0TEDnSe_bmv9Krx4qB) · [RDS](https://roadmap.sh/aws/rds@fkMF-2PQZ00UdwxhQt1ds)

🧪 **Lab**
- [Lab 06 – S3 Vectors, hybrid search & rerank](labs/06-vector-search-hybrid-rerank/)

🎯 Task trọng tâm: 1.4, 1.5.3, 1.5.4, 4.2.2

### Tuần 4 – S3 + Agentic AI phần 1
🎬 **Video (≈ 2h)**
- Section 3 phần 3: *S3 Storage Classes → S3 Access Points* + quiz section 3
- Section 4 phần 1: *Section Intro → Agent Squad* — Bedrock Agents, multi-agent, memory, Strands, Agent Squad

🗺️ **roadmap.sh**
- **AI Agents**: [What are AI Agents?](https://roadmap.sh/ai-agents/what-are-ai-agents@aFZAm44nP5NefX_9TpT0A) · [Agent Loop](https://roadmap.sh/ai-agents/agent-loop@Eih4eybuYB3C2So8K0AT3) · [ReAct (Reason + Act)](https://roadmap.sh/ai-agents/react-reason--act@53xDks6JQ33fHMa3XcuCd) · [Tool Definition](https://roadmap.sh/ai-agents/tool-definition@qakbxB8xe7Y8gejC5cZnK) · [LLM Native "Function Calling"](https://roadmap.sh/ai-agents/llm-native-function-calling@aafZxtjxiwzJH1lwHBODi) · [Manual (from scratch)](https://roadmap.sh/ai-agents/manual-from-scratch@US6T5dXM8IY9V2qZnTOFW) · [Stopping Criteria](https://roadmap.sh/ai-agents/stopping-criteria@K0G-Lw069jXUJwZqHtybd) · [Short-Term Memory](https://roadmap.sh/ai-agents/short-term--memory@M3U6RfIqaiut2nuOibY8W) · [Long Term Memory](https://roadmap.sh/ai-agents/long-term-memory@Ue633fz6Xu2wa2-KOAtdP)
- **AWS**: [S3](https://roadmap.sh/aws/s3@PN3xAYfQ-_QgZCRCnsEca) · [Bucket / Object Lifecycle](https://roadmap.sh/aws/bucket--object-lifecycle@8i6zpjkMC_Pg-tDNmrx4n)

🧪 **Lab**
- [Lab 07 – Agent loop từ con số 0](labs/07-agent-loop-from-scratch/)

🎯 Task trọng tâm: 2.1.1, 2.1.2, 2.1.3, 2.1.6, 3.2

### Tuần 5 – Agentic AI phần 2
🎬 **Video (≈ 2h10m)**
- Section 4 phần 2: *AgentCore Introduction → Amazon Quick Hands-On* + quiz section 4 — AgentCore, MCP, OpenAPI tools, human-in-the-loop, Q Apps, Amazon Quick

🗺️ **roadmap.sh**
- **AI Agents**: [Model Context Protocol (MCP)](https://roadmap.sh/ai-agents/model-context-protocol-mcp@1B0IqRNYdtbHDi1jHSXuI) · [MCP Servers](https://roadmap.sh/ai-agents/mcp-servers@yv_-87FVM7WKn5iv6LW9q) · [Creating MCP Servers](https://roadmap.sh/ai-agents/creating-mcp-servers@1NXIN-Hbjl5rPy_mqxQYW) · [Multi-Agents](https://roadmap.sh/ai-agents/multi-agents@FjAYD6ZhAuPcS6gbvBBtE) · [Tool sandboxing / Permissioning](https://roadmap.sh/ai-agents/tool-sandboxing--permissioning@UVzLGXG6K7HQVHmw8ZAv2) · [Human in the Loop Evaluation](https://roadmap.sh/ai-agents/human-in-the-loop-evaluation@rHxdxN97ZcU7MPl8L1jzN)
- **AI Engineer**: [Building an MCP Client](https://roadmap.sh/ai-engineer/building-an-mcp-client@0Rk0rCbmRFJT2GKwUibQS) · [Multi-Agent Systems](https://roadmap.sh/ai-engineer/multi-agents@kG1bkF2oY21CJOm9zhdpn)
- **Prompt Engineering**: [Writing Tool Descriptions](https://roadmap.sh/prompt-engineering/writing-tool-descriptions@FLPjKWbh-e2ESOCnhNScM)
- **AI Red Teaming**: [Agentic AI Security](https://roadmap.sh/ai-red-teaming/agentic-ai-security@FVsKivsJrIb82B0lpPmgw)

🧪 **Lab**
- [Lab 08 – Strands Agents, MCP & AgentCore](labs/08-strands-mcp-agentcore/)

🎯 Task trọng tâm: 2.1, 2.5.5, 5.1.7

### Tuần 6 – Tối ưu vận hành + SageMaker
🎬 **Video (≈ 1h55m)**
- Section 5 – Operational Efficiency & Optimization + quiz
- Section 6 – Managing Models with SageMaker AI + quiz

🗺️ **roadmap.sh**
- **AI Engineer**: [Prompt Caching](https://roadmap.sh/ai-engineer/prompt-caching@bqqY0gsZkBpcHMZw1hcZ5) · [Cost & Latency Monitoring](https://roadmap.sh/ai-engineer/costlatency-monitoring@CG3XTMPug98s-EP0_rn1Y) · [Self-Hosted AI Models](https://roadmap.sh/ai-engineer/self-hosted-models@_qqITQ8O0Q0RWUeZsUXnY) · [Pre-trained Models](https://roadmap.sh/ai-engineer/pre-trained-models@d7fzv_ft12EopsQdmEsel)
- **Prompt Engineering**: [Model Size & Cost](https://roadmap.sh/prompt-engineering/model-size--cost@lPg8HxiQtLqBTYOqVsE7P) · [Context Budgeting](https://roadmap.sh/prompt-engineering/context-budgeting@T2Uk0A5y1Bd4hPeNDH7yq) · [Classification & Routing](https://roadmap.sh/prompt-engineering/classification--routing@Yj4bxqQ-HucNOPlMH9KPq) · [Context Compaction](https://roadmap.sh/prompt-engineering/context-compaction@7zEX143oxzNsCvUbpXjv1)
- **AI Agents**: [Token Based Pricing](https://roadmap.sh/ai-agents/token-based-pricing@1fiWPBV99E2YncqdCgUw2)
- **AWS**: [Quotas](https://roadmap.sh/aws/quotas@PYgs4niQRlLKCBMfM4qf9)

🧪 **Lab**
- [Lab 09 – Tối ưu chi phí & hiệu năng](labs/09-cost-performance/)
- [Lab 10 – SageMaker JumpStart](labs/10-sagemaker-jumpstart/) *(tuỳ chọn — tốn phí GPU theo giờ)*

🎯 Task trọng tâm: Domain 4 (4.1, 4.2), 1.2.3, 1.2.4, 2.2, 2.4.3
✋ **Mốc giữa kỳ**: quiz tổng hợp 15 câu trải đều D1–D4 với skill

### Tuần 7 – Công cụ xây dựng ứng dụng
🎬 **Video (≈ 2h55m)**
- Section 7 – More Tools for Building AI Applications + quiz — Lambda, API Gateway, AppConfig, Step Functions, CI/CD, Outposts/Wavelength, SQS/SNS/EventBridge

🗺️ **roadmap.sh**
- **AWS**: [Lambda](https://roadmap.sh/aws/lambda@741vsAPTXJLVUlazFg0q4) · [Cold Start and Limitations](https://roadmap.sh/aws/cold-start-and-limitations@EuOv19jDSj56Cy7PqvtNv) · [API Gateway](https://roadmap.sh/aws/api-gateway@T0dvezPWX6rAiKweT0TkG) · [Event Bridge / Scheduled Execution](https://roadmap.sh/aws/event-bridge--scheduled-execution@0CUfDEMwCwSHVdqkP8lOG) · [Roles](https://roadmap.sh/aws/roles@7nI202hX41mI5ms9LZonh)
- **Prompt Engineering**: [Prompt Chaining](https://roadmap.sh/prompt-engineering/prompt-chaining@IjVFEJNvVbJXe1sDE02xU)
- **AI Agents**: [DAG Agents](https://roadmap.sh/ai-agents/dag-agents@Ep8RoZSy_Iq_zWXlGQLZo)

🧪 **Lab**
- [Lab 11 – API serverless + đổi model bằng AppConfig](labs/11-serverless-api-appconfig/)
- [Lab 12 – Step Functions prompt chaining](labs/12-stepfunctions-prompt-chaining/)

🎯 Task trọng tâm: 1.2.2, 1.2.3, 2.3, 2.4, 2.5

### Tuần 8 – Governance, QA & Security
🎬 **Video (≈ 3h10m)**
- Section 8 – Governance and QA + quiz — evaluation, ROUGE/BLEU/BERTScore, Bedrock Model Evaluations, CloudWatch, CloudTrail, X-Ray, Lake Formation
- Section 9 – Security, Identity, and Compliance + quiz (đã có Associate → 1.5x, bỏ hands-on)

🗺️ **roadmap.sh**
- **AI Engineer**: [LLM Evaluations](https://roadmap.sh/ai-engineer/llm-evaluations@FJ3ZwbTdiFyebrFi96tnz) · [Model-Based Evals](https://roadmap.sh/ai-engineer/model-based-evals@LJ6_U5lOdc0uRngutj7Ro) · [Human Evals](https://roadmap.sh/ai-engineer/human-evals@QIx5nT75l2Cn2q75-TxfD) · [Regression Testing](https://roadmap.sh/ai-engineer/regression-testing@Bkzi3QyzKyHxcHE7sodRZ) · [LLM Observability](https://roadmap.sh/ai-engineer/llm-observability@1bBgMVISENC-XBwuZFlUk) · [Tracing & Logging](https://roadmap.sh/ai-engineer/tracing--logging@cdapQf0Owxdx6olAHTrbq) · [Production Monitoring](https://roadmap.sh/ai-engineer/production-monitoring@3gwVG4XaO83z3Yzdd84Z-)
- **Prompt Engineering**: [Building Eval Sets](https://roadmap.sh/prompt-engineering/building-eval-sets@qmdlkbTNajQz-9q5WWU2y) · [LLM-as-Judge](https://roadmap.sh/prompt-engineering/llm-as-judge@KbudsXFeMu72RCblJ8SIe)
- **AI Red Teaming**: [Threat Modeling](https://roadmap.sh/ai-red-teaming/threat-modeling@RDOaTBWP3aIJPUp_kcafm) · [API Protection](https://roadmap.sh/ai-red-teaming/api-protection@Tszl26iNBnQBdBEWOueDA)
- **AWS**: [IAM](https://roadmap.sh/aws/iam@xmKeB4hEi2DunmhAsvS1X) · [Cloudwatch](https://roadmap.sh/aws/cloudwatch@VAYxwJH10PFjGS8poKd9-) · [VPC](https://roadmap.sh/aws/vpc@Sv2aT8eI1RvJhvoKVYQEX)

🧪 **Lab**
- [Lab 13 – Observability & evaluation](labs/13-observability-evaluation/)

🎯 Task trọng tâm: Domain 3, Domain 5, 4.3

### Tuần 9 – Các dịch vụ "nên biết" + tradeoffs
🎬 **Video (≈ 5h15m, xem 1.5x còn ≈ 3h30m)**
- Section 10–18 – Services You Should Know (analytics, compute, database, dev tools, ML, management, migration, networking, storage)
- **Section 19 – Notes on GenAI Architectural Tradeoffs** (xem kỹ)

🗺️ **roadmap.sh**
- **AWS**: [Well Architected Framework](https://roadmap.sh/aws/well-architected-framework@eKuC7VmkGVYFnbC2Rvn8D) · [Shared Responsibility Model](https://roadmap.sh/aws/shared-responsibility-model@0flGtxZmxQKxO3c3sguwp) · [ECS](https://roadmap.sh/aws/ecs@EqUT0wpdPRDGtGAZ7nneY) · [Fargate](https://roadmap.sh/aws/fargate@OI8y54RhFpfS_l1L9VTZe) · [ElastiCache](https://roadmap.sh/aws/elasticache@9TcYdsdmvKWWHoyE6uNbC) · [Cloudfront](https://roadmap.sh/aws/cloudfront@zFgnu2fL0EUKIMz9tVH1j)
- **AI Engineer**: [Open vs Closed Source Models](https://roadmap.sh/ai-engineer/closed-vs-open-source-models@RBwGsq9DngUsl8PrrCbqx)

🧪 **Lab**
- [Lab 14 – Capstone: thiết kế (và dựng) AnyChat](labs/14-capstone/): Phần A thiết kế kiến trúc (ADR, tradeoffs, Well-Architected GenAI Lens). Phần B dựng MVP từ các lab trước là tuỳ chọn.

- Ôn lại toàn bộ chủ đề yếu trong PROGRESS.md

### Tuần 10 – Practice exam & thi (≈ 8–10h)
- **Practice Exam 1** trong điều kiện thi thật (180 phút, không tra cứu)
- Review **mọi** câu, kể cả câu đúng: vì sao đúng, vì sao từng đáp án khác sai
- Ôn 2–3 ngày theo domain yếu — mở lại lab tương ứng (bảng domain ↔ lab ở đầu file)
- **Practice Exam 2** → review
- Section 21 – Wrapping Up
- Chạy `bash labs/tools/check_costly_resources.sh` lần cuối
- **Đặt lịch thi khi đạt ≥ 80% ở cả hai đề**

## Chiến thuật phòng thi
- ~2,4 phút/câu. Câu nào quá 3 phút thì đánh dấu và đi tiếp.
- Gạch chân ràng buộc trong đề: *cost-effective, least operational overhead, lowest latency, without code changes…* Phần lớn đáp án sai là đáp án "làm được nhưng vi phạm ràng buộc".
- Đoán sai không bị trừ điểm, đừng bỏ trống.
- Multiple response phải chọn đủ mọi đáp án đúng mới có điểm.

## Tài liệu bổ sung
- Exam guide (link ở đầu file): đọc lại danh sách task trước khi thi.
- AWS Skill Builder: tìm bộ câu hỏi/khoá ôn chính thức cho AIP-C01 (nếu có).
- AWS docs của Bedrock (Knowledge Bases, Guardrails, Model Evaluation, inference options), AgentCore, SageMaker deployment.

## Dùng skill `aip-c01-coach`
Mở Claude Code trong thư mục này rồi hỏi tự nhiên, ví dụ:
- "hôm nay học gì?" · "mình xem xong phần Knowledge Bases rồi"
- "giải thích hierarchical chunking" · "so sánh Bedrock Agents với AgentCore"
- "hướng dẫn mình làm lab 03" · "lab 02 báo lỗi AccessDeniedException"
- "quiz mình 5 câu về Guardrails" · "practice exam 1 mình được 68%, sai mấy câu này…"
- "mình đã sẵn sàng thi chưa?"

Tiến độ được lưu trong [PROGRESS.md](PROGRESS.md).
