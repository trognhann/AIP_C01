"""Bước 1 – Kiểm tra môi trường: credentials, Region, quyền gọi Bedrock."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import boto3

from common import config
from common.bedrock import chat, client
from common.lab_utils import run


def main():
    print(f"Region đang dùng: {config.REGION}")
    ident = boto3.client("sts", region_name=config.REGION).get_caller_identity()
    print(f"✅ Credentials OK — account {ident['Account']}, identity {ident['Arn']}")
    if ident["Arn"].endswith(":root"):
        print("⚠️  Bạn đang dùng root user. Hãy tạo IAM user/role riêng cho lab (xem README, Chuẩn bị).")

    models = client("bedrock").list_foundation_models(byOutputModality="TEXT")["modelSummaries"]
    print(f"✅ Gọi được Bedrock control plane — thấy {len(models)} model sinh text ở {config.REGION}")

    print(f"\nThử một lời gọi Converse tới {config.MODEL_ID} …")
    r = chat("Reply with exactly: OK", max_tokens=10, temperature=0)
    print(f"✅ Model trả lời: {r.text!r} ({r.input_tokens} token vào, {r.output_tokens} token ra, {r.latency_ms} ms)")
    print("\nMôi trường đã sẵn sàng cho các lab. 🎉")


if __name__ == "__main__":
    run(main)
