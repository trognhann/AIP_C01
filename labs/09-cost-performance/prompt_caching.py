"""Lab 09 – Bước 3: Bedrock prompt caching — cache phần prefix dài (system prompt + tài liệu) giữa các request.

    python labs/09-cost-performance/prompt_caching.py

Hỗ trợ tuỳ model và Region, và prefix phải đủ dài (số token tối thiểu mỗi cache checkpoint khác nhau
theo model) — kiểm tra docs. Nếu không thấy cacheRead/cacheWrite trong usage, model hiện tại chưa hỗ trợ.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import client, load_docs  # noqa: E402

# Prefix dài và KHÔNG đổi giữa các request: toàn bộ tài liệu chính sách (~vài nghìn token).
HANDBOOK = "\n\n".join(load_docs().values())
SYSTEM_BLOCKS = [
    {"text": "You are AnyCompany's policy assistant. Answer in one sentence using only this handbook:\n\n" + HANDBOOK},
    {"cachePoint": {"type": "default"}},  # mọi thứ TRƯỚC điểm này được cache
]
QUESTIONS = [
    "What is the hotel limit in San Francisco?",
    "How long is the probation period?",
    "Which export formats does CloudNotes support?",
]


def ask(question: str) -> tuple[str, dict, int]:
    t0 = time.perf_counter()
    resp = client("bedrock-runtime").converse(
        modelId=config.MODEL_ID,
        system=SYSTEM_BLOCKS,
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig={"temperature": 0, "maxTokens": 100},
    )
    ms = int((time.perf_counter() - t0) * 1000)
    text = "".join(b.get("text", "") for b in resp["output"]["message"]["content"]).strip()
    return text, resp["usage"], ms


def main() -> None:
    print(f"Model: {config.MODEL_ID}\n")
    print(f"{'#':<3}{'input':>8}{'cacheWrite':>12}{'cacheRead':>11}{'latency ms':>12}  câu trả lời")
    seen_cache = False
    for i, q in enumerate(QUESTIONS, 1):
        text, u, ms = ask(q)
        w, rd = u.get("cacheWriteInputTokens", 0), u.get("cacheReadInputTokens", 0)
        seen_cache |= bool(w or rd)
        print(f"{i:<3}{u['inputTokens']:>8}{w:>12}{rd:>11}{ms:>12}  {text[:70]}")
    if seen_cache:
        print("\n👉 Lần 1 GHI cache (cacheWrite), các lần sau ĐỌC cache (cacheRead): token đọc từ cache được tính giá thấp hơn")
        print("   nhiều và latency thường giảm. Cache có TTL ngắn (vài phút) → hợp với traffic dày, prefix lặp lại.")
    else:
        print("\n⚠️  Không thấy cacheWrite/cacheRead: model/Region này chưa hỗ trợ prompt caching hoặc prefix chưa đủ dài")
        print("   (kiểm tra docs). Thử LAB_MODEL_ID khác có hỗ trợ prompt caching.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ ValidationException thường nghĩa là model không hỗ trợ cachePoint — đổi LAB_MODEL_ID (kiểm tra docs).")
