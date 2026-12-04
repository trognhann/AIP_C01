"""Lab 07 – Bộ nhớ của agent: short-term (lịch sử hội thoại) và long-term (sự kiện bền vững).

    python labs/07-agent-loop-from-scratch/memory.py

Phần A: cùng một đoạn hội thoại 6 lượt, chạy với 3 chiến lược quản lý lịch sử và so sánh token + "trí nhớ".
Phần B: trích sự kiện về người dùng thành JSON (long-term memory), rồi mở "phiên mới" và dùng lại.
Dùng SMALL_MODEL_ID cho rẻ.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import client, load_docs  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
MODEL = config.SMALL_MODEL_ID
WINDOW = 2  # giữ lại 2 lượt hỏi–đáp gần nhất

POLICY = load_docs()["expense-policy.md"]
BASE_SYSTEM = "You are a concise travel-policy assistant (answer in 1-2 sentences). Policy:\n" + POLICY

SCRIPT = [
    "Hi, I'm Lan from the Finance team. I'm planning a business trip.",
    "The trip is to London for 3 nights next month.",
    "What's the hotel limit per night there?",
    "And the daily meal limit for that trip?",
    "Can I fly premium economy? The flight is 11 hours.",
    "Remind me: which city am I going to, and for how many nights?",
]


def converse(messages, system, **extra):
    return client("bedrock-runtime").converse(
        modelId=MODEL, system=[{"text": system}], messages=messages,
        inferenceConfig={"temperature": 0, "maxTokens": 300}, **extra,
    )


def summarize(old_summary: str, dropped: list[dict]) -> str:
    transcript = "\n".join(f"{m['role']}: {m['content'][0]['text']}" for m in dropped)
    resp = converse(
        [{"role": "user", "content": [{"text": f"Previous summary: {old_summary or '(none)'}\n\nNew messages:\n{transcript}\n\n"
                                                "Update the summary of facts about the user and their trip in at most 50 words."}]}],
        "You write compact conversation summaries.",
    )
    return resp["output"]["message"]["content"][0]["text"].strip()


def run(strategy: str) -> list[dict]:
    print(f"\n=== Chiến lược: {strategy} ===")
    history, summary = [], ""
    for turn, user_text in enumerate(SCRIPT, 1):
        history.append({"role": "user", "content": [{"text": user_text}]})
        if strategy != "full" and len(history) > 2 * WINDOW + 1:
            dropped, history = history[:-(2 * WINDOW + 1)], history[-(2 * WINDOW + 1):]
            if strategy == "window+summary":
                summary = summarize(summary, dropped)
        system = BASE_SYSTEM + (f"\n\nConversation summary so far: {summary}" if summary else "")
        resp = converse(history, system)
        answer = resp["output"]["message"]["content"][0]["text"].strip()
        history.append({"role": "assistant", "content": [{"text": answer}]})
        print(f"  Lượt {turn}: input {resp['usage']['inputTokens']:>5} tokens · {len(history)} message trong lịch sử")
    print(f"  🗨  Câu cuối \"{SCRIPT[-1]}\"\n      → {answer}")
    if summary:
        print(f"  📝 Summary: {summary}")
    return history


def extract_long_term_facts(history: list[dict]) -> dict:
    """Trích sự kiện bền vững thành JSON bằng tool use (ép model trả về đúng schema)."""
    transcript = "\n".join(f"{m['role']}: {m['content'][0]['text']}" for m in history)
    tool = {"toolSpec": {
        "name": "save_user_facts",
        "description": "Save durable facts about the user for future sessions.",
        "inputSchema": {"json": {"type": "object", "properties": {
            "name": {"type": "string"}, "team": {"type": "string"},
            "upcoming_trips": {"type": "array", "items": {"type": "object", "properties": {
                "city": {"type": "string"}, "nights": {"type": "integer"}}}},
        }, "required": ["name"]}},
    }}
    messages = [{"role": "user", "content": [{"text": "Extract durable facts about the user from this conversation:\n" + transcript}]}]
    try:
        resp = converse(messages, "You extract user facts.", toolConfig={"tools": [tool], "toolChoice": {"tool": {"name": "save_user_facts"}}})
    except ClientError as e:
        if e.response["Error"]["Code"] != "ValidationException":
            raise
        print("  (model không hỗ trợ toolChoice ép tool cụ thể — thử lại không ép; kiểm tra docs)")
        resp = converse(messages, "You extract user facts. Always call save_user_facts.", toolConfig={"tools": [tool]})
    for block in resp["output"]["message"]["content"]:
        if "toolUse" in block:
            return block["toolUse"]["input"]
    return {}


def main() -> None:
    print("PHẦN A – Short-term memory")
    run("full")
    run("window")
    history = run("window+summary")
    print("\n👉 'full': nhớ hết nhưng input tokens tăng mỗi lượt (tốn tiền, có ngày tràn context window).")
    print("👉 'window': token ổn định nhưng có thể QUÊN chi tiết đã trôi khỏi cửa sổ (vd. số đêm) ở câu cuối.")
    print("👉 'window+summary': token ổn định VÀ nhớ ý chính — đổi lại tốn thêm vài lần gọi model để tóm tắt.")

    print("\nPHẦN B – Long-term memory")
    facts = extract_long_term_facts(history)
    OUT.mkdir(exist_ok=True)
    (OUT / "long_term_memory.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False))
    print(f"  💾 Đã lưu out/long_term_memory.json: {json.dumps(facts, ensure_ascii=False)}")

    new_session = [{"role": "user", "content": [{"text": "Hi again! Do you remember my name and where I'm travelling?"}]}]
    resp = converse(new_session, BASE_SYSTEM + "\n\nKnown facts about this user (long-term memory): " + json.dumps(facts))
    print(f"  🆕 Phiên mới (lịch sử rỗng) → {resp['output']['message']['content'][0]['text'].strip()}")
    print("👉 Trong production: lịch sử phiên lưu ở DynamoDB (TTL), sự kiện dài hạn ở DB/vector store,"
          " hoặc dùng AgentCore Memory (short-term + long-term) thay vì tự viết.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ Kiểm tra quyền bedrock:InvokeModel và LAB_SMALL_MODEL_ID.")
