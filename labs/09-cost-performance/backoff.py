"""Lab 09 – Bước 5: retry với exponential backoff + jitter khi bị throttle.

    python labs/09-cost-performance/backoff.py

Mô phỏng hoàn toàn local — KHÔNG gọi AWS (đừng cố tình spam Bedrock để tạo ThrottlingException).
"""
import random
import time
from collections import Counter


class ThrottlingException(Exception):
    pass


class FlakyService:
    """Giả lập API bị giới hạn tốc độ: mỗi lần gọi có xác suất `p` trả ThrottlingException."""

    def __init__(self, p: float, seed: int = 7):
        self.p, self.rng = p, random.Random(seed)

    def call(self) -> str:
        if self.rng.random() < self.p:
            raise ThrottlingException("Rate exceeded")
        return "OK"


def call_with_backoff(fn, max_attempts: int = 6, base: float = 0.1, cap: float = 2.0, rng=random):
    """Full jitter: chờ ngẫu nhiên trong [0, min(cap, base * 2^attempt)]."""
    waits = []
    for attempt in range(max_attempts):
        try:
            return fn(), waits
        except ThrottlingException:
            if attempt == max_attempts - 1:
                raise
            wait = rng.uniform(0, min(cap, base * 2 ** attempt))
            waits.append(round(wait, 2))
            time.sleep(wait)


def thundering_herd(clients: int = 30, jitter: bool = True) -> Counter:
    """Thời điểm retry lần 3 của nhiều client cùng bị throttle một lúc, gom theo khung 0.1s."""
    rng = random.Random(1)
    base, attempt = 0.1, 3
    times = [rng.uniform(0, base * 2 ** attempt) if jitter else base * 2 ** attempt for _ in range(clients)]
    return Counter(round(t, 1) for t in times)


def main() -> None:
    print("1) 5 request tới dịch vụ throttle 60% thời gian:")
    svc = FlakyService(p=0.6)
    for i in range(1, 6):
        try:
            result, waits = call_with_backoff(svc.call)
            print(f"   request {i}: {result} sau {len(waits)} lần retry, chờ {waits} giây")
        except ThrottlingException:
            print(f"   request {i}: THẤT BẠI sau 6 lần thử → đưa vào hàng đợi (SQS) để xử lý sau")

    print("\n2) 30 client cùng bị throttle một lúc — thời điểm retry lần 3:")
    for label, jitter in (("không jitter", False), ("có jitter  ", True)):
        buckets = thundering_herd(jitter=jitter)
        print(f"   {label}: {len(buckets)} khung thời gian, đông nhất {max(buckets.values())} client cùng lúc")
    print("   👉 Không jitter: mọi client retry CÙNG lúc → lại bị throttle (thundering herd). Jitter rải đều tải.")

    print("\n3) Trên thực tế không cần tự viết — boto3 có sẵn (xem labs/common/bedrock.py):")
    print('   Config(retries={"max_attempts": 6, "mode": "adaptive"})')
    print("   'standard' = exponential backoff + jitter; 'adaptive' thêm giới hạn tốc độ phía client.")
    print("👉 Throttling kéo dài không phải lỗi tạm thời: cần SQS làm buffer, Cross-Region Inference, tăng quota,")
    print("   hoặc Provisioned Throughput — retry chỉ giải quyết các đợt tăng ngắn.")


if __name__ == "__main__":
    main()
