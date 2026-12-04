"""Lab 12 – dọn dẹp: xoá stack aipc01-prompt-chain (state machine + IAM role).

    python labs/12-stepfunctions-prompt-chaining/cleanup.py

Lịch sử execution của Standard workflow bị xoá theo state machine. Ở trạng thái nghỉ, Step Functions
không tính tiền (Standard tính theo state transition), nhưng vẫn nên xoá cho gọn.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from botocore.exceptions import ClientError  # noqa: E402

from common.bedrock import client  # noqa: E402
import _cfn  # noqa: E402

STACK = "aipc01-prompt-chain"


def main():
    try:
        client("cloudformation").describe_stacks(StackName=STACK)
    except ClientError as e:
        if "does not exist" in str(e):
            print(f"ℹ️  Stack {STACK} không tồn tại — không có gì để xoá.")
            (HERE / ".state.json").unlink(missing_ok=True)
            return
        raise
    if _cfn.delete(STACK):
        print("✅ Đã xoá stack.")
        (HERE / ".state.json").unlink(missing_ok=True)
    else:
        sys.exit("❌ Xoá stack thất bại — xem lý do ở trên hoặc tab Events trong console CloudFormation.")


if __name__ == "__main__":
    main()
