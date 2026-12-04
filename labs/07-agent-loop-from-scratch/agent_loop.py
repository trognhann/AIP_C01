"""Lab 07 – Agent loop tự viết bằng Converse API (tool use), không framework.

    python labs/07-agent-loop-from-scratch/agent_loop.py
    python labs/07-agent-loop-from-scratch/agent_loop.py "câu hỏi của bạn"

Vòng lặp: model suy nghĩ → yêu cầu gọi tool (stopReason=tool_use) → code của BẠN chạy tool →
gửi toolResult lại → lặp đến khi model trả lời xong (end_turn) hoặc chạm giới hạn an toàn.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # labs/ → import common
sys.path.insert(0, str(Path(__file__).resolve().parent))  # thư mục lab → import tools
from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import approx_cost, client  # noqa: E402
from tools import TOOL_SPECS, TOOLS, ToolError  # noqa: E402

MAX_STEPS = 6  # stopping criteria: chặn vòng lặp vô hạn / chi phí bùng nổ
MAX_SECONDS = 90  # giới hạn thời gian cho cả lượt (giống Lambda timeout / Step Functions TimeoutSeconds)

SYSTEM = (
    "You are AnyCompany's HR & travel assistant. Use the tools to look up policies and employee data; "
    "never guess numbers. Think step by step, call one or more tools, then give a short final answer "
    "that cites the policy source file. If the tools cannot answer, say you don't know."
)

DEFAULT_QUESTION = (
    "I'm employee E100. How many annual leave days do I have left this year? "
    "Also, what's the maximum hotel + meal budget for a 3-night business trip to London?"
)


def run_tool(name: str, args: dict) -> tuple[str, dict]:
    """Chạy tool → (status, kết quả). Lỗi được trả về model thay vì làm sập agent."""
    fn = TOOLS.get(name)
    if fn is None:  # allowlist: model chỉ được gọi tool bạn đã đăng ký
        return "error", {"error": f"Unknown tool {name}"}
    try:
        return "success", fn(**args)
    except ToolError as e:
        return "error", {"error": str(e)}
    except TypeError as e:  # thiếu/thừa tham số so với chữ ký hàm
        return "error", {"error": f"Invalid arguments: {e}"}


def agent(question: str) -> None:
    rt = client("bedrock-runtime")
    messages = [{"role": "user", "content": [{"text": question}]}]
    total_in = total_out = 0
    started = time.monotonic()
    print(f"👤 {question}\n")

    for step in range(1, MAX_STEPS + 1):
        if time.monotonic() - started > MAX_SECONDS:
            print(f"⏱  Quá {MAX_SECONDS}s — dừng an toàn.")
            break
        resp = rt.converse(
            modelId=config.MODEL_ID,
            system=[{"text": SYSTEM}],
            messages=messages,
            toolConfig={"tools": TOOL_SPECS},
            inferenceConfig={"temperature": 0, "maxTokens": 1000},
        )
        usage = resp["usage"]
        total_in += usage["inputTokens"]
        total_out += usage["outputTokens"]
        msg = resp["output"]["message"]
        messages.append(msg)  # lịch sử = "short-term memory" của agent
        print(f"── Bước {step} · stopReason={resp['stopReason']} · input {usage['inputTokens']} tokens")

        tool_results = []
        for block in msg["content"]:
            if "text" in block and block["text"].strip():
                print(f"   🧠 {block['text'].strip()}")
            if "toolUse" in block:
                tu = block["toolUse"]
                print(f"   🔧 {tu['name']}({json.dumps(tu['input'], ensure_ascii=False)})")
                status, result = run_tool(tu["name"], tu["input"])
                print(f"   {'📄' if status == 'success' else '⚠️ '} {json.dumps(result, ensure_ascii=False)[:220]}")
                tool_results.append({"toolResult": {
                    "toolUseId": tu["toolUseId"],
                    "content": [{"text": json.dumps(result, ensure_ascii=False)}],
                    "status": status,
                }})

        if resp["stopReason"] == "tool_use":
            messages.append({"role": "user", "content": tool_results})
            continue
        break
    else:
        print(f"🛑 Chạm MAX_STEPS={MAX_STEPS} — agent bị dừng (stopping criteria).")

    cost = approx_cost(config.MODEL_ID, total_in, total_out)
    print(f"\n📊 Tổng: {step} lần gọi model · {total_in} input + {total_out} output tokens"
          + (f" · ≈ ${cost:.5f}" if cost is not None else ""))
    print("👉 Để ý input tokens tăng dần mỗi bước: mỗi lần gọi phải gửi lại TOÀN BỘ lịch sử + định nghĩa tool.")


if __name__ == "__main__":
    try:
        agent(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_QUESTION)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        tips = {
            "AccessDeniedException": "Thiếu quyền bedrock:InvokeModel hoặc chưa có quyền truy cập model.",
            "ValidationException": "Model ID/Region sai, hoặc model không hỗ trợ tool use — thử LAB_MODEL_ID khác.",
            "ThrottlingException": "Bị giới hạn tốc độ — đợi rồi chạy lại.",
        }
        sys.exit(f"[{code}] {e.response['Error'].get('Message', '')}\n→ {tips.get(code, 'Đọc lỗi ở trên.')}")
