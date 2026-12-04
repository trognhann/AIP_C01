"""Lab 08 – Bước 2: MCP server phơi các tool HR/Finance qua Model Context Protocol (transport stdio).

Thường không chạy tay — strands_with_mcp.py tự khởi động server này như một tiến trình con.
Muốn xem server hoạt động độc lập: python labs/08-strands-mcp-agentcore/mcp_server.py (Ctrl+C để thoát).

Bất kỳ MCP client nào (Strands, Claude Code, IDE…) đều dùng được các tool này mà không cần biết code bên trong.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import hr_logic

try:  # mcp >= 2.0 đổi tên FastMCP → MCPServer
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer

import hr_logic  # noqa: E402

server = MCPServer("aipc01-hr-tools")


@server.tool()
def search_policies(query: str, department: str | None = None) -> dict:
    """Search AnyCompany's current (2026) internal policies. department is optional: HR, Finance, IT or Product."""
    return hr_logic.search_policies(query, department)


@server.tool()
def get_leave_record(employee_id: str) -> dict:
    """Get an employee's years of service and annual leave days used this year (IDs look like E100)."""
    return hr_logic.get_leave_record(employee_id)


@server.tool()
def calculate_trip_budget(city: str, nights: int, international: bool) -> dict:
    """Calculate the maximum reimbursable hotel and meal budget for a business trip (nights 1-30)."""
    return hr_logic.calculate_trip_budget(city, nights, international)


if __name__ == "__main__":
    server.run()  # mặc định transport="stdio"
