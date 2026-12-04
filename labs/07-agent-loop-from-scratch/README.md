# Lab 07 – Agent loop từ con số 0

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 4 | ~60 phút | < $0.02 (vài chục lần gọi Nova Lite/Micro) | Chỉ gọi API Bedrock, không tạo tài nguyên |

**Exam tasks:** 2.1.1, 2.1.2, 2.1.3, 2.1.5, 2.1.6, 1.6.2, 4.1.1

**Học trước:**
- Khoá Udemy: Section 2 – "More Depth on the Bedrock Converse API"; Section 4 – "LLM Agents in Bedrock", "Hands On: Amazon Bedrock Agents Classic", "Short and Long-Term Agent Memory"
- roadmap.sh: [Agent Loop](https://roadmap.sh/ai-agents/agent-loop@Eih4eybuYB3C2So8K0AT3) · [Tool Definition](https://roadmap.sh/ai-agents/tool-definition@qakbxB8xe7Y8gejC5cZnK) · [LLM Native "Function Calling"](https://roadmap.sh/ai-agents/llm-native-function-calling@aafZxtjxiwzJH1lwHBODi) · [ReAct (Reason + Act)](https://roadmap.sh/ai-agents/react-reason--act@53xDks6JQ33fHMa3XcuCd) · [Manual (from scratch)](https://roadmap.sh/ai-agents/manual-from-scratch@US6T5dXM8IY9V2qZnTOFW) · [Stopping Criteria](https://roadmap.sh/ai-agents/stopping-criteria@K0G-Lw069jXUJwZqHtybd) · [Short-Term Memory](https://roadmap.sh/ai-agents/short-term--memory@M3U6RfIqaiut2nuOibY8W) · [Long Term Memory](https://roadmap.sh/ai-agents/long-term-memory@Ue633fz6Xu2wa2-KOAtdP)

## Mục tiêu
- Tự viết vòng lặp agent bằng **Converse API tool use** để hiểu điều mà Bedrock Agents, AgentCore hay Strands làm "bên dưới".
- Thiết kế tool tốt: description rõ ràng, JSON Schema chặt, **validate tham số**, trả lỗi về cho model thay vì làm sập agent.
- Cài các **rào chắn**: allowlist tool, giới hạn số bước (stopping criteria), giới hạn thời gian, **human-in-the-loop** cho hành động có tác động thật.
- So sánh các chiến lược **bộ nhớ ngắn hạn** (full history, sliding window, window + summary) và **bộ nhớ dài hạn**.

## Chuẩn bị
- Đã làm Lab 00 (venv, credentials, model access cho Amazon Nova).
- Model mặc định hỗ trợ tool use. Nếu đổi `LAB_MODEL_ID`, chọn model có hỗ trợ tool use trên Converse API (kiểm tra docs).
- Đọc nhanh `labs/07-agent-loop-from-scratch/tools.py`: 4 tool (tra chính sách, xem số ngày phép đã dùng, tính ngân sách công tác, nộp đơn nghỉ phép).

## Các bước

### Bước 1 – Chạy agent và đọc trace
```bash
python labs/07-agent-loop-from-scratch/agent_loop.py
```
Câu hỏi mặc định cần **nhiều tool**: số ngày phép còn lại của E100 (cần `get_leave_record` + `search_policies` để biết người ≥ 5 năm được 22 ngày) và ngân sách công tác London 3 đêm (`calculate_trip_budget`).

Quan sát từng bước:
- `stopReason=tool_use` → model *yêu cầu* gọi tool; **code của bạn** mới là bên chạy tool.
- Model có thể gọi nhiều tool trong một bước (song song).
- Kết quả tool quay lại dưới dạng `toolResult` trong message `role=user`.
- Dòng 📊 cuối: input tokens **tăng dần** mỗi bước vì phải gửi lại toàn bộ lịch sử + định nghĩa tool.

❓ Agent trả lời còn bao nhiêu ngày? Tự tính lại: E100 có 6 năm thâm niên → 22 ngày, đã dùng 7, còn 2 ngày chuyển từ năm trước — nhưng chính sách nói ngày chuyển sang phải dùng trước 31/3. Model có để ý điều kiện này không? Phép tính do model làm hay do tool làm? Nếu muốn con số luôn đúng, bạn sẽ chuyển logic nào vào tool?

### Bước 2 – Tool lỗi và tham số xấu
```bash
python labs/07-agent-loop-from-scratch/agent_loop.py "What's the trip budget for 45 nights in Tokyo, international?"
python labs/07-agent-loop-from-scratch/agent_loop.py "Show the leave record for employee X9."
```
Quan sát `⚠️` — tool trả `status: error` kèm lý do, model đọc lỗi rồi tự sửa hoặc giải thích cho người dùng.

❓ Vì sao không `raise` exception lên làm sập cả vòng lặp? Trong Bedrock Agents classic, ai chịu trách nhiệm validate tham số: OpenAPI schema hay Lambda của action group?

### Bước 3 – Human-in-the-loop
```bash
python labs/07-agent-loop-from-scratch/agent_loop.py "I'm E100. Please submit a leave request for 3 days starting 2026-12-21."
```
Agent gọi `submit_leave_request` → script dừng và hỏi bạn **Duyệt? (y/n)**. Thử cả hai lựa chọn.

❓ Trên AWS, cơ chế nào tương đương? (gợi ý: Step Functions `.waitForTaskToken`, Bedrock Agents *user confirmation* / *return of control*, Amazon A2I.)

### Bước 4 – Stopping criteria
Mở `agent_loop.py`, đặt `MAX_STEPS = 1`, chạy lại bước 1. Agent bị dừng giữa chừng. Đặt lại `MAX_STEPS = 6`.

❓ Ngoài số bước, bạn còn giới hạn gì để tránh "agent chạy mãi đốt tiền"? (thời gian, tổng token, số lần gọi cùng một tool, ngân sách $/phiên…)

### Bước 5 – Bộ nhớ ngắn hạn và dài hạn
```bash
python labs/07-agent-loop-from-scratch/memory.py
```
Phần A chạy cùng 6 lượt hội thoại với 3 chiến lược; so sánh cột *input tokens* và câu trả lời cho câu cuối ("Remind me: which city… how many nights?"):
- `full` – nhớ hết, token tăng tuyến tính.
- `window` – token ổn định, nhưng chi tiết cũ trôi mất.
- `window+summary` – token ổn định và giữ ý chính nhờ bản tóm tắt.

Phần B trích sự kiện bền vững (tên, team, chuyến đi) thành JSON bằng tool use, lưu `out/long_term_memory.json`, rồi mở "phiên mới" với lịch sử rỗng — agent vẫn nhớ nhờ long-term memory.

❓ Thông tin nào nên vào long-term memory, thông tin nào không (gợi ý: PII, dữ liệu nhạy cảm, thứ hết hạn nhanh)?

## Thử thách mở rộng
1. Thêm tool `get_public_holidays(country)` và hỏi một câu cần cả 3 tool.
2. Ghi mỗi bước của agent (tool, tham số, thời gian, token) ra `out/trace.jsonl` — đây chính là *tracing* mà AgentCore Observability / Bedrock agent trace làm sẵn (Task 3.4.1, 4.3.4).
3. Cho agent "tự kiểm tra": sau câu trả lời cuối, gọi model lần nữa để đối chiếu câu trả lời với kết quả tool (self-critique) — đổi lại tốn thêm bao nhiêu token?

## Góc đề thi
- *Agent đôi khi lặp vô hạn giữa các tool, chi phí tăng vọt* → đặt **stopping conditions** (số bước tối đa, timeout) — vd. Step Functions với giới hạn vòng lặp và `TimeoutSeconds`, Lambda timeout (Task 2.1.3).
- *Agent cần thực hiện hành động tài chính, yêu cầu người phê duyệt trước* → human-in-the-loop: Step Functions `.waitForTaskToken` hoặc Bedrock Agents user confirmation (Task 2.1.5) — giống bước 3.
- *Model gửi tham số sai kiểu/thiếu cho tool* → JSON Schema chặt trong định nghĩa tool + **validate trong Lambda/tool** + trả lỗi có cấu trúc để model tự sửa (Task 2.1.6).
- *Chatbot nhiều lượt tốn token tăng dần và đôi khi lỗi vượt context window* → sliding window + tóm tắt lịch sử, lưu lịch sử phiên ở **DynamoDB** (Task 1.6.2, 4.1.1).
- *Cần agent managed có sẵn memory ngắn/dài hạn, ít code nhất* → **Amazon Bedrock AgentCore Memory** (hoặc session memory của Bedrock Agents), thay vì tự viết như lab này.

## Dọn dẹp ⚠️
Lab này không tạo tài nguyên AWS. Có thể xoá `labs/07-agent-loop-from-scratch/out/` (chỉ chứa file JSON local).
