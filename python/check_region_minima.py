"""The region minima of exact_g.py, recomputed by a second implementation with a second solver.

For a tessellation {p,q}, a number of holes h, a region A_{p,q}(K) and the number n of tiles
found by exact_g.py, the script minimizes with CP-SAT (OR-Tools) the number of tiles over the
polyforms with h holes that contain the central tile, lie inside A_{p,q}(K) and have at most n
tiles.  The minimum of exact_g.py is confirmed when CP-SAT proves that this minimum is n.  No
polyform at all has fewer tiles than the lower bound L for g_{p,q}(h) of the paper (Corollary 2.2,
or Theorem 5.6 when q = 3, computed by table2.py), so when n = L the search stops at the first
polyform with n tiles, which is then a minimum.  Every polyform found is checked with the flood
fill of tess.py.  The script shares with exact_g.py only the tessellation of tess.py; the model
is written independently:

  - the cyclic order of the q tiles at a vertex comes from the geometry (geometry.embed): it is
    the order of the directions of the geodesics from the vertex to the centres of its tiles,
    measured in the Klein model, where geodesics are straight; consecutive tiles are then
    checked to share an edge at the vertex;
  - the Euler characteristic of A is written twice.  Locally, as the sum over the vertices v
    of the region of chi_v(S) = [S is not empty] - e_v(S)/2 + |S|/p, where S is the set of
    tiles of A at v and e_v(S) is the number of edges at v with a tile of S on at least one
    side, counted edge by edge; one Boolean variable for each vertex v and each set S of tiles
    of the region at v, exactly one of them true at each vertex, gives chi_v.  Globally, as
    V(A) - E(A) + |A|, with one Boolean variable for each vertex and each edge of the region,
    true when it belongs to a tile of A.  Both are set equal to 1 - h;
  - connectivity: an integer flow from the central tile, along edges shared by two tiles of A,
    delivers one unit to every other tile of A; two valid inequalities (the dual graph of A has
    at least |A| - 1 edges, and every tile of A shares an edge with another one) help the solver.

Every variable and every coefficient is an integer.  CP-SAT is a solver of a different kind from
HiGHS (constraint programming with clause learning, on integer variables), so the two computations
of each minimum are independent.

Usage:
  python3 check_region_minima.py P Q H K N [--time-limit SECONDS] [--workers W]
        the cell {P,Q}, H holes, region A_{P,Q}(K), with N tiles found by exact_g.py
  python3 check_region_minima.py --table1 | --beyond [--time-limit SECONDS] [--workers W]
        every cell of exact_g.py --table1 (h <= 5) or --beyond (6 <= h <= 8), with K and N read
        from the files of data/

One line for each cell goes to the standard output, the time of its solve to the standard error
stream.  Needs OR-Tools (pip install ortools).
"""
import argparse
import math
import os
import sys
import time

from ortools.sat.python import cp_model

from tess import Tessellation
from geometry import embed, center
from exact_g import REGIONS, BEYOND, data_name, load_polyform
import table2


def klein(z):
    return 2 * z / (1 + abs(z) ** 2)


def vertex_cycles(T, pos, region_vertices):
    """For each vertex, its q tiles in cyclic order (by angle), and the edge between consecutive tiles."""
    cen = {}
    cycles = {}
    for v in region_vertices:
        ts = T.vtiles[v]
        assert len(ts) == T.q, "a vertex of the region is not surrounded in the tessellation"
        kv = klein(pos[v])
        for t in ts:
            if t not in cen:
                cen[t] = klein(center([pos[u] for u in T.tiles[t]]))
        order = sorted(ts, key=lambda t: math.atan2((cen[t] - kv).imag, (cen[t] - kv).real))
        shared = []
        for i in range(T.q):
            a, b = order[i], order[(i + 1) % T.q]
            common = [e for e in T.tile_edges[a] if v in e and sorted(T.etiles[e]) == sorted((a, b))]
            assert len(common) == 1, "consecutive tiles around a vertex do not share an edge there"
            shared.append(common[0])
        cycles[v] = (order, shared)
    return cycles


def build(T, pos, K, h, n_max):
    p, q = T.p, T.q
    NR = T.layer_count[K]
    region = range(NR)
    m = cp_model.CpModel()
    x = [m.NewBoolVar("x%d" % t) for t in region]
    m.Add(x[0] == 1)
    verts = sorted({v for t in region for v in T.tiles[t]})
    edges = sorted({e for t in region for e in T.tile_edges[t]}, key=lambda e: tuple(sorted(e)))
    inner = [e for e in edges if sum(1 for s in T.etiles[e] if s < NR) == 2]
    u = {e: m.NewBoolVar("") for e in inner}
    cycles = vertex_cycles(T, pos, verts)
    local = []
    for v in verts:
        order, shared = cycles[v]
        pos_in = [i for i in range(q) if order[i] < NR]
        lam = {}
        for mask in range(1 << len(pos_in)):
            S = frozenset(pos_in[j] for j in range(len(pos_in)) if mask >> j & 1)
            lam[S] = m.NewBoolVar("")
        m.AddExactlyOne(lam.values())
        for i in pos_in:
            m.Add(sum(var for S, var in lam.items() if i in S) == x[order[i]])
        for i in range(q):
            if shared[i] in u:
                j = (i + 1) % q
                m.Add(sum(var for S, var in lam.items() if i in S and j in S) == u[shared[i]])
        for S, var in lam.items():
            if S:
                e_v = sum(1 for i in range(q) if i in S or (i + 1) % q in S)
                coef = 2 * p - p * e_v + 2 * len(S)          # 2p * chi_v(S)
                if coef:
                    local.append((coef, var))
    m.Add(sum(c * var for c, var in local) == 2 * p * (1 - h))
    yv = []
    for v in verts:
        y = m.NewBoolVar("")
        ts = [t for t in T.vtiles[v] if t < NR]
        for t in ts:
            m.AddImplication(x[t], y)
        m.AddBoolOr([x[t] for t in ts]).OnlyEnforceIf(y)
        yv.append(y)
    we = []
    for e in edges:
        w = m.NewBoolVar("")
        ts = [t for t in T.etiles[e] if t < NR]
        for t in ts:
            m.AddImplication(x[t], w)
        m.AddBoolOr([x[t] for t in ts]).OnlyEnforceIf(w)
        we.append(w)
    m.Add(sum(yv) - sum(we) + sum(x) == 1 - h)
    m.Add(sum(x) <= n_max)
    big = max(n_max - 1, 1)
    out_f = [[] for _ in region]
    in_f = [[] for _ in region]
    for e in inner:
        a, b = [t for t in T.etiles[e] if t < NR]
        for s, t in ((a, b), (b, a)):
            f = m.NewIntVar(0, big, "")
            m.Add(f <= big * u[e])
            out_f[s].append(f)
            in_f[t].append(f)
    m.Add(sum(out_f[0]) - sum(in_f[0]) == sum(x) - 1)
    for t in region:
        if t != 0:
            m.Add(sum(in_f[t]) - sum(out_f[t]) == x[t])
    # valid for every connected A with at least two tiles: its dual graph has at least |A| - 1 edges,
    # and every tile of A shares an edge with another tile of A
    m.Add(sum(u.values()) >= sum(x) - 1)
    for t in region:
        if t != 0:
            m.Add(sum(u[e] for e in T.tile_edges[t] if e in u) >= x[t])
    return m, x, NR


class StopAt(cp_model.CpSolverSolutionCallback):
    """Stops the search at the first polyform with at most `tiles` tiles."""

    def __init__(self, tiles):
        super().__init__()
        self.tiles = tiles

    def on_solution_callback(self):
        if self.ObjectiveValue() <= self.tiles:
            self.StopSearch()


def solve(T, pos, K, h, n, low, time_limit, workers):
    """Minimizes |A| over the polyforms A of the region with h holes and at most n tiles.

    No polyform has fewer than `low` tiles, so the search stops at the first one with `low` tiles."""
    m, x, NR = build(T, pos, K, h, n)
    m.Minimize(sum(x))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = workers
    t0 = time.time()
    status = s.Solve(m, StopAt(low))
    seconds = time.time() - t0
    tiles = None
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        tiles = [t for t in range(NR) if s.Value(x[t])]
    return status, tiles, s.BestObjectiveBound(), seconds


def check_cell(p, q, h, K, n, time_limit, workers):
    """Prints one line: the minimum of the region, proved by CP-SAT or by the paper's lower bound."""
    T = Tessellation(p, q, K + 1)
    pos, worst = embed(T)
    assert worst < 1e-8, "the tessellation does not close up geometrically"
    low, source = table2.lower_bound(p, q, h)
    assert low <= n, "fewer tiles than the paper's lower bound"
    status, tiles, bound, seconds = solve(T, pos, K, h, n, low, time_limit, workers)
    print("  [%.0f s]" % seconds, file=sys.stderr, flush=True)
    ok = False
    if tiles is None:
        verdict = "no polyform with at most %d tiles found (%s)" % (
            n, "there is none" if status == cp_model.INFEASIBLE else "time limit")
    else:
        holes = T.holes(tiles)
        assert T.is_connected(tiles) and 0 in tiles and len(holes) == h, "the polyform found is wrong"
        k = len(tiles)
        found = "%d tiles, holes of sizes %s (flood fill)" % (
            k, " ".join(map(str, sorted((len(H) for H in holes), reverse=True))))
        if k < n:
            verdict = "%s; FEWER THAN %d" % (found, n)
        elif status == cp_model.OPTIMAL:
            verdict, ok = "%s; fewer: none (proved)" % found, True
        elif k == low:
            verdict, ok = "%s; fewer: none (%s)" % (found, source), True
        else:
            verdict = "%s; fewer: undecided within %.0f s (bound %d)" % (
                found, time_limit, math.ceil(bound - 1e-9))
    print("{%d,%d}, h = %d, A(%d) (%d tiles): %s  %s"
          % (p, q, h, K, T.layer_count[K], verdict, "confirmed" if ok else "NOT CONFIRMED"), flush=True)
    return ok


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cell", nargs="*", type=int, help="P Q H K N")
    ap.add_argument("--table1", action="store_true")
    ap.add_argument("--beyond", action="store_true")
    ap.add_argument("--time-limit", type=float, default=1800.0)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args(argv)
    if a.table1 or a.beyond:
        data = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "data")
        cells = []
        if a.table1:
            cells += [(p, q, h) for (p, q) in REGIONS for h in range(1, 6)]
        if a.beyond:
            cells += [(p, q, h) for (p, q), hs in BEYOND.items() for h in hs]
        results = []
        for p, q, h in cells:
            _, _, _, K, tiles, _, _ = load_polyform(os.path.join(data, data_name(p, q, h)))
            results.append(check_cell(p, q, h, K, len(tiles), a.time_limit, a.workers))
        print("%d of %d region minima confirmed" % (sum(results), len(results)))
        return 0 if all(results) else 1
    if len(a.cell) != 5:
        ap.print_help()
        return 2
    return 0 if check_cell(*a.cell, a.time_limit, a.workers) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
