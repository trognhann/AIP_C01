"""Bước 4 (tuỳ chọn) – So sánh Comprehend với Bedrock Guardrails trên cùng ticket.

Cần guardrail của Lab 03 (labs/03-guardrails/.state.json) còn tồn tại.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json

from common.bedrock import client, load_jsonl
from comprehend_utils import detect_pii, redact
from common.lab_utils import run

GUARDRAIL_STATE = Path(__file__).resolve().parents[1] / "03-guardrails" / ".state.json"


def main():
    if not GUARDRAIL_STATE.exists():
        sys.exit("ℹ️  Chưa có guardrail của Lab 03 (hoặc đã cleanup). Chạy labs/03-guardrails/create_guardrail.py trước.")
    g = json.loads(GUARDRAIL_STATE.read_text(encoding="utf-8"))
    for t in [x for x in load_jsonl("support-tickets.jsonl") if x["ticket_id"] in ("T-1001", "T-1002", "T-1006")]:
        comp = redact(t["text"], detect_pii(t["text"]))
        r = client("bedrock-runtime").apply_guardrail(
            guardrailIdentifier=g["guardrail_id"], guardrailVersion=g["guardrail_version"],
            source="INPUT", content=[{"text": {"text": t["text"]}}],
        )
        gr = r["outputs"][0]["text"] if r.get("outputs") else t["text"]
        print(f"=== {t['ticket_id']}")
        print(f"Comprehend : {comp}")
        print(f"Guardrails : [{r['action']}] {gr}\n")
    print(
        "👀 Comprehend trả vị trí + điểm tin cậy → bạn tự quyết che, định tuyến, lưu metadata (linh hoạt, dùng trong "
        "pipeline dữ liệu/ingestion). Guardrails áp chính sách ngay tại lời gọi model (chặn hoặc che theo cấu hình, "
        "có denied topics, prompt attack, grounding). Đề thi hay kết hợp cả hai: defense in depth (Task 3.1.4)."
    )


if __name__ == "__main__":
    run(main)
