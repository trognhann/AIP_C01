"""Logic nghiệp vụ dùng chung cho lab 08 (không phụ thuộc framework agent nào).

Tách logic khỏi lớp "tool" giúp cùng một hàm được phơi ra qua nhiều kiểu: @tool của Strands,
MCP server, Lambda của action group… — đây là ý tưởng của Task 2.1.6/2.1.7.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.bedrock import load_docs, load_metadata  # noqa: E402

EMPLOYEES = {
    "E100": {"name": "Nguyen Van An", "years_of_service": 6, "used_annual_days": 7},
    "E200": {"name": "Maria Garcia", "years_of_service": 2, "used_annual_days": 15},
}
HIGH_COST_CITIES = {"new york", "san francisco", "london"}


def search_policies(query: str, department: str | None = None) -> dict:
    words = set(re.findall(r"[a-z0-9]+", query.lower())) - {"the", "a", "of", "and", "for", "is", "how", "what", "many"}
    if not words:
        raise ValueError("query must contain specific keywords")
    scored = []
    for name, text in load_docs().items():
        meta = load_metadata(name)
        if meta.get("year") != 2026 or (department and meta.get("department") != department):
            continue
        for section in re.split(r"\n(?=## )", text):
            score = sum(section.lower().count(w) for w in words)
            if score:
                scored.append((score, name, section.strip()))
    scored.sort(reverse=True)
    return {"results": [{"source": n, "text": s[:900]} for _, n, s in scored[:2]]}


def get_leave_record(employee_id: str) -> dict:
    emp = EMPLOYEES.get(employee_id.upper().strip())
    if not emp:
        raise ValueError(f"Unknown employee '{employee_id}'. Valid IDs look like E100.")
    return {"employee_id": employee_id.upper(), **emp}


def calculate_trip_budget(city: str, nights: int, international: bool) -> dict:
    if not 1 <= int(nights) <= 30:
        raise ValueError("nights must be between 1 and 30")
    hotel = 320 if city.lower().strip() in HIGH_COST_CITIES else 220
    meal = 85 if international else 60
    return {"city": city, "nights": nights, "max_hotel_total": hotel * nights, "max_meals_total": meal * (nights + 1),
            "max_total": hotel * nights + meal * (nights + 1)}
