"""Cấu hình dùng chung cho mọi lab.

Đổi model/Region bằng biến môi trường thay vì sửa code, ví dụ:
    export LAB_MODEL_ID=us.amazon.nova-pro-v1:0
Nếu một model ID báo lỗi (model cũ/legacy, chưa có quyền truy cập), chạy
    python3 00-setup-converse/list_models.py
để xem model và inference profile đang dùng được trong tài khoản của bạn.
"""
import os

REGION = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION") or "us-east-1"

# Model chat. Mặc định dùng họ Amazon Nova qua cross-Region inference profile "us.*":
# rẻ, không cần điền form use case như một số model bên thứ ba.
MODEL_ID = os.getenv("LAB_MODEL_ID", "us.amazon.nova-lite-v1:0")
SMALL_MODEL_ID = os.getenv("LAB_SMALL_MODEL_ID", "us.amazon.nova-micro-v1:0")
LARGE_MODEL_ID = os.getenv("LAB_LARGE_MODEL_ID", "us.amazon.nova-pro-v1:0")

# Embedding model (Titan Text Embeddings V2 cho phép chọn 256/512/1024 chiều).
EMBED_MODEL_ID = os.getenv("LAB_EMBED_MODEL_ID", "amazon.titan-embed-text-v2:0")

# Rerank model không có ở mọi Region; kiểm tra docs nếu báo lỗi.
RERANK_REGION = os.getenv("LAB_RERANK_REGION", "us-west-2")
RERANK_MODEL_ARN = os.getenv(
    "LAB_RERANK_MODEL_ARN",
    f"arn:aws:bedrock:{RERANK_REGION}::foundation-model/amazon.rerank-v1:0",
)

# Mọi tài nguyên lab tạo ra đều có tiền tố này và tag Project=aipc01-labs,
# để tools/check_costly_resources.sh tìm và nhắc bạn xoá.
LAB_PREFIX = os.getenv("LAB_PREFIX", "aipc01")
LAB_TAGS = {"Project": "aipc01-labs"}

# Giá tham khảo (USD / 1 triệu token) để ước lượng chi phí trong lab.
# Giá thay đổi theo thời gian và Region — kiểm tra https://aws.amazon.com/bedrock/pricing/
APPROX_PRICE_PER_MTOK = {
    "nova-micro": (0.035, 0.14),
    "nova-lite": (0.06, 0.24),
    "nova-pro": (0.80, 3.20),
}
