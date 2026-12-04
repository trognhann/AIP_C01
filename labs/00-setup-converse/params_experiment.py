"""Bước 5 – Thí nghiệm tham số suy luận: temperature, topP, maxTokens, stopSequences, và token theo ngôn ngữ."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import config
from common.bedrock import chat
from common.lab_utils import run

CREATIVE = "Suggest one short, catchy name for a note-taking app. Reply with the name only."


def temperature_test():
    print("=== 1. Temperature: chạy cùng prompt 4 lần ===")
    for temp in (0.0, 1.0):
        names = [chat(CREATIVE, temperature=temp, max_tokens=20).text.strip() for _ in range(4)]
        print(f"temperature={temp}: {names} → {len(set(names))} kết quả khác nhau")
    print("👀 Temperature thấp → ổn định (hợp với trích xuất, phân loại, trả lời theo tài liệu); cao → đa dạng (sáng tạo).\n")


def top_p_test():
    print("=== 2. topP (nucleus sampling), temperature=1.0 ===")
    for top_p in (0.1, 0.95):
        names = [
            chat(CREATIVE, max_tokens=20, temperature=1.0, inferenceConfig={"temperature": 1.0, "topP": top_p, "maxTokens": 20}).text.strip()
            for _ in range(4)
        ]
        print(f"topP={top_p}: {names} → {len(set(names))} khác nhau")
    print("👀 topP nhỏ chỉ cho chọn trong nhóm token xác suất cao nhất → ít đa dạng hơn.\n")


def max_tokens_test():
    print("=== 3. maxTokens quá nhỏ ===")
    r = chat("Explain how vector databases work.", max_tokens=25)
    print(f"Output: {r.text!r}")
    print(f"stopReason={r.stop_reason} (max_tokens = bị cắt giữa chừng)")
    print("👀 maxTokens giới hạn chi phí và độ trễ, nhưng đặt quá thấp sẽ làm câu trả lời bị cụt.\n")


def stop_sequence_test():
    print("=== 4. stopSequences ===")
    r = chat(
        "List 5 benefits of RAG as a numbered list (1., 2., 3., ...).",
        max_tokens=300,
        inferenceConfig={"maxTokens": 300, "temperature": 0.2, "stopSequences": ["3."]},
    )
    print(f"Output:\n{r.text}")
    if r.stop_reason == "stop_sequence":
        print("stopReason=stop_sequence → model dừng ngay khi sắp sinh ra '3.'\n")
    else:
        print(f"stopReason={r.stop_reason} → model không sinh ra '3.' (thử đổi định dạng danh sách trong prompt)\n")


def token_language_test():
    print("=== 5. Cùng nội dung, khác ngôn ngữ → khác số token ===")
    en = "Employees receive 18 days of paid annual leave per year and can carry over up to 5 days."
    vi = "Nhân viên được 18 ngày nghỉ phép có lương mỗi năm và được chuyển tối đa 5 ngày sang năm sau."
    for label, text in (("English", en), ("Tiếng Việt", vi)):
        r = chat(f"Repeat exactly: {text}", max_tokens=80, temperature=0)
        print(f"{label:11}: input={r.input_tokens} token, output={r.output_tokens} token")
    print("👀 Tiếng Việt thường tốn nhiều token hơn cho cùng ý → chi phí và context window bị dùng nhiều hơn.")


def main():
    print(f"Model: {config.MODEL_ID}\n")
    temperature_test()
    top_p_test()
    max_tokens_test()
    stop_sequence_test()
    token_language_test()


if __name__ == "__main__":
    run(main)
