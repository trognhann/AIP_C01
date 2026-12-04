"""Lab 10 – Liệt kê và xoá an toàn SageMaker endpoint (thứ tốn tiền theo giờ dù không ai gọi).

Liệt kê (chỉ đọc):
    python labs/10-sagemaker-jumpstart/endpoints.py
Xoá một endpoint (hỏi xác nhận bằng cách gõ lại đúng tên):
    python labs/10-sagemaker-jumpstart/endpoints.py --delete <endpoint-name>

Khi xoá, script dọn theo thứ tự: inference components (nếu có) → endpoint → endpoint config → model.
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import client  # noqa: E402

GONE_CODES = {"ValidationException", "ResourceNotFound", "ResourceNotFoundException"}


def instance_types(sm, endpoint_config: str) -> str:
    try:
        variants = sm.describe_endpoint_config(EndpointConfigName=endpoint_config)["ProductionVariants"]
    except ClientError:
        return "?"
    parts = []
    for v in variants:
        if "ServerlessConfig" in v:
            parts.append("serverless")
        else:
            parts.append(f"{v.get('InstanceType', '?')}×{v.get('InitialInstanceCount', 1)}")
    return ", ".join(parts)


def list_endpoints(sm) -> None:
    found = False
    for page in sm.get_paginator("list_endpoints").paginate():
        for ep in page["Endpoints"]:
            found = True
            name = ep["EndpointName"]
            desc = sm.describe_endpoint(EndpointName=name)
            ics = sm.list_inference_components(EndpointNameEquals=name)["InferenceComponents"]
            mark = "🧪 lab" if name.startswith(config.LAB_PREFIX) else "      "
            print(f"{mark} {name:<45} {ep['EndpointStatus']:<12} {instance_types(sm, desc['EndpointConfigName']):<28}"
                  f" inference components: {len(ics)}  (tạo {ep['CreationTime']:%Y-%m-%d %H:%M})")
    if not found:
        print(f"✅ Không có SageMaker endpoint nào ở {config.REGION}.")
    else:
        print("\n⚠️  Endpoint InService tính tiền theo giờ instance kể cả khi không có request. Xoá khi làm xong:")
        print("   python labs/10-sagemaker-jumpstart/endpoints.py --delete <endpoint-name>")
    print("ℹ️  Script chỉ xem Region hiện tại. Đổi Region: AWS_REGION=<region> python …")


def wait_gone(describe, name: str, timeout: int = 900) -> None:
    start = time.monotonic()
    while time.monotonic() - start < timeout:
        try:
            describe(name)
        except ClientError as e:
            if e.response["Error"]["Code"] in GONE_CODES:
                return
            raise
        time.sleep(15)
    raise TimeoutError(f"{name} vẫn chưa xoá xong sau {timeout}s — kiểm tra trong console.")


def delete_endpoint(sm, name: str) -> None:
    desc = sm.describe_endpoint(EndpointName=name)
    cfg_name = desc["EndpointConfigName"]
    cfg = sm.describe_endpoint_config(EndpointConfigName=cfg_name)
    models = {v["ModelName"] for v in cfg["ProductionVariants"] if v.get("ModelName")}
    ics = [ic["InferenceComponentName"] for ic in sm.list_inference_components(EndpointNameEquals=name)["InferenceComponents"]]

    print(f"Endpoint: {name} ({desc['EndpointStatus']}) · config: {cfg_name} · models: {sorted(models) or '-'} · "
          f"inference components: {ics or '-'}")
    if not sys.stdin.isatty():
        sys.exit("Cần chạy trong terminal để xác nhận xoá.")
    if input("Gõ lại tên endpoint để XÁC NHẬN xoá: ").strip() != name:
        sys.exit("Tên không khớp — không xoá gì.")

    for ic in ics:
        spec = sm.describe_inference_component(InferenceComponentName=ic).get("Specification", {})
        if spec.get("ModelName"):
            models.add(spec["ModelName"])
        sm.delete_inference_component(InferenceComponentName=ic)
        print(f"🗑  Đang xoá inference component {ic} …")
        wait_gone(lambda n: sm.describe_inference_component(InferenceComponentName=n), ic)

    sm.delete_endpoint(EndpointName=name)
    print(f"🗑  Đã gửi lệnh xoá endpoint {name} (ngừng tính tiền instance khi xoá xong)")
    sm.delete_endpoint_config(EndpointConfigName=cfg_name)
    print(f"🗑  Đã xoá endpoint config {cfg_name}")
    for m in sorted(models):
        try:
            sm.delete_model(ModelName=m)
            print(f"🗑  Đã xoá model {m}")
        except ClientError as e:
            print(f"   (bỏ qua model {m}: {e.response['Error']['Code']})")
    print("✅ Xong. Chạy lại không tham số để kiểm tra không còn endpoint nào.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Liệt kê / xoá SageMaker endpoint")
    parser.add_argument("--delete", metavar="ENDPOINT_NAME")
    args = parser.parse_args()
    sm = client("sagemaker")
    if args.delete:
        delete_endpoint(sm, args.delete)
    else:
        list_endpoints(sm)


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        code = e.response["Error"]["Code"]
        hint = "Thiếu quyền sagemaker:List*/Describe*/Delete*." if code == "AccessDeniedException" else "Đọc lỗi ở trên."
        sys.exit(f"[{code}] {e.response['Error'].get('Message', '')}\n→ {hint}")
