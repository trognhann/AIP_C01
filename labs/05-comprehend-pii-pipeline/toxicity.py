"""Bước 2 – Đo toxicity của ticket bằng Comprehend DetectToxicContent."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.bedrock import load_jsonl
from comprehend_utils import toxicity
from common.lab_utils import run

THRESHOLD = 0.5


def main():
    tickets = load_jsonl("support-tickets.jsonl")
    results = toxicity([t["text"] for t in tickets])
    for t, r in zip(tickets, results):
        top = sorted(r.get("Labels", []), key=lambda l: -l["Score"])[:2]
        labels = ", ".join(f"{l['Name']}={l['Score']:.2f}" for l in top)
        flag = "🚩" if r["Toxicity"] >= THRESHOLD else "  "
        print(f"{flag} {t['ticket_id']}: toxicity={r['Toxicity']:.2f}  {labels}")
    print(
        f"\n👀 Ticket xúc phạm (T-1004) nên vượt ngưỡng {THRESHOLD}. Ticket prompt injection (T-1005) thì không độc hại "
        "về ngôn từ → toxicity KHÔNG thay được bộ lọc prompt attack. Mỗi lớp bảo vệ bắt một loại rủi ro khác nhau."
    )


if __name__ == "__main__":
    run(main)
