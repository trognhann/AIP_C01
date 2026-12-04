"""Lab 11 – gọi API vừa deploy.

    python labs/11-serverless-api-appconfig/invoke.py                       # 1 câu hỏi
    python labs/11-serverless-api-appconfig/invoke.py --watch 6             # hỏi lặp 6 lần, cách 20s
    python labs/11-serverless-api-appconfig/invoke.py --bad-request         # gửi body sai để thấy lỗi 400
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import _cfn  # noqa: E402

STACK = "aipc01-genai-api"


def post(url: str, payload) -> tuple[int, dict]:
    data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"content-type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=35) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            return e.code, json.loads(body or b"{}")
        except json.JSONDecodeError:
            return e.code, {"raw": body.decode(errors="replace")}


def show(status: int, body: dict):
    if status == 200:
        u = body.get("usage", {})
        print(f"✅ {status} · model={body.get('modelId')} · {body.get('latencyMs')} ms · "
              f"tokens in/out={u.get('inputTokens')}/{u.get('outputTokens')}")
        print("   ", (body.get("answer") or "").strip().replace("\n", " ")[:300])
    else:
        print(f"⚠️  {status} · {body}")
        if body.get("error") == "AccessDeniedException":
            print("   → IAM role của Lambda không được phép gọi model này (xem AllowedModelPattern trong template)"
                  " hoặc tài khoản chưa có quyền truy cập model.")
        elif status == 503 or status == 504:
            print("   → API Gateway hết thời gian chờ (HTTP API tối đa 30s). Model trả lời quá lâu?")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--question", default="In one sentence: what is retrieval-augmented generation?")
    ap.add_argument("--watch", type=int, default=0, help="gửi lặp N lần, mỗi lần cách 20 giây")
    ap.add_argument("--bad-request", action="store_true", help="gửi body không hợp lệ")
    args = ap.parse_args()

    url = _cfn.outputs(STACK)["ApiUrl"]
    print(f"🌐 API: {url}\n")

    if args.bad_request:
        show(*post(url, b"not json"))
        show(*post(url, {"question": ""}))
        print("\n👀 Lambda từ chối request sai TRƯỚC khi gọi Bedrock → không tốn token (request validation).")
        return

    for i in range(max(1, args.watch)):
        if i:
            time.sleep(20)
        print(f"[{time.strftime('%H:%M:%S')}] ", end="")
        show(*post(url, {"question": args.question}))

    if args.watch:
        print("\n👀 Nếu bạn chạy switch_model.py trong lúc đang watch, modelId sẽ đổi sau tối đa ~15 giây"
              " (thời gian Lambda cache cấu hình) mà không cần deploy lại Lambda.")


if __name__ == "__main__":
    main()
