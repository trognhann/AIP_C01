"""Liệt kê model sinh text và inference profile dùng được ở Region hiện tại.

Dùng khi một lab báo ValidationException vì model ID: chọn ID khác rồi
    export LAB_MODEL_ID=<id>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import config
from common.bedrock import client
from common.lab_utils import run


def main():
    bedrock = client("bedrock")

    print(f"=== Foundation models sinh TEXT ở {config.REGION} ===")
    print(f"{'modelId':55} {'provider':12} {'inference types':28} lifecycle")
    models = bedrock.list_foundation_models(byOutputModality="TEXT")["modelSummaries"]
    for m in sorted(models, key=lambda m: (m["providerName"], m["modelId"])):
        types = ",".join(m.get("inferenceTypesSupported", []))
        status = m.get("modelLifecycle", {}).get("status", "?")
        print(f"{m['modelId']:55} {m['providerName']:12} {types:28} {status}")

    print("\n=== System-defined inference profiles (cross-Region inference) ===")
    profiles, token = [], None
    while True:
        kwargs = {"typeEquals": "SYSTEM_DEFINED", "maxResults": 100}
        if token:
            kwargs["nextToken"] = token
        resp = bedrock.list_inference_profiles(**kwargs)
        profiles += resp.get("inferenceProfileSummaries", [])
        token = resp.get("nextToken")
        if not token:
            break
    for p in sorted(profiles, key=lambda p: p["inferenceProfileId"]):
        print(f"{p['inferenceProfileId']:55} {p.get('status', '')}")

    print("\n=== Model ID trong labs/common/config.py ===")
    known = {m["modelId"] for m in models} | {p["inferenceProfileId"] for p in profiles}
    for name in ("MODEL_ID", "SMALL_MODEL_ID", "LARGE_MODEL_ID", "EMBED_MODEL_ID"):
        mid = getattr(config, name)
        # Embedding model không nằm trong danh sách TEXT, kiểm tra riêng
        if name == "EMBED_MODEL_ID":
            emb = bedrock.list_foundation_models(byOutputModality="EMBEDDING")["modelSummaries"]
            ok = mid in {m["modelId"] for m in emb}
        else:
            ok = mid in known
        print(f"{'✅' if ok else '❌'} {name} = {mid}")
    print(
        "\n💡 ON_DEMAND = gọi trực tiếp bằng modelId. INFERENCE_PROFILE = phải gọi qua profile "
        "(vd. us.amazon.nova-lite-v1:0). Lifecycle LEGACY = sắp ngừng hỗ trợ, nên đổi model."
    )


if __name__ == "__main__":
    run(main)
