"""Lab 06 – Bước 4: lấy top-8 bằng vector search rồi xếp lại bằng Bedrock Rerank API.

    python labs/06-vector-search-hybrid-rerank/rerank.py
    python labs/06-vector-search-hybrid-rerank/rerank.py "câu hỏi của bạn"

Rerank model chỉ có ở một số Region (mặc định dùng LAB_RERANK_REGION=us-west-2) — kiểm tra docs.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import chunks
from botocore.exceptions import ClientError  # noqa: E402

from chunks import DIMENSIONS, embed_chunks, hint, make_chunks  # noqa: E402
from common import config  # noqa: E402
from common.bedrock import client, cosine, embed  # noqa: E402

CANDIDATES = 8
KEEP = 3


def main() -> None:
    question = sys.argv[1] if len(sys.argv) > 1 else "Can I bring my partner to a client dinner and expense the wine?"
    chunks = make_chunks()
    vectors = embed_chunks(chunks)
    qv = embed(question, dimensions=DIMENSIONS)
    scored = sorted(((cosine(qv, vectors[c["id"]]), c) for c in chunks), key=lambda x: x[0], reverse=True)
    candidates = [c for _, c in scored[:CANDIDATES]]

    print(f"❓ {question}\n\n1) Vector search – top {CANDIDATES} ứng viên:")
    for i, (s, c) in enumerate(scored[:CANDIDATES], 1):
        print(f"   {i}. cosine={s:.3f}  {c['doc']} › {c['section']}")

    resp = client("bedrock-agent-runtime", region=config.RERANK_REGION).rerank(
        queries=[{"type": "TEXT", "textQuery": {"text": question}}],
        sources=[
            {"type": "INLINE", "inlineDocumentSource": {"type": "TEXT", "textDocument": {"text": c["text"]}}}
            for c in candidates
        ],
        rerankingConfiguration={
            "type": "BEDROCK_RERANKING_MODEL",
            "bedrockRerankingConfiguration": {
                "numberOfResults": KEEP,
                "modelConfiguration": {"modelArn": config.RERANK_MODEL_ARN},
            },
        },
    )
    print(f"\n2) Sau rerank – chỉ giữ {KEEP} chunk đưa vào prompt:")
    for r in resp["results"]:
        c = candidates[r["index"]]
        print(f"   relevance={r['relevanceScore']:.3f}  (vị trí cũ #{r['index'] + 1})  {c['doc']} › {c['section']}")
    print("\n👉 Embedding so sánh câu hỏi và chunk một cách độc lập (bi-encoder, nhanh). Reranker đọc câu hỏi")
    print("   CÙNG chunk (cross-encoder) nên chính xác hơn nhưng chậm/đắt hơn → chỉ chạy trên vài chục ứng viên.")
    print("👉 Ít chunk hơn nhưng đúng hơn = ít token đầu vào hơn và ít nhiễu hơn cho model.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        print(hint(e))
        sys.exit(
            f"Nếu lỗi liên quan đến model/Region: rerank model có thể chưa có ở {config.RERANK_REGION} "
            "hoặc tài khoản chưa có quyền. Thử: export LAB_RERANK_REGION=<region khác> (kiểm tra docs)."
        )
