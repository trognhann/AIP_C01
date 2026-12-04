"""Bước 4 – Giữ vector store luôn mới: sửa một tài liệu trong S3 rồi chạy ingestion job (incremental sync).

    python labs/02-knowledge-bases/sync_kb.py --edit      # đổi hotel limit $220 → $250 và sync
    python labs/02-knowledge-bases/sync_kb.py --restore   # khôi phục bản gốc và sync
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import time

from common.bedrock import DATA_DIR, client
from kb_utils import data_source_id, kb_id
from common.lab_utils import load_state, run

DOC = "expense-policy.md"
QUESTION = "What is the standard hotel limit per night?"


def top_chunk(kid: str) -> str:
    resp = client("bedrock-agent-runtime").retrieve(
        knowledgeBaseId=kid,
        retrievalQuery={"text": QUESTION},
        retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 1}},
    )
    results = resp["retrievalResults"]
    return results[0]["content"].get("text", "").replace("\n", " ")[:200] if results else "(không có kết quả)"


def sync(kid: str, dsid: str):
    agent = client("bedrock-agent")
    job = agent.start_ingestion_job(knowledgeBaseId=kid, dataSourceId=dsid, description="aipc01 lab 02 sync")["ingestionJob"]
    jid = job["ingestionJobId"]
    print(f"⏳ Ingestion job {jid} …", end="", flush=True)
    while True:
        job = agent.get_ingestion_job(knowledgeBaseId=kid, dataSourceId=dsid, ingestionJobId=jid)["ingestionJob"]
        if job["status"] in ("COMPLETE", "FAILED", "STOPPED"):
            break
        print(".", end="", flush=True)
        time.sleep(5)
    print(f" {job['status']}")
    stats = job.get("statistics", {})
    print(
        f"📊 scanned={stats.get('numberOfDocumentsScanned')} · new={stats.get('numberOfNewDocumentsIndexed')} · "
        f"modified={stats.get('numberOfModifiedDocumentsIndexed')} · deleted={stats.get('numberOfDocumentsDeleted')} · "
        f"failed={stats.get('numberOfDocumentsFailed')}"
    )
    if job.get("failureReasons"):
        print("❌", job["failureReasons"])


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--edit", action="store_true")
    g.add_argument("--restore", action="store_true")
    args = ap.parse_args()

    bucket = load_state(__file__).get("bucket")
    if not bucket:
        sys.exit("❌ Chưa có bucket. Chạy upload_docs.py trước.")
    kid = kb_id(__file__)
    dsid = data_source_id(__file__, kid)

    original = (DATA_DIR / "kb-docs" / DOC).read_text(encoding="utf-8")
    body = original.replace("$220 per night", "$250 per night") if args.edit else original
    print(f"Trước khi sync, top-1 chunk cho '{QUESTION}':\n  «{top_chunk(kid)}»\n")
    client("s3").put_object(Bucket=bucket, Key=DOC, Body=body.encode(), ContentType="text/markdown")
    print(f"↑ Đã ghi {'bản sửa ($250)' if args.edit else 'bản gốc ($220)'} của {DOC} lên S3.")
    print(f"Ngay sau khi ghi S3 (chưa sync), top-1 vẫn là:\n  «{top_chunk(kid)}»\n")
    sync(kid, dsid)
    print(f"\nSau khi sync, top-1:\n  «{top_chunk(kid)}»")
    print(
        "\n👀 Ghi file lên S3 KHÔNG tự cập nhật vector store. Ingestion job chỉ xử lý tài liệu mới/đổi/xoá "
        "(incremental). Trong production: EventBridge schedule hoặc S3 event → Lambda gọi StartIngestionJob (Task 1.4.5)."
    )


if __name__ == "__main__":
    run(main)
