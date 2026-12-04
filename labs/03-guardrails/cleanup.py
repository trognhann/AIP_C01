"""Dọn dẹp Lab 03: xoá guardrail (mọi version)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from botocore.exceptions import ClientError

from common.bedrock import client
from common.lab_utils import clear_state, load_state, run


def main():
    gid = load_state(__file__).get("guardrail_id")
    if not gid:
        print("ℹ️  Không có guardrail nào trong .state.json.")
        return
    try:
        client("bedrock").delete_guardrail(guardrailIdentifier=gid)
        print(f"🗑  Đã xoá guardrail {gid} (gồm mọi version).")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceNotFoundException":
            raise
        print(f"ℹ️  Guardrail {gid} không còn tồn tại.")
    clear_state(__file__)
    print("✅ Xong. Guardrail không tính phí khi không dùng, nhưng dọn để tài khoản gọn gàng.")


if __name__ == "__main__":
    run(main)
