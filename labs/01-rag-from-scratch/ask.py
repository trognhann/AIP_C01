"""Bước 3 – Hỏi đáp RAG: retrieve top-K → ghép prompt → Converse → câu trả lời có trích nguồn.

Ví dụ:
    python labs/01-rag-from-scratch/ask.py "What is the minimum password length?"
    python labs/01-rag-from-scratch/ask.py "What is the minimum password length?" --year 2026
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse

from common.bedrock import approx_cost, chat
from common import config
from common.lab_utils import run
from rag_core import STRATEGIES, SYSTEM, build_prompt, load_or_build, retrieve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--strategy", choices=STRATEGIES, default="heading")
    ap.add_argument("--dims", type=int, choices=(256, 512, 1024), default=1024)
    ap.add_argument("--k", type=int, default=3, help="số chunk đưa vào prompt (top-K)")
    ap.add_argument("--year", type=int, help="metadata filter, vd. 2026")
    ap.add_argument("--show-prompt", action="store_true")
    args = ap.parse_args()

    index = load_or_build(args.strategy, args.dims)
    results = retrieve(index, args.question, k=args.k, dims=args.dims, year=args.year)

    print(f"🔎 Top-{args.k} chunk (strategy={args.strategy}, dims={args.dims}, year filter={args.year}):")
    for r in results:
        first_line = r["context"].strip().splitlines()[0][:70]
        print(f"  {r['score']:.3f}  {r['doc']:32} year={r['metadata'].get('year')}  «{first_line}»")

    prompt = build_prompt(args.question, results)
    if args.show_prompt:
        print("\n--- PROMPT gửi model ---\n" + prompt + "\n------------------------")

    r = chat(prompt, system=SYSTEM, temperature=0, max_tokens=400)
    print(f"\n💬 {r.text}")
    cost = approx_cost(config.MODEL_ID, r.input_tokens, r.output_tokens)
    print(f"\n📊 input={r.input_tokens} token (phần lớn là context) · output={r.output_tokens} · {r.latency_ms} ms"
          + (f" · ≈ ${cost:.6f}" if cost is not None else ""))


if __name__ == "__main__":
    run(main)
