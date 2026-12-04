"""Lab 11 – dọn dẹp: xoá các hosted configuration version tạo ngoài CloudFormation, rồi xoá stack.

    python labs/11-serverless-api-appconfig/cleanup.py
    python labs/11-serverless-api-appconfig/cleanup.py --force   # nếu xoá stack bị chặn bởi AppConfig deletion protection

Vì sao không chỉ "delete-stack"?
- switch_model.py tạo thêm hosted configuration version bằng API, CloudFormation không biết chúng.
  Configuration profile còn version "lạ" có thể khiến CloudFormation xoá profile thất bại.
- AppConfig có tính năng deletion protection: environment/profile vừa được đọc cấu hình gần đây
  có thể bị chặn xoá trong một khoảng thời gian (kiểm tra docs). --force xoá trực tiếp với
  DeletionProtectionCheck=BYPASS rồi xoá stack lần nữa.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from botocore.exceptions import ClientError  # noqa: E402

from common.bedrock import client  # noqa: E402
import _cfn  # noqa: E402

STACK = "aipc01-genai-api"
STATE = HERE / ".state.json"


def stack_exists() -> bool:
    try:
        client("cloudformation").describe_stacks(StackName=STACK)
        return True
    except ClientError as e:
        if "does not exist" in str(e):
            return False
        raise


def delete_versions(appconfig, app_id: str, profile_id: str, keep: set[int]):
    """Xoá mọi hosted configuration version trừ các version trong `keep`."""
    versions, token = [], None
    while True:
        kw = {"ApplicationId": app_id, "ConfigurationProfileId": profile_id}
        if token:
            kw["NextToken"] = token
        page = appconfig.list_hosted_configuration_versions(**kw)
        versions += [v["VersionNumber"] for v in page.get("Items", [])]
        token = page.get("NextToken")
        if not token:
            break
    for v in versions:
        if v in keep:
            continue
        appconfig.delete_hosted_configuration_version(
            ApplicationId=app_id, ConfigurationProfileId=profile_id, VersionNumber=v
        )
        print(f"   🗑  hosted configuration version {v}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="bỏ qua AppConfig deletion protection nếu bị chặn")
    args = ap.parse_args()

    if not stack_exists():
        print(f"ℹ️  Stack {STACK} không tồn tại — không có gì để xoá.")
        STATE.unlink(missing_ok=True)
        return

    out = _cfn.outputs(STACK)
    appconfig = client("appconfig")
    initial = int(out["InitialVersion"])

    print("1) Xoá các hosted configuration version do switch_model.py tạo (ngoài CloudFormation):")
    delete_versions(appconfig, out["AppId"], out["ProfileId"], keep={initial})

    print("2) Xoá stack (Lambda, HTTP API, IAM role, log group, AppConfig app/env/profile):")
    if _cfn.delete(STACK):
        print("✅ Đã xoá stack.")
        STATE.unlink(missing_ok=True)
        return

    if not args.force:
        sys.exit("❌ Xoá stack thất bại (xem lý do ở trên). Nếu lý do là deletion protection của AppConfig, chạy lại với"
                 " --force, hoặc đợi hết thời gian bảo vệ rồi chạy lại.")

    print("3) --force: xoá trực tiếp phần AppConfig với DeletionProtectionCheck=BYPASS rồi xoá stack lần nữa.")
    delete_versions(appconfig, out["AppId"], out["ProfileId"], keep=set())
    for fn, kw in (
        (appconfig.delete_environment, {"ApplicationId": out["AppId"], "EnvironmentId": out["EnvId"]}),
        (appconfig.delete_configuration_profile, {"ApplicationId": out["AppId"], "ConfigurationProfileId": out["ProfileId"]}),
    ):
        try:
            fn(DeletionProtectionCheck="BYPASS", **kw)
        except ClientError as e:
            if e.response["Error"]["Code"] != "ResourceNotFoundException":
                raise
    if _cfn.delete(STACK):
        print("✅ Đã xoá stack.")
        STATE.unlink(missing_ok=True)
    else:
        sys.exit("❌ Vẫn chưa xoá được. Mở console CloudFormation → stack aipc01-genai-api → tab Events để xem lý do.")


if __name__ == "__main__":
    main()
