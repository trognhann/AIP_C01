"""Bước 2 – Gọi prompt đã quản lý qua Converse: modelId = ARN của prompt version, truyền promptVariables.

Model, tham số suy luận và template đều nằm trong Prompt Management, không nằm trong code.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import re

from common.bedrock import DATA_DIR, client
from common.lab_utils import load_state, run

QUESTION = "Can I carry over unused annual leave, and is there a deadline?"


def policy_section() -> str:
    text = (DATA_DIR / "kb-docs" / "hr-leave-policy.md").read_text(encoding="utf-8")
    return re.split(r"\n(?=## )", text)[1]  # mục "## 1. Annual leave"


def main():
    state = load_state(__file__)
    if "v1_arn" not in state:
        sys.exit("❌ Chưa có prompt. Chạy: python labs/04-prompt-management/create_prompt.py")
    context = policy_section()
    for label in ("v1_arn", "v2_arn"):
        arn = state[label]
        resp = client("bedrock-runtime").converse(
            modelId=arn,
            promptVariables={"context": {"text": context}, "question": {"text": QUESTION}},
        )
        text = "".join(b.get("text", "") for b in resp["output"]["message"]["content"])
        u = resp["usage"]
        print(f"=== {label[:2]} · …{arn[-40:]}")
        print(text)
        print(f"📊 input={u['inputTokens']} · output={u['outputTokens']}\n")
    print(
        "👀 Cùng code, cùng biến, chỉ khác ARN version → hành vi khác. Kết hợp với AppConfig (Lab 11) để chuyển "
        "version mà không deploy lại. Khi dùng prompt ARN, Converse không nhận system/inferenceConfig/toolConfig "
        "riêng — những thứ đó đã nằm trong prompt (kiểm tra docs)."
    )


if __name__ == "__main__":
    run(main)
