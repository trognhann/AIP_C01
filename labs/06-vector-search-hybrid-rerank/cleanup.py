"""Lab 06 – Dọn dẹp: xoá các index và vector bucket S3 Vectors mà lab đã tạo.

    python labs/06-vector-search-hybrid-rerank/cleanup.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import chunks
from botocore.exceptions import ClientError  # noqa: E402

from chunks import STATE, load_state  # noqa: E402
from common.bedrock import client  # noqa: E402

GONE = {"NotFoundException", "ResourceNotFoundException"}


def main() -> None:
    state = load_state()
    if "bucket" not in state:
        print("Không có gì để xoá (.state.json không có vector bucket).")
        return
    s3v, bucket = client("s3vectors"), state["bucket"]
    for index in state.get("indexes", []):
        try:
            s3v.delete_index(vectorBucketName=bucket, indexName=index)
            print(f"🗑  Đã xoá index {index}")
        except ClientError as e:
            if e.response["Error"]["Code"] not in GONE:
                raise
    try:
        s3v.delete_vector_bucket(vectorBucketName=bucket)
        print(f"🗑  Đã xoá vector bucket {bucket}")
    except ClientError as e:
        if e.response["Error"]["Code"] not in GONE:
            raise
    STATE.unlink(missing_ok=True)
    print("✅ Xong. Embedding cache trong out/ là file local, giữ lại hay xoá đều được.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ Xoá thủ công trong console S3 → Vector buckets nếu cần.")
