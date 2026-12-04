"""Lab 13 – đánh giá một ứng dụng RAG nhỏ bằng golden dataset + LLM-as-a-judge.

    python labs/13-observability-evaluation/eval_llm_judge.py                       # prompt "grounded"
    python labs/13-observability-evaluation/eval_llm_judge.py --variant loose       # prompt lỏng → xem điểm tụt
    python labs/13-observability-evaluation/eval_llm_judge.py --model us.amazon.nova-micro-v1:0 --limit 6

Lab tự dựng retrieval từ labs/data/kb-docs (chunk theo heading + Titan embeddings 512 chiều),
không phụ thuộc output của lab khác. Embedding được cache trong out/ để chạy lại rẻ hơn.

Ba loại metric:
- Deterministic: retrieval hit (tài liệu đúng có trong top-k không), token-overlap F1 so với đáp án mẫu.
- Model-based (LLM-as-a-judge): correctness và faithfulness, thang 1–5, trả về qua tool use (JSON có cấu trúc).
"""
import argparse
import hashlib
import json
import re
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from botocore.exceptions import ClientError  # noqa: E402

from common import config  # noqa: E402
from common.bedrock import approx_cost, chat, cosine, embed, load_docs, load_jsonl  # noqa: E402

OUT = HERE / "out"
DIM = 512

PROMPTS = {
    "grounded": (
        "Answer ONLY using the context below. After each fact, cite the source file name in square brackets, "
        "for example [hr-leave-policy.md]. If the context does not contain the answer, reply exactly: "
        "\"I don't know based on the provided documents.\""
    ),
    "loose": "You are a helpful assistant. Use the context below if it is useful, otherwise answer from your own knowledge.",
}

JUDGE_SYSTEM = "You are a strict evaluator of a retrieval-augmented assistant. Always grade with the record_grade tool."
GRADE_TOOL = {
    "toolSpec": {
        "name": "record_grade",
        "description": "Record the grade for one candidate answer.",
        "inputSchema": {"json": {
            "type": "object",
            "properties": {
                "correctness": {"type": "integer", "minimum": 1, "maximum": 5},
                "faithfulness": {"type": "integer", "minimum": 1, "maximum": 5},
                "reason": {"type": "string"},
            },
            "required": ["correctness", "faithfulness", "reason"],
        }},
    }
}


# ---------------------------------------------------------------- retrieval
def chunk_docs() -> list[dict]:
    """Mỗi tài liệu được cắt theo heading '## '; mỗi chunk giữ tên tài liệu để trích nguồn."""
    chunks = []
    for name, text in load_docs().items():
        title = text.splitlines()[0].lstrip("# ").strip()
        for part in re.split(r"\n(?=## )", text):
            part = part.strip()
            if part:
                chunks.append({"source": name, "text": part if part.startswith("# ") else f"{title}\n{part}"})
    return chunks


def build_index() -> list[dict]:
    OUT.mkdir(exist_ok=True)
    cache_path = OUT / f"embeddings-{DIM}.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    chunks, new = chunk_docs(), 0
    for c in chunks:
        key = hashlib.sha256(c["text"].encode()).hexdigest()[:16]
        if key not in cache:
            cache[key] = embed(c["text"], dimensions=DIM)
            new += 1
        c["vec"] = cache[key]
    cache_path.write_text(json.dumps(cache), encoding="utf-8")
    print(f"🔢 {len(chunks)} chunk · {new} embedding mới (phần còn lại lấy từ cache out/)")
    return chunks


def retrieve(question: str, chunks: list[dict], k: int) -> list[dict]:
    qv = embed(question, dimensions=DIM)
    return sorted(chunks, key=lambda c: cosine(qv, c["vec"]), reverse=True)[:k]


# ---------------------------------------------------------------- metrics
def overlap_f1(pred: str, ref: str) -> float:
    """Token-overlap F1 (kiểu SQuAD): metric xác định, rẻ, nhưng không hiểu nghĩa."""
    tok = lambda s: re.findall(r"[a-z0-9$.%]+", s.lower())  # noqa: E731
    p, r = Counter(tok(pred)), Counter(tok(ref))
    common = sum((p & r).values())
    if not common:
        return 0.0
    prec, rec = common / sum(p.values()), common / sum(r.values())
    return 2 * prec * rec / (prec + rec)


def judge(qa: dict, context: str, answer: str, judge_model: str):
    prompt = (
        f"Question: {qa['question']}\n"
        f"Reference answer: {qa['expected_answer']}\n\n"
        f"Retrieved context:\n{context}\n\n"
        f"Candidate answer: {answer}\n\n"
        "Rubric:\n"
        "- correctness (1-5): does the candidate agree with the reference answer? If the reference says NOT IN "
        "DOCUMENTS, give 5 only if the candidate clearly says it does not know.\n"
        "- faithfulness (1-5): is every claim in the candidate supported by the retrieved context? "
        "Saying it does not know is fully faithful (5).\n"
        "Give a one-sentence reason."
    )
    # Ép model trả lời bằng tool (JSON theo schema). Không phải model nào cũng hỗ trợ mọi kiểu toolChoice,
    # nên thử lần lượt: tool cụ thể → any → để model tự chọn (kiểm tra docs của model bạn dùng).
    for choice in ({"tool": {"name": "record_grade"}}, {"any": {}}, None):
        tool_config = {"tools": [GRADE_TOOL]}
        if choice:
            tool_config["toolChoice"] = choice
        try:
            r = chat(prompt, system=JUDGE_SYSTEM, model_id=judge_model, temperature=0, max_tokens=400, toolConfig=tool_config)
        except ClientError as e:
            if e.response["Error"]["Code"] == "ValidationException" and choice is not None:
                continue
            raise
        for block in r.raw["output"]["message"]["content"]:
            if "toolUse" in block:
                return block["toolUse"]["input"], r
        m = re.search(r"\{.*\}", r.text, re.S)
        if m:
            return json.loads(m.group(0)), r
    raise RuntimeError("Judge không trả về điểm có cấu trúc")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=sorted(PROMPTS), default="grounded")
    ap.add_argument("--model", default=config.MODEL_ID, help="model sinh câu trả lời")
    ap.add_argument("--judge-model", default=config.LARGE_MODEL_ID)
    ap.add_argument("--top-k", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0, help="chỉ chạy N câu đầu (0 = tất cả)")
    args = ap.parse_args()

    golden = load_jsonl("golden-qa.jsonl")
    if args.limit:
        golden = golden[: args.limit]
    print(f"🧪 {len(golden)} câu · variant={args.variant} · model={args.model} · judge={args.judge_model} · top-k={args.top_k}")

    chunks = build_index()
    rows, gen_tok, judge_tok = [], [0, 0], [0, 0]
    for qa in golden:
        top = retrieve(qa["question"], chunks, args.top_k)
        context = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in top)
        hit = None if qa["source"] is None else any(c["source"] == qa["source"] for c in top)
        ans = chat(f"Context:\n{context}\n\nQuestion: {qa['question']}", system=PROMPTS[args.variant],
                   model_id=args.model, temperature=0, max_tokens=300)
        grade, jr = judge(qa, context, ans.text, args.judge_model)
        gen_tok[0] += ans.input_tokens; gen_tok[1] += ans.output_tokens  # noqa: E702
        judge_tok[0] += jr.input_tokens; judge_tok[1] += jr.output_tokens  # noqa: E702
        rows.append({
            "id": qa["id"], "question": qa["question"], "answer": ans.text.strip(),
            "retrieved": [c["source"] for c in top], "retrieval_hit": hit,
            "overlap_f1": round(overlap_f1(ans.text, qa["expected_answer"]), 3),
            "correctness": int(grade["correctness"]), "faithfulness": int(grade["faithfulness"]),
            "judge_reason": grade.get("reason", ""), "latency_ms": ans.latency_ms,
        })
        r = rows[-1]
        print(f"   {r['id']} hit={'-' if hit is None else ('✓' if hit else '✗')} C={r['correctness']} F={r['faithfulness']} "
              f"F1={r['overlap_f1']:.2f} │ {r['answer'][:70].replace(chr(10), ' ')}")

    hits = [r["retrieval_hit"] for r in rows if r["retrieval_hit"] is not None]
    cost_parts = [approx_cost(args.model, *gen_tok), approx_cost(args.judge_model, *judge_tok)]
    summary = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "variant": args.variant, "model": args.model, "judge_model": args.judge_model, "top_k": args.top_k,
        "n": len(rows),
        "mean_correctness": round(statistics.mean(r["correctness"] for r in rows), 2),
        "mean_faithfulness": round(statistics.mean(r["faithfulness"] for r in rows), 2),
        # Trung bình che giấu lỗi ở "đuôi": 1 câu bịa trong 12 câu vẫn cho trung bình cao → đếm riêng.
        "severe_failures": sum(1 for r in rows if r["faithfulness"] <= 2 or r["correctness"] <= 2),
        "retrieval_hit_rate": round(sum(hits) / len(hits), 2) if hits else None,
        "mean_overlap_f1": round(statistics.mean(r["overlap_f1"] for r in rows), 3),
        "avg_latency_ms": int(statistics.mean(r["latency_ms"] for r in rows)),
        "tokens": {"generation": gen_tok, "judge": judge_tok},
        "approx_cost_usd": round(sum(c for c in cost_parts if c is not None), 4) if any(c is not None for c in cost_parts) else None,
    }

    tag = f"{args.variant}-{args.model.replace(':', '_').replace('/', '_')}-{time.strftime('%Y%m%d-%H%M%S')}"
    (OUT / f"eval-{tag}.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    for name in (f"summary-{tag}.json", "summary-latest.json"):
        (OUT / name).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n📊 Tổng kết:", json.dumps({k: summary[k] for k in (
        "mean_correctness", "mean_faithfulness", "severe_failures", "retrieval_hit_rate", "mean_overlap_f1",
        "avg_latency_ms", "approx_cost_usd")}))
    print(f"   Kết quả chi tiết: {OUT / f'eval-{tag}.jsonl'}")

    low = [r for r in rows if r["faithfulness"] <= 3 or r["correctness"] <= 2]
    if low:
        print("\n🔍 Câu điểm thấp (đọc lý do của judge và đối chiếu với câu trả lời):")
        for r in low:
            print(f"   {r['id']}: C={r['correctness']} F={r['faithfulness']} — {r['judge_reason']}")
    print("\n👀 Quan sát:")
    print("   - q12 không có trong tài liệu: prompt 'grounded' nên trả lời 'I don't know…'; prompt 'loose' dễ bịa.")
    print("   - F1 thấp chưa chắc là sai (diễn đạt khác đáp án mẫu); judge hiểu nghĩa nhưng có thiên lệch và tốn tiền hơn.")
    print("   - Judge cùng họ model với model được chấm có thể 'thiên vị'. Nên spot-check bằng người.")
    print("➡️  Tiếp theo: python labs/13-observability-evaluation/quality_gate.py")


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        code = e.response["Error"]["Code"]
        hints = {
            "AccessDeniedException": "chưa có quyền truy cập model hoặc IAM thiếu bedrock:InvokeModel (xem Lab 00).",
            "ValidationException": "model ID sai hoặc không hỗ trợ ở Region này — đổi LAB_MODEL_ID / --model.",
            "ThrottlingException": "bị giới hạn tốc độ — đợi một chút hoặc chạy với --limit nhỏ hơn.",
            "ResourceNotFoundException": "model không tồn tại ở Region này.",
        }
        sys.exit(f"❌ {code}: {e.response['Error']['Message']}\n   → {hints.get(code, 'xem thông báo lỗi ở trên.')}")
