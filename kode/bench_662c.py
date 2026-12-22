"""Experiment IV-D: Codeforces 662C with and without the transform, m = 100000 random columns.

cf662c.exe evaluates the XOR convolution with the fast transform, while cf662c_langsung.exe
evaluates the same sum directly for every r. Both must print the same answer. Times are
wall-clock times of the whole program, including start-up and input reading.
Output: hasil/waktu_662c.csv
"""
import csv
import random
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAST, DIRECT = HERE / "cf662c.exe", HERE / "cf662c_langsung.exe"
M = 100_000
DIRECT_RUNS = {10: 5, 12: 5, 14: 5, 16: 3, 18: 1, 20: 1}
FAST_RUNS = 5


def run(exe, text):
    start = time.perf_counter()
    out = subprocess.run([str(exe)], input=text, capture_output=True, check=True).stdout
    return time.perf_counter() - start, int(out)


def median(values):
    return sorted(values)[len(values) // 2]


def main():
    random.seed(2026)
    inputs = {}
    for n in DIRECT_RUNS:
        rows = ["".join(random.choices("01", k=M)) for _ in range(n)]
        inputs[n] = (f"{n} {M}\n" + "\n".join(rows) + "\n").encode()
    for exe in (FAST, DIRECT):
        run(exe, b"3 4\n0110\n1010\n0111\n")  # warm-up, not timed

    times = {n: {FAST: [], DIRECT: []} for n in inputs}
    answers = {n: set() for n in inputs}
    for r in range(FAST_RUNS):
        for exe, runs in ((FAST, dict.fromkeys(inputs, FAST_RUNS)), (DIRECT, DIRECT_RUNS)):
            for n in random.sample(list(inputs), len(inputs)):
                if r < runs[n]:
                    t, ans = run(exe, inputs[n])
                    times[n][exe].append(t)
                    answers[n].add(ans)

    with open(HERE / "hasil" / "waktu_662c.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "m", "direct_s", "fast_s", "direct_runs", "fast_runs", "same_answer", "answer"])
        for n in inputs:
            d, f = median(times[n][DIRECT]), median(times[n][FAST])
            w.writerow([n, M, f"{d:.4f}", f"{f:.4f}", DIRECT_RUNS[n], FAST_RUNS, len(answers[n]) == 1,
                        min(answers[n])])
            print(f"n={n:2d} direct {d:9.4f} s  fast {f:.4f} s  ratio {d / f:8.1f}  same answer "
                  f"{len(answers[n]) == 1}", flush=True)


if __name__ == "__main__":
    main()
