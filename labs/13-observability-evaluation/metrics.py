"""Lab 13 – đọc CloudWatch metrics của Bedrock (namespace AWS/Bedrock).

    python labs/13-observability-evaluation/metrics.py            # 24 giờ gần nhất
    python labs/13-observability-evaluation/metrics.py --hours 3

Metrics có sẵn, KHÔNG cần bật invocation logging. Chúng xuất hiện sau vài phút.
"""
import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from common.bedrock import approx_cost, client  # noqa: E402

METRICS = [  # (id, metric name, statistic)
    ("calls", "Invocations", "Sum"),
    ("tok_in", "InputTokenCount", "Sum"),
    ("tok_out", "OutputTokenCount", "Sum"),
    ("lat", "InvocationLatency", "Average"),
    ("throttles", "InvocationThrottles", "Sum"),
    ("client_err", "InvocationClientErrors", "Sum"),
    ("server_err", "InvocationServerErrors", "Sum"),
]


def model_ids(cw) -> list[str]:
    """Tìm các giá trị dimension ModelId đã có metric (tên có thể là model ID hoặc inference profile ID)."""
    ids, token = set(), None
    while True:
        kw = {"Namespace": "AWS/Bedrock", "MetricName": "Invocations"}
        if token:
            kw["NextToken"] = token
        page = cw.list_metrics(**kw)
        for m in page.get("Metrics", []):
            for d in m.get("Dimensions", []):
                if d["Name"] == "ModelId":
                    ids.add(d["Value"])
        token = page.get("NextToken")
        if not token:
            return sorted(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=24)
    args = ap.parse_args()

    cw = client("cloudwatch")
    ids = model_ids(cw)
    if not ids:
        print("ℹ️  Chưa có metric AWS/Bedrock nào. Gọi model vài lần (vd. chạy eval_llm_judge.py) rồi đợi ~5 phút.")
        return

    end = datetime.now(timezone.utc)
    start = end - timedelta(hours=args.hours)
    period = args.hours * 3600  # gộp cả khoảng thời gian thành 1 điểm dữ liệu
    print(f"📈 AWS/Bedrock, {args.hours} giờ gần nhất\n")
    print(f"{'ModelId':45} {'calls':>6} {'in tok':>8} {'out tok':>8} {'avg ms':>7} {'thr':>4} {'4xx':>4} {'5xx':>4} {'~USD':>8}")
    for mid in ids[:10]:
        queries = [
            {
                "Id": qid,
                "MetricStat": {
                    "Metric": {"Namespace": "AWS/Bedrock", "MetricName": name,
                               "Dimensions": [{"Name": "ModelId", "Value": mid}]},
                    "Period": period,
                    "Stat": stat,
                },
                "ReturnData": True,
            }
            for qid, name, stat in METRICS
        ]
        res = cw.get_metric_data(MetricDataQueries=queries, StartTime=start, EndTime=end)
        v = {r["Id"]: (sum(r["Values"]) if r["Values"] else 0) for r in res["MetricDataResults"]}
        cost = approx_cost(mid, int(v["tok_in"]), int(v["tok_out"]))
        print(f"{mid[:45]:45} {v['calls']:>6.0f} {v['tok_in']:>8.0f} {v['tok_out']:>8.0f} {v['lat']:>7.0f} "
              f"{v['throttles']:>4.0f} {v['client_err']:>4.0f} {v['server_err']:>4.0f} "
              f"{(f'{cost:.4f}' if cost is not None else '?'):>8}")

    print("\n👀 Quan sát:")
    print("   - Token count là cơ sở để ước lượng chi phí và đặt alarm khi token tăng đột biến (anomaly detection).")
    print("   - InvocationThrottles > 0 → cần backoff/hàng đợi/cross-Region inference hoặc tăng quota.")
    print("   - Metrics cho biết BAO NHIÊU; muốn biết prompt NÀO tốn kém thì cần invocation logs (logs_insights.py).")


if __name__ == "__main__":
    main()
