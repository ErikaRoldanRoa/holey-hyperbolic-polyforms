"""Figure 9: tiles per hole in the {2k,3}-tessellations for k = 4, 5, 6.

The lower bound n3(h)/h of Theorem 5.6 and the punctured spirals V_min^{2k,k}(h)/h
of Theorem 1.8, with the two constants of Corollary 5.7 (dashed); see q3_bounds.py.

Usage:  python3 fig_q3_bounds.py OUTPUT.pdf [hmax]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from q3_bounds import beta, pmin_table

BLUE = "#2a78d6"     # construction (upper bound)
ORANGE = "#eb6834"   # counting obstruction (lower bound)
INK2 = "#52514e"
GRID = "#e4e3df"


def series(k, hmax):
    p = 2 * k
    Pk = pmin_table(p, k, hmax + 1)
    V = [(Pk[h] + (p - 2) * h) // 2 + 1 for h in range(1, hmax + 1)]
    P3 = pmin_table(p, 3, V[-1] + hmax + 5)
    N3 = []
    for h in range(1, hmax + 1):
        n = 1
        while (p - 2) * n + 2 - P3[n + h] < (p + 2) * h:
            n += 1
        N3.append(n)
    return V, N3


def main(out, hmax=120):
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.3))
    hs = list(range(1, hmax + 1))
    for ax, k in zip(axes, (4, 5, 6)):
        p = 2 * k
        V, N3 = series(k, hmax)
        up = 2 * k - 2 - 1 / beta(p, k)
        lo = p * beta(p, 3) - 1
        ax.axhline(up, color=BLUE, lw=0.9, ls=(0, (4, 3)), zorder=1)
        ax.axhline(lo, color=ORANGE, lw=0.9, ls=(0, (4, 3)), zorder=1)
        ax.plot(hs, [v / h for v, h in zip(V, hs)], color=BLUE, lw=2, zorder=3, label=r"punctured spirals $\mathcal{V}^{2k,k}_{min}(h)/h$")
        ax.plot(hs, [n / h for n, h in zip(N3, hs)], color=ORANGE, lw=2, zorder=3, label=r"lower bound $n_3(h)/h$")
        ax.set_title(r"$\{%d,3\}$" % p, fontsize=11)
        ax.set_xlabel(r"number of holes $h$", fontsize=9, color=INK2)
        ax.set_xlim(0, hmax)
        ax.set_ylim(lo - 0.6, up + 1.6)
        ax.grid(axis="y", color=GRID, lw=0.6)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(labelsize=8, colors=INK2)
        ax.text(hmax, up + 0.07, "%.3f" % up, color=BLUE, fontsize=8, ha="right", va="bottom")
        ax.text(hmax, lo - 0.07, "%.3f" % lo, color=ORANGE, fontsize=8, ha="right", va="top")
    axes[0].set_ylabel("tiles per hole", fontsize=9, color=INK2)
    axes[0].legend(fontsize=8, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "q3_bounds.pdf", int(sys.argv[2]) if len(sys.argv) > 2 else 120)
