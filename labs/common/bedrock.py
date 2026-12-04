"""Hàm dùng chung: gọi Bedrock Converse, tạo embedding, đọc dữ liệu mẫu, ước lượng chi phí.

Dùng trong script lab:
    import sys; from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common.bedrock import chat, embed
"""
import json
import math
import time
from dataclasses import dataclass, field
from pathlib import Path

import boto3
from botocore.config import Config

from . import config

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

# Retry "adaptive": tự exponential backoff + giới hạn tốc độ phía client khi gặp ThrottlingException.
_BOTO_CONFIG = Config(retries={"max_attempts": 6, "mode": "adaptive"}, read_timeout=120)


def client(service: str, region: str | None = None):
    return boto3.client(service, region_name=region or config.REGION, config=_BOTO_CONFIG)


@dataclass
class ChatResult:
    text: str
    input_tokens: int
    output_tokens: int
    latency_ms: int
    stop_reason: str
    raw: dict = field(repr=False)


def chat(
    prompt: str,
    system: str | None = None,
    model_id: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 800,
    **extra,
) -> ChatResult:
    """Một lượt hỏi–đáp qua Converse API. `extra` được truyền thẳng vào converse()
    (vd. guardrailConfig, toolConfig, additionalModelRequestFields)."""
    kwargs = {
        "modelId": model_id or config.MODEL_ID,
        "messages": [{"role": "user", "content": [{"text": prompt}]}],
        "inferenceConfig": {"temperature": temperature, "maxTokens": max_tokens},
    }
    if system:
        kwargs["system"] = [{"text": system}]
    kwargs.update(extra)
    t0 = time.perf_counter()
    resp = client("bedrock-runtime").converse(**kwargs)
    latency_ms = int((time.perf_counter() - t0) * 1000)
    text = "".join(b.get("text", "") for b in resp["output"]["message"]["content"])
    usage = resp["usage"]
    return ChatResult(text, usage["inputTokens"], usage["outputTokens"], latency_ms, resp["stopReason"], resp)


def embed(text: str, dimensions: int = 1024, normalize: bool = True, model_id: str | None = None) -> list[float]:
    """Embedding bằng Titan Text Embeddings V2 (dimensions: 256, 512 hoặc 1024)."""
    body = {"inputText": text, "dimensions": dimensions, "normalize": normalize}
    resp = client("bedrock-runtime").invoke_model(
        modelId=model_id or config.EMBED_MODEL_ID,
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json",
    )
    return json.loads(resp["body"].read())["embedding"]


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def load_docs(folder: str = "kb-docs") -> dict[str, str]:
    """Đọc các tài liệu .md mẫu trong labs/data/<folder>/ → {tên file: nội dung}."""
    return {p.name: p.read_text(encoding="utf-8") for p in sorted((DATA_DIR / folder).glob("*.md"))}


def load_metadata(doc_name: str, folder: str = "kb-docs") -> dict:
    """Đọc metadata của tài liệu (định dạng file .metadata.json của Bedrock Knowledge Bases)."""
    p = DATA_DIR / folder / f"{doc_name}.metadata.json"
    return json.loads(p.read_text(encoding="utf-8"))["metadataAttributes"] if p.exists() else {}


def load_jsonl(name: str) -> list[dict]:
    return [json.loads(l) for l in (DATA_DIR / name).read_text(encoding="utf-8").splitlines() if l.strip()]


def approx_cost(model_id: str, input_tokens: int, output_tokens: int) -> float | None:
    """Ước lượng chi phí USD theo bảng giá tham khảo trong config (None nếu không biết giá)."""
    for key, (p_in, p_out) in config.APPROX_PRICE_PER_MTOK.items():
        if key in model_id:
            return input_tokens / 1e6 * p_in + output_tokens / 1e6 * p_out
    return None
