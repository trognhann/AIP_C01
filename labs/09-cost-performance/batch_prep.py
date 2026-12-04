"""Lab 09 – Bước 6: chuẩn bị dữ liệu cho Bedrock batch inference (không chạy job).

    python labs/09-cost-performance/batch_prep.py

Tạo out/batch-input.jsonl — mỗi dòng là một record {recordId, modelInput}. modelInput dùng định dạng body
gốc của model (giống InvokeModel); với Amazon Nova là messages + inferenceConfig (kiểm tra docs cho model khác).
Script chỉ IN RA request CreateModelInvocationJob mẫu: chạy job thật cần IAM service role, S3 bucket và
một số lượng record tối thiểu mỗi job (kiểm tra docs).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import config  # noqa: E402
from common.bedrock import load_jsonl  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
INSTRUCTION = (
    "Classify this support ticket into one category: BILLING, ACCOUNT_ACCESS, HOW_TO, ABUSE, SECURITY, COMPLIANCE. "
    "Reply with the category only.\n\nTicket: "
)


def main() -> None:
    tickets = load_jsonl("support-tickets.jsonl")
    OUT.mkdir(exist_ok=True)
    path = OUT / "batch-input.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for t in tickets:
            record = {
                "recordId": t["ticket_id"],
                "modelInput": {
                    "messages": [{"role": "user", "content": [{"text": INSTRUCTION + t["text"]}]}],
                    "inferenceConfig": {"maxTokens": 10, "temperature": 0},
                },
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"✅ Đã ghi {len(tickets)} record vào {path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path}")
    print("   Dòng đầu:", path.read_text(encoding="utf-8").splitlines()[0][:160], "…")

    request = {
        "jobName": f"{config.LAB_PREFIX}-ticket-classification",
        "roleArn": "arn:aws:iam::<ACCOUNT_ID>:role/<BedrockBatchRole>",
        "modelId": config.MODEL_ID,
        "inputDataConfig": {"s3InputDataConfig": {"s3Uri": "s3://<bucket>/batch/input/batch-input.jsonl"}},
        "outputDataConfig": {"s3OutputDataConfig": {"s3Uri": "s3://<bucket>/batch/output/"}},
        "tags": [{"key": k, "value": v} for k, v in config.LAB_TAGS.items()],
    }
    print("\n📄 Request mẫu cho bedrock.create_model_invocation_job(**request):")
    print(json.dumps(request, indent=2))
    print("\n👉 Batch inference: bất đồng bộ, đọc/ghi S3, rẻ hơn on-demand cho model hỗ trợ (kiểm tra docs pricing).")
    print("   Hợp với phân loại/tóm tắt hàng loạt ban đêm — không hợp với chatbot cần trả lời ngay.")
    print("👉 Kết quả trả về là file .jsonl.out trên S3, mỗi dòng có recordId để ghép lại với input.")


if __name__ == "__main__":
    main()
