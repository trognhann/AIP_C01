"""Bước 3 – Converse API vs InvokeModel.

Converse: một định dạng request chung cho mọi model → đổi model chỉ cần đổi modelId.
InvokeModel: body theo định dạng riêng của từng nhà cung cấp model.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import config
from common.bedrock import approx_cost, chat, client
from common.lab_utils import run

SYSTEM = "You are a concise assistant for AnyCompany employees. Answer in Vietnamese."
QUESTION = "Giải thích Retrieval-Augmented Generation (RAG) trong đúng 3 câu."


def via_converse():
    print(f"--- Converse API · model {config.MODEL_ID}")
    r = chat(QUESTION, system=SYSTEM, max_tokens=300)
    print(r.text)
    cost = approx_cost(config.MODEL_ID, r.input_tokens, r.output_tokens)
    print(
        f"\n📊 input={r.input_tokens} token · output={r.output_tokens} token · {r.latency_ms} ms · "
        f"stopReason={r.stop_reason}" + (f" · ≈ ${cost:.6f}" if cost is not None else "")
    )


def via_invoke_model():
    """Cùng câu hỏi nhưng gọi InvokeModel với body native của Amazon Nova."""
    if "nova" not in config.MODEL_ID:
        print("\n(Bỏ qua InvokeModel: ví dụ body bên dưới chỉ đúng cho Amazon Nova.)")
        return
    print(f"\n--- InvokeModel (body native của Amazon Nova) · model {config.MODEL_ID}")
    body = {
        "schemaVersion": "messages-v1",
        "system": [{"text": SYSTEM}],
        "messages": [{"role": "user", "content": [{"text": QUESTION}]}],
        "inferenceConfig": {"max_new_tokens": 300, "temperature": 0.2},
    }
    print("Request body:", json.dumps(body, ensure_ascii=False)[:200], "…")
    resp = client("bedrock-runtime").invoke_model(
        modelId=config.MODEL_ID, body=json.dumps(body), contentType="application/json", accept="application/json"
    )
    payload = json.loads(resp["body"].read())
    text = payload.get("output", {}).get("message", {}).get("content", [{}])[0].get("text", "")
    print(text)
    print(f"\n📊 usage trong body: {payload.get('usage')}")
    print(
        "👀 Để ý: tên tham số khác Converse (max_new_tokens vs maxTokens) và cấu trúc response cũng khác. "
        "Đổi sang model hãng khác thì phải viết lại body — Converse thì không."
    )


def main():
    via_converse()
    via_invoke_model()


if __name__ == "__main__":
    run(main)
