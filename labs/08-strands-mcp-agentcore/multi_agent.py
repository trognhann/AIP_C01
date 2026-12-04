"""Lab 08 – Bước 3: multi-agent theo mẫu "agents as tools" (supervisor + specialist).

    python labs/08-strands-mcp-agentcore/multi_agent.py

Orchestrator không có tool nghiệp vụ nào — nó chỉ chia việc cho 2 agent chuyên trách,
mỗi agent có system prompt và bộ tool riêng (đặc quyền tối thiểu cho từng agent).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import strands_agent
from botocore.exceptions import ClientError  # noqa: E402
from strands import tool  # noqa: E402

from strands_agent import build_agent, calculate_trip_budget, get_leave_record, search_policies  # noqa: E402

CALLS: list[str] = []


@tool
def ask_hr_specialist(question: str) -> str:
    """Ask the HR specialist about leave, onboarding and employee records.

    Args:
        question: A self-contained question for the HR specialist, including any employee ID.
    """
    CALLS.append("hr")
    hr = build_agent([search_policies, get_leave_record], "You are the HR specialist. Use tools; be brief.", quiet=True)
    return str(hr(question))


@tool
def ask_finance_specialist(question: str) -> str:
    """Ask the Finance specialist about travel budgets and expense rules.

    Args:
        question: A self-contained question for the Finance specialist.
    """
    CALLS.append("finance")
    fin = build_agent([search_policies, calculate_trip_budget], "You are the Finance specialist. Use tools; be brief.", quiet=True)
    return str(fin(question))


def main() -> None:
    question = (
        "I'm E100 and I want to take 3 days off right after a 3-night business trip to London. "
        "How many leave days have I used, and what's my max hotel + meal budget for the trip?"
    )
    orchestrator = build_agent(
        [ask_hr_specialist, ask_finance_specialist],
        "You are a supervisor. Split the user's request, delegate each part to the right specialist, "
        "then combine their answers into one short reply.",
    )
    print(f"👤 {question}\n🤖 ", end="")
    orchestrator(question)
    print(f"\n\n🧭 Thứ tự uỷ quyền: {CALLS}")
    print("👉 Cùng ý tưởng với Bedrock Agents multi-agent collaboration (supervisor) và Agent Squad (classifier định tuyến).")
    print("   Đổi lại: nhiều lần gọi model hơn → latency và chi phí cao hơn một agent đơn.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ Kiểm tra credentials, quyền bedrock:InvokeModel* và LAB_MODEL_ID.")
