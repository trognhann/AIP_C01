"""Bước 1 – Tạo S3 bucket và upload tài liệu mẫu + file .metadata.json (data source cho Knowledge Base)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from botocore.exceptions import ClientError

from common import config
from common.bedrock import DATA_DIR, client
from kb_utils import account_id
from common.lab_utils import run, save_state


def main():
    s3 = client("s3")
    bucket = f"{config.LAB_PREFIX}-kb-{account_id()}-{config.REGION}"
    try:
        if config.REGION == "us-east-1":
            s3.create_bucket(Bucket=bucket)
        else:
            s3.create_bucket(Bucket=bucket, CreateBucketConfiguration={"LocationConstraint": config.REGION})
        print(f"✅ Đã tạo bucket s3://{bucket}")
    except ClientError as e:
        if e.response["Error"]["Code"] != "BucketAlreadyOwnedByYou":
            raise
        print(f"ℹ️  Bucket s3://{bucket} đã có sẵn, dùng lại.")
    s3.put_bucket_tagging(
        Bucket=bucket, Tagging={"TagSet": [{"Key": k, "Value": v} for k, v in config.LAB_TAGS.items()]}
    )
    save_state(__file__, bucket=bucket)

    files = sorted((DATA_DIR / "kb-docs").iterdir())
    for f in files:
        ctype = "application/json" if f.suffix == ".json" else "text/markdown"
        s3.put_object(Bucket=bucket, Key=f.name, Body=f.read_bytes(), ContentType=ctype)
        print(f"  ↑ {f.name}")
    print(f"\n✅ Đã upload {len(files)} file ({len(files) // 2} tài liệu + metadata) lên s3://{bucket}/")
    print(
        "👀 Mỗi tài liệu X.md có file X.md.metadata.json cùng thư mục — Knowledge Base đọc nó để gắn "
        "metadata (department, year, …) vào từng chunk, dùng cho metadata filtering.\n"
        f"Tiếp theo: tạo Knowledge Base trong console với data source = s3://{bucket}/ (README, Bước 2)."
    )


if __name__ == "__main__":
    run(main)
