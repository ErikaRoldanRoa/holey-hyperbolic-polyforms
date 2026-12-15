"""The fewest tiles of a {p,q}-polyform with exactly h holes, inside a region: an exact integer program.

For a region A_{p,q}(K) (the complete K-layered polyform of Definition 3.1, centred at
tile 0), the program computes the minimum number of tiles of a polyform with exactly h
holes among the polyforms that contain the central tile and lie inside A_{p,q}(K), and
proves that it is the minimum (integer programming with HiGHS, through scipy).  Every
polyform it returns is checked again from its list of tiles alone, with tess.py: it is
edge-connected, and a flood fill of its complement finds exactly h holes.

The method.  A polyform A is a set of tiles whose interior is connected, that is, its
dual graph is connected.  Viewed as a closed subset of the plane, A is a finite
connected 2-complex (its tiles, and their edges and vertices), and by Alexander duality
its first Betti number is its number of holes, the number of bounded components of the
complement.  Since A is connected and planar,

    1 - h(A) = chi(A) = V(A) - E(A) + |A|,

where V(A) and E(A) count the vertices and edges of the tiles of A.  The program writes
chi(A) as a sum of local terms, one for each vertex v of the region: if k of the q tiles
at v belong to A, forming r maximal runs in the cyclic order around v (r = 0 when k = q),
then v lies on k + r edges of A (k when k = q), so assigning to v the share 1 of itself,
1/2 of each of its edges and 1/p of each of its tiles gives

    chi(A) = sum over v of  [k >= 1] - (k + r)/2 + k/p   ( = -phi_v ).

For each vertex v and each set S of tiles at v, a variable lambda(v,S) says that the
tiles of A at v are exactly S.  With x_t = 1 when the tile t is in A and u_e = 1 when
both tiles of the edge e are in A, the constraints are

    sum_S lambda(v,S) = 1,   sum_{S contains t} lambda(v,S) = x_t,
    sum_{S contains a and b} lambda(v,S) = u_e  (a, b consecutive at v, sharing the edge e),
    sum over v and S of  2p * phi(S) * lambda(v,S) = 2p (h - 1),     x_0 = 1,

and a single-commodity flow from tile 0 that delivers one unit to every other tile of A
along edges with u_e = 1, so that the dual graph of A is connected.  The objective is
the number of tiles, sum x_t.  When x is integral, each lambda(v, .) is the indicator of
the actual set of tiles at v, so the constraint on phi says exactly h(A) = h, and the
optimum is the minimum over the polyforms described above.  The variables lambda make
the linear relaxation strong enough for HiGHS to prove optimality within minutes in
regions of several hundred tiles.

Usage:
  python3 exact_g.py P Q H [-K LAYERS] [--time-limit SECONDS] [--save FILE]
        one cell: the minimum for {P,Q} and H holes inside A_{P,Q}(LAYERS)
        (default LAYERS: the region used for Table 1, see REGIONS)
  python3 exact_g.py --table1 [--time-limit SECONDS] [--data DIR]
        every cell of Table 1 (h = 1..5 in eight tessellations), a summary table, and
        one file per cell with its optimal polyform in DIR (default: data/)
  python3 exact_g.py --beyond [--time-limit SECONDS] [--data DIR]
        the cells with 6 <= h <= 8 listed in BEYOND, in the regions BEYOND_REGIONS
  python3 exact_g.py P Q H [-K LAYERS] --larger-holes
        after the minimum n: is there a polyform in the same region with at most n tiles
        and H holes, one of which has two or more tiles?  When there is none, every
        polyform of the region with n tiles and H holes has only single-tile holes
  python3 exact_g.py P Q H [-K LAYERS] --symmetric [--save FILE]
        after the minimum n: a polyform in the same region with n tiles and H holes that is
        invariant under a symmetry of the tessellation fixing the central tile (a rotation or a
        reflection), when there is one; with --save it is the polyform written
  python3 exact_g.py --check FILE [FILE ...]
        re-verify saved polyforms (see load_polyform for the format)
  python3 exact_g.py --selftest
        the local Euler formula against the flood fill of tess.py on random polyforms,
        and h = 1 against Theorem 1.2 in 18 tessellations

The times of the solves are printed on the standard error stream.

Each cell states what was proved: the minimum among the polyforms that contain the
central tile and lie inside A_{p,q}(K), when the solver proves optimality within the
time limit (default 600 s), and otherwise the best polyform found and the solver's
lower bound.  The lower bounds of the paper (table2.py) then certify g_{p,q}(h) when
they meet the minimum found.
"""
import argparse
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix

from tess import Tessellation
import table2

# The region A_{p,q}(K) of each tessellation in --table1, chosen so that every entry is solved to
# optimality within the time limit of 600 s (README, section "Computing g_{p,q}(h) in a region").
REGIONS = {(3, 7): 4, (3, 8): 4, (4, 5): 4, (4, 6): 4, (5, 4): 5, (5, 5): 4, (6, 4): 4, (7, 3): 7}
# The cells of --beyond, 6 <= h <= 8, and their regions.
BEYOND = {(3, 7): (6, 7, 8), (3, 8): (6, 7, 8), (4, 5): (6, 7, 8), (4, 6): (6, 7, 8),
          (5, 4): (6, 7, 8), (5, 5): (6, 7, 8), (6, 4): (6, 7, 8), (7, 3): (6, 7, 8)}
BEYOND_REGIONS = {(3, 7): 4, (3, 8): 4, (4, 5): 4, (4, 6): 4, (5, 4): 5, (5, 5): 4, (6, 4): 4, (7, 3): 6}

FORMAT_VERSION = 1


# ----- the combinatorics around a vertex ----------------------------------------------

def vertex_cycle(T, v):
    """The q tiles at the vertex v in cyclic order, and the edge shared by each tile and the next.

    Two tiles at v are consecutive around v exactly when they share an edge incident to v.
    v must be saturated (q tiles), which holds for every vertex of A(K-1) in a
    Tessellation with K layers.
    """
    ts = T.vtiles[v]
    assert len(ts) == T.q, ("vertex not saturated", v)
    edges_at = {}
    for t in ts:
        cyc = T.tiles[t]
        i = cyc.index(v)
        edges_at[t] = (frozenset((v, cyc[i - 1])), frozenset((v, cyc[(i + 1) % len(cyc)])))
    order, shared = [ts[0]], []
    came_from = None
    while True:
        t = order[-1]
        nxt = None
        for e in edges_at[t]:
            if e == came_from:
                continue
            others = [s for s in T.etiles[e] if s != t]
            assert len(others) == 1
            nxt, via = others[0], e
            break
        shared.append(via)
        if nxt == order[0]:
            break
        order.append(nxt)
        came_from = via
    assert len(order) == T.q and len(set(order)) == T.q
    return order, shared


def runs(members, q):
    """The number of maximal runs of the positions in members among 0..q-1 taken cyclically (0 if all)."""
    if len(members) == q:
        return 0
    return sum(1 for i in members if (i - 1) % q not in members)


def phi2p(p, q, members):
    """2p * phi for a vertex whose tiles in A sit at the positions members: 2p (h(A) - 1) = sum of these."""
    k = len(members)
    if k == 0:
        return 0
    return (p - 2) * k + p * runs(members, q) - 2 * p


# ----- the integer program --------------------------------------------------------------

def build_model(T, K, h, n_max=None, multi_tile_hole=False, symmetry=None):
    """The integer program for {p,q}, h holes, region A(K); T must have at least K+1 layers.

    With multi_tile_hole, the polyform must also have a hole of two or more tiles: a
    variable s_t = [t is not in A and its p edge-neighbours are] counts the holes made
    of a single tile, and at most h - 1 of them are allowed.  With symmetry, a permutation
    of the tiles of A(K) (see symmetries), the polyform must be invariant under it.
    """
    p, q = T.p, T.q
    NR = T.layer_count[K]
    region = range(NR)
    verts = sorted({v for t in region for v in T.tiles[t]})
    inner = sorted({e for t in region for e in T.tile_edges[t]
                    if sum(1 for s in T.etiles[e] if s < NR) == 2}, key=lambda e: tuple(sorted(e)))
    eid = {e: k for k, e in enumerate(inner)}
    nE = len(inner)
    # one variable lambda(v,S) for each vertex v and each set S of positions around v of tiles
    # of the region (tiles outside the region never belong to A)
    vdata = []
    nP = 0
    for v in verts:
        order, shared = vertex_cycle(T, v)
        pos_in = [i for i in range(q) if order[i] < NR]
        pv = []
        for m in range(1 << len(pos_in)):
            members = frozenset(pos_in[j] for j in range(len(pos_in)) if m >> j & 1)
            pv.append(members)
        vdata.append((v, order, shared, nP, pv))
        nP += len(pv)
    # variables: x_t (tiles), u_e (inner edges), lambda(v,S), flows on the two arcs of each inner
    # edge, and with multi_tile_hole the indicators s_t of the single-tile holes
    ox, ou, ol = 0, NR, NR + nE
    of = ol + nP
    single = [t for t in region if t != 0 and len(T.adj[t]) == p and all(s < NR for s in T.adj[t])] \
        if multi_tile_hole else []
    os_ = of + 2 * nE
    nvar = os_ + len(single)
    if n_max is None:
        n_max = NR
    big = max(n_max - 1, 1)
    rows, cols, vals, lo, hi = [], [], [], [], []
    nrow = 0

    def add(coeffs, low, high):
        nonlocal nrow
        for j, a in coeffs:
            rows.append(nrow)
            cols.append(j)
            vals.append(a)
        lo.append(low)
        hi.append(high)
        nrow += 1

    euler = []
    for v, order, shared, first, pv in vdata:
        add([(ol + first + j, 1) for j in range(len(pv))], 1, 1)
        for i in range(q):
            t = order[i]
            if t < NR:
                add([(ol + first + j, 1) for j, S in enumerate(pv) if i in S] + [(ox + t, -1)], 0, 0)
            a, b = order[i], order[(i + 1) % q]
            if a < NR and b < NR:
                k = eid[shared[i]]
                i2 = (i + 1) % q
                add([(ol + first + j, 1) for j, S in enumerate(pv) if i in S and i2 in S] + [(ou + k, -1)], 0, 0)
        for j, S in enumerate(pv):
            coef = phi2p(p, q, S)
            if coef:
                euler.append((ol + first + j, coef))
    add(euler, 2 * p * (h - 1), 2 * p * (h - 1))
    add([(ox + t, 1) for t in region], 1, n_max)
    # connectivity: tile 0 sends one unit of flow to every other tile of A, along shared edges
    arcs = []
    for k, e in enumerate(inner):
        a, b = [s for s in T.etiles[e] if s < NR]
        arcs.append((a, b))
        arcs.append((b, a))
    out_a = [[] for _ in region]
    in_a = [[] for _ in region]
    for j, (s, t) in enumerate(arcs):
        out_a[s].append(j)
        in_a[t].append(j)
    for t in region:
        if t == 0:
            add([(of + j, 1) for j in out_a[t]] + [(of + j, -1) for j in in_a[t]]
                + [(ox + s, -1) for s in region if s != 0], 0, 0)
        else:
            add([(of + j, 1) for j in in_a[t]] + [(of + j, -1) for j in out_a[t]] + [(ox + t, -1)], 0, 0)
    for k in range(nE):
        add([(of + 2 * k, 1), (of + 2 * k + 1, 1), (ou + k, -big)], -np.inf, 0)
    # valid for every connected A containing tile 0: its dual graph has at least |A| - 1 edges,
    # and each tile of A other than tile 0 shares an edge with another tile of A
    add([(ou + k, 1) for k in range(nE)] + [(ox + t, -1) for t in region], -1, np.inf)
    for t in region:
        if t != 0:
            add([(ou + eid[e], 1) for e in T.tile_edges[t] if e in eid] + [(ox + t, -1)], 0, np.inf)
    if multi_tile_hole:
        for j, t in enumerate(single):
            add([(os_ + j, 1), (ox + t, 1)], -np.inf, 1)
            for s in T.adj[t]:
                add([(os_ + j, 1), (ox + s, -1)], -np.inf, 0)
            add([(os_ + j, 1), (ox + t, 1)] + [(ox + s, -1) for s in T.adj[t]], 1 - p, np.inf)
        add([(os_ + j, 1) for j in range(len(single))], -np.inf, h - 1)
    if symmetry is not None:
        for t in region:
            if symmetry[t] > t:
                add([(ox + t, 1), (ox + symmetry[t], -1)], 0, 0)
    c = np.zeros(nvar)
    c[ox:ox + NR] = 1
    integrality = np.zeros(nvar)
    integrality[ox:ox + NR] = 1
    lb = np.zeros(nvar)
    ub = np.ones(nvar)
    ub[of:os_] = big
    lb[ox + 0] = 1
    A = coo_matrix((vals, (rows, cols)), shape=(nrow, nvar)).tocsr()
    return dict(c=c, A=A, lo=np.array(lo, dtype=float), hi=np.array(hi, dtype=float),
                integrality=integrality, lb=lb, ub=ub, NR=NR, ox=ox, nvar=nvar, nrow=nrow)


def solve_cell(p, q, h, K, time_limit=600.0, n_max=None, multi_tile_hole=False, symmetry=None):
    """Minimum number of tiles of a {p,q}-polyform with h holes containing tile 0 inside A_{p,q}(K).

    Returns a dict: status ('optimal', 'time limit', 'infeasible'), tiles (the best
    polyform found, or None), n, bound (a proved lower bound within the region), seconds.
    """
    T = Tessellation(p, q, K + 1)
    t0 = time.time()
    m = build_model(T, K, h, n_max, multi_tile_hole, None if symmetry is None else symmetry(T))
    res = milp(m["c"], constraints=LinearConstraint(m["A"], m["lo"], m["hi"]),
               integrality=m["integrality"], bounds=Bounds(m["lb"], m["ub"]),
               options={"time_limit": time_limit, "disp": False, "mip_rel_gap": 0.0})
    seconds = time.time() - t0
    out = dict(p=p, q=q, h=h, K=K, region_tiles=m["NR"], seconds=seconds, T=T,
               variables=m["nvar"], constraints=m["nrow"])
    if res.status == 2:
        out.update(status="infeasible", tiles=None, n=None, bound=math.inf)
        return out
    tiles = None
    if res.x is not None:
        tiles = sorted(t for t in range(m["NR"]) if res.x[m["ox"] + t] > 0.5)
    bound = getattr(res, "mip_dual_bound", None)
    if res.status == 0:
        status = "optimal"
        bound = len(tiles)
    else:
        status = "time limit"
        bound = -math.inf if bound is None or not np.isfinite(bound) else math.ceil(bound - 1e-6)
        if tiles is not None and bound >= len(tiles):
            status = "optimal"
    out.update(status=status, tiles=tiles, n=None if tiles is None else len(tiles), bound=bound)
    return out


# ----- independent verification and description --------------------------------------

def verify(T, K, tiles, h):
    """Check, from the tile list alone, that tiles is a polyform in A(K) containing tile 0 with h holes.

    Uses only tess.py: edge-connectivity (Tessellation.is_connected) and the flood fill of
    the complement (Tessellation.holes), in the tessellation T with K+1 layers, whose
    outer layer then lies in the unbounded component.  Returns the list of holes.
    """
    S = set(tiles)
    assert len(S) == len(tiles), "repeated tile"
    assert T.K >= K + 1
    assert 0 in S, "the central tile is missing"
    assert all(0 <= t < len(T.tiles) and T.layer[t] <= K for t in S), "a tile lies outside A(K)"
    assert T.is_connected(S), "not edge-connected"
    holes = T.holes(S)
    assert len(holes) == h, "flood fill finds %d holes, not %d" % (len(holes), h)
    return holes


def describe(T, tiles, holes):
    """Hole sizes, interior vertices, outer perimeter, P_min(n+h), and whether the dual graph is a tree."""
    S = set(tiles)
    n, h = len(S), len(holes)
    filled = S.union(*holes) if holes else S
    p_outer = T.perimeter(filled)
    interior = sum(1 for v in T.vertices_of(S) if all(t in S for t in T.vtiles[v]) and len(T.vtiles[v]) == T.q)
    b = T.interior_edges(S)
    return dict(hole_sizes=sorted((len(H) for H in holes), reverse=True), interior_vertices=interior,
                outer_perimeter=p_outer, pmin_n_plus_h=table2.pmin(T.p, T.q, n + h),
                pmin_filled=table2.pmin(T.p, T.q, len(filled)), dual_edges=b, acyclic=(b == n - 1))


# ----- saved polyforms --------------------------------------------------------------------

def write_polyform(path, p, q, h, K, tiles, info):
    """Write a polyform in the plain-text format read by load_polyform."""
    lines = [
        "# A {%d,%d}-polyform with %s and %d tiles, found by python/exact_g.py." % (p, q, holes_text(h), len(tiles)),
        "# Region: A_{%d,%d}(%d); the polyform contains the central tile 0." % (p, q, K),
        "# %s" % info,
        "# Format (version %d): one 'key value ...' entry per line, '#' starts a comment.  The tiles" % FORMAT_VERSION,
        "# are numbered as in tess.Tessellation(p, q, layers): layer by layer from the central tile 0,",
        "# a numbering that does not depend on the number of layers built.  Load and re-verify with",
        "#   python3 python/exact_g.py --check FILE",
        "format %d" % FORMAT_VERSION,
        "p %d" % p,
        "q %d" % q,
        "holes %d" % h,
        "region %d" % K,
        "n %d" % len(tiles),
        "tiles " + " ".join(str(t) for t in sorted(tiles)),
    ]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


def load_polyform(path):
    """Read a saved polyform and re-verify it from scratch; returns (p, q, h, K, tiles, holes, T).

    The format is plain text, one entry per line, "key value ...", where '#' starts a comment:
        format 1
        p P
        q Q               the tessellation {P,Q}
        holes H           the number of holes
        region K          the polyform lies inside A_{P,Q}(K) and contains its central tile 0
        n N               the number of tiles
        tiles t1 ... tN   the tiles, numbered as in tess.Tessellation(P, Q, layers): layer by
                          layer from the central tile 0, a numbering that does not depend on
                          the number of layers built
    The polyform is checked as in verify, in Tessellation(P, Q, K + 1).
    """
    data = {}
    with open(path) as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if line:
                key, *rest = line.split()
                data[key] = rest
    assert int(data["format"][0]) == FORMAT_VERSION
    p, q, h, K, n = (int(data[k][0]) for k in ("p", "q", "holes", "region", "n"))
    tiles = [int(t) for t in data["tiles"]]
    assert len(tiles) == n, "the tile list does not have n tiles"
    T = Tessellation(p, q, K + 1)
    holes = verify(T, K, tiles, h)
    return p, q, h, K, tiles, holes, T


def data_name(p, q, h):
    return "g_%d_%d_h%d.txt" % (p, q, h)


def holes_text(h):
    return "1 hole" if h == 1 else "%d holes" % h


# ----- checks of the formulation -----------------------------------------------------------

def euler_holes(T, K, tiles):
    """1 + (1/2p) * sum over the vertices of A(K) of 2p * phi: the number of holes of a polyform in A(K)."""
    S = set(tiles)
    NR = T.layer_count[K]
    total = 0
    for v in sorted({v for t in range(NR) for v in T.tiles[t]}):
        order, _ = vertex_cycle(T, v)
        total += phi2p(T.p, T.q, frozenset(i for i in range(T.q) if order[i] in S))
    assert total % (2 * T.p) == 0
    return total // (2 * T.p) + 1


def eroded_polyform(T, K, keep, rng):
    """Delete random tiles from A(K) while the rest stays edge-connected: holes of all shapes appear."""
    S = set(range(T.layer_count[K]))
    order = sorted(S)
    rng.shuffle(order)
    for t in order:
        if len(S) <= keep:
            break
        S.discard(t)
        if not T.is_connected(S):
            S.add(t)
    return S


SELFTEST_TESSELLATIONS = [(3, 7), (3, 8), (4, 5), (4, 6), (5, 4), (5, 5), (6, 4), (7, 3), (8, 3), (4, 8), (3, 9)]
THEOREM12_TESSELLATIONS = [(3, 7), (3, 8), (3, 9), (3, 10), (4, 5), (4, 6), (4, 7), (5, 4), (5, 5), (5, 6),
                           (6, 4), (6, 5), (7, 3), (7, 4), (8, 3), (8, 4), (9, 3), (10, 3)]


def selftest(trials=300, seed=7):
    """The local Euler formula against the flood fill, and h = 1 against Theorem 1.2."""
    import random
    rng = random.Random(seed)
    print("1. The number of holes from the local terms phi_v equals the flood fill of tess.py, on polyforms")
    print("   obtained from A(3) by deleting random tiles while keeping edge-connectivity (seed %d)." % seed)
    for p, q in SELFTEST_TESSELLATIONS:
        T = Tessellation(p, q, 4)
        NR = T.layer_count[3]
        maxh = multi = pinch = 0
        verts = sorted({v for t in range(NR) for v in T.tiles[t]})
        cycles = {v: vertex_cycle(T, v)[0] for v in verts}
        for _ in range(trials):
            A = eroded_polyform(T, 3, rng.randint(max(1, NR // 5), NR), rng)
            holes = T.holes(A)
            assert euler_holes(T, 3, A) == len(holes), "local Euler formula disagrees with the flood fill"
            maxh = max(maxh, len(holes))
            multi += sum(1 for H in holes if len(H) > 1)
            for v in verts:
                m = frozenset(i for i in range(q) if cycles[v][i] in A)
                if 0 < len(m) < q and runs(m, q) >= 2:
                    pinch += 1
        print("   {%d,%d}: %d polyforms, up to %d holes, %d holes of two or more tiles, %d vertices where the"
              " polyform meets itself (two or more runs): all agree" % (p, q, trials, maxh, multi, pinch))
    print("2. h = 1: the fewest tiles of a polyform with one hole, containing the central tile inside A(3),")
    print("   equals g_{p,q}(1) = pq - 2p - q + 3 (Theorem 1.2).")
    for p, q in THEOREM12_TESSELLATIONS:
        r = solve_cell(p, q, 1, 3, time_limit=600)
        assert r["status"] == "optimal"
        verify(r["T"], 3, r["tiles"], 1)
        g1 = p * q - 2 * p - q + 3
        assert r["n"] == g1, (p, q, r["n"], g1)
        print("   {%d,%d}: %d tiles = %d" % (p, q, r["n"], g1), flush=True)
    return 0


# ----- reporting -------------------------------------------------------------------------

def certificate(p, q, h, n):
    """The paper's lower bound for g_{p,q}(h), its source, and whether it equals n."""
    lb, src = table2.lower_bound(p, q, h)
    return lb, src, (n is not None and lb == n)


def table1_value(p, q, h):
    return table2.TABLE1[(p, q)][h - 1] if (p, q) in table2.TABLE1 and h <= 5 else None


def run_cell(p, q, h, K, time_limit, data_dir=None):
    """Solve one cell, re-verify and describe its polyform, print the result, save it in data_dir."""
    r = solve_cell(p, q, h, K, time_limit)
    T = r["T"]
    print("{%d,%d}, h = %d, inside A_{%d,%d}(%d) (%d tiles; %d variables, %d constraints):"
          % (p, q, h, p, q, K, r["region_tiles"], r["variables"], r["constraints"]), flush=True)
    print("  [%.1f s]" % r["seconds"], file=sys.stderr, flush=True)
    r["desc"] = None
    if r["tiles"] is None:
        print("  no polyform with %s in the region%s" % (
            holes_text(h), "" if r["status"] == "infeasible" else " found within the time limit"), flush=True)
        return r
    holes = verify(T, K, r["tiles"], h)
    d = r["desc"] = describe(T, r["tiles"], holes)
    n = r["n"]
    if r["status"] == "optimal":
        print("  minimum %d tiles, proved optimal in the region" % n)
    else:
        print("  %d tiles found, not proved optimal within %.0f s; the solver proved at least %s tiles"
              % (n, time_limit, r["bound"]))
    print("  re-verified from the tile list: edge-connected, %s by flood fill, of sizes %s"
          % (holes_text(h), " ".join(map(str, d["hole_sizes"]))))
    print("  interior vertices %d; outer perimeter %d, P_min(n+h) = P_min(%d) = %d; the dual graph %s"
          % (d["interior_vertices"], d["outer_perimeter"], n + h, d["pmin_n_plus_h"],
             "is a tree" if d["acyclic"] else "has cycles"))
    lb, src, ok = certificate(p, q, h, n)
    line = "  lower bound for g_{%d,%d}(%d) in the paper: %d (%s)" % (p, q, h, lb, src)
    if ok:
        line += ", so g_{%d,%d}(%d) = %d" % (p, q, h, n)
    print(line)
    tab = table1_value(p, q, h)
    if tab is not None:
        print("  Table 1: %d%s" % (tab, "" if tab == n else ("  (the region minimum is smaller)" if n < tab
                                                             else "  (the region minimum is larger)")))
    print("  tiles: " + " ".join(map(str, r["tiles"])), flush=True)
    if data_dir is not None:
        os.makedirs(data_dir, exist_ok=True)
        if r["status"] == "optimal":
            info = ("Proved optimal in the region: no polyform with fewer tiles and %s contains "
                    "tile 0 and lies in A_{%d,%d}(%d)." % (holes_text(h), p, q, K))
        else:
            info = "Not proved optimal: the solver proved at least %s tiles in the region." % r["bound"]
        write_polyform(os.path.join(data_dir, data_name(p, q, h)), p, q, h, K, r["tiles"], info)
    return r


def summary(results):
    print()
    print("Summary.  K: the region A_{p,q}(K), with its number of tiles; min: the fewest tiles of a polyform with")
    print("h holes containing the central tile inside A_{p,q}(K) (opt: proved optimal there); lower bound: the")
    print("paper's lower bound for g_{p,q}(h) (Corollary 2.2, or Theorem 5.6 when q = 3); g: the value of")
    print("g_{p,q}(h) when min equals the lower bound.  For the polyform found: hole sizes, interior vertices,")
    print("outer perimeter p_o against P_min(n+h), and whether its dual graph is a tree.")
    print("%-6s %2s %7s %2s %5s %4s %4s  %-18s %4s  %-16s %4s %5s %10s %5s" % (
        "{p,q}", "h", "Table 1", "K", "tiles", "min", "opt", "lower bound", "g", "holes", "int", "p_o",
        "P_min(n+h)", "tree"))
    for r in results:
        p, q, h, K = r["p"], r["q"], r["h"], r["K"]
        tab = table1_value(p, q, h)
        lb, src, ok = certificate(p, q, h, r["n"])
        d = r["desc"]
        print("%-6s %2d %7s %2d %5d %4s %4s  %-18s %4s  %-16s %4s %5s %10s %5s" % (
            "{%d,%d}" % (p, q), h, tab if tab is not None else "-", K, r["region_tiles"],
            r["n"] if r["n"] is not None else "-", "yes" if r["status"] == "optimal" else "no",
            "%d (%s)" % (lb, "Cor. 2.2" if src.startswith("Corollary") else "Thm 5.6"),
            r["n"] if ok else "-", ",".join(map(str, d["hole_sizes"])) if d else "-",
            d["interior_vertices"] if d else "-", d["outer_perimeter"] if d else "-",
            d["pmin_n_plus_h"] if d else "-", ("yes" if d["acyclic"] else "no") if d else "-"))


def larger_holes(p, q, h, K, n, time_limit):
    """Is there a polyform containing tile 0 inside A(K), with at most n tiles and h holes, one of two or more tiles?"""
    r = solve_cell(p, q, h, K, time_limit, n_max=n, multi_tile_hole=True)
    print("  [%.1f s]" % r["seconds"], file=sys.stderr, flush=True)
    if r["status"] == "infeasible":
        print("  no polyform in the region with at most %d tiles and %s has a hole of two or more tiles"
              % (n, holes_text(h)))
    elif r["tiles"] is not None:
        holes = verify(r["T"], K, r["tiles"], h)
        assert any(len(H) > 1 for H in holes)
        print("  a polyform with %d tiles and holes of sizes %s" % (
            r["n"], " ".join(map(str, sorted((len(H) for H in holes), reverse=True)))))
    else:
        print("  polyforms with at most %d tiles and a hole of two or more tiles: undecided within %.0f s"
              % (n, time_limit))
    return r


def symmetries(T, K):
    """The symmetries of the tessellation that fix the central tile, as permutations of the tiles of A(K).

    Each is determined by the image of the vertex cycle of tile 0 (turned by k positions, and
    reversed for a reflection) and extended across shared edges, tile by tile, combinatorially;
    such a symmetry preserves the layers, so it permutes the tiles of A(K).  Returns a list of
    (name, permutation): the 2p - 1 symmetries other than the identity, except that only the
    rotations by d/p of a turn with d dividing p are kept; reflections first.
    """
    p = T.p
    NR = T.layer_count[K]
    c0 = T.tiles[0]
    out = []
    for flip in (True, False):
        for k in range(p):
            if not flip and (k == 0 or p % k):
                continue      # invariance under the rotation by k/p is invariance under the one by gcd(k,p)/p
            img = [c0[(k - i) % p] if flip else c0[(k + i) % p] for i in range(p)]
            vmap = dict(zip(c0, img))
            tmap = {0: 0}
            queue = [0]
            while queue:
                t = queue.pop()
                cyc = T.tiles[t]
                for i in range(p):
                    a, b = cyc[i], cyc[(i + 1) % p]
                    s = [u for u in T.etiles[frozenset((a, b))] if u != t]
                    if not s or s[0] >= NR or s[0] in tmap:
                        continue
                    s = s[0]
                    s2 = [u for u in T.etiles[frozenset((vmap[a], vmap[b]))] if u != tmap[t]][0]
                    tmap[s] = s2
                    cs, c2 = T.tiles[s], list(T.tiles[s2])
                    if flip:
                        c2.reverse()
                    j, j2 = cs.index(b), c2.index(vmap[b])
                    assert cs[(j + 1) % p] == a and c2[(j2 + 1) % p] == vmap[a]
                    for m in range(p):
                        u, w = cs[(j + m) % p], c2[(j2 + m) % p]
                        assert vmap.setdefault(u, w) == w, "not a symmetry"
                    queue.append(s)
            assert sorted(tmap) == list(range(NR)) and sorted(tmap.values()) == list(range(NR))
            for t in range(NR):
                assert {vmap[v] for v in T.tiles[t]} == set(T.tiles[tmap[t]]), "not a symmetry"
            if flip:
                name = "the reflection in the line through the centre of tile 0 and %s" % (
                    "one of its vertices" if k % 2 == 0 else "the midpoint of one of its edges")
            else:
                name = "the rotation by 1/%d of a turn about the centre of tile 0" % (p // k)
            out.append((name, [tmap[t] for t in range(NR)]))
    return out


def symmetric_polyform(p, q, h, K, n, time_limit):
    """A polyform containing tile 0 inside A(K) with n tiles and h holes, invariant under a symmetry fixing tile 0.

    Tries the symmetries in the order of symmetries(); returns (name, tiles) or (None, None).
    Reflections in conjugate lines give the same answer, so only one line of each kind is tried.
    """
    T = Tessellation(p, q, K + 1)
    tried = set()
    for name, perm in symmetries(T, K):
        if name in tried:
            continue
        tried.add(name)
        r = solve_cell(p, q, h, K, time_limit, n_max=n, symmetry=lambda T_, perm=perm: perm)
        print("  [%.1f s]" % r["seconds"], file=sys.stderr, flush=True)
        if r["tiles"] is not None:
            verify(r["T"], K, r["tiles"], h)
            assert all(perm[t] in set(r["tiles"]) for t in r["tiles"])
            return name, r["tiles"]
    return None, None


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cell", nargs="*", type=int, help="P Q H")
    ap.add_argument("-K", type=int, default=None, help="the region A(K) (default: REGIONS)")
    ap.add_argument("--time-limit", type=float, default=600.0, help="seconds per cell (default 600)")
    ap.add_argument("--save", default=None, help="file for the polyform of one cell")
    ap.add_argument("--table1", action="store_true", help="every cell of Table 1")
    ap.add_argument("--beyond", action="store_true", help="the cells of BEYOND, 6 <= h <= 8")
    ap.add_argument("--larger-holes", action="store_true",
                    help="with P Q H: also look for a polyform with as few tiles and a hole of two or more tiles")
    ap.add_argument("--symmetric", action="store_true",
                    help="with P Q H: also look for a polyform with as few tiles invariant under a symmetry")
    ap.add_argument("--data", default=None, help="directory of the polyform files (default: data/)")
    ap.add_argument("--check", nargs="+", default=None, metavar="FILE", help="re-verify saved polyforms")
    ap.add_argument("--selftest", action="store_true", help="checks of the formulation")
    a = ap.parse_args(argv)
    data_dir = a.data or os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "data")
    if a.selftest:
        return selftest()
    if a.check:
        for path in a.check:
            p, q, h, K, tiles, holes, T = load_polyform(path)
            d = describe(T, tiles, holes)
            print("%s: a {%d,%d}-polyform with %d tiles inside A(%d), containing tile 0, edge-connected, with %s "
                  "(sizes %s): verified" % (os.path.basename(path), p, q, len(tiles), K, holes_text(h),
                                            " ".join(map(str, d["hole_sizes"]))))
        return 0
    table1_cells = [(p, q, h) for (p, q) in table2.TABLE1 for h in range(1, 6)]
    if a.table1 or a.beyond:
        cells = [(p, q, h, REGIONS[(p, q)]) for p, q, h in table1_cells] if a.table1 else []
        if a.beyond:
            cells += [(p, q, h, BEYOND_REGIONS[(p, q)]) for (p, q), hs in BEYOND.items() for h in hs]
        results = [run_cell(p, q, h, K, a.time_limit, data_dir) for p, q, h, K in cells]
        summary(results)
        return 0
    if len(a.cell) != 3:
        ap.print_help()
        return 2
    p, q, h = a.cell
    K = a.K if a.K is not None else REGIONS.get((p, q), 3)
    r = run_cell(p, q, h, K, a.time_limit)
    tiles, info = r["tiles"], "Status: %s." % r["status"]
    if a.symmetric and r["status"] == "optimal":
        name, sym = symmetric_polyform(p, q, h, K, r["n"], a.time_limit)
        if sym is None:
            print("  no polyform of the region with %d tiles and %s is invariant under a symmetry fixing tile 0"
                  % (r["n"], holes_text(h)))
        else:
            holes = verify(r["T"], K, sym, h)
            d = describe(r["T"], sym, holes)
            print("  a polyform with %d tiles invariant under %s: holes of sizes %s, outer perimeter %d,"
                  " the dual graph %s" % (len(sym), name, " ".join(map(str, d["hole_sizes"])), d["outer_perimeter"],
                                          "is a tree" if d["acyclic"] else "has cycles"))
            print("  tiles: " + " ".join(map(str, sym)), flush=True)
            tiles = sym
            info = ("Proved optimal in the region (no polyform with fewer tiles and %s contains tile 0 and lies "
                    "in A_{%d,%d}(%d)); invariant under %s." % (holes_text(h), p, q, K, name))
    if a.save and tiles is not None:
        write_polyform(a.save, p, q, h, K, tiles, info)
    if a.larger_holes and r["status"] == "optimal":
        larger_holes(p, q, h, K, r["n"], a.time_limit)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
