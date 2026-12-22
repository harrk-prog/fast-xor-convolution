"""Experiment IV-C: check cf662c against full brute force and time it on the largest input.

Brute force tries every subset of row flips and column flips (2^(n+m) cases), so it only
depends on the problem statement, not on the reduction used in cf662c.cpp.
Output: hasil/uji_662c.txt
"""
import random
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXE = HERE / "cf662c.exe"


def solve(text):
    return int(subprocess.run([str(EXE)], input=text, capture_output=True, text=True, check=True).stdout)


def brute(rows):
    n, m = len(rows), len(rows[0])
    best = n * m
    for r in range(1 << n):
        for c in range(1 << m):
            ones = sum(
                int(rows[i][j]) ^ (r >> i & 1) ^ (c >> j & 1) for i in range(n) for j in range(m)
            )
            best = min(best, ones)
    return best


def to_input(rows):
    return f"{len(rows)} {len(rows[0])}\n" + "\n".join(rows) + "\n"


def main():
    random.seed(2026)
    out = []
    sample = ["0110", "1010", "0111"]
    got = solve(to_input(sample))
    out.append(f"sample from statement: got {got}, expected 2")

    lulus = 0
    total = 300
    for _ in range(total):
        n, m = random.randint(1, 4), random.randint(1, 5)
        rows = ["".join(random.choice("01") for _ in range(m)) for _ in range(n)]
        lulus += solve(to_input(rows)) == brute(rows)
    out.append(f"random tests (n <= 4, m <= 5) against brute force: {lulus} / {total}")

    n, m = 20, 100_000
    rows = ["".join(random.choice("01") for _ in range(m)) for _ in range(n)]
    text = to_input(rows)
    times = []
    for _ in range(5):
        s = time.perf_counter()
        ans = solve(text)
        times.append(time.perf_counter() - s)
    times.sort()
    out.append(f"largest input n = 20, m = 100000: answer {ans}, median {times[2] * 1000:.1f} ms "
               f"(process start + I/O included, limit 6000 ms)")

    (HERE / "hasil" / "uji_662c.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
