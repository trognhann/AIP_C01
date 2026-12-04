"""Lab 06 – Bước 3: so sánh keyword search (BM25), vector search và hybrid (Reciprocal Rank Fusion).

Chạy hoàn toàn local (chỉ gọi Bedrock để tạo embedding, có cache):
    python labs/06-vector-search-hybrid-rerank/hybrid_search.py
    python labs/06-vector-search-hybrid-rerank/hybrid_search.py "câu hỏi của bạn"
"""
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import chunks
from botocore.exceptions import ClientError  # noqa: E402

from chunks import DIMENSIONS, embed_chunks, hint, make_chunks  # noqa: E402
from common.bedrock import cosine, embed  # noqa: E402

STOPWORDS = set("a an and are as at be by can do does for from how i in is it my of on or the to what when where which who with you your".split())


def tokenize(text: str) -> list[str]:
    # Giữ nguyên token có gạch nối (eu-west-1) để khớp chính xác mã/tên riêng.
    return [t for t in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()) if t not in STOPWORDS]


class BM25:
    """BM25 tối giản — thuật toán keyword search mà OpenSearch dùng mặc định."""

    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.docs = [Counter(tokenize(d)) for d in docs]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lens) / len(self.lens)
        self.k1, self.b = k1, b
        df = Counter(t for d in self.docs for t in d)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: str) -> list[float]:
        out = []
        for d, length in zip(self.docs, self.lens):
            s = 0.0
            for t in tokenize(query):
                if t in d:
                    tf = d[t]
                    s += self.idf[t] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * length / self.avg))
            out.append(s)
        return out


def rank(scores: list[float]) -> list[int]:
    return sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    """Reciprocal Rank Fusion: cộng 1/(k + thứ hạng) từ mỗi danh sách. Không cần chuẩn hoá điểm
    giữa BM25 (không giới hạn) và cosine (−1..1) — đó là lý do RRF phổ biến cho hybrid search."""
    fused = Counter()
    for ranking in rankings:
        for pos, idx in enumerate(ranking):
            fused[idx] += 1 / (k + pos + 1)
    return [i for i, _ in fused.most_common()]


def compare(question: str, chunks: list[dict], vectors: dict, bm25: BM25, top: int = 3) -> None:
    kw = rank(bm25.scores(question))
    qv = embed(question, dimensions=DIMENSIONS)
    vec = rank([cosine(qv, vectors[c["id"]]) for c in chunks])
    hyb = rrf([kw, vec])
    print(f"\n❓ {question}")
    for label, order in (("BM25  ", kw), ("Vector", vec), ("Hybrid", hyb)):
        names = " | ".join(f"{chunks[i]['doc'].replace('.md', '')} › {chunks[i]['section'][:28]}" for i in order[:top])
        print(f"   {label}: {names}")


def main() -> None:
    chunks = make_chunks()
    vectors = embed_chunks(chunks)
    bm25 = BM25([c["text"] for c in chunks])

    if len(sys.argv) > 1:
        compare(sys.argv[1], chunks, vectors, bm25)
        return

    compare("Which tool do I use to submit expenses, and what is the deadline?", chunks, vectors, bm25)
    print("   👉 Tên riêng (ExpensePro) và con số: keyword search thường mạnh.")
    compare("Which customers have their data in eu-west-1?", chunks, vectors, bm25)
    print("   👉 Mã chính xác như 'eu-west-1': BM25 khớp đúng token; vector có thể chỉ thấy 'nói về Region'.")
    compare("Someone emailed me pretending to be IT and asked for my login. What should I do?", chunks, vectors, bm25)
    print("   👉 Câu hỏi diễn đạt khác hoàn toàn tài liệu (không có chữ 'phishing'): vector search hiểu ý nghĩa.")
    print("\nHybrid lấy điểm mạnh của cả hai → đây là lý do đề thi hay chọn 'hybrid search' khi truy vấn")
    print("vừa có thuật ngữ chính xác vừa có ngôn ngữ tự nhiên (Task 1.5.4).")
    print("\nTiếp theo: python labs/06-vector-search-hybrid-rerank/rerank.py")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(hint(e))
