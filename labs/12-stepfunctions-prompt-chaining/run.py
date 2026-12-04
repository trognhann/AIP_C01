"""Lab 12 – chạy prompt chain và đọc execution history.

    python labs/12-stepfunctions-prompt-chaining/run.py
    python labs/12-stepfunctions-prompt-chaining/run.py --topic "How we use RAG for HR questions"
    python labs/12-stepfunctions-prompt-chaining/run.py --simulate-outage   # model chính "sập" → fallback
"""
import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from common.bedrock import client  # noqa: E402
import _cfn  # noqa: E402

STACK = "aipc01-prompt-chain"


def history(sfn, execution_arn: str) -> list[dict]:
    events, token = [], None
    while True:
        kw = {"executionArn": execution_arn, "maxResults": 1000}
        if token:
            kw["nextToken"] = token
        page = sfn.get_execution_history(**kw)
        events += page["events"]
        token = page.get("nextToken")
        if not token:
            return events


def print_timeline(events: list[dict]):
    """In các state đã đi qua, số lần gọi task (để thấy Retry) và lỗi (để thấy Catch)."""
    scheduled = Counter()
    current = None
    print("\n🧭 Timeline:")
    for ev in events:
        t = ev["type"]
        if t.endswith("StateEntered"):
            current = ev["stateEnteredEventDetails"]["name"]
            print(f"   → {current}")
        elif t == "TaskScheduled":
            scheduled[current] += 1
            if scheduled[current] > 1:
                print(f"      ↻ retry lần {scheduled[current] - 1}")
        elif t in ("TaskFailed", "TaskTimedOut"):
            d = ev.get("taskFailedEventDetails") or ev.get("taskTimedOutEventDetails") or {}
            print(f"      ✗ {d.get('error')}: {(d.get('cause') or '')[:120]}")
        elif t == "ExecutionFailed":
            d = ev.get("executionFailedEventDetails", {})
            print(f"   ✗ ExecutionFailed {d.get('error')}: {d.get('cause')}")
    calls = sum(scheduled.values())
    print(f"\n   Tổng số lần gọi Bedrock: {calls} (kể cả lần lỗi; lần gọi thành công mới tốn token)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="Why AnyCompany requires MFA for VPN and AWS accounts")
    ap.add_argument("--audience", default="new employees")
    ap.add_argument("--simulate-outage", action="store_true", help="model chính trỏ tới ARN không tồn tại")
    args = ap.parse_args()

    arn = _cfn.outputs(STACK)["StateMachineArn"]
    sfn = client("stepfunctions")
    payload = {"topic": args.topic, "audience": args.audience}
    if args.simulate_outage:
        payload["simulatePrimaryOutage"] = True

    name = f"aipc01-{int(time.time())}"
    ex = sfn.start_execution(stateMachineArn=arn, name=name, input=json.dumps(payload))
    print(f"▶️  Execution {name} — theo dõi trực quan trong console Step Functions (Graph view).")

    deadline = time.time() + 300
    while True:
        d = sfn.describe_execution(executionArn=ex["executionArn"])
        if d["status"] != "RUNNING":
            break
        if time.time() > deadline:
            sys.exit("⏳ Quá 5 phút vẫn RUNNING — xem trong console.")
        time.sleep(3)

    print(f"Trạng thái: {d['status']}")
    print_timeline(history(sfn, ex["executionArn"]))

    if d["status"] == "SUCCEEDED":
        out = json.loads(d["output"])
        print("\n📋 Outline:\n" + out["outline"].strip())
        print("\n📝 Draft:\n" + out["draft"].strip())
        print(f"\n🔍 Critique: {out['critique'].strip()} · revisions={out['revisions']} · usedFallback={out['usedFallback']}")
        print("\n👀 Quan sát:")
        print("   - Mỗi bước là một prompt nhỏ, rõ ràng; output bước trước là input bước sau (prompt chaining).")
        print("   - Decide giới hạn tối đa 1 vòng Revise (stopping criteria) → chi phí có trần.")
        if out["usedFallback"]:
            print("   - Model chính lỗi → Retry 2 lần (backoff + jitter) → Catch chuyển sang model dự phòng.")
        if out["critique"].strip() == "SKIPPED":
            print("   - Bước review lỗi nhưng workflow vẫn trả bản nháp (graceful degradation).")
    else:
        print("\n👀 Khi CẢ model chính và dự phòng đều lỗi, workflow dừng ở state Fail AllModelsUnavailable.")


if __name__ == "__main__":
    main()
