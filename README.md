# AIP_C01

Ôn thi **AWS Certified Generative AI Developer – Professional (AIP-C01)** theo khoá Udemy *Ultimate AWS Certified Generative AI Developer Professional* (Frank Kane & Stéphane Maarek), kết hợp chủ đề nền tảng từ [roadmap.sh](https://roadmap.sh) và 15 bài lab thực hành trên AWS.

| File | Nội dung |
|---|---|
| [ROADMAP.md](ROADMAP.md) | Lộ trình 10 tuần: video Udemy + chủ đề roadmap.sh + lab cho từng tuần |
| [PROGRESS.md](PROGRESS.md) | Checklist tiến độ, điểm số, chủ đề yếu, nhật ký học |
| [labs/](labs/README.md) | 15 lab thực hành (Bedrock, RAG, Guardrails, agent, MCP, Step Functions, evaluation…) |
| `notes/` | Ghi chú theo section |
| `materials/` | Tài liệu khoá học tải về bằng script (không commit) |
| `.claude/skills/aip-c01-coach/` | Skill Claude Code làm huấn luyện viên ôn thi |

## Tài liệu & link

| Tài liệu | Link |
|---|---|
| Khoá học Udemy | [Ultimate AWS Certified Generative AI Developer Professional](https://www.udemy.com/course/ultimate-aws-certified-generative-ai-developer-professional/) — học qua Udemy Business thì đăng nhập bằng tài khoản công ty |
| Slide, study guide, code của khoá | [Trang tài liệu chính thức của giảng viên](https://www.sundog-education.com/ultimate-aws-certified-generative-ai-developer-professional-course-materials/) (link trong bài *Get the Course Materials*) — tải tự động bằng `python3 scripts/download_materials.py` |
| Exam guide AIP-C01 | https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html |
| Trang chứng chỉ (đăng ký thi) | https://aws.amazon.com/certification/certified-generative-ai-developer-professional/ |
| roadmap.sh | [AI Engineer](https://roadmap.sh/ai-engineer) · [AI Agents](https://roadmap.sh/ai-agents) · [Prompt Engineering](https://roadmap.sh/prompt-engineering) · [AI Red Teaming](https://roadmap.sh/ai-red-teaming) · [AWS](https://roadmap.sh/aws) |

Script tải tài liệu lưu vào `materials/`, gồm slide PDF (~680 trang), study guide (10 trang) và code/dữ liệu cho hands-on, đã giải nén sẵn. Tài liệu có bản quyền của Sundog Software, chỉ dành cho học viên đã đăng ký và chỉ dùng cá nhân. `materials/` nằm trong `.gitignore`, đừng commit.

## Thiết lập máy mới (vd. máy ở nhà)

```bash
git clone -b study-plan-and-labs https://github.com/trognhann/AIP_C01.git
cd AIP_C01
bash scripts/setup.sh        # venv + thư viện lab + tải tài liệu + kiểm tra AWS CLI
aws configure                # nếu setup báo chưa có credentials (hoặc: aws sso login)
claude                       # mở Claude Code, hỏi "hôm nay học gì?"
```

Windows không có Git Bash/WSL thì chạy tay:
```powershell
python -m venv .venv
.venv\Scripts\pip install -r labs\requirements.txt
.venv\Scripts\python scripts\download_materials.py
```

**Học trên nhiều máy:** tiến độ nằm trong `PROGRESS.md` và `notes/`, nên đồng bộ qua git.
- Đầu buổi: `git pull`
- Cuối buổi: `git add PROGRESS.md notes/ && git commit -m "Cập nhật tiến độ" && git push`

## Xem nhanh
```bash
python3 .claude/skills/aip-c01-coach/scripts/progress.py   # tiến độ
bash labs/tools/check_costly_resources.sh                   # tài nguyên AWS còn tính tiền
```
