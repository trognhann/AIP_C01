"""Lab 11 – Bước 1: deploy stack HTTP API + Lambda + AppConfig.

Chạy từ gốc repo:
    python labs/11-serverless-api-appconfig/deploy.py
Tương đương với AWS CLI:
    aws cloudformation deploy --stack-name aipc01-genai-api \
      --template-file labs/11-serverless-api-appconfig/template.yaml \
      --capabilities CAPABILITY_IAM --tags Project=aipc01-labs \
      --parameter-overrides ModelId=us.amazon.nova-lite-v1:0
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from common import config  # noqa: E402
import _cfn  # noqa: E402

STACK = "aipc01-genai-api"


def main():
    out = _cfn.deploy(
        STACK,
        HERE / "template.yaml",
        params={"ModelId": config.MODEL_ID},
        tags=config.LAB_TAGS,
    )
    (HERE / ".state.json").write_text(
        json.dumps({"stack": STACK, "outputs": out, "extra_versions": []}, indent=2), encoding="utf-8"
    )
    print("\n✅ Stack sẵn sàng. Outputs:")
    for k, v in out.items():
        print(f"   {k:15} {v}")
    print(
        "\n👀 Quan sát: model ban đầu là", config.MODEL_ID,
        "— nó nằm trong AppConfig (hosted configuration), KHÔNG nằm trong code Lambda."
        "\n   Mở console AppConfig → aipc01-genai-api → model-config để xem version 1."
        "\n➡️  Tiếp theo: python labs/11-serverless-api-appconfig/invoke.py"
    )


if __name__ == "__main__":
    main()
