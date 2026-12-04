"""Hàm dùng riêng cho Lab 03: đọc guardrail đã tạo, gọi ApplyGuardrail, tóm tắt assessments."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.bedrock import client
from common.lab_utils import load_state


def guardrail(script_file: str) -> tuple[str, str]:
    state = load_state(script_file)
    if "guardrail_id" not in state:
        sys.exit("❌ Chưa có guardrail. Chạy: python labs/03-guardrails/create_guardrail.py")
    return state["guardrail_id"], state["guardrail_version"]


def apply(script_file: str, content: list[dict], source: str = "INPUT") -> dict:
    gid, ver = guardrail(script_file)
    return client("bedrock-runtime").apply_guardrail(
        guardrailIdentifier=gid, guardrailVersion=ver, source=source, content=content
    )


def apply_text(script_file: str, text: str, source: str = "INPUT") -> dict:
    return apply(script_file, [{"text": {"text": text}}], source)


def summarize(assessments: list[dict]) -> list[str]:
    """Chuyển assessments của ApplyGuardrail thành danh sách ngắn: chính sách nào đã kích hoạt."""
    hits = []
    for a in assessments:
        for t in a.get("topicPolicy", {}).get("topics", []):
            hits.append(f"topic:{t['name']}→{t['action']}")
        for f in a.get("contentPolicy", {}).get("filters", []):
            if f.get("action") != "NONE" or f.get("detected"):
                hits.append(f"content:{f['type']}({f['confidence']})→{f['action']}")
        wp = a.get("wordPolicy", {})
        for w in wp.get("customWords", []) + wp.get("managedWordLists", []):
            hits.append(f"word:{w['match']}→{w['action']}")
        sp = a.get("sensitiveInformationPolicy", {})
        for p in sp.get("piiEntities", []):
            hits.append(f"pii:{p['type']}→{p['action']}")
        for r in sp.get("regexes", []):
            hits.append(f"regex:{r.get('name')}→{r['action']}")
        for g in a.get("contextualGroundingPolicy", {}).get("filters", []):
            hits.append(f"grounding:{g['type']} score={g['score']:.2f} (ngưỡng {g['threshold']})→{g['action']}")
    return hits
