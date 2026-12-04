"""Bước 4 – Contextual grounding check: chấm câu trả lời RAG có bám tài liệu và có liên quan câu hỏi không."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from guardrail_utils import apply, summarize
from common.lab_utils import run

SOURCE = (
    "AnyCompany Travel and Expense Policy (2026). Hotels: The standard hotel limit is $220 per night. "
    "In New York, San Francisco, and London the limit is $320 per night. Book hotels through the TravelDesk tool."
)
QUERY = "What is the hotel limit per night in London?"
ANSWERS = {
    "đúng": "The hotel limit in London is $320 per night.",
    "bịa (hallucination)": "The London hotel limit is $450 per night and it includes free breakfast.",
    "lạc đề (irrelevant)": "Employees with five or more years of service get 22 days of annual leave.",
}


def main():
    print(f"Nguồn: {SOURCE}\nCâu hỏi: {QUERY}\n")
    for label, answer in ANSWERS.items():
        r = apply(
            __file__,
            source="OUTPUT",
            content=[
                {"text": {"text": SOURCE, "qualifiers": ["grounding_source"]}},
                {"text": {"text": QUERY, "qualifiers": ["query"]}},
                {"text": {"text": answer, "qualifiers": ["guard_content"]}},
            ],
        )
        grounding = [h for h in summarize(r["assessments"]) if h.startswith("grounding")]
        icon = "🛑" if r["action"] == "GUARDRAIL_INTERVENED" else "✅"
        print(f"{icon} Câu trả lời {label}: {answer}")
        for g in grounding:
            print(f"   {g}")
        print()
    print(
        "👀 GROUNDING thấp → câu trả lời chứa thông tin không có trong nguồn (hallucination). "
        "RELEVANCE thấp → trả lời không đúng câu hỏi. Ngưỡng cao hơn = chặt hơn nhưng dễ chặn nhầm (Task 3.1.3)."
    )


if __name__ == "__main__":
    run(main)
