"""Experiment IV-A (matrix side) and the running-time figures.

1. For N = 4, 8, 16, 32: H H = N I, (1/N) H B H is diagonal with diagonal H b,
   the Kronecker factorization M_n ... M_1 equals H, and H_2m = (H_2 x I_m)(I_2 x H_m).
2. Consequences of the diagonalization: det B is the product of the entries of H b, rank B is
   the number of nonzero entries of H b, and B^k a = (1/N) H ((H b)^k .* (H a)).
3. Plot hasil/waktu.csv (from bench.exe) to ../gambar/waktu.png and
   hasil/urutan.csv (from bench_urutan.exe) to ../gambar/urutan.png.
Output: hasil/verifikasi.txt
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
H2 = np.array([[1, 1], [1, -1]])
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#1b9e77"
INK, MUTED = "#1f1f1f", "#6b6b6b"


def hadamard(n):
    N = 1 << n
    return np.array([[(-1) ** bin(i & j).count("1") for j in range(N)] for i in range(N)])


def xor_matrix(b):
    N = len(b)
    return np.array([[b[k ^ i] for i in range(N)] for k in range(N)])


def factors(n):
    return [np.kron(np.kron(np.eye(1 << (n - t), dtype=int), H2), np.eye(1 << (t - 1), dtype=int))
            for t in range(1, n + 1)]


def determinant(A):
    """Exact integer determinant (fraction-free elimination)."""
    A = [[int(x) for x in row] for row in A]
    n, sign, prev = len(A), 1, 1
    for k in range(n - 1):
        pivot = next((r for r in range(k, n) if A[r][k]), None)
        if pivot is None:
            return 0
        if pivot != k:
            A[k], A[pivot], sign = A[pivot], A[k], -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[-1][-1]


def check_matrices():
    rng = np.random.default_rng(2026)
    lines = []
    for n in range(2, 6):
        N = 1 << n
        H = hadamard(n)
        b = rng.integers(0, 10, N)
        B = xor_matrix(b)
        D = H @ B @ H // N
        product = np.eye(N, dtype=int)
        for M in factors(n):
            product = M @ product
        half = np.eye(N // 2, dtype=int)
        ok = [
            np.array_equal(H @ H, N * np.eye(N, dtype=int)),
            np.array_equal(D, np.diag(np.diag(D))),
            np.array_equal(np.diag(D), H @ b),
            np.array_equal(product, H),
            all(np.count_nonzero(M[r]) == 2 for M in factors(n) for r in range(N)),
            np.array_equal(np.kron(H2, half) @ np.kron(np.eye(2, dtype=int), hadamard(n - 1)), H),
        ]
        lines.append(f"N = {N:2d}: HH = NI {ok[0]}, (1/N)HBH diagonal {ok[1]}, diag = Hb {ok[2]}, "
                     f"M_n...M_1 = H {ok[3]}, two nonzeros per row {ok[4]}, "
                     f"H_2m = (H_2 x I_m)(I_2 x H_m) {ok[5]}")
    return lines


def check_consequences():
    rng = np.random.default_rng(2027)
    trials, det_ok, rank_ok, power_ok, singular = 200, 0, 0, 0, 0
    for _ in range(trials):
        n = int(rng.integers(1, 5))
        N = 1 << n
        H = hadamard(n)
        a, b = rng.integers(0, 4, N), rng.integers(0, 4, N)  # small entries, so zeros in H b occur
        B, eig = xor_matrix(b), H @ b
        prod = 1
        for x in eig:
            prod *= int(x)
        det_ok += determinant(B) == prod
        rank_ok += np.linalg.matrix_rank(B) == np.count_nonzero(eig)
        singular += prod == 0
        same, c = True, a.astype(object)
        for k in range(1, 6):
            c = B.astype(object) @ c
            same &= np.array_equal(N * c, H.astype(object) @ (eig.astype(object) ** k * (H @ a)))
        power_ok += same
    b, h2 = np.array([3, 0, 1, 2]), hadamard(2)[:, 2]
    a = np.array([1, 2, 0, 1])
    B = xor_matrix(b)
    return [
        f"det B = product of H b: {det_ok} / {trials} (singular in {singular})",
        f"rank B = number of nonzero entries of H b: {rank_ok} / {trials}",
        f"B^k a = (1/N) H ((H b)^k .* (H a)), k = 1..5: {power_ok} / {trials}",
        f"example b = (3, 0, 1, 2): H b = {(hadamard(2) @ b).tolist()}, B h_2 = {(B @ h2).tolist()} "
        f"for h_2 = {h2.tolist()}, B a = {(B @ a).tolist()}, B(a + h_2) = {(B @ (a + h2)).tolist()}, "
        f"B^2 a = {(B @ B @ a).tolist()}",
    ]


def style(ax):
    ax.grid(True, which="major", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK)


def plot_times():
    rows = list(csv.DictReader(open(HERE / "hasil" / "waktu.csv", encoding="utf-8")))
    N = np.array([int(r["N"]) for r in rows])
    fast = np.array([float(r["fast_ms"]) for r in rows])
    naive = np.array([float(r["naive_ms"]) for r in rows])
    has = naive > 0

    fig, ax = plt.subplots(figsize=(3.4, 2.4), dpi=600)
    ax.plot(N[has], naive[has], color=ORANGE, lw=1.5, marker="s", ms=4, ls="--", label="Naive, $O(N^2)$")
    ax.plot(N, fast, color=BLUE, lw=1.5, marker="o", ms=4, label="Fast WHT, $O(N\\,\\log N)$")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("Vector length $N$")
    ax.set_ylabel("Running time (ms)")
    style(ax)
    last = np.where(has)[0][-1]
    ax.annotate(f"{naive[last]:.0f} ms", (N[last], naive[last]), textcoords="offset points",
                xytext=(7, -3), ha="left", color=INK, fontsize=8)
    ax.annotate(f"{fast[last]:.2f} ms", (N[last], fast[last]), textcoords="offset points",
                xytext=(-2, 7), ha="right", color=INK, fontsize=8)
    ax.set_ylim(top=ax.get_ylim()[1] * 3)
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE.parent / "gambar" / "waktu.png")
    return float(naive[last] / fast[last]), int(N[last])


def plot_order():
    rows = list(csv.DictReader(open(HERE / "hasil" / "urutan.csv", encoding="utf-8")))
    N = np.array([int(r["N"]) for r in rows])
    stages = np.array([float(r["stages_ns_per_op"]) for r in rows])
    recursive = np.array([float(r["recursive_ns_per_op"]) for r in rows])

    fig, ax = plt.subplots(figsize=(3.4, 2.3), dpi=600)
    ax.set_xscale("log", base=2)
    ax.set_ylim(0, 1.0)
    for size_mb, name in ((1.25, "L2"), (12, "L3")):  # vector length at which 8N bytes fill the cache
        x = size_mb * 2**20 / 8
        ax.axvline(x, color=MUTED, lw=0.8, ls=":")
        ax.annotate(f"{name} full", (x, 0.97), textcoords="offset points", xytext=(-3, 0), ha="right",
                    va="top", color=INK, fontsize=8)
    ax.plot(N, stages, color=BLUE, lw=1.5, marker="o", ms=4, label="Stage by stage")
    ax.plot(N, recursive, color=GREEN, lw=1.5, marker="^", ms=4.5, ls="--", label="Recursive")
    ax.set_xlabel("Vector length $N$")
    ax.set_ylabel("Time per operation (ns)")
    style(ax)
    ax.legend(frameon=False, loc="lower left", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE.parent / "gambar" / "urutan.png")


def main():
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                         "font.size": 9, "mathtext.fontset": "stix"})
    lines = check_matrices() + check_consequences()
    speedup, n_last = plot_times()
    plot_order()
    lines.append(f"speedup at N = {n_last}: {speedup:.0f}x")
    (HERE / "hasil" / "verifikasi.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
