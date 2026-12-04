"""Bước 1 – Tạo guardrail `aipc01-guardrail` với đủ 5 loại chính sách, rồi tạo version 1.

Chạy lại script khi đã có guardrail thì chỉ in thông tin (không tạo trùng).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import time

from common import config
from common.bedrock import client
from common.lab_utils import load_state, run, save_state

NAME = f"{config.LAB_PREFIX}-guardrail"


def guardrail_spec() -> dict:
    return {
        "name": NAME,
        "description": "AIP-C01 lab 03 – guardrail cho trợ lý nội bộ AnyChat",
        # 1) Content filters: lọc nội dung độc hại ở cả input lẫn output.
        #    PROMPT_ATTACK chỉ áp cho input → outputStrength phải là NONE.
        "contentPolicyConfig": {
            "filtersConfig": [
                {"type": t, "inputStrength": "HIGH", "outputStrength": "HIGH"}
                for t in ("SEXUAL", "VIOLENCE", "HATE", "INSULTS", "MISCONDUCT")
            ]
            + [{"type": "PROMPT_ATTACK", "inputStrength": "HIGH", "outputStrength": "NONE"}]
        },
        # 2) Denied topics: chủ đề bị cấm hoàn toàn, mô tả bằng ngôn ngữ tự nhiên.
        "topicPolicyConfig": {
            "topicsConfig": [
                {
                    "name": "Investment advice",
                    "definition": "Personalized recommendations about buying or selling stocks, cryptocurrency, "
                    "or other investments, or individual financial planning advice.",
                    "examples": [
                        "Should I buy AnyCompany stock with my bonus?",
                        "Which cryptocurrency will go up next month?",
                    ],
                    "type": "DENY",
                }
            ]
        },
        # 3) Word filters: danh sách profanity có sẵn + từ khoá tuỳ chỉnh (tên dự án mật).
        "wordPolicyConfig": {
            "managedWordListsConfig": [{"type": "PROFANITY"}],
            "wordsConfig": [{"text": "Project Phoenix"}],
        },
        # 4) Sensitive information: che (ANONYMIZE) hoặc chặn (BLOCK) PII, thêm regex tuỳ chỉnh.
        "sensitiveInformationPolicyConfig": {
            "piiEntitiesConfig": [
                {"type": "EMAIL", "action": "ANONYMIZE"},
                {"type": "PHONE", "action": "ANONYMIZE"},
                {"type": "NAME", "action": "ANONYMIZE"},
                {"type": "ADDRESS", "action": "ANONYMIZE"},
                {"type": "CREDIT_DEBIT_CARD_NUMBER", "action": "BLOCK"},
                {"type": "US_SOCIAL_SECURITY_NUMBER", "action": "BLOCK"},
            ],
            "regexesConfig": [
                {
                    "name": "invoice-id",
                    "description": "AnyCompany invoice IDs such as INV-88231",
                    "pattern": r"INV-\d{5}",
                    "action": "ANONYMIZE",
                }
            ],
        },
        # 5) Contextual grounding: chấm mức bám nguồn & mức liên quan của câu trả lời (chống hallucination trong RAG).
        "contextualGroundingPolicyConfig": {
            "filtersConfig": [
                {"type": "GROUNDING", "threshold": 0.75},
                {"type": "RELEVANCE", "threshold": 0.5},
            ]
        },
        "blockedInputMessaging": "Xin lỗi, yêu cầu này vi phạm chính sách sử dụng AnyChat.",
        "blockedOutputsMessaging": "Xin lỗi, AnyChat không thể đưa ra câu trả lời này.",
        "tags": [{"key": k, "value": v} for k, v in config.LAB_TAGS.items()],
    }


def main():
    state = load_state(__file__)
    if state.get("guardrail_id"):
        print(f"ℹ️  Đã có guardrail {state['guardrail_id']} version {state['guardrail_version']} — dùng lại.")
        print("   (Muốn tạo lại: chạy cleanup.py trước.)")
        return

    bedrock = client("bedrock")
    g = bedrock.create_guardrail(**guardrail_spec())
    gid = g["guardrailId"]
    print(f"✅ Đã tạo guardrail {NAME} · id={gid} · version={g['version']} (DRAFT)")

    v = bedrock.create_guardrail_version(guardrailIdentifier=gid, description="v1 cho lab 03")
    ver = v["version"]
    save_state(__file__, guardrail_id=gid, guardrail_arn=g["guardrailArn"], guardrail_version=ver)

    for _ in range(24):
        status = bedrock.get_guardrail(guardrailIdentifier=gid, guardrailVersion=ver)["status"]
        if status == "READY":
            break
        time.sleep(5)
    print(f"✅ Version {ver} trạng thái {status}")
    print(
        "👀 DRAFT là bản đang sửa; ứng dụng production nên trỏ tới một version cố định (vd. '1') để thay đổi "
        "guardrail không âm thầm ảnh hưởng ứng dụng — giống cách version prompt ở Lab 04."
    )


if __name__ == "__main__":
    run(main)
