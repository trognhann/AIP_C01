"""Bước 2 – Tạo index: embed mọi chunk bằng Titan Text Embeddings V2, lưu vào out/index-<strategy>-<dims>.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import time

from common.lab_utils import run
from rag_core import STRATEGIES, build_index, index_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strategy", choices=STRATEGIES, default="heading")
    ap.add_argument("--dims", type=int, choices=(256, 512, 1024), default=1024)
    args = ap.parse_args()

    t0 = time.perf_counter()
    chunks = build_index(args.strategy, args.dims)
    secs = time.perf_counter() - t0
    size_kb = index_path(args.strategy, args.dims).stat().st_size / 1024
    print(f"\n✅ {len(chunks)} vector × {args.dims} chiều → {index_path(args.strategy, args.dims)} ({size_kb:.0f} KB, {secs:.1f}s)")
    print(
        "👀 So sánh kích thước file giữa --dims 256 và 1024: ít chiều → lưu trữ và tìm kiếm rẻ/nhanh hơn. "
        "Đổi embedding model hoặc số chiều ⇒ phải embed lại TOÀN BỘ (vector không tương thích)."
    )


if __name__ == "__main__":
    run(main)
