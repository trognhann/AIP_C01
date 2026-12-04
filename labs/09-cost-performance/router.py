"""Lab 09 – Bước 4: định tuyến theo độ khó — câu dễ cho model nhỏ, câu khó cho model lớn.

    python labs/09-cost-performance/router.py

Router là một lần gọi model nhỏ, rất rẻ (vài token output). Bedrock cũng có Intelligent Prompt Routing
làm việc này managed giữa các model cùng họ.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import approx_cost, chat, load_docs  # noqa: E402

HANDBOOK = "\n\n".join(load_docs().values())
SYSTEM = "Answer briefly using only this handbook:\n\n" + HANDBOOK

QUESTIONS = [
    "What is the minimum password length?",
    "Where is data stored for EU customers?",
    "How long is the probation period?",
    "An employee with 4 years of service has 9 unused leave days at year end. How many carry over, and until when? Explain.",
    "A 20-person team needs SSO and audit logs. Which CloudNotes plan fits and what is the yearly cost?",
    "Is a 9-hour flight in premium economy plus 3 nights at $340 in London compliant? Explain each item.",
]

ROUTER_PROMPT = (
    "Classify the user question as SIMPLE (a single fact lookup) or COMPLEX (needs multi-step reasoning or "
    "a calculation). Reply with exactly one word: SIMPLE or COMPLEX.\n\nQuestion: {q}"
)


def cost(model_id: str, inp: int, out: int) -> float:
    return approx_cost(model_id, inp, out) or 0.0


def main() -> None:
    routed_total = always_large_total = 0.0
    print(f"{'route':<9}{'model':<28}{'≈ USD':>10}  câu hỏi / câu trả lời")
    for q in QUESTIONS:
        label = chat(ROUTER_PROMPT.format(q=q), model_id=config.SMALL_MODEL_ID, temperature=0, max_tokens=5)
        route = "COMPLEX" if "COMPLEX" in label.text.upper() else "SIMPLE"
        target = config.LARGE_MODEL_ID if route == "COMPLEX" else config.SMALL_MODEL_ID
        ans = chat(q, system=SYSTEM, model_id=target, temperature=0, max_tokens=250)

        c = cost(config.SMALL_MODEL_ID, label.input_tokens, label.output_tokens) + cost(target, ans.input_tokens, ans.output_tokens)
        routed_total += c
        # Ước lượng nếu luôn dùng model lớn: cùng số token, giá model lớn (không gọi thêm để tiết kiệm).
        always_large_total += cost(config.LARGE_MODEL_ID, ans.input_tokens, ans.output_tokens)
        print(f"{route:<9}{target:<28}{c:>10.6f}  {q}\n{'':<47}→ {ans.text.strip()[:110]}")

    saved = 1 - routed_total / always_large_total if always_large_total else 0
    print(f"\n📊 Có router: ≈ ${routed_total:.6f} · Luôn dùng model lớn (ước lượng): ≈ ${always_large_total:.6f} · tiết kiệm ≈ {saved:.0%}")
    print("👉 Kiểm tra: các câu SIMPLE trả lời bằng model nhỏ có đúng không? Router phân loại sai thì sao?")
    print("👉 Biến thể 'cascade': luôn thử model nhỏ trước, chỉ chuyển lên model lớn khi model nhỏ báo không chắc.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ Kiểm tra LAB_SMALL_MODEL_ID / LAB_LARGE_MODEL_ID và quyền truy cập model.")
