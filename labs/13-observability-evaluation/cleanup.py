"""Lab 13 – dọn dẹp: tắt (hoặc khôi phục) invocation logging, xoá log group và IAM role của lab.

    python labs/13-observability-evaluation/cleanup.py
    python labs/13-observability-evaluation/cleanup.py --purge-out   # xoá luôn kết quả eval trong out/
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import client  # noqa: E402

LOG_GROUP = f"{config.LAB_PREFIX}-bedrock-invocations"
ROLE_NAME = f"{config.LAB_PREFIX}-bedrock-logging-role"
STATE = HERE / ".state.json"


def ignore(codes, fn, **kw):
    try:
        fn(**kw)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] in codes:
            return False
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--purge-out", action="store_true")
    args = ap.parse_args()

    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    bedrock = client("bedrock")
    current = bedrock.get_model_invocation_logging_configuration().get("loggingConfig") or {}
    if current.get("cloudWatchConfig", {}).get("logGroupName") == LOG_GROUP:
        previous = state.get("previous_config")
        if previous:
            bedrock.put_model_invocation_logging_configuration(loggingConfig=previous)
            print("↩️  Đã khôi phục cấu hình invocation logging trước khi làm lab.")
        else:
            bedrock.delete_model_invocation_logging_configuration()
            print("🔕 Đã tắt invocation logging.")
    else:
        print("ℹ️  Invocation logging không trỏ tới log group của lab — giữ nguyên.")

    if ignore({"ResourceNotFoundException"}, client("logs").delete_log_group, logGroupName=LOG_GROUP):
        print(f"🗑  log group {LOG_GROUP}")
    iam = client("iam")
    ignore({"NoSuchEntity"}, iam.delete_role_policy, RoleName=ROLE_NAME, PolicyName="write-invocation-logs")
    if ignore({"NoSuchEntity"}, iam.delete_role, RoleName=ROLE_NAME):
        print(f"🗑  IAM role {ROLE_NAME}")

    STATE.unlink(missing_ok=True)
    if args.purge_out and (HERE / "out").exists():
        shutil.rmtree(HERE / "out")
        print("🗑  out/")
    print("✅ Xong.")


if __name__ == "__main__":
    main()
