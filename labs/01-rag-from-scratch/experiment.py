"""Bước 4 – Đo chất lượng retrieval trên golden-qa.jsonl: hit@1 và hit@3 theo chunking × số chiều.

hit@k = tỉ lệ câu hỏi mà tài liệu nguồn đúng nằm trong top-k kết quả (Task 5.1.6).
Lần chạy đầu sẽ embed 6 index (vài trăm lời gọi Titan, chi phí < $0.01, mất vài phút).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse

from common.bedrock import load_jsonl
from common.lab_utils import run
from rag_core import STRATEGIES, load_or_build, retrieve


def evaluate(strategy: str, dims: int, questions: list[dict], year: int | None = None) -> tuple[float, float, list[str]]:
    index = load_or_build(strategy, dims, verbose=False)
    h1 = h3 = 0
    misses = []
    for q in questions:
        docs = [r["doc"] for r in retrieve(index, q["question"], k=3, dims=dims, year=year)]
        h1 += docs[:1] == [q["source"]]
        h3 += q["source"] in docs
        if docs[:1] != [q["source"]]:
            misses.append(f"{q['id']} → top1={docs[0] if docs else None}")
    return h1 / len(questions), h3 / len(questions), misses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dims", type=int, nargs="+", default=[256, 1024])
    args = ap.parse_args()

    questions = [q for q in load_jsonl("golden-qa.jsonl") if q["source"]]  # bỏ câu "không có trong tài liệu"
    print(f"{len(questions)} câu hỏi có nguồn trong golden-qa.jsonl\n")
    print(f"{'strategy':14} {'dims':>5} {'hit@1':>7} {'hit@3':>7}  top-1 sai")
    for s in STRATEGIES:
        for d in args.dims:
            h1, h3, misses = evaluate(s, d, questions)
            print(f"{s:14} {d:>5} {h1:>7.0%} {h3:>7.0%}  {', '.join(misses) or '—'}")

    print("\n--- Ảnh hưởng của metadata filter (year=2026) với câu hỏi về IT security (q06, q07) ---")
    it_qs = [q for q in questions if q["id"] in ("q06", "q07")]
    for year in (None, 2026):
        h1, _, misses = evaluate("heading", 1024, it_qs, year=year)
        print(f"year filter={year}: hit@1={h1:.0%}  {', '.join(misses) or ''}")
    print(
        "\n👀 Để ý:\n"
        "- Chunking ảnh hưởng hit@1 nhiều hơn số chiều trên bộ dữ liệu nhỏ này.\n"
        "- Chính sách 2024 (đã bị thay thế) có thể 'tranh' top-1 với bản 2026 → metadata filter "
        "hoặc xoá tài liệu cũ khỏi index (Task 1.4.2, 1.4.5).\n"
        "- hit@k chỉ đo retrieval. Câu trả lời cuối còn phụ thuộc prompt và model (đánh giá ở Lab 13)."
    )


if __name__ == "__main__":
    run(main)
