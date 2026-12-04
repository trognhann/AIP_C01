"""Lab 08 – Bước 2: agent Strands lấy tool từ MCP server thay vì định nghĩa tool trong code.

    python labs/08-strands-mcp-agentcore/strands_with_mcp.py
    python labs/08-strands-mcp-agentcore/strands_with_mcp.py "câu hỏi của bạn"
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import strands_agent
from botocore.exceptions import ClientError  # noqa: E402
from mcp import StdioServerParameters, stdio_client  # noqa: E402
from strands.tools.mcp import MCPClient  # noqa: E402

from strands_agent import build_agent  # noqa: E402

SERVER = Path(__file__).resolve().parent / "mcp_server.py"


def main() -> None:
    question = sys.argv[1] if len(sys.argv) > 1 else "What's the max budget for a 2-night domestic trip to Chicago?"
    # MCP client khởi động server như tiến trình con và nói chuyện qua stdin/stdout.
    mcp_client = MCPClient(lambda: stdio_client(StdioServerParameters(command=sys.executable, args=[str(SERVER)])))
    with mcp_client:
        tools = mcp_client.list_tools_sync()
        print("🔌 Tool khám phá được từ MCP server:")
        for t in tools:
            print(f"   · {t.tool_name}: {t.tool_spec['description'][:80]}")
        agent = build_agent(tools=tools)
        print(f"\n👤 {question}\n🤖 ", end="")
        result = agent(question)
        print(f"\n\n🔧 Tool đã gọi: {list(result.metrics.tool_metrics.keys())}")
    print("👉 Agent không import hr_logic — chỉ biết tool qua giao thức MCP. Đổi server (Lambda, ECS, AgentCore Gateway)"
          " mà agent không phải sửa.")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        sys.exit(f"[{e.response['Error']['Code']}] {e.response['Error'].get('Message', '')}\n"
                 "→ Kiểm tra credentials, quyền bedrock:InvokeModel* và LAB_MODEL_ID.")
