"""Bước 4 – Streaming: đo time-to-first-token (TTFT) so với tổng thời gian.

Với chatbot, người dùng cảm nhận độ trễ qua TTFT, không phải tổng thời gian.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import config
from common.bedrock import chat, client
from common.lab_utils import run

PROMPT = "Write a 250-word onboarding welcome message for a new AnyCompany employee."


def main():
    print(f"--- Không streaming (converse) · {config.MODEL_ID}")
    r = chat(PROMPT, max_tokens=500)
    print(f"Người dùng chờ {r.latency_ms} ms mới thấy chữ đầu tiên (= toàn bộ câu trả lời, {r.output_tokens} token).")

    print(f"\n--- Streaming (converse_stream) · {config.MODEL_ID}\n")
    t0 = time.perf_counter()
    resp = client("bedrock-runtime").converse_stream(
        modelId=config.MODEL_ID,
        messages=[{"role": "user", "content": [{"text": PROMPT}]}],
        inferenceConfig={"maxTokens": 500, "temperature": 0.2},
    )
    ttft = None
    usage = {}
    stop_reason = None
    for event in resp["stream"]:
        if "contentBlockDelta" in event:
            if ttft is None:
                ttft = (time.perf_counter() - t0) * 1000
            print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
        elif "messageStop" in event:
            stop_reason = event["messageStop"]["stopReason"]
        elif "metadata" in event:
            usage = event["metadata"]["usage"]
    total = (time.perf_counter() - t0) * 1000
    print("\n")
    print(f"📊 TTFT ≈ {ttft:.0f} ms · tổng ≈ {total:.0f} ms · stopReason={stop_reason} · usage={usage}")
    print(
        "👀 Tổng thời gian gần như không đổi, nhưng TTFT giảm mạnh → người dùng thấy phản hồi gần như ngay. "
        "Trên đề thi: 'improve perceived latency / real-time chat' → streaming (ConverseStream, "
        "InvokeModelWithResponseStream, WebSocket/API Gateway streaming)."
    )


if __name__ == "__main__":
    run(main)
