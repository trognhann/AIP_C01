"""Lab 13 – quality gate: trả exit code 1 nếu kết quả đánh giá dưới ngưỡng.

    python labs/13-observability-evaluation/quality_gate.py
    python labs/13-observability-evaluation/quality_gate.py --min-faithfulness 4.8 --summary labs/13-observability-evaluation/out/summary-latest.json

Trong CI/CD (vd. một bước CodeBuild trong CodePipeline), exit code ≠ 0 làm pipeline dừng →
prompt/model mới không được deploy nếu làm chất lượng tụt (regression testing).
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", type=Path, default=HERE / "out" / "summary-latest.json")
    ap.add_argument("--min-correctness", type=float, default=4.0)
    ap.add_argument("--min-faithfulness", type=float, default=4.5)
    ap.add_argument("--min-hit-rate", type=float, default=0.8)
    ap.add_argument("--max-severe", type=int, default=0,
                    help="số câu tối đa được phép có correctness hoặc faithfulness ≤ 2 (vd. bịa câu trả lời)")
    args = ap.parse_args()

    if not args.summary.exists():
        sys.exit(f"❌ Không thấy {args.summary}. Chạy eval_llm_judge.py trước.")
    s = json.loads(args.summary.read_text(encoding="utf-8"))

    checks = [  # (tên, giá trị, ngưỡng, True nếu "càng cao càng tốt")
        ("mean_correctness", s["mean_correctness"], args.min_correctness, True),
        ("mean_faithfulness", s["mean_faithfulness"], args.min_faithfulness, True),
        ("retrieval_hit_rate", s["retrieval_hit_rate"], args.min_hit_rate, True),
        ("severe_failures", s.get("severe_failures"), args.max_severe, False),
    ]
    print(f"🚦 Quality gate cho lần chạy {s['timestamp']} (variant={s['variant']}, model={s['model']})")
    failed = False
    for name, value, threshold, higher_is_better in checks:
        ok = value is not None and (value >= threshold if higher_is_better else value <= threshold)
        failed |= not ok
        print(f"   {'✅' if ok else '❌'} {name:20} {value!s:>6}  (ngưỡng {'≥' if higher_is_better else '≤'} {threshold})")

    if failed:
        print("\nGATE FAILED — không deploy thay đổi này.")
        sys.exit(1)
    print("\nGATE PASSED — có thể deploy.")


if __name__ == "__main__":
    main()
