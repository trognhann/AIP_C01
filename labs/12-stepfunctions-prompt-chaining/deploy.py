"""Lab 12 – deploy state machine prompt chaining (Step Functions + Bedrock).

    python labs/12-stepfunctions-prompt-chaining/deploy.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from common import config  # noqa: E402
import _cfn  # noqa: E402

STACK = "aipc01-prompt-chain"
GEO_PREFIXES = ("us.", "eu.", "apac.", "jp.", "au.", "ca.", "global.")


def foundation_id(model_id: str) -> str:
    """'us.amazon.nova-lite-v1:0' → 'amazon.nova-lite-v1:0'.

    Lab này gọi foundation model trực tiếp (on-demand) trong Region của stack, nên IAM policy chỉ cần
    ARN của foundation model. Dùng cross-Region inference profile thì phải cấp quyền cho CẢ profile
    và foundation model ở các Region đích (xem Lab 11)."""
    for p in GEO_PREFIXES:
        if model_id.startswith(p):
            return model_id[len(p):]
    return model_id


def main():
    primary, fallback = foundation_id(config.MODEL_ID), foundation_id(config.SMALL_MODEL_ID)
    print(f"Model chính: {primary} · Model dự phòng: {fallback}")
    out = _cfn.deploy(
        STACK,
        HERE / "template.yaml",
        params={"PrimaryModelId": primary, "FallbackModelId": fallback},
        tags=config.LAB_TAGS,
    )
    (HERE / ".state.json").write_text(json.dumps({"stack": STACK, "outputs": out}, indent=2), encoding="utf-8")
    print("\n✅ State machine:", out["StateMachineArn"])
    print("👀 Mở console Step Functions → aipc01-prompt-chain → Edit → Workflow Studio để xem sơ đồ các state.")
    print("➡️  Tiếp theo: python labs/12-stepfunctions-prompt-chaining/run.py")


if __name__ == "__main__":
    main()
