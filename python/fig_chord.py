"""Figure 8: chords cannot be ignored in Proposition 5.2, even for polyforms without holes.

Left: in {8,4}, the polyform A (gray) of the sixteen tiles meeting a tile C,
except for a tile E sharing an edge with C; A has fifteen tiles and no holes,
and the edge between C and E (red) is its only chord.
Right: the punctured {8,3}-polyform A~ (gray) and its 16 = |A| + c(A) one-tile
holes: one for each tile of A, and the tile W_C at the centre of C (red), the
hole contributed by the chord.  The same example is the counterexample to the
first version of Proposition 5.2 (see check_prop52.py).

Usage:  python3 fig_chord.py OUTPUT.pdf
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle

from tess import Tessellation
from geometry import embed, center, polygon_path, geodesic
from puncture import Punctured, chords

GRAY = "#9a9a9a"
LIGHT = "#e9e9e9"
EDGE = "#3a3a3a"
RED = "#c0392b"
PINK = "#f4b6ae"


def draw_tile(ax, verts, face, lw=0.6, ec=EDGE, z=1):
    pts = polygon_path(verts, 12)
    ax.add_patch(Polygon([(w.real, w.imag) for w in pts], closed=True, fc=face, ec=ec, lw=lw, zorder=z))


def main(out):
    T = Tessellation(8, 4, 4)
    pos, worst = embed(T, rotation=0.3927)
    assert worst < 1e-8
    C = 0
    ring = [t for t in range(len(T.tiles)) if T.layer[t] == 2]
    edge_nbrs = sorted(t for t in ring if t in T.adj[C])
    missing = edge_nbrs[0]
    A = set(ring) - {missing}
    ch = chords(T, A)
    assert len(ch) == 1
    PA = Punctured(T, A)
    assert PA.n_holes == 16

    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.6))
    # ---- left: the {8,4} polyform ------------------------------------------
    ax = axes[0]
    for t in range(len(T.tiles)):
        if T.layer[t] > 3:
            continue
        verts = [pos[v] for v in T.tiles[t]]
        face = GRAY if t in A else LIGHT
        draw_tile(ax, verts, face, lw=0.5)
    u, v = tuple(ch[0])
    seg = geodesic(pos[u], pos[v], 30)
    ax.plot([w.real for w in seg], [w.imag for w in seg], color=RED, lw=3.2, zorder=5, solid_capstyle="round")
    cC = center([pos[x] for x in T.tiles[C]])
    ax.text(cC.real, cC.imag, "$C$", ha="center", va="center", fontsize=14, zorder=6)
    cm = center([pos[x] for x in T.tiles[missing]])
    ax.text(cm.real, cm.imag, "$E$", ha="center", va="center", fontsize=12, zorder=6)

    # ---- right: the punctured {8,3} polyform ---------------------------------
    ax = axes[1]
    tile_center = {t: center([pos[x] for x in T.tiles[t]]) for t in range(len(T.tiles)) if T.layer[t] <= 3}
    tri_center = {}

    def tri(t, x, y):
        key = (t, frozenset((x, y)))
        if key not in tri_center:
            tri_center[key] = center([tile_center[t], pos[x], pos[y]])
        return tri_center[key]

    def gray_tile(x):
        # around vertex x: triangles (centre of T, x, y) for each tile T at x and each edge xy of T
        pts = []
        tiles_at = T.vtiles[x]
        # order tiles around x by angle at x
        import cmath
        tiles_at = sorted(tiles_at, key=lambda t: cmath.phase(tile_center[t] - pos[x]) if t in tile_center else 0)
        corners = []
        for t in tiles_at:
            cyc = T.tiles[t]
            i = cyc.index(x)
            for y in (cyc[i - 1], cyc[(i + 1) % len(cyc)]):
                corners.append(tri(t, x, y))
        corners = sorted(set(corners), key=lambda w: cmath.phase(w - pos[x]))
        return corners

    def white_tile(t):
        cyc = T.tiles[t]
        n = len(cyc)
        return [tri(t, cyc[i], cyc[(i + 1) % n]) for i in range(n)]

    VA = T.vertices_of(A)
    shown_v = set(x for t in range(len(T.tiles)) if T.layer[t] <= 2 for x in T.tiles[t])
    for t in range(len(T.tiles)):
        if T.layer[t] > 2:
            continue
        face = LIGHT
        if t in A:
            face = "white"
        if t == C:
            face = PINK
        draw_tile(ax, white_tile(t), face, lw=0.4)
    for x in shown_v:
        if len(T.vtiles[x]) < T.q or any(T.layer[t] > 3 for t in T.vtiles[x]):
            continue
        draw_tile(ax, gray_tile(x), GRAY if x in VA else LIGHT, lw=0.4)
    ax.text(tile_center[C].real, tile_center[C].imag, "$W_C$", ha="center", va="center", fontsize=11, zorder=6)

    for ax in axes:
        ax.add_patch(Circle((0, 0), 1, fc=LIGHT, ec="#777777", lw=0.6, zorder=0))
        ax.set_xlim(-1.01, 1.01)
        ax.set_ylim(-1.01, 1.01)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "chord_counterexample.pdf")
