"""Draws saved polyforms of exact_g.py, and recounts their holes from the geometry.

Each polyform (a file written by exact_g.py, see load_polyform there) is drawn in the
Poincare disk (geometry.py), moved by an isometry so that it is centred: its tiles in
gray, its holes in red, the other tiles of the region in light gray; the title gives the
lower bound of the paper (table2.py), and g_{p,q}(h) when the number of tiles meets it.

Before drawing, the holes are counted a second time, by a method independent of the
flood fill of tess.py.  In the Klein model the tiles are convex Euclidean polygons; the
boundary edges of the polyform are oriented with the polyform on their left and joined
into closed curves: at each vertex, a curve arriving along a boundary edge leaves along
the next boundary edge counterclockwise around the vertex, turning across tiles outside
the polyform.  The outer boundary is one such curve, run counterclockwise, and each hole
is bounded by one curve, run clockwise, so the number of holes is the number of curves
with negative signed area.

Usage:  python3 fig_exact.py OUTPUT.pdf [FILE ...]
        without FILE: the polyforms of data/ for the eleven entries of Table 1 found by exact_g.py,
        which have fewer tiles than in the first arXiv version (table2.FOUND_BY_EXACT_G)
"""
import cmath
import math
import os
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle

from geometry import embed, polygon_path, center
from exact_g import load_polyform, data_name
import table2

GRAY = "#9a9a9a"
LIGHT = "#ececec"
EDGE = "#3a3a3a"
RED = "#e05a47"


def klein(z):
    return 2 * z / (1 + abs(z) ** 2)


def signed_area(points):
    return 0.5 * sum((a.real * b.imag - b.real * a.imag) for a, b in zip(points, points[1:] + points[:1]))


def geometric_holes(T, pos, tiles):
    """Holes counted from the boundary curves of the polyform in the Klein model (see the docstring)."""
    S = set(tiles)
    kp = {}
    out_edges = defaultdict(list)
    for t in S:
        cyc = list(T.tiles[t])
        pts = [klein(pos[v]) for v in cyc]
        for v, z in zip(cyc, pts):
            kp[v] = z
        if signed_area(pts) < 0:
            cyc.reverse()
        for i in range(len(cyc)):
            a, b = cyc[i], cyc[(i + 1) % len(cyc)]
            if sum(1 for u in T.etiles[frozenset((a, b))] if u in S) == 1:
                out_edges[a].append(b)

    def angle(v, w):
        return cmath.phase(kp[w] - kp[v])

    nxt = {}
    for u, ws in out_edges.items():
        for v in ws:
            back = angle(v, u)
            nxt[(u, v)] = min(out_edges[v], key=lambda w: (angle(v, w) - back) % (2 * math.pi) or 2 * math.pi)
    used = set()
    areas = []
    for e in nxt:
        if e in used:
            continue
        cycle = []
        while e not in used:
            used.add(e)
            cycle.append(kp[e[0]])
            e = (e[1], nxt[e])
        areas.append(signed_area(cycle))
    assert all(abs(a) > 1e-12 for a in areas)
    positive = sum(1 for a in areas if a > 0)
    assert positive == 1, "the outer boundary is not a single counterclockwise curve"
    return sum(1 for a in areas if a < 0)


def recentred(T, pos, tiles):
    """The positions moved by the isometry of the disk that takes the centre of the polyform to 0."""
    c = center([center([pos[v] for v in T.tiles[t]]) for t in tiles])
    return {v: (z - c) / (1 - c.conjugate() * z) for v, z in pos.items()}


def draw(ax, T, pos, tiles, holes, layers):
    """The tiles of layers <= layers, leaving out those too close to the circle at infinity to be seen."""
    hole_tiles = set().union(*holes) if holes else set()
    S = set(tiles)
    for t in range(len(T.tiles)):
        if T.layer[t] > layers or (t not in S and max(abs(pos[v]) for v in T.tiles[t]) > 0.995):
            continue
        face = GRAY if t in S else (RED if t in hole_tiles else LIGHT)
        pts = polygon_path([pos[v] for v in T.tiles[t]], 10)
        ax.add_patch(Polygon([(w.real, w.imag) for w in pts], closed=True, fc=face, ec=EDGE,
                             lw=0.35 if t not in S else 0.5, zorder=2 if t in S else 1))
    ax.add_patch(Circle((0, 0), 1, fc="white", ec="#777777", lw=0.6, zorder=0))
    ax.set_xlim(-1.01, 1.01)
    ax.set_ylim(-1.01, 1.01)
    ax.set_aspect("equal")
    ax.axis("off")


def main(out, paths):
    n = len(paths)
    cols = min(n, 3)
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(3.3 * cols, 3.6 * rows), squeeze=False)
    for k, path in enumerate(paths):
        p, q, h, K, tiles, holes, T = load_polyform(path)
        pos, worst = embed(T)
        assert worst < 1e-8, "the tessellation does not close up geometrically"
        hg = geometric_holes(T, pos, tiles)
        assert hg == h, "geometric count %d differs from %d" % (hg, h)
        print("%s: {%d,%d}, %d tiles; holes: %d by the flood fill of tess.py, %d from the boundary curves"
              % (os.path.basename(path), p, q, len(tiles), len(holes), hg))
        ax = axes[k // cols][k % cols]
        layers = min(K + 1, max(T.layer[t] for t in tiles) + 2)
        draw(ax, T, recentred(T, pos, tiles), tiles, holes, layers)
        title = "$\\{%d,%d\\}$, $h=%d$: %d tiles" % (p, q, h, len(tiles))
        if (p, q, h) in table2.FOUND_BY_EXACT_G:
            title += " (first version: %d)" % table2.TABLE1_FIRST_VERSION[(p, q)][h - 1]
        lb = table2.lower_bound(p, q, h)[0]
        if lb == len(tiles):
            title += "\nlower bound %d: $g_{%d,%d}(%d) = %d$" % (lb, p, q, h, len(tiles))
        else:
            title += "\nlower bound %d" % lb
        ax.set_title(title, fontsize=9)
    for k in range(n, rows * cols):
        axes[k // cols][k % cols].axis("off")
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    print("wrote", out)


def improved_entries(data_dir):
    """The saved polyforms of the entries of Table 1 found by exact_g.py, in the order of Table 1."""
    return [os.path.join(data_dir, data_name(p, q, h)) for p, q, h in table2.FOUND_BY_EXACT_G]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    files = sys.argv[2:] or improved_entries(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                          os.pardir, "data"))
    main(sys.argv[1], files)
