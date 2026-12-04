"""Phần dùng chung của lab 06: chia tài liệu thành chunk kèm metadata, tạo/cached embedding, báo lỗi dễ hiểu.

Không chạy trực tiếp file này — các script khác trong lab import nó.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError  # noqa: E402

from common.bedrock import embed, load_docs, load_metadata  # noqa: E402

LAB_DIR = Path(__file__).resolve().parent
OUT = LAB_DIR / "out"
STATE = LAB_DIR / ".state.json"
DIMENSIONS = 1024


def make_chunks() -> list[dict]:
    """Mỗi mục '## ...' của một tài liệu thành một chunk.

    Tiêu đề tài liệu được chèn vào đầu mỗi chunk ("contextual chunk header") để chunk
    vẫn có nghĩa khi đứng một mình, vd. biết "Section 1" là của chính sách IT năm 2024 hay 2026.
    """
    chunks = []
    for name, text in load_docs().items():
        meta = load_metadata(name)
        title = text.splitlines()[0].lstrip("# ").strip()
        for i, part in enumerate(re.split(r"\n(?=## )", text.strip())):
            section = part.splitlines()[0].lstrip("# ").strip()
            body = part if i == 0 else f"{title}\n{part}"
            chunks.append({"id": f"{name}#{i}", "doc": name, "section": section, "text": body.strip(), **meta})
    return chunks


def embed_chunks(chunks: list[dict], dimensions: int = DIMENSIONS) -> dict[str, list[float]]:
    """Embedding cho mọi chunk, có cache trong out/ để chạy lại không tốn thêm tiền."""
    OUT.mkdir(exist_ok=True)
    cache_file = OUT / f"embeddings-{dimensions}.json"
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    new = 0
    vectors = {}
    for c in chunks:
        key = hashlib.sha256(f"{dimensions}:{c['text']}".encode()).hexdigest()
        if key not in cache:
            cache[key] = embed(c["text"], dimensions=dimensions)
            new += 1
        vectors[c["id"]] = cache[key]
    cache_file.write_text(json.dumps(cache))
    print(f"   Embedding: {len(chunks)} chunk ({new} mới gọi Bedrock, {len(chunks) - new} lấy từ cache)")
    return vectors


def load_state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save_state(state: dict) -> None:
    STATE.write_text(json.dumps(state, indent=2))


def hint(e: ClientError) -> str:
    code = e.response["Error"]["Code"]
    msg = e.response["Error"].get("Message", "")
    tips = {
        "AccessDeniedException": "Thiếu quyền IAM (s3vectors:*, bedrock:InvokeModel) hoặc chưa có quyền truy cập model.",
        "ValidationException": "Tham số, model ID hoặc Region không hợp lệ — kiểm tra biến LAB_* và AWS_REGION.",
        "ResourceNotFoundException": "Không tìm thấy tài nguyên — đã chạy s3vectors_lab.py chưa, hay đã cleanup?",
        "NotFoundException": "Không tìm thấy tài nguyên — đã chạy s3vectors_lab.py chưa, hay đã cleanup?",
        "ThrottlingException": "Bị giới hạn tốc độ — đợi vài giây rồi chạy lại.",
        "ServiceUnavailableException": "Dịch vụ tạm thời không khả dụng — thử lại sau.",
    }
    return f"[{code}] {msg}\n→ {tips.get(code, 'Đọc thông báo lỗi ở trên.')}"
