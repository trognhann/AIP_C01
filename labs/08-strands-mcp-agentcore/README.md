# Lab 08 – Strands Agents, MCP & AgentCore

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 5 | ~75 phút (+30 phút nếu làm bước 4) | < $0.03 cho bước 1–3; bước 4 tốn thêm vài cent nếu xoá ngay (kiểm tra pricing AgentCore) | Bước 1–3: gọi API Bedrock, chạy local · Bước 4 (tuỳ chọn): AgentCore Runtime |

**Exam tasks:** 2.1.1, 2.1.4, 2.1.6, 2.1.7, 2.5.5, 1.5.6

**Học trước:**
- Khoá Udemy: Section 4 – "Multi-Agent Workflows", "Strands Agents", "Agent Squad", "Amazon AgentCore Introduction", "AgentCore Memory and Tools", "AgentCore Bedrock Import, Gateway, and Identity", "Lab: Strands Agents, Amazon Bedrock AgentCore, Agent Squad", "Model Context Protocol (MCP)", "OpenAPI and Tool Usage"
- roadmap.sh: [Model Context Protocol (MCP)](https://roadmap.sh/ai-agents/model-context-protocol-mcp@1B0IqRNYdtbHDi1jHSXuI) · [Creating MCP Servers](https://roadmap.sh/ai-agents/creating-mcp-servers@1NXIN-Hbjl5rPy_mqxQYW) · [MCP Client](https://roadmap.sh/ai-agents/mcp-client@CGVstUxVXLJcYZrwk3iNQ) · [Building an MCP Server](https://roadmap.sh/ai-engineer/building-an-mcp-server@oLGfKjcqBzJ3vd6Cg-T1B) · [Multi-Agents](https://roadmap.sh/ai-agents/multi-agents@FjAYD6ZhAuPcS6gbvBBtE) · [Multi-Agent Systems](https://roadmap.sh/ai-engineer/multi-agents@kG1bkF2oY21CJOm9zhdpn) · [Tool sandboxing / Permissioning](https://roadmap.sh/ai-agents/tool-sandboxing--permissioning@UVzLGXG6K7HQVHmw8ZAv2) · [Writing Tool Descriptions](https://roadmap.sh/prompt-engineering/writing-tool-descriptions@FLPjKWbh-e2ESOCnhNScM)

## Mục tiêu
- Viết lại agent của lab 07 bằng **Strands Agents** và thấy framework lo phần nào (vòng lặp, lịch sử, JSON Schema từ docstring).
- Tự viết một **MCP server** và cho agent dùng tool qua giao thức MCP thay vì import code.
- Dựng **multi-agent** theo mẫu supervisor ("agents as tools").
- (Tuỳ chọn) Đóng gói agent cho **Amazon Bedrock AgentCore Runtime**.

## Chuẩn bị
- Đã làm Lab 07 (hiểu vòng lặp tool use).
- `pip install -r labs/requirements.txt` (có `strands-agents` và `mcp`).
- Gói `mcp` bản 2.x đổi `FastMCP` thành `MCPServer`; `mcp_server.py` đã xử lý cả hai bản.
- Đọc nhanh `hr_logic.py`: logic nghiệp vụ tách riêng, không phụ thuộc framework — cùng một hàm được phơi ra qua `@tool` của Strands và qua MCP.

## Các bước

### Bước 1 – Agent bằng Strands
```bash
python labs/08-strands-mcp-agentcore/strands_agent.py
```
Quan sát:
- Dòng 📐: JSON Schema Strands **tự sinh** từ type hints + phần `Args:` trong docstring. Description viết dở = model chọn sai tool.
- Câu trả lời được stream ra màn hình; cuối cùng là số vòng lặp, token và danh sách tool đã gọi.

So sánh độ dài code với `labs/07-agent-loop-from-scratch/agent_loop.py`.

❓ Framework giấu vòng lặp đi. Khi agent trả lời sai, bạn sẽ tìm nguyên nhân ở đâu (gợi ý: `result.metrics`, trace, OpenTelemetry/AgentCore Observability)?

### Bước 2 – Tool qua MCP
```bash
python labs/08-strands-mcp-agentcore/strands_with_mcp.py
```
Script khởi động `mcp_server.py` như một **tiến trình con** (transport stdio), gọi `list_tools` để **khám phá** tool, rồi đưa danh sách đó cho agent. Agent không import `hr_logic` — chỉ biết tool qua giao thức.

❓ MCP server này chạy local qua stdio. Trên AWS bạn sẽ host một MCP server nhẹ, stateless ở đâu? Còn server cần giữ kết nối lâu, nhiều phụ thuộc thì sao? (Task 2.1.7)

### Bước 3 – Multi-agent (supervisor)
```bash
python labs/08-strands-mcp-agentcore/multi_agent.py
```
Orchestrator chỉ có 2 tool là… 2 agent khác (`ask_hr_specialist`, `ask_finance_specialist`). Mỗi specialist có system prompt và **bộ tool riêng** — HR không gọi được tool ngân sách và ngược lại (least privilege cho agent).

Quan sát dòng 🧭: thứ tự uỷ quyền, và cảm nhận thời gian chạy so với bước 1.

❓ Khi nào multi-agent đáng giá hơn một agent có nhiều tool? Khi nào chỉ làm tăng latency và chi phí?

### Bước 4 (tuỳ chọn) – Chạy trên Amazon Bedrock AgentCore Runtime
`agentcore/agentcore_app.py` bọc một agent Strands bằng `BedrockAgentCoreApp`: một HTTP server có `/invocations` và `/ping` — đúng hợp đồng mà AgentCore Runtime gọi.

**4a. Chạy thử local (miễn phí ngoài tiền gọi model):**
```bash
pip install -r labs/08-strands-mcp-agentcore/agentcore/requirements.txt
python labs/08-strands-mcp-agentcore/agentcore/agentcore_app.py
# terminal khác:
curl -s localhost:8080/ping
curl -s -X POST localhost:8080/invocations -H 'Content-Type: application/json' \
     -d '{"prompt": "Max budget for 2 nights in London, international?"}'
```

**4b. Deploy lên AgentCore Runtime** — công cụ CLI thay đổi nhanh, làm theo docs hiện hành (kiểm tra docs). Hai lựa chọn tại thời điểm viết lab; **chỉ cài một trong hai** vì cả hai đều tạo lệnh tên `agentcore`:

- *AgentCore CLI (npm, AWS đang khuyến nghị):*
  ```bash
  npm install -g @aws/agentcore
  agentcore create --name aipc01Agent --template agent-python-strands   # rồi chép tool + system prompt từ agentcore_app.py vào code được sinh ra
  agentcore dev                                                         # chạy local
  agentcore deploy
  agentcore invoke --runtime <tên-runtime> --payload '{"prompt": "Max budget for 2 nights in London?"}'
  ```
- *Starter toolkit (pip, đã ngừng phát triển nhưng vẫn chạy với agent có sẵn):*
  ```bash
  pip install bedrock-agentcore-starter-toolkit
  cd labs/08-strands-mcp-agentcore/agentcore
  agentcore configure -e agentcore_app.py -rf requirements.txt
  agentcore deploy
  agentcore invoke '{"prompt": "Max budget for 2 nights in London, international?"}'
  ```

Execution role của runtime cần quyền `bedrock:InvokeModel*` cho model trong `LAB_MODEL_ID` (kiểm tra docs nếu gặp AccessDenied).

❓ AgentCore Runtime cho bạn những gì mà tự chạy agent trên Lambda hay ECS không có sẵn? (gợi ý: cô lập session, phiên chạy dài, Identity, Memory, Gateway, Observability)

## Thử thách mở rộng
1. Thêm `get_leave_record` vào `agentcore_app.py` và hỏi một câu cần hai tool.
2. Dùng `MCPClient(..., tool_filters=...)` hoặc `prefix=` (xem chữ ký `MCPClient` trong package `strands`) để chỉ cho agent thấy một phần tool của server — một dạng tool permissioning.
3. Kết nối `mcp_server.py` vào một MCP host khác (vd. Claude Code: `claude mcp add`) và hỏi cùng câu hỏi.

## Góc đề thi
- *Cần MCP server nhẹ, stateless để phơi vài tool cho agent* → **AWS Lambda**; *tool phức tạp, kết nối lâu, nhiều phụ thuộc* → **Amazon ECS** (Fargate) (Task 2.1.7).
- *Biến API/Lambda có sẵn thành tool MCP cho agent mà không viết server, kèm xác thực* → **AgentCore Gateway** (+ AgentCore Identity).
- *Chạy agent viết bằng framework bất kỳ (Strands, LangGraph…) ở production, cần cô lập session và memory managed* → **AgentCore Runtime + AgentCore Memory**, thay vì tự dựng hạ tầng.
- *Yêu cầu phức tạp gồm nhiều lĩnh vực, mỗi lĩnh vực cần dữ liệu và quyền riêng* → multi-agent với supervisor (Bedrock Agents multi-agent collaboration, Strands agents-as-tools) hoặc định tuyến bằng classifier (**Agent Squad**) (Task 2.1.1, 2.1.4).
- *Model chọn sai tool* → sửa **description** và schema của tool trước khi nghĩ đến đổi model (Task 2.1.6).

## Dọn dẹp ⚠️
- Bước 1–3: không tạo tài nguyên AWS.
- Bước 4b: **phải xoá** runtime đã deploy.
  - Starter toolkit: `agentcore destroy` (thêm `--delete-ecr-repo` để xoá cả ECR repository; chạy `--dry-run` trước để xem sẽ xoá gì).
  - AgentCore CLI (npm): dùng lệnh xoá tài nguyên của CLI (xem `agentcore --help`, kiểm tra docs). Nếu không chắc, xoá stack CloudFormation do CLI tạo trong console CloudFormation.
  - Sau đó chạy `bash labs/tools/check_costly_resources.sh` để chắc không còn runtime nào.
