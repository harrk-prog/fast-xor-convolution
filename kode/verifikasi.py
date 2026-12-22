"""Experiment IV-A (matrix side) and the running-time figure.

1. For N = 4, 8, 16, 32: H H = N I, (1/N) H B H is diagonal with diagonal H b,
   and the Kronecker factorization M_n ... M_1 equals H.
2. Plot hasil/waktu.csv (from bench.exe) to ../gambar/waktu.png.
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


def hadamard(n):
    N = 1 << n
    return np.array([[(-1) ** bin(i & j).count("1") for j in range(N)] for i in range(N)])


def xor_matrix(b):
    N = len(b)
    return np.array([[b[k ^ i] for i in range(N)] for k in range(N)])


def factors(n):
    return [np.kron(np.kron(np.eye(1 << (n - t), dtype=int), H2), np.eye(1 << (t - 1), dtype=int))
            for t in range(1, n + 1)]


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
        ok = [
            np.array_equal(H @ H, N * np.eye(N, dtype=int)),
            np.array_equal(D, np.diag(np.diag(D))),
            np.array_equal(np.diag(D), H @ b),
            np.array_equal(product, H),
            all(np.count_nonzero(M[r]) == 2 for M in factors(n) for r in range(N)),
        ]
        lines.append(f"N = {N:2d}: HH = NI {ok[0]}, (1/N)HBH diagonal {ok[1]}, diag = Hb {ok[2]}, "
                     f"M_n...M_1 = H {ok[3]}, two nonzeros per row {ok[4]}")
    return lines


def plot_times():
    rows = list(csv.DictReader(open(HERE / "hasil" / "waktu.csv", encoding="utf-8")))
    N = np.array([int(r["N"]) for r in rows])
    fast = np.array([float(r["fast_ms"]) for r in rows])
    naive = np.array([float(r["naive_ms"]) for r in rows])
    has = naive > 0

    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                         "font.size": 9, "mathtext.fontset": "stix"})
    fig, ax = plt.subplots(figsize=(3.4, 2.4), dpi=300)
    blue, orange, ink, muted = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b"
    ax.plot(N[has], naive[has], color=orange, lw=1.5, marker="s", ms=4, ls="--", label="Naive, $O(N^2)$")
    ax.plot(N, fast, color=blue, lw=1.5, marker="o", ms=4, label="Fast WHT, $O(N\\,\\log N)$")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("Vector length $N$")
    ax.set_ylabel("Running time (ms)")
    ax.grid(True, which="major", color="#e6e6e6", lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(muted)
    ax.tick_params(colors=muted, labelcolor=ink)
    last = np.where(has)[0][-1]
    ax.annotate(f"{naive[last]:.0f} ms", (N[last], naive[last]), textcoords="offset points",
                xytext=(7, -3), ha="left", color=ink, fontsize=8)
    ax.annotate(f"{fast[last]:.1f} ms", (N[last], fast[last]), textcoords="offset points",
                xytext=(-2, 7), ha="right", color=ink, fontsize=8)
    ax.set_ylim(top=ax.get_ylim()[1] * 3)
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    fig.tight_layout()
    out = HERE.parent / "gambar" / "waktu.png"
    fig.savefig(out)
    return out, float(naive[last] / fast[last]), int(N[last])


def main():
    lines = check_matrices()
    out, speedup, n_last = plot_times()
    lines.append(f"speedup at N = {n_last}: {speedup:.0f}x")
    (HERE / "hasil" / "verifikasi.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("figure:", out)


if __name__ == "__main__":
    main()
