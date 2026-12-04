"""Lab 13 (tuỳ chọn) – xuất golden dataset sang định dạng JSONL cho Amazon Bedrock Evaluations.

    python labs/13-observability-evaluation/export_bedrock_eval_dataset.py
    python labs/13-observability-evaluation/export_bedrock_eval_dataset.py --with-responses   # kèm câu trả lời của lần eval gần nhất

Mỗi dòng: {"prompt", "referenceResponse", "category"}; với --with-responses thêm "modelResponses"
để dùng chế độ "bring your own inference responses" (chấm câu trả lời của ứng dụng RAG của bạn
thay vì để Bedrock tự gọi model). Định dạng có thể thay đổi — kiểm tra docs trước khi tạo job.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from common.bedrock import load_jsonl  # noqa: E402

OUT = HERE / "out"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--with-responses", action="store_true")
    args = ap.parse_args()

    answers = {}
    if args.with_responses:
        runs = sorted(OUT.glob("eval-*.jsonl"))
        if not runs:
            sys.exit("❌ Chưa có kết quả eval trong out/. Chạy eval_llm_judge.py trước.")
        answers = {json.loads(l)["id"]: json.loads(l)["answer"] for l in runs[-1].read_text(encoding="utf-8").splitlines() if l.strip()}
        print(f"Dùng câu trả lời từ {runs[-1].name}")

    OUT.mkdir(exist_ok=True)
    path = OUT / "bedrock-eval-dataset.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for qa in load_jsonl("golden-qa.jsonl"):
            rec = {"prompt": qa["question"], "referenceResponse": qa["expected_answer"],
                   "category": qa["source"] or "unanswerable"}
            if qa["id"] in answers:
                rec["modelResponses"] = [{"response": answers[qa["id"]], "modelIdentifier": "aipc01-rag"}]
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"✅ {path}")
    print("➡️  Upload file lên một S3 bucket tên aipc01-…, rồi vào console Bedrock → Evaluations → tạo job"
          " 'LLM-as-a-judge' trỏ tới file này. Nhớ xoá bucket sau khi xong.")


if __name__ == "__main__":
    main()
