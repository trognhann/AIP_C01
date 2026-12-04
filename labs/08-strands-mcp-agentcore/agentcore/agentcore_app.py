"""Lab 08 – Bước 4 (tuỳ chọn): đóng gói agent Strands để chạy trên Amazon Bedrock AgentCore Runtime.

File này tự chứa (không import labs/common) vì khi deploy chỉ thư mục agentcore/ được đóng gói.

Chạy thử local:
    pip install -r labs/08-strands-mcp-agentcore/agentcore/requirements.txt
    python labs/08-strands-mcp-agentcore/agentcore/agentcore_app.py
    # terminal khác:
    curl -s localhost:8080/ping
    curl -s -X POST localhost:8080/invocations -H 'Content-Type: application/json' \
         -d '{"prompt": "Max budget for 2 nights in London, international?"}'
"""
import os

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent, tool
from strands.models import BedrockModel

# Không import được common.config khi deploy → đọc từ biến môi trường, mặc định giống common/config.py.
MODEL_ID = os.getenv("LAB_MODEL_ID", "us.amazon.nova-lite-v1:0")
REGION = os.getenv("AWS_REGION", "us-east-1")

app = BedrockAgentCoreApp()


@tool
def calculate_trip_budget(city: str, nights: int, international: bool) -> dict:
    """Calculate the maximum reimbursable hotel and meal budget for a business trip under AnyCompany's 2026 policy.

    Args:
        city: Destination city.
        nights: Number of hotel nights (1-30).
        international: True if the trip is international.
    """
    if not 1 <= int(nights) <= 30:
        raise ValueError("nights must be between 1 and 30")
    hotel = 320 if city.lower().strip() in {"new york", "san francisco", "london"} else 220
    meal = 85 if international else 60
    return {"max_hotel_total": hotel * nights, "max_meals_total": meal * (nights + 1), "max_total": hotel * nights + meal * (nights + 1)}


agent = Agent(
    model=BedrockModel(model_id=MODEL_ID, region_name=REGION, temperature=0),
    tools=[calculate_trip_budget],
    system_prompt="You are AnyCompany's travel assistant. Use the tool for any budget question. Be brief.",
    callback_handler=None,
)


@app.entrypoint
def invoke(payload: dict) -> dict:
    """AgentCore Runtime gọi hàm này cho mỗi request tới /invocations."""
    result = agent(payload.get("prompt", "Hello"))
    return {"result": str(result)}


if __name__ == "__main__":
    app.run()  # mở HTTP server cổng 8080 với /invocations và /ping — đúng hợp đồng của AgentCore Runtime
