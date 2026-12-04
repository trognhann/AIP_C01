"""Bước 1 – So sánh 3 chiến lược chunking trên bộ tài liệu mẫu (không gọi AWS)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag_core import STRATEGIES, make_chunks


def main():
    print(f"{'strategy':14} {'số chunk':>9} {'từ TB/chunk (embed)':>20} {'từ TB/context (đưa model)':>27}")
    examples = {}
    for s in STRATEGIES:
        chunks = make_chunks(s)
        avg_text = sum(len(c["text"].split()) for c in chunks) / len(chunks)
        avg_ctx = sum(len(c["context"].split()) for c in chunks) / len(chunks)
        print(f"{s:14} {len(chunks):>9} {avg_text:>20.0f} {avg_ctx:>27.0f}")
        examples[s] = next(c for c in chunks if c["doc"] == "expense-policy.md" and "Hotels" in c["context"])

    for s, c in examples.items():
        print(f"\n--- Ví dụ [{s}] chunk chứa mục 'Hotels' của expense-policy.md")
        print("TEXT được embed:\n  " + c["text"][:300].replace("\n", "\n  "))
        if c["context"] != c["text"]:
            print("CONTEXT đưa cho model (parent):\n  " + c["context"][:300].replace("\n", "\n  "))

    print(
        "\n👀 Để ý:\n"
        "- fixed: cắt ngang giữa các mục → một chunk có thể trộn 'Meals' và 'Hotels'.\n"
        "- heading: mỗi chunk là một mục trọn vẹn, nhưng mục dài thì vector bị 'loãng'.\n"
        "- hierarchical: embed đoạn nhỏ (chính xác khi tìm) nhưng đưa cả mục cho model (đủ ngữ cảnh)."
    )


if __name__ == "__main__":
    main()
