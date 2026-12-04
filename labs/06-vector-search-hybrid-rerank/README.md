# Lab 06 – S3 Vectors, hybrid search & rerank

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 3 | ~60–75 phút | < $0.05 (embedding ~40 chunk, vài truy vấn S3 Vectors, 1–2 lần rerank) | API (S3 Vectors + Bedrock), phần hybrid chạy local |

**Exam tasks:** 1.4.1, 1.4.2, 1.4.5, 1.5.3, 1.5.4, 4.2.2

**Học trước:**
- Khoá Udemy: Section 2 – "Vector Stores and Semantic Search"; Section 3 – "Using and Tuning OpenSearch as a Vector Store", "Amazon S3 Vectors", "Amazon S3 Vectors – Hands On", "Amazon Aurora and the pgvector Extension", "Keeping your Vector Store Up to Date", "Re-Ranker Modules in Bedrock"
- roadmap.sh: [Vector Database](https://roadmap.sh/ai-engineer/vector-database@zZA1FBhf1y4kCoUZ-hM4H) · [Indexing Embeddings](https://roadmap.sh/ai-engineer/indexing-embeddings@5TQnO9B4_LTHwqjI7iHB1) · [Performing Similarity Search](https://roadmap.sh/ai-engineer/performing-similarity-search@ZcbRPtgaptqKqWBgRrEBU) · [Semantic Search](https://roadmap.sh/ai-engineer/semantic-search@eMfcyBxnMY_l_5-8eg6sD) · [RAG and Dynamic Filters](https://roadmap.sh/ai-engineer/rag--dynamic-filters@LnQ2AatMWpExUHcZhDIPd) · [Embeddings and Vector Search](https://roadmap.sh/ai-agents/embeddings-and-vector-search@UIm54UmICKgep6s8Itcyv)

## Mục tiêu
- Tự tạo một vector store managed (Amazon S3 Vectors): bucket, index, ghi vector kèm metadata, truy vấn.
- Thấy tận mắt **metadata filtering** sửa lỗi "tài liệu cũ lọt vào context" như thế nào.
- So sánh **keyword (BM25) – vector – hybrid (RRF)** trên cùng bộ câu hỏi, hiểu khi nào mỗi cách thắng.
- Dùng **Bedrock Rerank API** để xếp lại ứng viên trước khi đưa vào prompt.

## Chuẩn bị
- Đã làm Lab 00 (venv, `aws configure`, model access cho Titan Text Embeddings V2).
- IAM user/role của bạn cần quyền `s3vectors:*` trên bucket `aipc01-vectors-*`, `bedrock:InvokeModel` (embedding) và `bedrock:Rerank` (bước 4).
- Bộ dữ liệu: 6 tài liệu trong `labs/data/kb-docs/` + metadata `.metadata.json` (department, year, doc_type). Chú ý có **hai** chính sách IT: 2024 (đã hết hiệu lực) và 2026.

## Các bước

### Bước 1 – Tạo vector store và nạp dữ liệu
```bash
python labs/06-vector-search-hybrid-rerank/s3vectors_lab.py
```
Script chia mỗi tài liệu theo heading `##` (≈ 40 chunk), chèn tiêu đề tài liệu vào đầu mỗi chunk, tạo embedding 1024 chiều (có cache trong `out/`), rồi tạo vector bucket `aipc01-vectors-<account>` + index `aipc01-kb-docs` (cosine) và `PutVectors` kèm metadata.

Quan sát: `metadata.text` được khai báo **non-filterable** — vẫn trả về cùng kết quả nhưng không lọc được (và không bị giới hạn kích thước như metadata filterable).

❓ Vì sao chèn tiêu đề tài liệu vào đầu từng chunk? Thử tưởng tượng chunk "1. Accounts and passwords" đứng một mình — model có biết nó thuộc chính sách năm nào không?

### Bước 2 – Metadata filtering
Vẫn trong output của bước 1:
- Truy vấn "minimum password length…" **không filter** → chunk của chính sách **2024** có thể nằm trong top kết quả. Nếu đưa vào prompt, model có thể trả lời "12 ký tự" (sai).
- Cùng truy vấn với `filter={"year": {"$eq": 2026}}` → chỉ còn tài liệu hiện hành.
- Câu hỏi mơ hồ "How many days do I have to submit something?" + filter `$and` (department = Finance, year = 2026).

Thử câu hỏi của bạn:
```bash
python labs/06-vector-search-hybrid-rerank/s3vectors_lab.py "Do I need MFA for AWS accounts?"
```
❓ Trong một hệ thống multi-tenant, bạn sẽ đặt `tenant_id` ở đâu và filter thế nào để tenant A không bao giờ thấy tài liệu của tenant B? Filter phía vector store hay lọc sau khi lấy kết quả — cách nào an toàn hơn, vì sao?

### Bước 3 – Keyword vs vector vs hybrid
```bash
python labs/06-vector-search-hybrid-rerank/hybrid_search.py
```
Script cài BM25 thuần Python (thuật toán keyword mặc định của OpenSearch) và gộp với vector search bằng **Reciprocal Rank Fusion** (cộng `1/(60 + thứ hạng)`). So sánh top-3 của mỗi cách cho 3 kiểu câu hỏi:
1. Có tên riêng/con số ("ExpensePro", "deadline") → BM25 thường thắng.
2. Có mã chính xác ("eu-west-1") → BM25 khớp đúng token.
3. Diễn đạt khác hẳn tài liệu (không có chữ "phishing") → vector thắng.

❓ Vì sao RRF không cần chuẩn hoá điểm BM25 (không giới hạn trên) và cosine (−1..1)? Khi nào bạn muốn tăng trọng số cho một phía?

### Bước 4 – Rerank
```bash
python labs/06-vector-search-hybrid-rerank/rerank.py
```
Lấy 8 ứng viên bằng vector search, gửi cho Bedrock Rerank API, giữ lại 3. Quan sát chunk nào được đẩy lên/xuống.

Nếu báo lỗi model/Region: rerank model chỉ có ở một số Region (mặc định script dùng `us-west-2`) — đổi `LAB_RERANK_REGION` / `LAB_RERANK_MODEL_ARN` theo docs (kiểm tra docs).

❓ Reranker chính xác hơn embedding, vậy sao không rerank toàn bộ kho tài liệu?

### Bước 5 (tuỳ chọn) – Hybrid search native của S3 Vectors
```bash
python labs/06-vector-search-hybrid-rerank/s3vectors_hybrid.py
```
S3 Vectors có tính năng full-text search trên metadata key (`textSearchConfigurations`) và truy vấn hybrid (`queryVector` + `queryTexts`, trộn bằng RRF). Đây là tính năng mới, có thể chưa có ở Region của bạn hoặc cần boto3 mới (kiểm tra docs) — lỗi thì bỏ qua, bước 3 đã minh hoạ cùng ý tưởng.

❓ So với tự cài BM25 + RRF ở bước 3, dùng tính năng managed thay đổi gì về "operational overhead"?

### Bước 6 (đọc hiểu, tuỳ chọn) – Cùng bài toán trên Aurora PostgreSQL + pgvector
Nếu bạn có PostgreSQL với extension `pgvector` (Aurora, RDS, hoặc Docker local), đây là SQL tương đương:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE chunks (id text PRIMARY KEY, department text, year int, content text, embedding vector(1024));
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);

-- vector search + metadata filter bằng WHERE thông thường
SELECT id, 1 - (embedding <=> :query_vec) AS similarity
FROM chunks WHERE year = 2026
ORDER BY embedding <=> :query_vec LIMIT 4;

-- keyword search bằng full-text search có sẵn của PostgreSQL
SELECT id FROM chunks
WHERE to_tsvector('english', content) @@ plainto_tsquery('english', 'ExpensePro deadline');
```
❓ Công ty đã chạy Aurora PostgreSQL cho dữ liệu nghiệp vụ và muốn JOIN kết quả vector với bảng `employees`. Chọn pgvector hay S3 Vectors?

## Thử thách mở rộng
1. Đổi `DIMENSIONS` trong `chunks.py` thành 256, chạy lại bước 3 (cache theo số chiều nên sẽ tạo embedding mới). Thứ hạng thay đổi nhiều không? Kích thước vector giảm 4 lần nghĩa là gì với chi phí lưu trữ?
2. Sửa một câu trong `labs/data/kb-docs/expense-policy.md` (bản copy của bạn), chạy lại bước 1: vì `key` giống nhau nên `PutVectors` **ghi đè** — đây chính là incremental update (Task 1.4.5). Chunk bị xoá khỏi tài liệu thì sao? (gợi ý: `DeleteVectors`).
3. Thêm trọng số vào RRF (vd. nhân 2 cho BM25) và tìm một câu hỏi mà trọng số đó giúp ích.

## Góc đề thi
- *RAG trả lời theo chính sách đã hết hiệu lực dù tài liệu mới đã được nạp* → thêm metadata (năm/phiên bản/trạng thái) và **metadata filter** khi truy vấn, đồng thời xoá/đánh dấu tài liệu cũ trong pipeline đồng bộ — đúng như bước 2.
- *Người dùng tìm bằng mã sản phẩm/mã lỗi chính xác, semantic search trả về kết quả "na ná"* → **hybrid search** (keyword + vector), vd. OpenSearch hybrid query hoặc hybrid của Knowledge Bases.
- *Top-K có chunk đúng nhưng nằm cuối, câu trả lời kém, muốn cải thiện mà không đổi embedding model* → thêm **reranker** (Bedrock rerank model) sau bước retrieve.
- *Hàng chục triệu vector, truy vấn thưa thớt, ưu tiên chi phí thấp, chấp nhận latency dưới giây* → **Amazon S3 Vectors**; cần latency vài ms, hybrid phức tạp, tải truy vấn cao → OpenSearch.
- *Đã dùng PostgreSQL, cần SQL join giữa dữ liệu quan hệ và vector* → **Aurora PostgreSQL + pgvector**.

## Dọn dẹp ⚠️
```bash
python labs/06-vector-search-hybrid-rerank/cleanup.py
```
Xoá các index (`aipc01-kb-docs`, `aipc01-kb-hybrid`) và vector bucket. S3 Vectors tính phí theo dung lượng lưu trữ và truy vấn nên chi phí lab rất nhỏ, nhưng vẫn nên xoá. Thư mục `out/` chỉ là cache embedding local.
