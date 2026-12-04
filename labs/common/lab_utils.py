"""Tiện ích nhỏ cho lab: giải thích lỗi AWS bằng tiếng Việt và lưu trạng thái (.state.json).

Dùng chung cho mọi lab: `from common.lab_utils import run, load_state, ...`
"""
import json
import sys
from pathlib import Path

from botocore.exceptions import ClientError, NoCredentialsError, NoRegionError

HINTS = {
    "AccessDeniedException": (
        "Thiếu quyền. Kiểm tra (1) IAM policy của user/role có quyền cho thao tác này "
        "(vd. bedrock:InvokeModel), (2) trong Bedrock console, model đã được cấp quyền truy cập "
        "(một số model bên thứ ba cần điền form use case)."
    ),
    "ValidationException": (
        "Request không hợp lệ. Thường do model ID sai, model không có ở Region này, hoặc model "
        "không hỗ trợ tính năng đang dùng. Chạy `python labs/00-setup-converse/list_models.py` "
        "để xem model dùng được rồi đổi biến môi trường LAB_MODEL_ID."
    ),
    "ResourceNotFoundException": "Không tìm thấy tài nguyên: ID sai, đã bị xoá, hoặc nằm ở Region khác (biến AWS_REGION).",
    "ThrottlingException": "Bị throttle vì vượt quota. boto3 đã tự retry với exponential backoff; đợi một lát rồi chạy lại.",
    "ServiceQuotaExceededException": "Vượt service quota. Xem Service Quotas console hoặc xoá bớt tài nguyên cũ.",
    "ConflictException": "Tài nguyên trùng tên hoặc đang bận. Đợi vài giây, hoặc chạy cleanup.py rồi tạo lại.",
    "ExpiredTokenException": "Credentials hết hạn. Đăng nhập lại (`aws sso login`) hoặc cập nhật access key.",
    "UnrecognizedClientException": "Credentials không hợp lệ. Kiểm tra `aws configure list`.",
    "TextSizeLimitExceededException": "Văn bản quá dài cho API này. Chia nhỏ văn bản rồi gọi lại.",
    "ModelNotReadyException": "Model chưa sẵn sàng. Đợi vài phút rồi thử lại.",
}


def run(main):
    """Chạy main() và đổi lỗi AWS thành lời giải thích dễ hiểu."""
    try:
        main()
    except ClientError as e:
        err = e.response.get("Error", {})
        code = err.get("Code", "")
        print(f"\n❌ AWS trả lỗi {code}: {err.get('Message', '')}")
        print("💡 " + HINTS.get(code, "Kiểm tra Region (AWS_REGION), quyền IAM và ID tài nguyên."))
        sys.exit(1)
    except NoCredentialsError:
        print("\n❌ Không tìm thấy AWS credentials. Chạy `aws configure` (hoặc `aws sso login`) trước.")
        sys.exit(1)
    except NoRegionError:
        print("\n❌ Chưa đặt Region. Chạy `export AWS_REGION=us-east-1`.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nĐã dừng.")
        sys.exit(130)


def _state_path(script_file: str) -> Path:
    return Path(script_file).resolve().parent / ".state.json"


def load_state(script_file: str) -> dict:
    p = _state_path(script_file)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save_state(script_file: str, **values) -> dict:
    state = load_state(script_file)
    state.update(values)
    _state_path(script_file).write_text(json.dumps(state, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return state


def clear_state(script_file: str):
    p = _state_path(script_file)
    if p.exists():
        p.unlink()


def out_dir(script_file: str) -> Path:
    d = Path(script_file).resolve().parent / "out"
    d.mkdir(exist_ok=True)
    return d


def confirm(question: str) -> bool:
    if "--yes" in sys.argv:
        return True
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")
