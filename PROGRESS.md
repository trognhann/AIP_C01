# Tiến độ ôn thi AIP-C01

> Skill `aip-c01-coach` đọc và cập nhật file này. Giữ đúng định dạng checkbox và các bảng.

## Thông tin người học
- Ngày bắt đầu: 2026-12-07
- Ngày thi dự kiến: 2027-02-15 (đề xuất ~2–2,5 tháng, chưa đặt lịch)
- Giờ học mỗi tuần: 8 giờ (~10–11 tiết × 45 phút/tuần)
- Nền tảng: SAA-C03, MLA-C02 (beta), AIF-C01 (xem 1.5x & bỏ hands-on cơ bản Section 9–18, chỉ làm quiz xác nhận)

## Lộ trình

### Tuần 1 – Khởi động, Bedrock & RAG cơ bản (2026-12-07 → 2026-12-13)
- [ ] Đọc exam guide AIP-C01
- [ ] roadmap.sh tuần 1 (11 chủ đề: LLM, token, sampling, embeddings, chunking, RAG)
- [ ] Section 1 – Introduction + tạo billing alarm
- [ ] Section 2 phần 1: Section Intro → Evaluating RAG Performance
- [ ] Lab 00 – Thiết lập & Converse API
- [ ] Lab 01 – RAG từ con số 0
- [ ] Lab 02 – Bedrock Knowledge Bases (đã chạy cleanup)
- [ ] Quiz tuần 1 với skill

### Tuần 2 – Guardrails, Prompt Engineering, xử lý dữ liệu (2026-12-14 → 2026-12-20)
- [ ] roadmap.sh tuần 2 (14 chủ đề: prompt structure, structured outputs, grounding, prompt injection, PII)
- [ ] Section 2 phần 2: Multimodal → Well-Architected GenAI Lens
- [ ] Quiz Section 2 (của khoá)
- [ ] Section 3 phần 1: Section Intro → Amazon Comprehend Medical
- [ ] Lab 03 – Bedrock Guardrails & red teaming (đã chạy cleanup)
- [ ] Lab 04 – Prompt Management & structured output (đã chạy cleanup)
- [ ] Lab 05 – Pipeline PII & toxicity với Comprehend
- [ ] Ghi chú notes/s02-bedrock.md
- [ ] Quiz tuần 2 với skill

### Tuần 3 – Vector stores (2026-12-21 → 2026-12-27)
- [ ] roadmap.sh tuần 3 (9 chủ đề: vector databases, similarity search, dynamic filters)
- [ ] Section 3 phần 2a: Intro to OpenSearch → Using and Tuning OpenSearch as a Vector Store
- [ ] Section 3 phần 2b: Amazon S3 Vectors → Amazon Aurora and the pgvector Extension
- [ ] Section 3 phần 2c: Amazon DynamoDB → Re-Ranker Modules in Bedrock
- [ ] Lab 06 – S3 Vectors, hybrid search & rerank (đã chạy cleanup)
- [ ] Quiz tuần 3 với skill

### Tuần 4 – S3 + Agentic AI phần 1 (2026-12-28 → 2027-01-03)
- [ ] roadmap.sh tuần 4 (11 chủ đề: agent loop, ReAct, function calling, memory)
- [ ] Section 3 phần 3: S3 Storage Classes → S3 Access Points
- [ ] Quiz Section 3 (của khoá)
- [ ] Ghi chú notes/s03-data.md
- [ ] Section 4 phần 1: Section Intro → Agent Squad
- [ ] Lab 07 – Agent loop từ con số 0
- [ ] Quiz tuần 4 với skill

### Tuần 5 – Agentic AI phần 2 (2027-01-04 → 2027-01-10)
- [ ] roadmap.sh tuần 5 (10 chủ đề: MCP, multi-agent, tool permissioning, agentic security)
- [ ] Section 4 phần 2a: AgentCore Introduction → AgentCore Evaluators
- [ ] Section 4 phần 2b: MCP → Amazon Quick Hands-On
- [ ] Quiz Section 4 (của khoá)
- [ ] Lab 08 – Strands Agents, MCP & AgentCore
- [ ] Ghi chú notes/s04-agentic.md

### Tuần 6 – Tối ưu vận hành + SageMaker (2027-01-11 → 2027-01-17)
- [ ] roadmap.sh tuần 6 (10 chủ đề: prompt caching, cost & latency, routing, context budgeting)
- [ ] Section 5 – Operational Efficiency and Optimization + quiz
- [ ] Section 6 – Managing Models with SageMaker AI + quiz
- [ ] Lab 09 – Tối ưu chi phí & hiệu năng
- [ ] Lab 10 – SageMaker JumpStart (tuỳ chọn; đã xoá endpoint)
- [ ] Ghi chú notes/s05-s06.md
- [ ] Mốc giữa kỳ: quiz tổng hợp 15 câu D1–D4

### Tuần 7 – Công cụ xây dựng ứng dụng (2027-01-18 → 2027-01-24)
- [ ] roadmap.sh tuần 7 (7 chủ đề: Lambda, API Gateway, EventBridge, prompt chaining)
- [ ] Section 7 phần 1: Lambda → Lab Prompt Chaining with Step Functions
- [ ] Section 7 phần 2: CodePipeline → AWS Outposts and GenAI
- [ ] Section 7 phần 3: AWS Wavelength → Amazon AppFlow + quiz
- [ ] Lab 11 – API serverless + đổi model bằng AppConfig (đã xoá stack)
- [ ] Lab 12 – Step Functions prompt chaining (đã xoá stack)
- [ ] Ghi chú notes/s07-tools.md

### Tuần 8 – Governance, QA & Security (2027-01-25 → 2027-01-31)
- [ ] roadmap.sh tuần 8 (14 chủ đề: evaluations, LLM-as-judge, observability, threat modeling)
- [ ] Section 8 – Governance and QA + quiz
- [ ] Section 9 – Security, Identity, and Compliance + quiz
- [ ] Lab 13 – Observability & evaluation (đã tắt invocation logging)
- [ ] Ghi chú notes/s08-s09.md
- [ ] Quiz tuần 8 với skill (D3 + D5)

### Tuần 9 – Dịch vụ "nên biết" + tradeoffs (2027-02-01 → 2027-02-07)
- [ ] roadmap.sh tuần 9 (7 chủ đề: Well-Architected, shared responsibility, containers, caching)
- [ ] Section 10–13 (Analytics, Compute/Container, Database, Developer Tools)
- [ ] Section 14–18 (ML, Management, Migration, Networking, Storage)
- [ ] Section 19 – Notes on GenAI Architectural Tradeoffs
- [ ] Lab 14 – Capstone: bản thiết kế kiến trúc + ADR
- [ ] Ôn hết chủ đề yếu đang mở

### Tuần 10 – Practice exam & thi (2027-02-08 → 2027-02-14)
- [ ] Practice Exam 1 (180 phút, điều kiện thi thật)
- [ ] Review toàn bộ Practice Exam 1
- [ ] Ôn domain yếu (mở lại lab tương ứng)
- [ ] Practice Exam 2
- [ ] Review toàn bộ Practice Exam 2
- [ ] Section 21 – Wrapping Up
- [ ] Chạy labs/tools/check_costly_resources.sh — không còn tài nguyên tốn phí
- [ ] Đặt lịch thi (≥ 80% cả hai đề)

## Điểm số
| Ngày | Loại | Điểm | Ghi chú |
|---|---|---|---|

## Chủ đề yếu
| Chủ đề | Task | Lần sai | Lần ôn gần nhất | Trạng thái |
|---|---|---|---|---|

## Nhật ký học
| Ngày | Nội dung | Thời gian | Ghi chú |
|---|---|---|---|
| 2026-12-07 | Section 1 – Bài 2: Course Overview + tạo notes/s01-introduction.md | ~10m | Đang đăng ký lại tài khoản AWS; còn nốt Section 1 & billing alarm |
