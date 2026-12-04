"""Lab 13 – phân tích Bedrock invocation logs bằng CloudWatch Logs Insights.

    python labs/13-observability-evaluation/logs_insights.py
    python labs/13-observability-evaluation/logs_insights.py --search password

Tên field trong truy vấn dựa trên schema của invocation log (modelId, input.inputTokenCount,
output.outputTokenCount, identity.arn…). Script in một log event mẫu trước để bạn tự đối chiếu
(kiểm tra docs nếu schema thay đổi).
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import client  # noqa: E402

LOG_GROUP = f"{config.LAB_PREFIX}-bedrock-invocations"

QUERIES = {
    "Token theo model (chi phí đến từ đâu?)":
        "stats count(*) as calls, sum(input.inputTokenCount) as inTokens, sum(output.outputTokenCount) as outTokens by modelId",
    "Ai đang gọi model (audit theo IAM identity)":
        "stats count(*) as calls by identity.arn",
    "10 lời gọi gần nhất":
        "fields @timestamp, operation, modelId, input.inputTokenCount, output.outputTokenCount | sort @timestamp desc | limit 10",
}


def run_query(logs, query: str, hours: int) -> list[dict]:
    end = int(time.time())
    qid = logs.start_query(logGroupName=LOG_GROUP, startTime=end - hours * 3600, endTime=end, queryString=query)["queryId"]
    while True:
        r = logs.get_query_results(queryId=qid)
        if r["status"] in ("Complete", "Failed", "Cancelled", "Timeout"):
            break
        time.sleep(1)
    if r["status"] != "Complete":
        print(f"   ✗ query {r['status']}")
        return []
    return [{f["field"]: f["value"] for f in row if not f["field"].startswith("@ptr")} for row in r["results"]]


def show_sample(logs):
    events = logs.filter_log_events(logGroupName=LOG_GROUP, limit=1).get("events", [])
    if not events:
        sys.exit("ℹ️  Log group chưa có event nào. Đợi 1–2 phút sau khi gọi model, hoặc kiểm tra bước enable_invocation_logging.py.")
    try:
        sample = json.loads(events[0]["message"])
    except json.JSONDecodeError:
        print(events[0]["message"][:500])
        return
    print("🔎 Một log event mẫu (rút gọn) — đây là schema mà các truy vấn bên dưới dựa vào:")
    brief = {k: sample[k] for k in ("timestamp", "operation", "modelId", "identity") if k in sample}
    brief["input"] = {k: v for k, v in sample.get("input", {}).items() if k != "inputBodyJson"}
    brief["output"] = {k: v for k, v in sample.get("output", {}).items() if k != "outputBodyJson"}
    print(json.dumps(brief, indent=2, ensure_ascii=False)[:1200])
    print("   (inputBodyJson/outputBodyJson chứa TOÀN BỘ prompt và response — đã ẩn ở đây)\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--search", help="tìm các lời gọi có prompt/response chứa từ khoá này (điều tra/forensics)")
    args = ap.parse_args()

    logs = client("logs")
    try:
        show_sample(logs)
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceNotFoundException":
            sys.exit(f"❌ Không thấy log group {LOG_GROUP}. Chạy enable_invocation_logging.py trước.")
        raise

    queries = dict(QUERIES)
    if args.search:
        safe = args.search.replace("/", "")
        queries[f"Lời gọi chứa '{safe}'"] = (
            f"fields @timestamp, modelId, identity.arn | filter @message like /(?i){safe}/ | sort @timestamp desc | limit 10"
        )
    for title, q in queries.items():
        print(f"📊 {title}\n   {q}")
        rows = run_query(logs, q, args.hours)
        for row in rows or [{"(không có kết quả)": ""}]:
            print("   ", json.dumps(row, ensure_ascii=False))
        print()

    print("👀 Quan sát: CloudTrail cho biết AI gọi API NÀO, khi nào (không chứa nội dung prompt); invocation logs cho biết"
          " NỘI DUNG prompt/response và token → dùng cho debug prompt, điều tra sự cố, phân tích chi phí.")


if __name__ == "__main__":
    main()
