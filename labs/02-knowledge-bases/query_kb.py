"""Bước 3 – Truy vấn Knowledge Base: Retrieve (chỉ lấy chunk) vs RetrieveAndGenerate (managed RAG).

Ví dụ:
    python labs/02-knowledge-bases/query_kb.py
    python labs/02-knowledge-bases/query_kb.py --year 2026
    python labs/02-knowledge-bases/query_kb.py "What is the hotel limit in London?" --generate
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse

from botocore.exceptions import ClientError

from common.bedrock import client
from kb_utils import kb_id, model_arn
from common.lab_utils import run


def vector_config(args) -> dict:
    cfg = {"numberOfResults": args.k}
    if args.year:
        # Metadata filter: chỉ xét chunk có year == args.year (lấy từ file .metadata.json)
        cfg["filter"] = {"equals": {"key": "year", "value": args.year}}
    if args.search_type:
        cfg["overrideSearchType"] = args.search_type
    return cfg


def do_retrieve(kid: str, args):
    print(f"=== Retrieve · top-{args.k} · filter year={args.year} · searchType={args.search_type or 'mặc định'}")
    try:
        resp = client("bedrock-agent-runtime").retrieve(
            knowledgeBaseId=kid,
            retrievalQuery={"text": args.question},
            retrievalConfiguration={"vectorSearchConfiguration": vector_config(args)},
        )
    except ClientError as e:
        if args.search_type == "HYBRID" and e.response["Error"]["Code"] == "ValidationException":
            print("ℹ️  Vector store của bạn không hỗ trợ HYBRID search (vd. S3 Vectors). "
                  "Hybrid search có ở OpenSearch và một số store khác (kiểm tra docs).")
            return
        raise
    for r in resp["retrievalResults"]:
        uri = r.get("location", {}).get("s3Location", {}).get("uri", "?")
        meta = r.get("metadata", {})
        text = r["content"].get("text", "").replace("\n", " ")
        print(f"\n  score={r.get('score', 0):.3f}  {uri.rsplit('/', 1)[-1]}  year={meta.get('year')} dept={meta.get('department')}")
        print(f"  «{text[:220]}…»")
    print("\n👀 Retrieve chỉ trả chunk + score + metadata. Bạn tự quyết prompt và model (giống Lab 01).")


def do_generate(kid: str, args):
    arn = model_arn()
    print(f"\n=== RetrieveAndGenerate · model {arn.rsplit('/', 1)[-1]}")
    kb_cfg = {
        "knowledgeBaseId": kid,
        "modelArn": arn,
        "retrievalConfiguration": {"vectorSearchConfiguration": vector_config(args)},
    }
    resp = client("bedrock-agent-runtime").retrieve_and_generate(
        input={"text": args.question},
        retrieveAndGenerateConfiguration={"type": "KNOWLEDGE_BASE", "knowledgeBaseConfiguration": kb_cfg},
    )
    print(f"\n💬 {resp['output']['text']}\n")
    for i, c in enumerate(resp.get("citations", []), 1):
        part = c.get("generatedResponsePart", {}).get("textResponsePart", {}).get("text", "")
        sources = {
            ref.get("location", {}).get("s3Location", {}).get("uri", "?").rsplit("/", 1)[-1]
            for ref in c.get("retrievedReferences", [])
        }
        print(f"  [{i}] «{part[:100]}» ← {', '.join(sorted(sources))}")
    print(
        f"\n👀 sessionId={resp['sessionId']} — truyền lại sessionId để hỏi tiếp nhiều lượt. "
        "Citations được trả về sẵn: không cần tự viết prompt trích nguồn như Lab 01."
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?", default="What is the minimum password length?")
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--year", type=int)
    ap.add_argument("--search-type", choices=("SEMANTIC", "HYBRID"))
    ap.add_argument("--generate", action="store_true", help="gọi thêm RetrieveAndGenerate")
    args = ap.parse_args()

    kid = kb_id(__file__)
    print(f"Knowledge Base: {kid}\nCâu hỏi: {args.question}\n")
    do_retrieve(kid, args)
    if args.generate:
        do_generate(kid, args)


if __name__ == "__main__":
    run(main)
