"""Lab 06 – Bước 5 (tuỳ chọn): hybrid search native của S3 Vectors (full-text + vector, trộn bằng RRF).

Đây là tính năng mới của S3 Vectors (tham số textSearchConfigurations / queryTexts). Có thể chưa có ở
mọi Region hoặc cần boto3 mới — kiểm tra docs. Nếu lỗi, bỏ qua bước này: bước 3 đã minh hoạ cùng ý tưởng.

    python labs/06-vector-search-hybrid-rerank/s3vectors_hybrid.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import chunks
from botocore.exceptions import ClientError  # noqa: E402

from chunks import DIMENSIONS, embed_chunks, hint, load_state, make_chunks, save_state  # noqa: E402
from common import config  # noqa: E402
from common.bedrock import client, embed  # noqa: E402

INDEX = f"{config.LAB_PREFIX}-kb-hybrid"


def main() -> None:
    state = load_state()
    if "bucket" not in state:
        sys.exit("Chạy s3vectors_lab.py trước để tạo vector bucket.")
    bucket, s3v = state["bucket"], client("s3vectors")

    try:
        s3v.create_index(
            vectorBucketName=bucket,
            indexName=INDEX,
            dataType="float32",
            dimension=DIMENSIONS,
            distanceMetric="cosine",
            metadataConfiguration={
                "nonFilterableMetadataKeys": ["text"],
                # Cho phép tìm full-text (BM25) trên key "text" dù nó non-filterable.
                "textSearchConfigurations": [{"metadataKey": "text", "language": "en"}],
            },
            tags=config.LAB_TAGS,
        )
        print(f"✅ Đã tạo index {INDEX} có full-text search")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ConflictException":
            raise
    state["indexes"] = sorted(set(state.get("indexes", [])) | {INDEX})
    save_state(state)

    chunks = make_chunks()
    vectors = embed_chunks(chunks)
    s3v.put_vectors(
        vectorBucketName=bucket,
        indexName=INDEX,
        vectors=[
            {"key": c["id"], "data": {"float32": vectors[c["id"]]}, "metadata": {"doc": c["doc"], "section": c["section"], "text": c["text"]}}
            for c in chunks
        ],
    )
    time.sleep(5)  # analyzer full-text có thể cần thời gian build (status BUILDING → ACTIVE)

    q = "Which customers have their data in eu-west-1?"
    resp = s3v.query_vectors(
        vectorBucketName=bucket,
        indexName=INDEX,
        topK=3,
        queryVector={"float32": embed(q, dimensions=DIMENSIONS)},
        queryTexts=[{"text": "eu-west-1", "metadataKey": "text"}],
        returnMetadata=True,
        returnScores=True,
    )
    print(f"\n❓ {q}  (hybrid: vector + full-text 'eu-west-1')")
    for r in resp["vectors"]:
        s = r.get("scores", {})
        print(f"   fused(RRF)={s.get('fused')}  bm25={s.get('bm25Scores')}  vectorDistance={s.get('vectorDistance')}  {r['key']}")
    print("\n👉 Cùng ý tưởng với bước 3, nhưng do dịch vụ managed làm — ít code, ít vận hành hơn.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        print(hint(e))
        sys.exit("Tính năng hybrid của S3 Vectors có thể chưa khả dụng ở Region này (kiểm tra docs). Có thể bỏ qua bước này.")
