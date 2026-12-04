"""Lab 09 – Bước 2: exact-match cache và semantic cache cho câu hỏi lặp lại.

    python labs/09-cost-performance/caching.py              # ngưỡng mặc định 0.90
    python labs/09-cost-performance/caching.py 0.75         # thử ngưỡng thấp hơn → xem "hit sai"

Cache sống trong bộ nhớ của script. Production: ElastiCache (Valkey/Redis), DynamoDB (exact-match, có TTL),
hoặc OpenSearch/vector store cho semantic cache.
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import chat, cosine, embed, load_docs  # noqa: E402

THRESHOLD = float(sys.argv[1]) if len(sys.argv) > 1 else 0.90
SYSTEM = "Answer in one sentence using only this policy:\n" + load_docs()["hr-leave-policy.md"]

QUESTIONS = [
    "How many days of annual leave do I get with 6 years of service?",
    "How many days of annual leave do I get with 6 years of service?",   # lặp y hệt → exact hit
    "how many days of annual leave do i get with 6 years of service",    # khác hoa/thường, dấu câu → normalize
    "With six years at the company, how much paid vacation do I receive?",  # diễn đạt khác → semantic hit?
    "How many days of annual leave do I get with 2 years of service?",   # GẦN GIỐNG nhưng đáp án KHÁC!
    "When do I need a doctor's note for sick leave?",
    "Do I need a medical certificate if I'm sick for three days?",       # diễn đạt khác → semantic hit?
]


def normalize(q: str) -> str:
    return " ".join("".join(ch for ch in q.lower() if ch.isalnum() or ch.isspace()).split())


def main() -> None:
    exact: dict[str, str] = {}
    semantic: list[tuple[list[float], str, str]] = []  # (vector, câu hỏi gốc, câu trả lời)
    model_calls = 0

    for q in QUESTIONS:
        key = hashlib.sha256(f"{config.MODEL_ID}|{SYSTEM}|{normalize(q)}".encode()).hexdigest()
        if key in exact:
            print(f"⚡ EXACT HIT   {q}\n   → {exact[key]}")
            continue
        qv = embed(q, dimensions=512)  # embedding rẻ hơn nhiều so với một lần gọi LLM
        best = max(semantic, key=lambda s: cosine(qv, s[0]), default=None)
        sim = cosine(qv, best[0]) if best else 0.0
        if best and sim >= THRESHOLD:
            print(f"🧠 SEMANTIC HIT (cos={sim:.3f})  {q}\n   ≈ \"{best[1]}\"\n   → {best[2]}")
            continue
        r = chat(q, system=SYSTEM, max_tokens=120, temperature=0)
        model_calls += 1
        exact[key] = r.text.strip()
        semantic.append((qv, q, r.text.strip()))
        print(f"💸 MISS (cos gần nhất={sim:.3f}) {q}\n   → {r.text.strip()}  [{r.input_tokens}+{r.output_tokens} tokens]")

    hits = len(QUESTIONS) - model_calls
    print(f"\n📊 {len(QUESTIONS)} câu hỏi · {model_calls} lần gọi model · {hits} lần trả từ cache (ngưỡng {THRESHOLD})")
    print("👉 Xem câu '2 years of service': nếu nó bị SEMANTIC HIT với câu '6 years', người dùng nhận đáp án SAI (22 thay vì 18).")
    print("   Ngưỡng thấp = nhiều hit, rẻ, nhưng rủi ro trả lời nhầm. Ngưỡng cao = an toàn, ít tiết kiệm.")
    print("👉 Exact cache an toàn tuyệt đối nhưng chỉ trúng khi câu hỏi giống hệt (sau normalize).")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ Kiểm tra quyền bedrock:InvokeModel, LAB_MODEL_ID và LAB_EMBED_MODEL_ID.")
