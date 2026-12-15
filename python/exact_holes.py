"""Does a {p,q}-polyform with n tiles and exactly h one-tile holes exist inside A(K-1)?

Integer program (HiGHS via scipy):
  x_t = 1  tile t in the polyform A,   y_t = 1  tile t is a hole,  w_t = 1 - x_t - y_t;
  a hole has all its edge-neighbours in A (so holes are pairwise non-adjacent);
  A is connected (flow from a fixed neighbour of tile 0);
  every other complementary tile reaches the outer layer through complementary
  tiles (flow from the outside), so the holes are exactly the y-tiles.
For q = 3 complementary tiles that touch also share an edge, so edge-connectivity
of the complement is the right notion.  Tile 0 is a hole without loss of generality.
With minimize=True the program returns the fewest tiles instead.

This is the computer search of Section 5.1 (the "search" row of Table 3): for each h,
the minimum number of tiles of a {2k,3}-polyform with exactly h holes, all of them
single tiles, among the polyforms contained in A_{2k,3}(4) (A_{8,3}(5) for
6 <= h <= 10) with a hole at the central tile.  The minimum equals V_min^{2k,k}(h),
the number of tiles of the punctured spiral of Theorem 1.8, in every case.
Restricting to single-tile holes loses nothing for these h: a polyform with
V_min^{2k,k}(h) - 1 tiles and h holes has slack (p+2)(M3(n,h) - h) at most 2 < p - 2,
so all its holes are single tiles (Section 5.1; see q3_bounds.py); the command below
prints that slack (a negative slack means that Theorem 5.6 alone already excludes
such a polyform).  The same search gives the {7,3} column of Table 1.

Usage:  python3 exact_holes.py                     every case of Table 3, then the {7,3} column of Table 1
        python3 exact_holes.py P LAYERS H [H ...]   one region and chosen numbers of holes

For each H, prints the minimum number of tiles of a {P,3}-polyform contained in
A_{P,3}(LAYERS) with exactly H holes, all single tiles, one of them the central
tile; the holes of the optimal polyform are recounted from scratch with tess.py.
Without arguments it runs, in this order:
  Table 3:                P, LAYERS = 8, 4 (H = 1..5);  8, 5 (H = 6..10);
                          10, 4 (H = 1..7);  12, 4 (H = 1..7)
  Table 1, {7,3} column:  P, LAYERS = 7, 4 (H = 1..5)
"""
import sys

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix


def exists(T, n, h, time_limit=600, region_layers=None, minimize=False):
    K = T.K
    inner = [t for t in range(len(T.tiles)) if T.layer[t] <= (region_layers or K - 1)]
    inner_set = set(inner)
    outer = [t for t in range(len(T.tiles)) if t not in inner_set]
    tiles = inner + outer
    idx = {t: i for i, t in enumerate(tiles)}
    nT = len(tiles)
    arcs = [(s, t) for s in tiles for t in T.adj[s] if t in idx]
    nA = len(arcs)
    # variable layout: x[nT], y[nT], f[nA] (A-connectivity), g[nA] (complement flow), gs[len(outer)]
    ox, oy, of, og = 0, nT, 2 * nT, 2 * nT + nA
    ogs = 2 * nT + 2 * nA
    nO = len(outer)
    nv = ogs + nO
    M = nT
    c = np.zeros(nv)
    integ = np.zeros(nv)
    integ[ox:ox + 2 * nT] = 1
    lb = np.zeros(nv)
    ub = np.full(nv, float(M))
    ub[ox:ox + 2 * nT] = 1
    for t in outer:                         # outer layer: always outside the polyform
        ub[ox + idx[t]] = 0
        ub[oy + idx[t]] = 0
    for t in inner:
        if T.layer[t] == (region_layers or K - 1):
            ub[oy + idx[t]] = 0             # a hole needs all its neighbours inside
    lb[oy + idx[0]] = 1                     # tile 0 is a hole
    root = min(T.adj[0])
    lb[ox + idx[root]] = 1
    ri, ci, vals, lo, hi = [], [], [], [], []
    r = 0

    def add(coeffs, l, u):
        nonlocal r
        for j, a in coeffs:
            ri.append(r)
            ci.append(j)
            vals.append(a)
        lo.append(l)
        hi.append(u)
        r += 1
    if minimize:
        c[ox:ox + nT] = 1
    else:
        add([(ox + i, 1) for i in range(nT)], n, n)
    add([(oy + i, 1) for i in range(nT)], h, h)
    for t in tiles:
        i = idx[t]
        add([(ox + i, 1), (oy + i, 1)], -np.inf, 1)
        for u in T.adj[t]:
            if u in idx:
                add([(oy + i, 1), (ox + idx[u], -1)], -np.inf, 0)
    outer_pos = {t: k for k, t in enumerate(outer)}
    out_a = {t: [] for t in tiles}
    in_a = {t: [] for t in tiles}
    for a, (s, t) in enumerate(arcs):
        out_a[s].append(a)
        in_a[t].append(a)
    # A-connectivity flow: root sends one unit to every other tile of A
    for t in tiles:
        i = idx[t]
        if t == root:
            co = [(of + a, 1) for a in out_a[t]] + [(of + a, -1) for a in in_a[t]]
            co += [(ox + idx[u], -1) for u in tiles if u != root]
            add(co, 0, 0)
        else:
            add([(of + a, 1) for a in in_a[t]] + [(of + a, -1) for a in out_a[t]] + [(ox + i, -1)], 0, 0)
    for a, (s, t) in enumerate(arcs):
        add([(of + a, 1), (ox + idx[s], -M)], -np.inf, 0)
        add([(of + a, 1), (ox + idx[t], -M)], -np.inf, 0)
    # complement flow: the outside (gs into outer tiles) feeds one unit to every complementary tile
    for t in tiles:
        i = idx[t]
        co = [(og + a, 1) for a in in_a[t]] + [(og + a, -1) for a in out_a[t]]
        if t in outer_pos:
            co.append((ogs + outer_pos[t], 1))
        # inflow - outflow = w_t = 1 - x_t - y_t
        co += [(ox + i, 1), (oy + i, 1)]
        add(co, 1, 1)
    for a, (s, t) in enumerate(arcs):
        # flow only between complementary tiles: g_st <= M w_s, g_st <= M w_t
        add([(og + a, 1), (ox + idx[s], M), (oy + idx[s], M)], -np.inf, M)
        add([(og + a, 1), (ox + idx[t], M), (oy + idx[t], M)], -np.inf, M)
    A = coo_matrix((vals, (ri, ci)), shape=(r, nv)).tocsr()
    res = milp(c, constraints=LinearConstraint(A, lo, hi), integrality=integ, bounds=Bounds(lb, ub),
               options={"time_limit": time_limit, "disp": False})
    if res.status == 0:
        X = [tiles[i] for i in range(nT) if res.x[ox + i] > 0.5]
        Y = [tiles[i] for i in range(nT) if res.x[oy + i] > 0.5]
        return True, X, Y, res
    return (False if res.status == 2 else None), None, None, res


PAPER_CASES = [(8, 4, range(1, 6)), (8, 5, range(6, 11)), (10, 4, range(1, 8)), (12, 4, range(1, 8)),
               (7, 4, range(1, 6))]


def main(argv):
    if not argv:
        cases = PAPER_CASES
    elif len(argv) >= 3:
        cases = [(int(argv[0]), int(argv[1]), [int(a) for a in argv[2:]])]
    else:
        print(__doc__)
        return 2
    failed = False
    for p, layers, hs in cases:
        failed = search(p, layers, list(hs)) or failed
    return 1 if failed else 0


def search(p, layers, hs):
    """Prints the minimum for each h in hs; returns True if a check fails."""
    from tess import Tessellation
    from q3_bounds import pmin_table
    T = Tessellation(p, 3, layers + 1)          # layer LAYERS+1 lies outside the region
    print("{%d,3}: polyforms inside A(%d) (%d tiles) with h single-tile holes, one at the central tile"
          % (p, layers, T.layer_count[layers]), flush=True)
    if p % 2 == 0:
        k = p // 2
        Pk = pmin_table(p, k, max(hs) + 1)
        vmin = {h: (Pk[h] + (p - 2) * h) // 2 + 1 for h in hs}
        P3 = pmin_table(p, 3, max(vmin[h] + h for h in hs))
    failed = False
    for h in hs:
        found, X, Y, res = exists(T, None, h, minimize=True)
        if not found:
            print("  h=%d: %s" % (h, "no such polyform in the region" if found is False
                                  else "no optimum within the time limit (%s)" % res.message))
            failed = True
            continue
        holes = T.holes(X)
        assert len(holes) == h and all(len(H) == 1 for H in holes), "hole recount disagrees"
        line = "  h=%d: minimum %d tiles" % (h, len(X))
        if p % 2 == 0:
            n = vmin[h] - 1
            slack = (p - 2) * n + 2 - P3[n + h] - (p + 2) * h
            line += ";  V_min^{%d,%d}(h) = %d (%s);  slack with V_min(h)-1 tiles: %d" % (
                p, k, vmin[h], "equal" if len(X) == vmin[h] else "DIFFERENT", slack)
            failed = failed or len(X) != vmin[h] or slack >= p - 2
        print(line, flush=True)
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
