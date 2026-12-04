# AIP_C01

Ôn thi **AWS Certified Generative AI Developer – Professional (AIP-C01)** theo khoá Udemy *Ultimate AWS Certified Generative AI Developer Professional* (Frank Kane & Stéphane Maarek), kết hợp chủ đề nền tảng từ [roadmap.sh](https://roadmap.sh) và 15 bài lab thực hành trên AWS.

| File | Nội dung |
|---|---|
| [ROADMAP.md](ROADMAP.md) | Lộ trình 10 tuần: video Udemy + chủ đề roadmap.sh + lab cho từng tuần |
| [PROGRESS.md](PROGRESS.md) | Checklist tiến độ, điểm số, chủ đề yếu, nhật ký học |
| [labs/](labs/README.md) | 15 lab thực hành (Bedrock, RAG, Guardrails, agent, MCP, Step Functions, evaluation…) |
| `notes/` | Ghi chú theo section |
| `.claude/skills/aip-c01-coach/` | Skill Claude Code làm huấn luyện viên ôn thi |

## Bắt đầu
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r labs/requirements.txt
```
Sau đó mở Claude Code trong thư mục này và hỏi: *"hôm nay học gì?"*, *"hướng dẫn mình làm lab 01"*, *"quiz mình 5 câu về RAG"*, *"mình đã sẵn sàng thi chưa?"* — hoặc gõ `/aip-c01-coach`.

Xem nhanh:
```bash
python3 .claude/skills/aip-c01-coach/scripts/progress.py   # tiến độ
bash labs/tools/check_costly_resources.sh                   # tài nguyên AWS còn tính tiền
```
