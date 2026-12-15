"""The punctured polyform of Section 5 (Definition 5.1, Proposition 5.2), computed exactly.

The {2k,3}-tessellation is the dual of the {3,2k}-tessellation obtained by
coning every tile of the {2k,k}-tessellation from its centre.  Its tiles are
therefore indexed by the vertices of {2k,k} ("gray") and by the tiles of
{2k,k} ("white"); two {2k,3}-tiles share an edge exactly when the
corresponding {3,2k}-vertices are adjacent: gray-gray along an edge of
{2k,k}, gray-white when the vertex lies on the tile.  Since three tiles meet
at every vertex of {2k,3}, two complementary tiles touching at a vertex
also share an edge, so holes are the bounded components of this graph.
"""
from collections import deque


def edges_of(T, A):
    return set(e for t in A for e in T.tile_edges[t])


def chords(T, A):
    """Edges of the tessellation joining two vertices of A that are not edges of A."""
    VA = T.vertices_of(A)
    EA = edges_of(T, A)
    out = []
    for e in T.etiles:
        u, v = tuple(e)
        if u in VA and v in VA and e not in EA:
            out.append(e)
    return out


class Punctured:
    """Holes and perimeter of the punctured {2k,3}-polyform A~ of a {2k,k}-polyform A."""

    def __init__(self, T, A):
        assert T.p == 2 * T.q, "needs the {2k,k}-tessellation"
        A = set(A)
        assert all(T.layer[t] < T.K for t in A)
        self.T = T
        self.A = A
        VA = T.vertices_of(A)
        self.tiles = VA                       # gray tiles of A~
        nbr_g = {}
        for e in T.etiles:
            u, v = tuple(e)
            nbr_g.setdefault(u, []).append(v)
            nbr_g.setdefault(v, []).append(u)

        def neighbours(node):
            kind, x = node
            if kind == 'g':
                for y in nbr_g[x]:
                    yield ('g', y)
                for t in T.vtiles[x]:
                    yield ('w', t)
            else:
                for y in T.tiles[x]:
                    yield ('g', y)

        def at_infinity(node):
            kind, x = node
            if kind == 'w':
                return T.layer[x] == T.K
            return len(T.vtiles[x]) < T.q

        inA = lambda node: node[0] == 'g' and node[1] in VA
        comp = {}
        comps = []
        nodes = [('g', v) for v in T.vtiles] + [('w', t) for t in range(len(T.tiles))]
        for s in nodes:
            if inA(s) or s in comp:
                continue
            cid = len(comps)
            comp[s] = cid
            dq = deque([s])
            members = [s]
            unb = False
            while dq:
                x = dq.popleft()
                if at_infinity(x):
                    unb = True
                for y in neighbours(x):
                    if not inA(y) and y not in comp:
                        comp[y] = cid
                        members.append(y)
                        dq.append(y)
            comps.append((unb, members))
        self.holes = [m for unb, m in comps if not unb]
        self.unbounded = set(x for unb, m in comps if unb for x in m)
        # outer perimeter of A~: tile edges between A~ and the unbounded component
        self.outer_perimeter = sum(1 for v in VA for y in neighbours(('g', v)) if y in self.unbounded)
        self.hole_perimeter = sum(1 for v in VA for y in neighbours(('g', v))
                                  if not inA(y) and y not in self.unbounded)

    @property
    def n_tiles(self):
        return len(self.tiles)

    @property
    def n_holes(self):
        return len(self.holes)

    def hole_sizes(self):
        return sorted(len(h) for h in self.holes)
