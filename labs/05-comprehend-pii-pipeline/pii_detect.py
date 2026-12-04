"""Bước 1 – Phát hiện và che PII trong ticket bằng Comprehend DetectPiiEntities."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json

from common.bedrock import client, load_jsonl
from comprehend_utils import MIN_SCORE, detect_pii, redact
from common.lab_utils import out_dir, run


def main():
    tickets = load_jsonl("support-tickets.jsonl")
    rows = []
    for t in tickets:
        ents = detect_pii(t["text"])
        red = redact(t["text"], ents)
        found = ", ".join(f"{e['Type']}={t['text'][e['BeginOffset']:e['EndOffset']]!r}({e['Score']:.2f})" for e in ents)
        print(f"{t['ticket_id']}: {found or 'không có PII'}")
        if ents:
            print(f"   → {red}")
        rows.append({"ticket_id": t["ticket_id"], "pii_types": sorted({e["Type"] for e in ents}), "text": red})

    # ContainsPiiEntities: chỉ trả về loại PII có trong văn bản (không có vị trí) — rẻ và đủ cho việc định tuyến
    labels = client("comprehend").contains_pii_entities(Text=tickets[0]["text"], LanguageCode="en")["Labels"]
    print(f"\nContainsPiiEntities({tickets[0]['ticket_id']}): {[l['Name'] for l in labels]}")

    path = out_dir(__file__) / "redacted-tickets.jsonl"
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    print(f"\n✅ Đã lưu bản đã che PII: {path}")
    print(
        f"👀 Để ý: mỗi entity có Type, vị trí (offset) và Score — bạn tự quyết che gì, với ngưỡng {MIN_SCORE}. "
        "Tên người Việt (T-1006) hay mã nội bộ (INV-88231) có được nhận diện không? Mã nội bộ cần regex riêng "
        "(Guardrails có regexesConfig — Lab 03)."
    )


if __name__ == "__main__":
    run(main)
