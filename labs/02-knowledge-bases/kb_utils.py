"""Hàm dùng riêng cho Lab 02: tìm KB/data source ID, dựng model ARN cho RetrieveAndGenerate."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import boto3

from common import config
from common.bedrock import client
from common.lab_utils import load_state, save_state

PROFILE_PREFIXES = ("us.", "eu.", "apac.", "global.", "us-gov.", "jp.", "au.", "ca.")


def account_id() -> str:
    return boto3.client("sts", region_name=config.REGION).get_caller_identity()["Account"]


def model_arn(model_id: str | None = None) -> str:
    """RetrieveAndGenerate cần ARN: foundation model hoặc inference profile."""
    mid = model_id or config.MODEL_ID
    if mid.startswith("arn:"):
        return mid
    if mid.startswith(PROFILE_PREFIXES):
        return f"arn:aws:bedrock:{config.REGION}:{account_id()}:inference-profile/{mid}"
    return f"arn:aws:bedrock:{config.REGION}::foundation-model/{mid}"


def kb_id(script_file: str) -> str:
    """Lấy KB ID từ biến môi trường KB_ID hoặc .state.json.
    Mọi KB ID từng dùng được ghi vào state["kb_ids"] để cleanup.py xoá hết."""
    state = load_state(script_file)
    kid = os.getenv("KB_ID") or state.get("kb_id")
    if not kid:
        sys.exit(
            "❌ Chưa có KB ID. Tạo Knowledge Base theo README (Bước 2) rồi chạy:\n"
            "   export KB_ID=<Knowledge base ID trong console>"
        )
    save_state(script_file, kb_id=kid, kb_ids=sorted(set(state.get("kb_ids", [])) | {kid}))
    return kid


def data_source_id(script_file: str, kid: str) -> str:
    ds_ids = load_state(script_file).get("ds_ids", {})
    dsid = os.getenv("DS_ID") or ds_ids.get(kid)
    if not dsid:
        summaries = client("bedrock-agent").list_data_sources(knowledgeBaseId=kid)["dataSourceSummaries"]
        if not summaries:
            sys.exit("❌ Knowledge Base chưa có data source nào.")
        dsid = summaries[0]["dataSourceId"]
    save_state(script_file, ds_ids={**ds_ids, kid: dsid})
    return dsid
