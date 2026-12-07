#!/usr/bin/env python3
"""Tóm tắt tiến độ ôn thi AIP-C01 từ PROGRESS.md.

Cách dùng (từ gốc repo):
    python3 .agents/skills/aip-c01-coach/scripts/progress.py [đường_dẫn/PROGRESS.md]
"""
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

CHECK_RE = re.compile(r"^\s*-\s*\[([ xX])\]\s*(.+?)\s*$")
WEEK_RE = re.compile(r"^###\s+(Tuần\s+\d+.*)$")
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def find_progress(arg):
    if arg:
        return Path(arg)
    candidates = [Path.cwd() / "PROGRESS.md"]
    try:
        root = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        candidates.append(Path(root) / "PROGRESS.md")
    except Exception:
        pass
    # scripts/ -> aip-c01-coach/ -> skills/ -> .agents/ -> repo root
    candidates.append(Path(__file__).resolve().parents[4] / "PROGRESS.md")
    for c in candidates:
        if c.exists():
            return c
    sys.exit("Không tìm thấy PROGRESS.md (chạy từ gốc repo hoặc truyền đường dẫn).")


def split_sections(text):
    """Trả về {tiêu đề '## ...': [dòng]}."""
    sections, current = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return sections


def find_section(sections, prefix):
    for name, lines in sections.items():
        if name.lower().startswith(prefix.lower()):
            return lines
    return []


def parse_table(lines):
    rows = [l.strip() for l in lines if l.strip().startswith("|")]
    if len(rows) < 2:
        return []
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    out = []
    for r in rows[2:]:
        cells = [c.strip() for c in r.strip("|").split("|")]
        if any(cells):
            out.append(dict(zip(header, cells)))
    return out


def to_date(s):
    m = DATE_RE.search(s or "")
    if not m:
        return None
    try:
        return date.fromisoformat(m.group(1))
    except ValueError:
        return None


def main():
    path = find_progress(sys.argv[1] if len(sys.argv) > 1 else None)
    sections = split_sections(path.read_text(encoding="utf-8"))
    today = date.today()

    # Thông tin người học
    info = {}
    for line in find_section(sections, "Thông tin"):
        m = re.match(r"^\s*-\s*([^:]+):\s*(.*)$", line)
        if m:
            info[m.group(1).strip()] = m.group(2).strip()
    onboarded = any(v for v in info.values())

    # Lộ trình theo tuần
    weeks, cur = [], None
    for line in find_section(sections, "Lộ trình"):
        wm = WEEK_RE.match(line)
        if wm:
            cur = {"title": wm.group(1).strip(), "items": []}
            weeks.append(cur)
            continue
        cm = CHECK_RE.match(line)
        if cm and cur is not None:
            cur["items"].append((cm.group(1).lower() == "x", cm.group(2)))

    total = sum(len(w["items"]) for w in weeks)
    done = sum(d for w in weeks for d, _ in w["items"])
    pct = round(100 * done / total) if total else 0

    print(f"📊 Tiến độ AIP-C01: {done}/{total} mục ({pct}%)  — file: {path}")
    if not onboarded:
        print("⚠️  CHƯA KHỞI TẠO: phần 'Thông tin người học' còn trống → hỏi ngày thi, giờ/tuần, nền tảng.")
    else:
        for k, v in info.items():
            print(f"   {k}: {v or '—'}")
        exam = to_date(info.get("Ngày thi dự kiến", ""))
        if exam:
            print(f"   ⏳ Còn {(exam - today).days} ngày đến kỳ thi ({exam.isoformat()})")

    current = next((w for w in weeks if not all(d for d, _ in w["items"])), None)
    print()
    parts = []
    for w in weeks:
        num = re.match(r"Tuần\s+(\d+)", w["title"]).group(1)
        n_done = sum(d for d, _ in w["items"])
        n_all = len(w["items"])
        parts.append("T%s %s" % (num, "✅" if n_done == n_all else "%d/%d" % (n_done, n_all)))
    print("Theo tuần: " + " | ".join(parts))
    if current:
        remaining = [t for d, t in current["items"] if not d]
        print(f"\n▶️  Tuần hiện tại: {current['title']}")
        print(f"   Mục kế tiếp: {remaining[0]}")
        for t in remaining[1:]:
            print(f"   · {t}")
    else:
        print("\n🎉 Đã hoàn thành toàn bộ lộ trình.")

    # Chủ đề yếu
    weak = [r for r in parse_table(find_section(sections, "Chủ đề yếu"))
            if "vững" not in r.get("Trạng thái", "").lower()]
    print(f"\n🧩 Chủ đề yếu đang mở: {len(weak)}")
    for r in weak:
        last = to_date(r.get("Lần ôn gần nhất", ""))
        stale = f" — {(today - last).days} ngày chưa ôn" if last else ""
        print(f"   · {r.get('Chủ đề', '?')} [{r.get('Task', '')}] sai {r.get('Lần sai', '?')} lần{stale}")

    # Điểm số
    scores = parse_table(find_section(sections, "Điểm số"))
    if scores:
        print("\n📝 Điểm gần nhất:")
        for r in scores[-3:]:
            print(f"   · {r.get('Ngày', '')} {r.get('Loại', '')}: {r.get('Điểm', '')} {r.get('Ghi chú', '')}".rstrip())

    # Nhật ký
    log = parse_table(find_section(sections, "Nhật ký"))
    dates = [d for d in (to_date(r.get("Ngày", "")) for r in log) if d]
    if dates:
        last = max(dates)
        print(f"\n🗓  Lần học gần nhất: {last.isoformat()} (cách đây {(today - last).days} ngày)")


if __name__ == "__main__":
    main()
