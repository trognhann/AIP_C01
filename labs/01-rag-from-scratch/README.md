# Lab 01 – RAG từ con số 0

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 1 | ~90 phút | < $0.02 | Chỉ gọi API (index lưu ở file JSON local) |

**Exam tasks:** 1.4.2, 1.5.1, 1.5.2, 1.5.3, 3.1.3, 5.1.6

**Học trước:** Section 2 – "Retrieval-Augmented Generation (RAG)", "Vector Stores and Semantic Search", "Pre-Retrieval and Chunking Strategies", "Optimizing your Vector Store and Embeddings", "Evaluating RAG Performance"
roadmap.sh: [What are Embeddings](https://roadmap.sh/ai-engineer/what-are-embeddings@--ig0Ume_BnXb9K2U7HJN) · [Chunking](https://roadmap.sh/ai-engineer/chunking@mX987wiZF7p3V_gExrPeX) · [Performing Similarity Search](https://roadmap.sh/ai-engineer/performing-similarity-search@ZcbRPtgaptqKqWBgRrEBU) · [Retrieval Process](https://roadmap.sh/ai-engineer/retrieval-process@OCGCzHQM2LQyUWmiqe6E0) · [RAG](https://roadmap.sh/ai-engineer/rag@IX1BJWGwGmB4L063g0Frf) · [RAG and Dynamic Filters](https://roadmap.sh/ai-engineer/rag-and-dynamic-filters@LnQ2AatMWpExUHcZhDIPd) · [RAG vs Fine-tuning](https://roadmap.sh/ai-engineer/rag-vs-fine-tuning@qlBEXrbV88e_wAGRwO9hW) · [Grounding](https://roadmap.sh/prompt-engineering/grounding@eYWcI8twTNUC-JftUuu_w)

## Mục tiêu
- Tự tay làm mọi bước của RAG: **chunk → embed → index → retrieve → prompt → generate**, để hiểu Bedrock Knowledge Bases (Lab 02) làm hộ bạn những gì.
- So sánh 3 chiến lược chunking (fixed-size, theo heading, hierarchical parent/child) và 2 mức số chiều embedding (256 vs 1024).
- Đo chất lượng retrieval bằng **hit@k** trên một golden dataset.
- Thấy vì sao **metadata filter** quan trọng khi kho có tài liệu cũ.

## Chuẩn bị
- Đã xong Lab 00 (venv, credentials, `check_setup.py` chạy OK).
- Dữ liệu: 6 tài liệu tiếng Anh của công ty giả định AnyCompany trong `labs/data/kb-docs/` (mỗi file có `.metadata.json` đi kèm) và 12 câu hỏi mẫu trong `labs/data/golden-qa.jsonl`. Lưu ý có **hai** bản chính sách IT security: 2026 (hiện hành) và 2024 (đã bị thay thế, số liệu khác).

## Các bước

### Bước 1 – So sánh chiến lược chunking (không gọi AWS)
```bash
python labs/01-rag-from-scratch/chunking.py
```
Quan sát: số chunk và độ dài trung bình của từng chiến lược; chunk `fixed` cắt ngang giữa mục "Meals" và "Hotels"; với `hierarchical`, phần được embed (child) ngắn hơn phần đưa cho model (parent).
❓ Tài liệu dài, có cấu trúc heading rõ ràng, câu hỏi thường rất cụ thể. Chiến lược nào cân bằng giữa "tìm chính xác" và "đủ ngữ cảnh"? (Task 1.5.1)

### Bước 2 – Tạo index
```bash
python labs/01-rag-from-scratch/build_index.py --strategy heading --dims 1024
python labs/01-rag-from-scratch/build_index.py --strategy heading --dims 256
```
Quan sát: số lời gọi embedding (= số chunk), kích thước file index 256 vs 1024 chiều.
❓ Nếu đổi từ Titan Text Embeddings V2 sang một embedding model khác, có dùng lại được index cũ không? (Task 1.5.2)

### Bước 3 – Hỏi đáp có trích nguồn
```bash
python labs/01-rag-from-scratch/ask.py "How many days of annual leave do I get after 6 years?"
python labs/01-rag-from-scratch/ask.py "What is the minimum password length?" --show-prompt
python labs/01-rag-from-scratch/ask.py "What is the minimum password length?" --year 2026
python labs/01-rag-from-scratch/ask.py "What is the policy on working remotely from another country?"
```
Quan sát:
- Điểm cosine của top-K và tài liệu nguồn; câu trả lời có `[tên-file]` trích dẫn.
- Câu hỏi về mật khẩu: không filter có thể lấy cả bản 2024 (12 ký tự) lẫn 2026 (14 ký tự); thêm `--year 2026` thì chỉ còn bản hiện hành.
- Câu hỏi không có trong tài liệu: model nên trả lời "không biết" nhờ system prompt (xem `SYSTEM` trong `rag_core.py`).
- `input tokens` lớn hơn nhiều `output tokens` — context chiếm phần lớn chi phí.

❓ Ngoài metadata filter, còn cách nào ngăn tài liệu cũ lọt vào câu trả lời? (gợi ý: vòng đời dữ liệu trong vector store, Task 1.4.5)

### Bước 4 – Đo hit@1 / hit@3
```bash
python labs/01-rag-from-scratch/experiment.py
```
Lần đầu sẽ embed 6 index (vài phút, chi phí < $0.01); các lần sau dùng lại file trong `out/`.
Quan sát: bảng hit@1 / hit@3 theo chiến lược × số chiều; danh sách câu bị top-1 sai; tác động của `year=2026` lên q06/q07.
❓ hit@3 = 100% nhưng người dùng vẫn nhận câu trả lời sai. Lỗi nằm ở bước nào, và bạn đo nó bằng gì? (Task 5.1.5, 5.2.4)

## Thử thách mở rộng
- Trong `rag_core.py`, đổi `fixed_size(text, size=80, overlap=15)` thành `size=30` và `size=200`, chạy lại `experiment.py`. Chunk quá nhỏ và quá lớn ảnh hưởng hit@k thế nào?
- Thêm **query rewriting**: trước khi retrieve, gọi `chat()` để viết lại câu hỏi tiếng Việt thành câu tiếng Anh ngắn gọn, rồi so sánh điểm cosine (Task 1.5.5).
- Thêm tham số `--k 1` và `--k 6` cho `ask.py`, so sánh số input token và chất lượng câu trả lời: top-K lớn hơn không phải lúc nào cũng tốt hơn.

## Góc đề thi
- *"Long, well-structured documents; answers need surrounding context but retrieval must be precise"* → **hierarchical chunking** (tìm bằng child, trả parent).
- *"The knowledge base returns outdated policy versions"* → **metadata filtering** (theo năm/phiên bản) và xoá/đồng bộ tài liệu cũ khỏi vector store; không phải fine-tuning.
- *"Reduce vector storage cost with minimal accuracy loss"* → giảm **số chiều embedding** (Titan V2: 1024 → 512/256), chấp nhận độ chính xác giảm nhẹ; nhớ phải re-embed toàn bộ.
- *"Company data changes daily; model must answer from current documents with citations"* → **RAG**, không phải fine-tuning hay continued pre-training.
- *"Measure whether retrieval returns the right documents"* → chỉ số retrieval (hit@k / context relevance) trên golden dataset — Bedrock có RAG evaluation cho Knowledge Bases (Lab 13).

## Dọn dẹp ⚠️
Không tạo tài nguyên AWS. Có thể xoá `labs/01-rag-from-scratch/out/` (index local) nếu muốn.
