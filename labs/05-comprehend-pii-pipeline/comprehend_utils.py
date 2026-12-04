"""Hàm dùng riêng cho Lab 05: phát hiện & che PII, đo toxicity bằng Amazon Comprehend."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.bedrock import client

MIN_SCORE = 0.8  # bỏ qua entity có độ tin cậy thấp hơn ngưỡng này


def detect_pii(text: str) -> list[dict]:
    ents = client("comprehend").detect_pii_entities(Text=text, LanguageCode="en")["Entities"]
    return [e for e in ents if e["Score"] >= MIN_SCORE]


def redact(text: str, entities: list[dict]) -> str:
    """Thay từng entity bằng [TYPE]. Đi từ cuối về đầu để offset không bị lệch."""
    for e in sorted(entities, key=lambda e: e["BeginOffset"], reverse=True):
        text = text[: e["BeginOffset"]] + f"[{e['Type']}]" + text[e["EndOffset"] :]
    return text


def toxicity(texts: list[str]) -> list[dict]:
    """DetectToxicContent nhận tối đa 10 đoạn mỗi lần gọi; trả về điểm toxicity tổng và nhãn chi tiết."""
    out = []
    for i in range(0, len(texts), 10):
        batch = texts[i : i + 10]
        resp = client("comprehend").detect_toxic_content(
            TextSegments=[{"Text": t} for t in batch], LanguageCode="en"
        )
        out += resp["ResultList"]
    return out
