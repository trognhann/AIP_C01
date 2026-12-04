"""Dọn dẹp Lab 02: data source → Knowledge Base → vector store → S3 bucket.

    python labs/02-knowledge-bases/cleanup.py          # hỏi xác nhận trước khi xoá
    python labs/02-knowledge-bases/cleanup.py --yes    # không hỏi
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import os
import time

from botocore.exceptions import ClientError

from common.bedrock import client
from common.lab_utils import clear_state, confirm, load_state, run


def describe_vector_store(storage: dict) -> str:
    t = storage.get("type")
    if t == "S3_VECTORS":
        c = storage["s3VectorsConfiguration"]
        return f"S3 Vectors index {c.get('indexArn') or c.get('indexName')} trong bucket {c.get('vectorBucketArn')}"
    if t == "OPENSEARCH_SERVERLESS":
        return f"OpenSearch Serverless collection {storage['opensearchServerlessConfiguration']['collectionArn']}"
    return f"vector store loại {t} (xoá thủ công trong console)"


def delete_kb(kid: str):
    agent = client("bedrock-agent")
    kb = agent.get_knowledge_base(knowledgeBaseId=kid)["knowledgeBase"]
    storage = kb["storageConfiguration"]
    print(f"Sẽ xoá: Knowledge Base {kb['name']} ({kid}), data source của nó, và {describe_vector_store(storage)}")
    if not confirm("Tiếp tục?"):
        sys.exit("Đã huỷ.")

    for ds in agent.list_data_sources(knowledgeBaseId=kid)["dataSourceSummaries"]:
        agent.delete_data_source(knowledgeBaseId=kid, dataSourceId=ds["dataSourceId"])
        print(f"  🗑  data source {ds['dataSourceId']}")
    time.sleep(5)
    agent.delete_knowledge_base(knowledgeBaseId=kid)
    print(f"  🗑  knowledge base {kid} (đang xoá…)")
    for _ in range(36):  # chờ tối đa ~3 phút trước khi xoá vector store bên dưới
        try:
            agent.get_knowledge_base(knowledgeBaseId=kid)
            time.sleep(5)
        except ClientError as e:
            if e.response["Error"]["Code"] == "ResourceNotFoundException":
                break
            raise

    t = storage.get("type")
    if t == "S3_VECTORS":
        c = storage["s3VectorsConfiguration"]
        s3v = client("s3vectors")
        if c.get("indexArn"):
            s3v.delete_index(indexArn=c["indexArn"])
        elif c.get("indexName"):
            s3v.delete_index(vectorBucketArn=c["vectorBucketArn"], indexName=c["indexName"])
        print("  🗑  S3 Vectors index")
        remaining = s3v.list_indexes(vectorBucketArn=c["vectorBucketArn"]).get("indexes", [])
        if remaining:
            print(f"  ℹ️  Vector bucket còn {len(remaining)} index khác → giữ lại bucket.")
        else:
            s3v.delete_vector_bucket(vectorBucketArn=c["vectorBucketArn"])
            print("  🗑  S3 Vectors bucket")
    elif t == "OPENSEARCH_SERVERLESS":
        arn = storage["opensearchServerlessConfiguration"]["collectionArn"]
        client("opensearchserverless").delete_collection(id=arn.rsplit("/", 1)[-1])
        print("  🗑  OpenSearch Serverless collection (đây là phần tốn tiền nhất)")
    else:
        print(f"  ⚠️  Hãy xoá vector store loại {t} thủ công trong console.")


def delete_bucket(bucket: str):
    s3 = client("s3")
    try:
        for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket):
            keys = [{"Key": o["Key"]} for o in page.get("Contents", [])]
            if keys:
                s3.delete_objects(Bucket=bucket, Delete={"Objects": keys})
        s3.delete_bucket(Bucket=bucket)
        print(f"  🗑  S3 bucket {bucket}")
    except ClientError as e:
        if e.response["Error"]["Code"] != "NoSuchBucket":
            raise


def main():
    state = load_state(__file__)
    # Mọi KB đã dùng trong lab (kể cả KB phụ ở phần Thử thách) + KB_ID nếu có
    ids = set(state.get("kb_ids", [])) | {i for i in (state.get("kb_id"), os.getenv("KB_ID")) if i}
    if not ids:
        print("ℹ️  Không có KB ID trong .state.json/KB_ID — bỏ qua bước xoá Knowledge Base.")
    for kid in sorted(ids):
        try:
            delete_kb(kid)
        except ClientError as e:
            if e.response["Error"]["Code"] != "ResourceNotFoundException":
                raise
            print(f"ℹ️  KB {kid} không còn tồn tại — bỏ qua.")
    if state.get("bucket"):
        delete_bucket(state["bucket"])
    clear_state(__file__)
    print(
        "\n✅ Xong. Còn lại (không tốn phí, xoá nếu muốn): IAM role AmazonBedrockExecutionRoleForKnowledgeBase_* "
        "do console tạo, và các security/network policy của OpenSearch Serverless (nếu đã dùng).\n"
        "Kiểm tra lại: bash labs/tools/check_costly_resources.sh"
    )


if __name__ == "__main__":
    run(main)
