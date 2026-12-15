"""Exact combinatorial {p,q}-tessellations, grown layer by layer.

A(1) is one p-gon; A(k+1) adds every tile needed to saturate the perimeter
vertices of A(k): the complete k-layered polyform A_{p,q}(k) of Definition 3.1
in the paper (Malen-Roldan-Toala, Extremal {p,q}-animals, Def. 1.2).
Everything is integer bookkeeping: no coordinates, no rounding.

Tiles are vertex cycles in counter-clockwise order.  Layer k+1 is built from
the perimeter cycle of A(k): a perimeter vertex carrying c tiles needs q-c
more, separated by q-c-1 new edges ("emanating" edges); each gap between two
consecutive emanating edges along the perimeter becomes one new tile.
"""
from collections import defaultdict


class Tessellation:
    def __init__(self, p, q, layers):
        assert (p - 2) * (q - 2) > 4, "hyperbolic only"
        self.p, self.q = p, q
        self.tiles = []          # tile id -> tuple of vertex ids (ccw)
        self.layer = []          # tile id -> layer index (1-based)
        self.nv = 0
        self.vtiles = defaultdict(list)   # vertex -> tiles containing it
        self.etiles = defaultdict(list)   # frozenset{u,v} -> tiles containing edge
        self.layer_count = [0]            # N(k) = number of tiles of A(k)
        self.boundary = []                # perimeter cycle of A(K), ccw
        self._grow(layers)
        self._finish()

    def _new_vertex(self):
        self.nv += 1
        return self.nv - 1

    def _add_tile(self, cyc, layer):
        t = len(self.tiles)
        self.tiles.append(tuple(cyc))
        self.layer.append(layer)
        n = len(cyc)
        for i in range(n):
            u, v = cyc[i], cyc[(i + 1) % n]
            self.vtiles[u].append(t)
            self.etiles[frozenset((u, v))].append(t)
        return t

    def _grow(self, K):
        p, q = self.p, self.q
        first = [self._new_vertex() for _ in range(p)]
        self._add_tile(first, 1)
        self.layer_count.append(1)
        B = list(first)                      # perimeter, ccw (polyform on the left)
        self.layer_boundaries = [list(B)]    # perimeter of A(1), A(2), ...
        for k in range(2, K + 1):
            m = len(B)
            c = [len(self.vtiles[b]) for b in B]
            # event sequence around the perimeter: emanating edges at b_i come
            # between boundary edge (b_{i-1},b_i) and boundary edge (b_i,b_{i+1})
            em = []   # list of (index i, new vertex w) in cyclic order
            for i in range(m):
                for _ in range(q - c[i] - 1):
                    em.append((i, self._new_vertex()))
            assert len(em) > 1, "no emanating edges"
            E = len(em)
            # a gap spanning j boundary edges needs r = p-j-3 private new
            # vertices; r = -1 (triangles across an edge) means the two
            # emanating edges of the gap meet in one apex: merge their ends
            parent = {w: w for _, w in em}

            def find(w):
                while parent[w] != w:
                    parent[w] = parent[parent[w]]
                    w = parent[w]
                return w
            gaps = []
            for g in range(E):
                a, ws = em[g]
                b, wt = em[(g + 1) % E]
                j = (b - a) % m           # boundary edges from b_a forward to b_b
                r = p - (j + 1) - 2
                assert r >= -1, (p, q, k, j)
                if r == -1:
                    parent[find(wt)] = find(ws)
                gaps.append((a, j, ws, wt, r))
            newB = []
            for a, j, ws, wt, r in gaps:
                ws, wt = find(ws), find(wt)
                path = [B[(a + s) % m] for s in range(j + 1)]
                zs = [self._new_vertex() for _ in range(max(r, 0))]
                # ccw cycle of the new tile: reversed shared path, then outward
                cyc = list(reversed(path)) + [ws] + zs + ([wt] if wt != ws else [])
                assert len(cyc) == p, (p, q, k, cyc)
                self._add_tile(cyc, k)
                for v in [ws] + zs:
                    if not newB or newB[-1] != v:
                        newB.append(v)
            while len(newB) > 1 and newB[0] == newB[-1]:
                newB.pop()
            B = newB
            self.layer_count.append(len(self.tiles))
            self.layer_boundaries.append(list(B))
        self.boundary = B
        self.K = K

    def _finish(self):
        self.tile_edges = []
        for cyc in self.tiles:
            n = len(cyc)
            self.tile_edges.append([frozenset((cyc[i], cyc[(i + 1) % n])) for i in range(n)])
        # edge adjacency of tiles
        self.adj = [set() for _ in self.tiles]
        for e, ts in self.etiles.items():
            assert len(ts) <= 2, "edge in >2 tiles"
            if len(ts) == 2:
                a, b = ts
                self.adj[a].add(b)
                self.adj[b].add(a)
        # sanity: every vertex of A(K-1) is saturated, no vertex exceeds q
        for v, ts in self.vtiles.items():
            assert len(ts) <= self.q, ("vertex with > q tiles", v, len(ts))
        for t, cyc in enumerate(self.tiles):
            if self.layer[t] <= self.K - 1:
                for v in cyc:
                    assert len(self.vtiles[v]) == self.q, ("unsaturated inner vertex", t, v)

    # ----- polyform parameters -------------------------------------------------
    def vertices_of(self, S):
        return set(v for t in S for v in self.tiles[t])

    def perimeter(self, S):
        """Number of edges of tiles in S that are in exactly one tile of S."""
        S = set(S)
        cnt = 0
        for t in S:
            for e in self.tile_edges[t]:
                if sum(1 for u in self.etiles[e] if u in S) == 1:
                    cnt += 1
        return cnt

    def interior_edges(self, S):
        S = set(S)
        return sum(1 for t in S for u in self.adj[t] if u in S) // 2

    def is_connected(self, S):
        S = set(S)
        if not S:
            return True
        start = next(iter(S))
        seen = {start}
        stack = [start]
        while stack:
            t = stack.pop()
            for u in self.adj[t]:
                if u in S and u not in seen:
                    seen.add(u)
                    stack.append(u)
        return len(seen) == len(S)

    def holes(self, S):
        """Bounded components of the complement of the closed polyform S.

        Complement tiles are joined through a shared edge (both sides outside S)
        or through a shared vertex that lies in no tile of S.  S must avoid the
        outermost layer, whose tiles then form the unbounded component.
        Returns the list of hole components (each a set of tile ids).
        """
        S = set(S)
        assert all(self.layer[t] < self.K for t in S), "polyform touches the outer layer"
        VS = self.vertices_of(S)
        comp = {}
        holes = []
        for t0 in range(len(self.tiles)):
            if t0 in S or t0 in comp:
                continue
            cid = len(holes)
            members = {t0}
            comp[t0] = cid
            stack = [t0]
            unbounded = False
            while stack:
                t = stack.pop()
                if self.layer[t] == self.K:
                    unbounded = True
                nbrs = set(self.adj[t])
                for v in self.tiles[t]:
                    if v not in VS:
                        nbrs.update(self.vtiles[v])
                for u in nbrs:
                    if u not in S and u not in comp:
                        comp[u] = cid
                        members.add(u)
                        stack.append(u)
            holes.append(None if unbounded else members)
        return [h for h in holes if h is not None]

    def layer_tiles(self, k):
        return [t for t in range(len(self.tiles)) if self.layer[t] == k]


def spiral_perimeters(T, nmax):
    """P_min(n) for 1 <= n <= nmax via the spirals S_{p,q}(n) of Definition 3.2 (Malen-Roldan-Toala, Thm 1.8).

    S(n) = A(k) plus the first n-N(k) tiles of layer k+1 in perimeter order.
    Every starting tile gives a genuine polyform, and the canonical start of
    Def. 4.1 is among them, so the minimum over starts equals P_min(n).
    """
    p = T.p
    P = {}
    N = T.layer_count
    for k in range(1, len(N)):
        if N[k] > nmax + 1 and k > 1:
            break
        base = list(range(N[k]))
        Pk = T.perimeter(base)
        if N[k] <= nmax:
            P[N[k]] = min(P.get(N[k], 10**9), Pk)
        if k + 1 >= len(N):
            break
        lay = list(range(N[k], N[k + 1]))   # layer k+1 tiles, in perimeter order
        L = len(lay)
        inA = set(base)
        best = [10**9] * L
        for s in range(L):
            cur = set()
            per = Pk
            for i in range(L - 1):
                t = lay[(s + i) % L]
                shared = sum(1 for u in T.adj[t] if u in inA or u in cur)
                per += p - 2 * shared
                cur.add(t)
                if per < best[i]:
                    best[i] = per
                if N[k] + i + 1 >= nmax:
                    break
        for i in range(L - 1):
            n = N[k] + i + 1
            if n <= nmax and best[i] < 10**9:
                P[n] = min(P.get(n, 10**9), best[i])
    return [P.get(n) for n in range(nmax + 1)]
