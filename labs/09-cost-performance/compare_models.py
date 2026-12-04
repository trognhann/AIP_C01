"""Lab 09 – Bước 1: cùng một tác vụ trên model nhỏ / vừa / lớn — so latency, time-to-first-token, token, chi phí.

    python labs/09-cost-performance/compare_models.py

Dùng ConverseStream để đo time-to-first-token (TTFT): người dùng thấy chữ đầu tiên nhanh cỡ nào.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import approx_cost, client, load_docs  # noqa: E402

POLICY = load_docs()["expense-policy.md"]
QUESTION = (
    "An employee flew 9 hours to London, stayed 3 nights at $340 per night, and spent $70 per day on meals. "
    "Which of these exceed the policy, and by how much in total? Answer in at most 4 bullet points."
)
# Đáp án đúng để tự chấm: khách sạn vượt $20/đêm × 3 = $60; ăn uống $70 < $85 (quốc tế) → OK;
# chuyến bay 9 giờ > 8 giờ → được premium economy.


def run(model_id: str) -> dict:
    t0 = time.perf_counter()
    ttft, text, usage = None, [], {}
    resp = client("bedrock-runtime").converse_stream(
        modelId=model_id,
        system=[{"text": "You check expenses against this policy:\n" + POLICY}],
        messages=[{"role": "user", "content": [{"text": QUESTION}]}],
        inferenceConfig={"temperature": 0, "maxTokens": 400},
    )
    for event in resp["stream"]:
        if "contentBlockDelta" in event:
            delta = event["contentBlockDelta"]["delta"].get("text", "")
            if delta and ttft is None:
                ttft = time.perf_counter() - t0
            text.append(delta)
        elif "metadata" in event:
            usage = event["metadata"].get("usage", {})
    total = time.perf_counter() - t0
    inp, out = usage.get("inputTokens", 0), usage.get("outputTokens", 0)
    return {"ttft": ttft or total, "total": total, "in": inp, "out": out,
            "cost": approx_cost(model_id, inp, out), "text": "".join(text).strip()}


def main() -> None:
    print(f"❓ {QUESTION}\n")
    rows = []
    for label, model_id in (("small", config.SMALL_MODEL_ID), ("default", config.MODEL_ID), ("large", config.LARGE_MODEL_ID)):
        try:
            r = run(model_id)
        except ClientError as e:
            print(f"⚠️  {model_id}: [{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')[:120]}")
            continue
        rows.append((label, model_id, r))
        print(f"── {label}: {model_id}\n{r['text']}\n")

    print(f"{'model':<10}{'TTFT (s)':>10}{'tổng (s)':>10}{'in':>7}{'out':>7}{'≈ USD':>12}")
    for label, model_id, r in rows:
        cost = f"{r['cost']:.6f}" if r["cost"] is not None else "?"
        print(f"{label:<10}{r['ttft']:>10.2f}{r['total']:>10.2f}{r['in']:>7}{r['out']:>7}{cost:>12}")
    print("\n👉 Tự chấm: khách sạn vượt $60 tổng, ăn uống hợp lệ, premium economy được phép. Model nhỏ có đúng không?")
    print("👉 Streaming không làm model nhanh hơn — nó làm người dùng THẤY chữ sớm hơn (TTFT ≪ tổng thời gian).")
    print("👉 Nếu model nhỏ đủ đúng cho loại câu hỏi này, chênh lệch giá nhân với hàng triệu request là rất lớn.")


if __name__ == "__main__":
    main()
