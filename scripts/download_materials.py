#!/usr/bin/env python3
"""Tải tài liệu khoá học (slide PDF, study guide, code/dữ liệu cho hands-on) về thư mục materials/.

Chỉ dành cho học viên đã đăng ký khoá "Ultimate AWS Certified Generative AI Developer Professional".
Repo này public và tài liệu có bản quyền của Sundog Software (không được phát tán), nên repo KHÔNG
lưu link file trực tiếp và KHÔNG commit file. Script đọc trang tài liệu chính thức của giảng viên
(link có trong bài "Get the Course Materials" của khoá) rồi tải các file PDF/ZIP được liệt kê ở đó.

Cách dùng (từ gốc repo, chỉ cần Python ≥ 3.9, không cần thư viện ngoài):
    python3 scripts/download_materials.py          # tải file còn thiếu + giải nén ZIP
    python3 scripts/download_materials.py --list   # chỉ liệt kê file tìm thấy
    python3 scripts/download_materials.py --force  # tải lại tất cả (khi giảng viên cập nhật slide)
"""
import argparse
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

MATERIALS_PAGE = (
    "https://www.sundog-education.com/"
    "ultimate-aws-certified-generative-ai-developer-professional-course-materials/"
)
ROOT = Path(__file__).resolve().parents[1]
HEADERS = {"User-Agent": "Mozilla/5.0 (course-materials-downloader)"}


def fetch(url: str):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120)


def find_files(html: str) -> list[str]:
    links = re.findall(r'href="(https://[^"]+?\.(?:pdf|zip))"', html, flags=re.IGNORECASE)
    return list(dict.fromkeys(links))  # bỏ trùng, giữ thứ tự


def download(url: str, path: Path, force: bool):
    if path.exists() and not force:
        print(f"  ✓ đã có    {path.name} ({path.stat().st_size / 1e6:.1f} MB)")
        return
    tmp = path.with_name(path.name + ".part")
    print(f"  ↓ đang tải {path.name} …", end="", flush=True)
    with fetch(url) as resp, open(tmp, "wb") as f:
        shutil.copyfileobj(resp, f)
    tmp.replace(path)
    print(f" xong ({path.stat().st_size / 1e6:.1f} MB)")


def extract(zip_path: Path, force: bool):
    out = zip_path.with_suffix("")
    if out.exists() and not force:
        print(f"  ✓ đã giải nén {zip_path.name} → {out.name}/")
        return
    if out.exists():
        shutil.rmtree(out)
    with zipfile.ZipFile(zip_path) as z:
        base = out.resolve()
        for name in z.namelist():  # chặn đường dẫn thoát ra ngoài thư mục đích
            if not (base / name).resolve().is_relative_to(base):
                sys.exit(f"❌ ZIP có đường dẫn không an toàn: {name}")
        z.extractall(out)
    print(f"  ✓ giải nén {zip_path.name} → {out.name}/ ({len(z.namelist())} mục)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dest", default=str(ROOT / "materials"), help="thư mục lưu (mặc định: materials/)")
    ap.add_argument("--list", action="store_true", help="chỉ liệt kê file, không tải")
    ap.add_argument("--force", action="store_true", help="tải lại và giải nén lại tất cả")
    args = ap.parse_args()

    print(f"Đọc trang tài liệu: {MATERIALS_PAGE}")
    try:
        with fetch(MATERIALS_PAGE) as resp:
            html = resp.read().decode("utf-8", "replace")
    except Exception as e:
        sys.exit(f"❌ Không mở được trang ({e}). Mở link trên bằng trình duyệt và tải thủ công.")

    files = find_files(html)
    if not files:
        sys.exit("❌ Không thấy file PDF/ZIP trên trang (trang có thể đã đổi). Mở link trên bằng trình duyệt.")
    if args.list:
        for url in files:
            print(f"  · {url.rsplit('/', 1)[-1]}")
        return

    dest = Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)
    for url in files:
        path = dest / url.rsplit("/", 1)[-1]
        download(url, path, args.force)
        if path.suffix.lower() == ".zip":
            extract(path, args.force)
    print(f"\n📂 Tài liệu nằm ở: {dest}")
    print("⚠️  Chỉ dùng cho cá nhân — thư mục này đã nằm trong .gitignore, đừng commit hay chia sẻ.")


if __name__ == "__main__":
    main()
