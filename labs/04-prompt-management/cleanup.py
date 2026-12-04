"""Dọn dẹp Lab 04: xoá prompt (DRAFT và mọi version)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from botocore.exceptions import ClientError

from common.bedrock import client
from common.lab_utils import clear_state, load_state, run


def main():
    pid = load_state(__file__).get("prompt_id")
    if not pid:
        print("ℹ️  Không có prompt nào trong .state.json.")
        return
    try:
        client("bedrock-agent").delete_prompt(promptIdentifier=pid)
        print(f"🗑  Đã xoá prompt {pid} (gồm mọi version).")
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceNotFoundException":
            raise
        print(f"ℹ️  Prompt {pid} không còn tồn tại.")
    clear_state(__file__)
    print("✅ Xong.")


if __name__ == "__main__":
    run(main)
