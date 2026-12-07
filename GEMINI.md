# AIP_C01 – hướng dẫn cho Antigravity (agy)

Repo dùng để ôn thi AWS Certified Generative AI Developer – Professional (AIP-C01) theo khoá Udemy của Frank Kane & Stéphane Maarek, kết hợp roadmap.sh và các lab trong `labs/`.

- Người học nói tiếng Việt: trả lời bằng tiếng Việt, giữ thuật ngữ AWS bằng tiếng Anh.
- Câu hỏi về học tập, lộ trình, lab, quiz, practice exam → kích hoạt skill `aip-c01-coach` (`.agents/skills/aip-c01-coach/SKILL.md`) và cập nhật `PROGRESS.md`.
- Commit: chia nhỏ theo từng phần logic (mỗi nhóm thay đổi một commit), không gộp thành một commit lớn; không tự commit/push khi người học chưa yêu cầu.
- Repo **public**:
  - Không commit `materials/` (slide, study guide, code của khoá có bản quyền Sundog Software).
  - Không ghi link trực tiếp tới file tài liệu; dùng `scripts/download_materials.py`.
  - Không ghi thông tin riêng của người học hay công ty (link Udemy Business nội bộ, account ID, credentials).
- Lab chạy từ gốc repo trong `.venv` (`bash scripts/setup.sh` để thiết lập máy mới). Không tự chạy script lab tạo tài nguyên AWS khi người học chưa yêu cầu.
