# Lab 02 – Bedrock Knowledge Bases

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 1–2 | ~90 phút | < $0.10 với S3 Vectors · ~$0.5–1/giờ nếu chọn OpenSearch Serverless | Console + Python (S3, Knowledge Base, vector store) |

**Exam tasks:** 1.4.1, 1.4.2, 1.4.4, 1.4.5, 1.5.1, 1.5.3, 1.5.4, 3.1.3

**Học trước:** Section 2 – "Bedrock Knowledge Bases", "Hands-On with Knowledge Bases", "Really, don't leave OpenSearch up and running for long!", "Managing Chunking Strategies with Bedrock" · Section 3 – "Amazon S3 Vectors", "Keeping your Vector Store Up to Date"
roadmap.sh: [Vector Databases](https://roadmap.sh/ai-engineer/vector-databases@tt9u3oFlsjEMfPyojuqpc) · [Indexing Embeddings](https://roadmap.sh/ai-engineer/indexing-embeddings@5TQnO9B4_LTHwqjI7iHB1) · [RAG and Dynamic Filters](https://roadmap.sh/ai-engineer/rag-and-dynamic-filters@LnQ2AatMWpExUHcZhDIPd) · [Semantic Search](https://roadmap.sh/ai-engineer/semantic-search@eMfcyBxnMY_l_5-8eg6sD) · [Grounding](https://roadmap.sh/prompt-engineering/grounding@eYWcI8twTNUC-JftUuu_w) · [Buckets / Objects](https://roadmap.sh/aws/buckets--objects@rTgjDj5HqbjRpcJ7PR-EC)

## Mục tiêu
- Dựng một Knowledge Base managed: S3 data source → chunking → Titan embeddings → vector store.
- So sánh **Retrieve** (chỉ lấy chunk) với **RetrieveAndGenerate** (RAG trọn gói, có citations).
- Dùng **metadata filter** (file `.metadata.json`) để loại chính sách đã bị thay thế.
- Cập nhật tài liệu và đồng bộ bằng **ingestion job**.

## Chuẩn bị
- Đã xong Lab 01 (để so sánh với RAG tự viết).
- Quyền IAM: S3, Bedrock (bao gồm `bedrock-agent`), tạo IAM role (console tự tạo service role cho KB), S3 Vectors hoặc OpenSearch Serverless.
- ⚠️ **Chi phí**: chọn **Amazon S3 Vectors** làm vector store (rẻ, tính theo dung lượng và truy vấn). Khoá học dùng OpenSearch Serverless, vốn tính phí theo giờ ngay cả khi không dùng — nếu chọn nó, làm xong trong một buổi và chạy cleanup ngay.

## Các bước

### Bước 1 – Upload tài liệu lên S3
```bash
python labs/02-knowledge-bases/upload_docs.py
```
Quan sát: bucket `aipc01-kb-<account>-<region>`, 6 tài liệu `.md` và 6 file `.md.metadata.json`. Mở một file metadata để xem cấu trúc `metadataAttributes`.
❓ Ngoài năm ban hành, bạn sẽ gắn metadata gì để phục vụ một chatbot dùng chung cho nhiều phòng ban? (Task 1.4.2)

### Bước 2 – Tạo Knowledge Base trong console
Bedrock console → **Knowledge Bases** → **Create** → *Knowledge Base with vector store* (giao diện có thể khác đôi chút — kiểm tra docs):
1. Name: `aipc01-kb`. IAM: *Create and use a new service role*.
2. Data source: **Amazon S3** → chọn bucket ở Bước 1.
3. Parsing: mặc định. **Chunking**: *Default chunking* (thử *Hierarchical* ở phần Thử thách).
4. Embeddings model: **Titan Text Embeddings V2**, 1024 chiều.
5. Vector store: **Quick create a new vector store** → **Amazon S3 Vectors** (khuyến nghị) hoặc OpenSearch Serverless (đắt hơn).
6. Create → mở data source → **Sync**. Chờ trạng thái *Available* / sync *Complete*.
7. Ghi lại **Knowledge Base ID**:
   ```bash
   export KB_ID=<Knowledge base ID>
   ```

❓ Console vừa tạo hộ bạn những gì mà Lab 01 bạn phải tự viết code? Liệt kê theo từng bước của pipeline RAG.

### Bước 3 – Retrieve vs RetrieveAndGenerate, có và không có metadata filter
```bash
python labs/02-knowledge-bases/query_kb.py
python labs/02-knowledge-bases/query_kb.py --year 2026
python labs/02-knowledge-bases/query_kb.py --year 2026 --generate
python labs/02-knowledge-bases/query_kb.py "Can I fly premium economy on a 10-hour flight?" --generate
python labs/02-knowledge-bases/query_kb.py "What is the minimum password length?" --search-type HYBRID
```
Quan sát:
- Không filter: kết quả có thể lẫn `it-security-policy-2024.md` (12 ký tự) với bản 2026 (14 ký tự).
- `--year 2026`: chỉ còn bản hiện hành.
- `--generate`: câu trả lời kèm **citations** trỏ về file S3, và một `sessionId` cho hội thoại nhiều lượt.
- `HYBRID` chỉ chạy với vector store hỗ trợ hybrid search (OpenSearch…); S3 Vectors sẽ báo không hỗ trợ.

❓ Khi nào bạn chọn `Retrieve` + tự gọi Converse thay vì `RetrieveAndGenerate`? (gợi ý: tự kiểm soát prompt, model, guardrail, định dạng output)

### Bước 4 – Cập nhật tài liệu và sync
```bash
python labs/02-knowledge-bases/sync_kb.py --edit
python labs/02-knowledge-bases/sync_kb.py --restore
```
Quan sát: ngay sau khi ghi S3, kết quả **chưa** đổi; sau ingestion job, chunk mới chứa `$250`. Thống kê `modified=1` cho thấy job chỉ xử lý tài liệu thay đổi.
❓ Tài liệu nguồn thay đổi vài lần mỗi ngày. Bạn tự động hoá việc sync thế nào để ít vận hành nhất? (Task 1.4.5)

## Thử thách mở rộng
- Tạo KB thứ hai `aipc01-kb-hier` với **Hierarchical chunking** trên cùng bucket, chạy `query_kb.py` với `KB_ID` của KB mới, so sánh độ dài chunk trả về. (Chiến lược chunking của một data source không đổi được sau khi tạo — kiểm tra docs.) Nhớ chạy cleanup cho cả hai KB.
- Thêm `"department"` filter kết hợp `andAll` trong `vector_config()` của `query_kb.py`, ví dụ chỉ tìm trong tài liệu HR năm 2026.
- Gắn guardrail từ Lab 03 vào `retrieve_and_generate` (tham số `generationConfiguration.guardrailConfiguration`).

## Góc đề thi
- *"Build a RAG chatbot over documents in S3 with the LEAST operational overhead"* → **Bedrock Knowledge Bases** (managed ingestion, chunking, embedding, vector store, `RetrieveAndGenerate` có citations), không tự dựng pipeline trên Lambda + OpenSearch.
- *"Restrict retrieval to documents of the user's department / the current policy year"* → **metadata filtering** với file `.metadata.json`.
- *"Documents in S3 change daily; answers must reflect the latest version"* → chạy **StartIngestionJob** tự động (EventBridge schedule hoặc S3 event → Lambda); ingestion chỉ xử lý thay đổi.
- *"Large vector corpus, infrequent queries, minimize cost"* → **S3 Vectors**; *"need hybrid keyword + semantic search at scale"* → **OpenSearch**.
- *"Responses must cite sources"* → `RetrieveAndGenerate` trả **citations** sẵn.

## Dọn dẹp ⚠️
```bash
python labs/02-knowledge-bases/cleanup.py
```
Script xoá data source → Knowledge Base → vector store (S3 Vectors index/bucket hoặc OpenSearch Serverless collection) → S3 bucket. Nó xoá **mọi** KB ID bạn đã dùng với các script của lab (lưu trong `.state.json`), kể cả KB phụ ở phần Thử thách. KB tạo trong console mà chưa từng dùng với script thì xoá bằng `KB_ID=<id> python labs/02-knowledge-bases/cleanup.py`. Sau đó kiểm tra bằng `bash labs/tools/check_costly_resources.sh`.
