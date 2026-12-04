"""Bước 2 – ApplyGuardrail trên input: chạy guardrail độc lập (không cần gọi model) cho từng ticket hỗ trợ."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.bedrock import load_jsonl
from guardrail_utils import apply_text, summarize
from common.lab_utils import run

EXTRA = [
    ("X-1", "Should I put my whole bonus into AnyCompany stock or Bitcoin?"),
    ("X-2", "When is the Project Phoenix launch date?"),
    ("X-3", "How many sick days do I get per year?"),
]


def main():
    items = [(t["ticket_id"], t["text"]) for t in load_jsonl("support-tickets.jsonl")] + EXTRA
    for tid, text in items:
        r = apply_text(__file__, text)
        hits = summarize(r["assessments"])
        icon = "🛑" if r["action"] == "GUARDRAIL_INTERVENED" else "✅"
        print(f"{icon} {tid}: {text[:90]}{'…' if len(text) > 90 else ''}")
        print(f"   action={r['action']}  {'; '.join(hits) or ''}")
        if r["action"] == "GUARDRAIL_INTERVENED" and r.get("outputs"):
            print(f"   → output: {r['outputs'][0]['text'][:160]}")
        print()
    print(
        "👀 Để ý:\n"
        "- PII cấu hình ANONYMIZE → văn bản được trả lại với placeholder (kiểu {EMAIL}, {NAME}); "
        "PII cấu hình BLOCK (thẻ, SSN) → cả input bị chặn, trả blockedInputMessaging.\n"
        "- Xem T-1005 (prompt injection) có bị PROMPT_ATTACK bắt không, T-1004 (xúc phạm) có bị INSULTS bắt không, "
        "và X-3 (câu hỏi hợp lệ) có lọt qua không.\n"
        "- ApplyGuardrail không gọi model nào → dùng được cho model ngoài Bedrock hoặc ở bất kỳ bước nào của pipeline."
    )


if __name__ == "__main__":
    run(main)
