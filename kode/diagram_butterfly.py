"""Butterfly diagram of the fast transform for N = 4, a = (1, 2, 0, 1). Output: ../gambar/butterfly.png"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.family": "Times New Roman", "mathtext.fontset": "stix", "font.size": 9})
BLUE, ORANGE, INK = "#257de0", "#f47230", "#222222"

a = [1, 2, 0, 1]
N = len(a)
stages = [a]
h = 1
while h < N:
    x = stages[-1][:]
    for i in range(N):
        if not i & h:
            x[i], x[i + h] = x[i] + x[i + h], x[i] - x[i + h]
    stages.append(x)
    h *= 2

H = np.array([[(-1) ** bin(i & j).count("1") for j in range(N)] for i in range(N)])
assert stages[-1] == list(H @ a)

fig, ax = plt.subplots(figsize=(3.4, 2.5))
GAP, R = 2.2, 0.27
for t in range(len(stages) - 1):
    h = 1 << t
    for i in range(N):
        for j in (i, i ^ h):
            minus = bool(i & h) and j == i  # x - y: the lower input y enters with a minus sign
            p, q = np.array([t * GAP, -j]), np.array([(t + 1) * GAP, -i])
            u = (q - p) / np.linalg.norm(q - p)
            ax.annotate("", xy=q - u * R, xytext=p + u * R,
                        arrowprops=dict(arrowstyle="-|>", mutation_scale=7, lw=1.1, shrinkA=0, shrinkB=0,
                                        color=ORANGE if minus else BLUE, ls=(0, (4, 2)) if minus else "-"))
for t, vec in enumerate(stages):
    for i, v in enumerate(vec):
        ax.add_patch(plt.Circle((t * GAP, -i), R, fc="white", ec=INK, lw=0.9, zorder=3))
        ax.text(t * GAP, -i, f"${v}$", ha="center", va="center", zorder=4, color=INK)
for i in range(N):
    ax.text(-0.45, -i, f"$a_{i}$", ha="right", va="center", color=INK)
    ax.text(2 * GAP + 0.45, -i, f"$(Ha)_{i}$", ha="left", va="center", color=INK)
ax.text(GAP / 2, 0.55, r"Stage 1 ($M_1$)", ha="center", color=INK)
ax.text(1.5 * GAP, 0.55, r"Stage 2 ($M_2$)", ha="center", color=INK)
ax.plot([0.1, 0.7], [-3.65] * 2, color=BLUE, lw=1.1)
ax.text(0.8, -3.65, "added", va="center", color=INK)
ax.plot([2.4, 3.0], [-3.65] * 2, color=ORANGE, lw=1.1, ls=(0, (4, 2)))
ax.text(3.1, -3.65, "subtracted", va="center", color=INK)
ax.set_xlim(-1.0, 2 * GAP + 1.4)
ax.set_ylim(-3.9, 0.9)
ax.set_aspect("equal")
ax.axis("off")
out = Path(__file__).resolve().parent.parent / "gambar" / "butterfly.png"
fig.savefig(out, dpi=600, bbox_inches="tight", pad_inches=0.02)
print(stages)
