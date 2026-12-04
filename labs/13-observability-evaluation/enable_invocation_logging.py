"""Lab 13 – Bước 1: bật Amazon Bedrock Model Invocation Logging → CloudWatch Logs.

    python labs/13-observability-evaluation/enable_invocation_logging.py
    python labs/13-observability-evaluation/enable_invocation_logging.py --force   # ghi đè cấu hình logging có sẵn (cấu hình cũ được lưu để cleanup khôi phục)

Invocation logging là thiết lập theo TÀI KHOẢN + REGION và mặc định TẮT. Khi bật, mọi lời gọi model
(InvokeModel, Converse…) trong Region này được ghi lại cả prompt lẫn response.
"""
import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import chat, client  # noqa: E402

LOG_GROUP = f"{config.LAB_PREFIX}-bedrock-invocations"
ROLE_NAME = f"{config.LAB_PREFIX}-bedrock-logging-role"
STATE = HERE / ".state.json"


def ensure_log_group(logs):
    try:
        logs.create_log_group(logGroupName=LOG_GROUP, tags=config.LAB_TAGS)
        print(f"   ✓ log group {LOG_GROUP}")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceAlreadyExistsException":
            raise
        print(f"   = log group {LOG_GROUP} đã có")
    logs.put_retention_policy(logGroupName=LOG_GROUP, retentionInDays=7)


def ensure_role(iam, account: str) -> str:
    """Role cho phép dịch vụ Bedrock ghi log vào đúng log group của lab (và chỉ từ tài khoản này)."""
    trust = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "bedrock.amazonaws.com"},
            "Action": "sts:AssumeRole",
            # Chống "confused deputy": chỉ Bedrock của chính tài khoản này được assume role
            "Condition": {
                "StringEquals": {"aws:SourceAccount": account},
                "ArnLike": {"aws:SourceArn": f"arn:aws:bedrock:{config.REGION}:{account}:*"},
            },
        }],
    }
    policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Action": ["logs:CreateLogStream", "logs:PutLogEvents"],
            "Resource": f"arn:aws:logs:{config.REGION}:{account}:log-group:{LOG_GROUP}:*",
        }],
    }
    try:
        arn = iam.create_role(
            RoleName=ROLE_NAME,
            AssumeRolePolicyDocument=json.dumps(trust),
            Description="Lab 13 - Bedrock model invocation logging to CloudWatch Logs",
            Tags=[{"Key": k, "Value": v} for k, v in config.LAB_TAGS.items()],
        )["Role"]["Arn"]
        print(f"   ✓ IAM role {ROLE_NAME}")
    except ClientError as e:
        if e.response["Error"]["Code"] != "EntityAlreadyExists":
            raise
        arn = iam.get_role(RoleName=ROLE_NAME)["Role"]["Arn"]
        print(f"   = IAM role {ROLE_NAME} đã có")
    iam.put_role_policy(RoleName=ROLE_NAME, PolicyName="write-invocation-logs", PolicyDocument=json.dumps(policy))
    return arn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="ghi đè cấu hình invocation logging đang có")
    args = ap.parse_args()

    bedrock = client("bedrock")
    current = bedrock.get_model_invocation_logging_configuration().get("loggingConfig")
    ours = (current or {}).get("cloudWatchConfig", {}).get("logGroupName") == LOG_GROUP
    if current and not ours and not args.force:
        print("⚠️  Tài khoản/Region này ĐÃ có cấu hình invocation logging (có thể do công ty bạn thiết lập):")
        print(json.dumps(current, indent=2, default=str))
        sys.exit("Không ghi đè. Nếu đây là tài khoản lab của riêng bạn, chạy lại với --force"
                 " (cấu hình cũ sẽ được lưu và cleanup.py khôi phục).")

    account = client("sts").get_caller_identity()["Account"]
    print("1) Tạo log group + IAM role cho Bedrock:")
    ensure_log_group(client("logs"))
    role_arn = ensure_role(client("iam"), account)

    print("2) Bật invocation logging (chỉ text; không ghi image/embedding):")
    logging_config = {
        "cloudWatchConfig": {"logGroupName": LOG_GROUP, "roleArn": role_arn},
        "textDataDeliveryEnabled": True,
        "imageDataDeliveryEnabled": False,
        "embeddingDataDeliveryEnabled": False,
    }
    for attempt in range(8):  # IAM role mới tạo cần vài giây để có hiệu lực
        try:
            bedrock.put_model_invocation_logging_configuration(loggingConfig=logging_config)
            break
        except ClientError as e:
            if e.response["Error"]["Code"] in ("ValidationException", "AccessDeniedException") and attempt < 7:
                print(f"   … chờ IAM role có hiệu lực ({e.response['Error']['Code']}), thử lại sau 5 giây")
                time.sleep(5)
                continue
            raise
    print("   ✓ invocation logging → CloudWatch Logs")

    previous = None
    if STATE.exists():
        previous = json.loads(STATE.read_text(encoding="utf-8")).get("previous_config")
    if current and not ours:
        previous = current
    STATE.write_text(json.dumps(
        {"log_group": LOG_GROUP, "role": ROLE_NAME, "previous_config": previous}, indent=2, default=str
    ), encoding="utf-8")

    print("3) Gửi vài request mẫu để có log:")
    for q in ("What is Amazon Bedrock?", "Give one tip to reduce LLM token cost.", "What is a password policy?"):
        try:
            r = chat(q, max_tokens=80)
            print(f"   · {r.input_tokens}/{r.output_tokens} tokens, {r.latency_ms} ms")
        except ClientError as e:
            print(f"   ✗ {e.response['Error']['Code']}: {e.response['Error']['Message'][:120]}")
            print("     → kiểm tra quyền truy cập model / LAB_MODEL_ID (xem Lab 00).")
            break

    print(f"\n✅ Log sẽ xuất hiện trong log group {LOG_GROUP} sau khoảng 1–2 phút.")
    print("👀 Mở một log event: bạn thấy toàn bộ prompt và response. Hãy nghĩ: dữ liệu này có PII không?"
          " Ai được đọc log group này? Giữ bao lâu? (retention đang đặt 7 ngày)")


if __name__ == "__main__":
    main()
