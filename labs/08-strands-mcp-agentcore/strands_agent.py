"""Lab 08 – Bước 1: cùng agent như lab 07 nhưng viết bằng Strands Agents SDK.

    python labs/08-strands-mcp-agentcore/strands_agent.py
    python labs/08-strands-mcp-agentcore/strands_agent.py "câu hỏi của bạn"

So sánh với labs/07-agent-loop-from-scratch/agent_loop.py: vòng lặp tool_use → toolResult,
lịch sử hội thoại, định nghĩa tool đều do framework lo. Bạn chỉ viết hàm + docstring.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import hr_logic
from botocore.exceptions import ClientError  # noqa: E402
from strands import Agent, tool  # noqa: E402
from strands.models import BedrockModel  # noqa: E402

import hr_logic  # noqa: E402
from common import config  # noqa: E402

SYSTEM = (
    "You are AnyCompany's HR & travel assistant. Use the tools; never guess numbers. "
    "Answer briefly and cite the policy source file."
)


# Strands đọc type hints + docstring (phần Args) để tự sinh JSON Schema cho tool.
@tool
def search_policies(query: str, department: str | None = None) -> dict:
    """Search AnyCompany's current (2026) internal policies: leave, expenses, IT security, onboarding, product FAQ.

    Args:
        query: Keywords describing the rule, e.g. 'annual leave days years of service'.
        department: Optional filter: HR, Finance, IT or Product.
    """
    return hr_logic.search_policies(query, department)


@tool
def get_leave_record(employee_id: str) -> dict:
    """Get an employee's years of service and annual leave days already used this year.

    Args:
        employee_id: Employee ID such as E100.
    """
    return hr_logic.get_leave_record(employee_id)


@tool
def calculate_trip_budget(city: str, nights: int, international: bool) -> dict:
    """Calculate the maximum reimbursable hotel and meal budget for a business trip.

    Args:
        city: Destination city.
        nights: Number of hotel nights (1-30).
        international: True if the trip is international.
    """
    return hr_logic.calculate_trip_budget(city, nights, international)


def build_agent(tools: list | None = None, system_prompt: str = SYSTEM, quiet: bool = False) -> Agent:
    model = BedrockModel(model_id=config.MODEL_ID, region_name=config.REGION, temperature=0)
    kwargs = {"callback_handler": None} if quiet else {}
    return Agent(model=model, tools=tools or [search_policies, get_leave_record, calculate_trip_budget],
                 system_prompt=system_prompt, **kwargs)


def main() -> None:
    question = sys.argv[1] if len(sys.argv) > 1 else (
        "I'm employee E100. How many annual leave days do I get per year, and how many have I used? "
        "Also, what's the max budget for 3 nights in London (international trip)?"
    )
    print("📐 JSON Schema Strands tự sinh từ docstring của calculate_trip_budget:")
    print("  ", calculate_trip_budget.tool_spec["inputSchema"]["json"])
    print(f"\n👤 {question}\n🤖 ", end="")
    agent = build_agent()
    result = agent(question)  # callback mặc định stream câu trả lời ra màn hình
    usage = result.metrics.accumulated_usage
    print(f"\n\n📊 stop_reason={result.stop_reason} · {result.metrics.cycle_count} vòng lặp · "
          f"{usage.get('inputTokens')} input + {usage.get('outputTokens')} output tokens")
    print(f"🔧 Tool đã gọi: {list(result.metrics.tool_metrics.keys())}")
    print("👉 ~40 dòng thay cho vòng lặp tự viết ở lab 07 — nhưng bạn vẫn cần hiểu vòng lặp để debug và đặt rào chắn.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ Kiểm tra credentials, quyền bedrock:InvokeModel* và LAB_MODEL_ID (model phải hỗ trợ tool use).")
