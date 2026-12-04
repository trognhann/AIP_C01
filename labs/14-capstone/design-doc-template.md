# AnyChat – Tài liệu thiết kế

Tác giả: · Ngày: · Phiên bản:

## 1. Tóm tắt (3–5 câu)
AnyChat làm gì, cho ai, kiến trúc chính là gì, chi phí và độ trễ dự kiến.

## 2. Ước lượng tải và chi phí
| Thông số | Giá trị | Cách tính / nguồn |
|---|---|---|
| Số câu hỏi / tháng | | 500 × 10 × 22 |
| Input tokens / câu (system + context + câu hỏi) | | đo ở Lab 09/13 |
| Output tokens / câu | | |
| Model chính / giá (USD / 1M token in, out) | | trang Bedrock pricing |
| Chi phí model / tháng | | |
| Chi phí khác (vector store, Guardrails, logs…) | | |
| **Tổng / tháng** | | so với ngân sách $50 |

## 3. Kiến trúc
```
(vẽ sơ đồ ASCII: người dùng → xác thực → API → guardrail → retrieval → model → tool → response;
 và luồng log / metric / eval)
```

## 4. Quyết định kiến trúc (ADR)

### ADR-1 Retrieval
- **Bối cảnh:**
- **Phương án:** (a) … (b) … (c) …
- **Quyết định:**
- **Hệ quả:** chi phí · độ trễ · vận hành · bảo mật
- **Exam tasks:**

### ADR-2 Model chính, dự phòng, routing
- **Bối cảnh:**
- **Phương án:**
- **Quyết định:**
- **Hệ quả:**
- **Exam tasks:**

### ADR-3 Orchestration của tool
- **Bối cảnh:**
- **Phương án:**
- **Quyết định:**
- **Hệ quả:**
- **Exam tasks:**

### ADR-4 Safety
- **Bối cảnh:**
- **Phương án:**
- **Quyết định:** (liệt kê cụ thể filter, PII entity + hành động mask/block, ngưỡng grounding)
- **Hệ quả:**
- **Exam tasks:**

### ADR-5 API, xác thực, cấu hình
- **Bối cảnh:**
- **Phương án:**
- **Quyết định:**
- **Hệ quả:**
- **Exam tasks:**

### ADR-6 Vận hành: resilience, logging, monitoring, eval
- **Bối cảnh:**
- **Phương án:**
- **Quyết định:**
- **Hệ quả:**
- **Exam tasks:**

## 5. Well-Architected Generative AI Lens – tự review
| Trụ cột | Thiết kế đáp ứng thế nào | Rủi ro còn lại |
|---|---|---|
| Operational Excellence | | |
| Security | | |
| Reliability | | |
| Performance Efficiency | | |
| Cost Optimization | | |
| Sustainability | | |

## 6. Rủi ro và cách giảm thiểu
| Rủi ro | Khả năng | Ảnh hưởng | Giảm thiểu |
|---|---|---|---|
| Model bịa câu trả lời về chính sách | | | |
| Lộ PII trong log | | | |
| Prompt injection qua tài liệu (indirect) | | | |
| Chi phí tăng đột biến | | | |

## 7. Năm câu hỏi tự ra đề
1. Tình huống: … Câu hỏi: … (A) … (B) … (C) … (D) … — Đáp án: … vì …
2.
3.
4.
5.
