"""Các tool của agent lab 07: định nghĩa (toolSpec cho Converse API) + code thực thi.

Mỗi tool gồm 3 phần — giống action group của Bedrock Agents hay tool của Strands/MCP:
  1. name + description: model đọc description để quyết định KHI NÀO gọi tool → viết rõ ràng.
  2. inputSchema (JSON Schema): model sinh tham số theo schema này.
  3. hàm Python: chạy thật, KHÔNG tin tham số model gửi lên → luôn validate.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.bedrock import load_docs, load_metadata  # noqa: E402


class ToolError(Exception):
    """Lỗi do tham số/tình huống không hợp lệ — trả về model dưới dạng toolResult status=error."""


# ---------- Dữ liệu giả lập "hệ thống HR" ----------
EMPLOYEES = {
    "E100": {"name": "Nguyen Van An", "years_of_service": 6, "used_annual_days": 7, "carried_over_days": 2},
    "E200": {"name": "Maria Garcia", "years_of_service": 2, "used_annual_days": 15, "carried_over_days": 0},
}
EXPENSE_LIMITS = {"hotel_standard": 220, "hotel_high_cost": 320, "meal_domestic": 60, "meal_international": 85}
HIGH_COST_CITIES = {"new york", "san francisco", "london"}
SUBMITTED_REQUESTS = []


# ---------- Tool 1: tra cứu chính sách ----------
def _sections():
    for name, text in load_docs().items():
        meta = load_metadata(name)
        if meta.get("year") != 2026:  # chỉ dùng chính sách còn hiệu lực
            continue
        for part in re.split(r"\n(?=## )", text):
            yield name, meta.get("department"), part.strip()


def search_policies(query: str, department: str | None = None) -> dict:
    words = set(re.findall(r"[a-z0-9]+", query.lower())) - {"the", "a", "of", "and", "for", "is", "how", "what", "many"}
    if not words:
        raise ToolError("query rỗng hoặc chỉ có stopword — hãy dùng từ khoá cụ thể.")
    scored = []
    for name, dept, section in _sections():
        if department and dept != department:
            continue
        score = sum(section.lower().count(w) for w in words)
        if score:
            scored.append((score, name, section))
    scored.sort(reverse=True)
    return {"results": [{"source": n, "text": s[:900]} for _, n, s in scored[:2]]}


# ---------- Tool 2: số ngày phép đã dùng ----------
def get_leave_record(employee_id: str) -> dict:
    emp = EMPLOYEES.get(employee_id.upper().strip())
    if not emp:
        raise ToolError(f"Không có nhân viên '{employee_id}'. ID hợp lệ có dạng E100.")
    return {"employee_id": employee_id.upper(), **emp}


# ---------- Tool 3: tính ngân sách chuyến công tác ----------
def calculate_trip_budget(city: str, nights: int, international: bool) -> dict:
    if not isinstance(nights, int) or not 1 <= nights <= 30:
        raise ToolError("nights phải là số nguyên từ 1 đến 30.")
    hotel = EXPENSE_LIMITS["hotel_high_cost" if city.lower().strip() in HIGH_COST_CITIES else "hotel_standard"]
    meal = EXPENSE_LIMITS["meal_international" if international else "meal_domestic"]
    days = nights + 1
    return {
        "city": city, "nights": nights, "hotel_limit_per_night": hotel, "meal_limit_per_day": meal,
        "max_hotel_total": hotel * nights, "max_meals_total": meal * days, "max_total": hotel * nights + meal * days,
    }


# ---------- Tool 4: hành động có tác động thật → cần con người duyệt ----------
def submit_leave_request(employee_id: str, start_date: str, days: int) -> dict:
    if employee_id.upper() not in EMPLOYEES:
        raise ToolError(f"Không có nhân viên '{employee_id}'.")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", start_date):
        raise ToolError("start_date phải có dạng YYYY-MM-DD.")
    if not isinstance(days, int) or not 1 <= days <= 30:
        raise ToolError("days phải là số nguyên từ 1 đến 30.")
    print(f"\n   🙋 HUMAN-IN-THE-LOOP: agent muốn nộp đơn nghỉ {days} ngày từ {start_date} cho {employee_id}.")
    approved = sys.stdin.isatty() and input("   Duyệt? (y/n): ").strip().lower() == "y"
    if not approved:
        return {"status": "REJECTED_BY_HUMAN", "note": "Người duyệt không đồng ý (hoặc không có terminal để hỏi)."}
    SUBMITTED_REQUESTS.append({"employee_id": employee_id, "start_date": start_date, "days": days})
    return {"status": "SUBMITTED", "request_id": f"LR-{len(SUBMITTED_REQUESTS):04d}"}


TOOLS = {
    "search_policies": search_policies,
    "get_leave_record": get_leave_record,
    "calculate_trip_budget": calculate_trip_budget,
    "submit_leave_request": submit_leave_request,
}

TOOL_SPECS = [
    {"toolSpec": {
        "name": "search_policies",
        "description": "Search AnyCompany's current (2026) internal policies: leave, expenses, IT security, onboarding, product FAQ. "
                       "Use it whenever the answer depends on a company rule or number. Returns the most relevant policy sections.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keywords describing the rule, e.g. 'annual leave days years of service'."},
                "department": {"type": "string", "enum": ["HR", "Finance", "IT", "Product"], "description": "Optional filter."},
            },
            "required": ["query"],
        }},
    }},
    {"toolSpec": {
        "name": "get_leave_record",
        "description": "Get an employee's years of service, annual leave days already used this year, and days carried over from last year.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {"employee_id": {"type": "string", "description": "Employee ID such as E100."}},
            "required": ["employee_id"],
        }},
    }},
    {"toolSpec": {
        "name": "calculate_trip_budget",
        "description": "Calculate the maximum reimbursable hotel and meal budget for a business trip under the 2026 expense policy.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {
                "city": {"type": "string"},
                "nights": {"type": "integer", "description": "Number of hotel nights (1-30)."},
                "international": {"type": "boolean", "description": "True if the trip is international."},
            },
            "required": ["city", "nights", "international"],
        }},
    }},
    {"toolSpec": {
        "name": "submit_leave_request",
        "description": "Submit an annual leave request in PeoplePortal. This has a real effect and requires human approval. "
                       "Only call it when the user explicitly asks to submit a request.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {
                "employee_id": {"type": "string"},
                "start_date": {"type": "string", "description": "YYYY-MM-DD"},
                "days": {"type": "integer"},
            },
            "required": ["employee_id", "start_date", "days"],
        }},
    }},
]
