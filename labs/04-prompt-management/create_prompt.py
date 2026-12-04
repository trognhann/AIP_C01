"""Bước 1 – Tạo prompt có tham số trong Bedrock Prompt Management và 2 version bất biến.

v1: biến thể "concise" (trả lời ≤ 2 câu) · v2: biến thể "detailed" (giải thích + bullet).
Ứng dụng trỏ vào ARN của một version cụ thể → đổi/rollback prompt mà không sửa code.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import config
from common.bedrock import client
from common.lab_utils import load_state, run, save_state

NAME = f"{config.LAB_PREFIX}-policy-answer"
BASE = """You are AnyChat, AnyCompany's internal assistant.
Answer using ONLY the policy excerpt inside <policy> tags. If the answer is not there, say you don't know.
<policy>
{{context}}
</policy>
Question: {{question}}
"""

VARIANTS = {
    "concise": {
        "style": "Answer in at most 2 sentences.",
        "inference": {"temperature": 0.1, "maxTokens": 200},
    },
    "detailed": {
        "style": "Answer with one summary sentence, then 2-4 bullet points, then name the policy section you used.",
        "inference": {"temperature": 0.3, "maxTokens": 600},
    },
}


def variant(name: str) -> dict:
    v = VARIANTS[name]
    return {
        "name": name,
        "templateType": "TEXT",
        "templateConfiguration": {
            "text": {
                "text": BASE + v["style"],
                "inputVariables": [{"name": "context"}, {"name": "question"}],
            }
        },
        "modelId": config.MODEL_ID,
        "inferenceConfiguration": {"text": v["inference"]},
    }


def main():
    if load_state(__file__).get("prompt_id"):
        print("ℹ️  Prompt đã tồn tại (xem .state.json). Chạy cleanup.py nếu muốn tạo lại.")
        return
    agent = client("bedrock-agent")

    p = agent.create_prompt(
        name=NAME,
        description="AIP-C01 lab 04 – trả lời câu hỏi chính sách",
        defaultVariant="concise",
        variants=[variant("concise")],
        tags=config.LAB_TAGS,
    )
    pid = p["id"]
    print(f"✅ Tạo prompt {NAME} · id={pid} · version={p['version']} (DRAFT)")

    v1 = agent.create_prompt_version(promptIdentifier=pid, description="v1 – concise")
    print(f"✅ Version {v1['version']}: {v1['arn']}")

    # Sửa DRAFT sang biến thể chi tiết rồi chốt thành version 2
    agent.update_prompt(promptIdentifier=pid, name=NAME, defaultVariant="detailed", variants=[variant("detailed")])
    v2 = agent.create_prompt_version(promptIdentifier=pid, description="v2 – detailed")
    print(f"✅ Version {v2['version']}: {v2['arn']}")

    save_state(__file__, prompt_id=pid, prompt_arn=p["arn"], v1_arn=v1["arn"], v2_arn=v2["arn"])
    print(
        "\n👀 Version là ảnh chụp bất biến của DRAFT. Sửa DRAFT không ảnh hưởng ứng dụng đang trỏ vào v1 "
        "→ có quy trình review/approve trước khi chuyển sang v2, và rollback = trỏ lại v1 (Task 1.6.3)."
    )


if __name__ == "__main__":
    run(main)
