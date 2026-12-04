"""Lab 11 – đổi model của API bằng AWS AppConfig, KHÔNG sửa hay deploy lại code.

    python labs/11-serverless-api-appconfig/switch_model.py                       # sang LARGE_MODEL_ID
    python labs/11-serverless-api-appconfig/switch_model.py --model-id us.amazon.nova-micro-v1:0
    python labs/11-serverless-api-appconfig/switch_model.py --invalid             # cấu hình sai → validator chặn

Mỗi lần chạy tạo 1 hosted configuration version mới rồi start_deployment.
Các version này nằm NGOÀI CloudFormation → cleanup.py phải xoá chúng trước khi xoá stack.
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import client  # noqa: E402
import _cfn  # noqa: E402

STACK = "aipc01-genai-api"
STATE = HERE / ".state.json"
SYSTEM_PROMPT = ("You are AnyCompany's internal assistant. Answer concisely in the user's language. "
                 "If you are not sure, say so.")


def remember_version(version: int):
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"stack": STACK}
    state.setdefault("extra_versions", []).append(version)
    STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-id", default=config.LARGE_MODEL_ID)
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--max-tokens", type=int, default=400)
    ap.add_argument("--invalid", action="store_true", help="gửi temperature=5 (vi phạm JSON schema validator)")
    args = ap.parse_args()

    out = _cfn.outputs(STACK)
    appconfig = client("appconfig")
    new_cfg = {
        "modelId": args.model_id,
        "temperature": 5 if args.invalid else args.temperature,
        "maxTokens": args.max_tokens,
        "systemPrompt": SYSTEM_PROMPT,
    }
    print("📝 Cấu hình mới:", json.dumps(new_cfg, ensure_ascii=False))

    try:
        version = appconfig.create_hosted_configuration_version(
            ApplicationId=out["AppId"],
            ConfigurationProfileId=out["ProfileId"],
            Content=json.dumps(new_cfg).encode(),
            ContentType="application/json",
            Description=f"switch_model.py → {args.model_id}",
        )["VersionNumber"]
        remember_version(version)
        print(f"   → hosted configuration version {version}")

        dep = appconfig.start_deployment(
            ApplicationId=out["AppId"],
            EnvironmentId=out["EnvId"],
            DeploymentStrategyId=out["StrategyId"],
            ConfigurationProfileId=out["ProfileId"],
            ConfigurationVersion=str(version),
            Description=f"Switch model to {args.model_id}",
            Tags=config.LAB_TAGS,
        )
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "BadRequestException":
            print(f"🛑 AppConfig từ chối: {e.response['Error']['Message']}")
            print("👀 Validator JSON Schema đã chặn cấu hình sai TRƯỚC khi nó đến Lambda → API vẫn chạy với cấu hình cũ.")
            return
        if code == "ConflictException":
            sys.exit("⏳ Đang có một deployment khác chạy trong environment này. Đợi vài giây rồi thử lại.")
        raise

    print(f"🚀 Deployment #{dep['DeploymentNumber']} bắt đầu (strategy aipc01-instant: không bake).")
    while True:
        d = appconfig.get_deployment(
            ApplicationId=out["AppId"], EnvironmentId=out["EnvId"], DeploymentNumber=dep["DeploymentNumber"]
        )
        print(f"   state={d['State']} {d.get('PercentageComplete', 0):.0f}%")
        if d["State"] in ("COMPLETE", "ROLLED_BACK", "REVERTED"):
            break
        time.sleep(3)

    if d["State"] == "COMPLETE":
        print("\n✅ Xong. Gọi lại API (invoke.py) sau ~15 giây: modelId trong response sẽ là", args.model_id)
        if "nova" not in args.model_id:
            print("⚠️  Model này nằm ngoài AllowedModelPattern (amazon.nova-*) của IAM role → API sẽ trả"
                  " AccessDeniedException. Đây chính là least privilege đang hoạt động.")
    else:
        print("\n↩️  Deployment bị rollback. Event log:")
        for ev in d.get("EventLog", [])[:5]:
            print("   ", ev.get("Description"))


if __name__ == "__main__":
    main()
