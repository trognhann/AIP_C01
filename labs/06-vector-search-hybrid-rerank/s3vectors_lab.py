"""Lab 06 – Bước 1–2: lưu embedding vào Amazon S3 Vectors và truy vấn có metadata filter.

Chạy: python labs/06-vector-search-hybrid-rerank/s3vectors_lab.py
      python labs/06-vector-search-hybrid-rerank/s3vectors_lab.py "câu hỏi của bạn"
Chạy lại nhiều lần được: bucket/index đã có thì dùng lại.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import chunks
from botocore.exceptions import ClientError  # noqa: E402

from chunks import DIMENSIONS, embed_chunks, hint, load_state, make_chunks, save_state  # noqa: E402
from common import config  # noqa: E402
from common.bedrock import client, embed  # noqa: E402

INDEX = f"{config.LAB_PREFIX}-kb-docs"


def ensure_bucket_and_index(s3v, state: dict) -> dict:
    if "bucket" not in state:
        account = client("sts").get_caller_identity()["Account"]
        state["bucket"] = f"{config.LAB_PREFIX}-vectors-{account}"
    bucket = state["bucket"]
    try:
        s3v.create_vector_bucket(vectorBucketName=bucket, tags=config.LAB_TAGS)
        print(f"✅ Đã tạo vector bucket {bucket}")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ConflictException":
            raise
        print(f"ℹ️  Vector bucket {bucket} đã tồn tại — dùng lại")
    try:
        s3v.create_index(
            vectorBucketName=bucket,
            indexName=INDEX,
            dataType="float32",
            dimension=DIMENSIONS,
            distanceMetric="cosine",
            # "text" có thể dài → để non-filterable (không lọc được nhưng vẫn trả về cùng kết quả).
            metadataConfiguration={"nonFilterableMetadataKeys": ["text"]},
            tags=config.LAB_TAGS,
        )
        print(f"✅ Đã tạo index {INDEX} ({DIMENSIONS} chiều, cosine)")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ConflictException":
            raise
        print(f"ℹ️  Index {INDEX} đã tồn tại — dùng lại")
    state["indexes"] = sorted(set(state.get("indexes", [])) | {INDEX})
    save_state(state)
    return state


def load_vectors(s3v, bucket: str) -> None:
    chunks = make_chunks()
    vectors = embed_chunks(chunks)
    items = [
        {
            "key": c["id"],
            "data": {"float32": vectors[c["id"]]},
            "metadata": {k: c[k] for k in ("doc", "section", "department", "year", "doc_type", "text")},
        }
        for c in chunks
    ]
    # PutVectors nhận tối đa vài trăm vector mỗi lần (kiểm tra docs) → chia lô cho an toàn.
    for i in range(0, len(items), 100):
        s3v.put_vectors(vectorBucketName=bucket, indexName=INDEX, vectors=items[i : i + 100])
    print(f"✅ Đã ghi {len(items)} vector (cùng key → ghi đè, nên chạy lại không bị trùng)")


def search(s3v, bucket: str, question: str, flt: dict | None = None, top_k: int = 4) -> list[dict]:
    kwargs = dict(
        vectorBucketName=bucket,
        indexName=INDEX,
        queryVector={"float32": embed(question, dimensions=DIMENSIONS)},
        topK=top_k,
        returnMetadata=True,
        returnDistance=True,
    )
    if flt:
        kwargs["filter"] = flt
    return s3v.query_vectors(**kwargs)["vectors"]


def show(title: str, results: list[dict]) -> None:
    print(f"\n🔎 {title}")
    for r in results:
        m = r.get("metadata", {})
        print(f"   distance={r.get('distance', 0):.3f}  [{m.get('department')}/{m.get('year')}] {r['key']} – {m.get('section')}")


def main() -> None:
    s3v = client("s3vectors")
    state = ensure_bucket_and_index(s3v, load_state())
    bucket = state["bucket"]
    load_vectors(s3v, bucket)

    if len(sys.argv) > 1:
        show(sys.argv[1], search(s3v, bucket, sys.argv[1]))
        return

    q = "What is the minimum password length and is MFA required for VPN?"
    show(f"Không filter: {q}", search(s3v, bucket, q))
    print("   👉 Để ý: chunk của chính sách 2024 (đã hết hiệu lực) có thể lọt vào top kết quả.")

    show("Filter year = 2026", search(s3v, bucket, q, {"year": {"$eq": 2026}}))
    print("   👉 Metadata filter loại tài liệu cũ TRƯỚC khi model đọc context → không còn câu trả lời mâu thuẫn.")

    q2 = "How many days do I have to submit something?"
    show(f"Câu hỏi mơ hồ, không filter: {q2}", search(s3v, bucket, q2))
    show(
        "Filter department = Finance AND year = 2026",
        search(s3v, bucket, q2, {"$and": [{"department": {"$eq": "Finance"}}, {"year": {"$eq": 2026}}]}),
    )
    print("   👉 Filter theo phòng ban giống cách lọc theo tenant/quyền truy cập trong hệ thống multi-tenant.")
    print("\nTiếp theo: python labs/06-vector-search-hybrid-rerank/hybrid_search.py")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(hint(e))
