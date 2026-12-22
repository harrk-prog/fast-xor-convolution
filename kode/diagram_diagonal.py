"""Convolution matrix B for N = 8 before and after the change of basis (1/N) H B H.
Output: ../gambar/diagonal.png"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from verifikasi import hadamard, xor_matrix

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 9})
BLUE, ORANGE, INK, FAINT, EDGE = "#257de0", "#f47230", "#222222", "#b5b5b5", "#d5d5d5"

b = np.array([3, 1, 4, 1, 5, 9, 2, 6])
N = len(b)
H = hadamard(3)
B = xor_matrix(b)
D = H @ B @ H // N
assert np.array_equal(D, np.diag(H @ b))

fig, axes = plt.subplots(1, 2, figsize=(3.4, 1.85))
for ax, A, name in zip(axes, (B, D), ("$B$", r"$\frac{1}{N}\,H B H$")):
    for i in range(N):
        for j in range(N):
            v = A[i, j]
            if A is B:
                color, alpha = BLUE, 0.05 * v  # darker means larger
            else:
                color, alpha = ORANGE, 0.3 if i == j else 0
            ax.add_patch(plt.Rectangle((j, i), 1, 1, fc=(*matplotlib.colors.to_rgb(color), alpha), ec=EDGE, lw=0.5))
            ax.text(j + 0.5, i + 0.53, f"${v}$", ha="center", va="center", fontsize=7.5, color=INK if v else FAINT)
    ax.set_title(name, fontsize=10, pad=5)
    ax.set_xlim(0, N)
    ax.set_ylim(N, 0)
    ax.set_aspect("equal")
    ax.axis("off")
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.86, wspace=0.09)
fig.savefig(Path(__file__).resolve().parent.parent / "gambar" / "diagonal.png", dpi=600, bbox_inches="tight",
            pad_inches=0.02)
print("H b =", (H @ b).tolist())
