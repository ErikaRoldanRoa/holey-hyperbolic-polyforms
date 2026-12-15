"""Poincare-disk coordinates for a combinatorial Tessellation, for drawing only.

The central tile is the regular p-gon of circumradius R, cosh R = cot(pi/p) cot(pi/q);
every other tile is the reflection of an already placed neighbour across
their common edge.  Each vertex reached twice is checked to land in the same
place, which also certifies the combinatorics of tess.py geometrically.
"""
import cmath
import math
from collections import deque


def reflect(z, a, b):
    """Reflect z across the hyperbolic geodesic through a and b (Poincare disk)."""
    cross = a.real * b.imag - a.imag * b.real
    if abs(cross) < 1e-14:
        d = a if abs(a) > abs(b) else b
        u = d / abs(d)
        return u * u * z.conjugate()
    # centre c of the circle orthogonal to the unit circle through a and b
    a1, a2, b1, b2 = a.real, a.imag, b.real, b.imag
    r1 = (1 + abs(a) ** 2) / 2
    r2 = (1 + abs(b) ** 2) / 2
    det = a1 * b2 - a2 * b1
    cx = (r1 * b2 - r2 * a2) / det
    cy = (a1 * r2 - b1 * r1) / det
    c = complex(cx, cy)
    rho2 = abs(c) ** 2 - 1
    return c + rho2 / (z - c).conjugate()


def embed(T, rotation=0.0):
    p, q = T.p, T.q
    R = math.acosh(1 / (math.tan(math.pi / p) * math.tan(math.pi / q)))
    r0 = math.tanh(R / 2)
    pos = {}
    for j, v in enumerate(T.tiles[0]):
        pos[v] = r0 * cmath.exp(1j * (2 * math.pi * j / p + rotation))
    placed = {0}
    dq = deque([0])
    worst = 0.0
    while dq:
        s = dq.popleft()
        sc = T.tiles[s]
        for t in T.adj[s]:
            if t in placed:
                continue
            tc = T.tiles[t]
            i = next(i for i in range(p) if frozenset((sc[i], sc[(i + 1) % p])) in set(T.tile_edges[t]))
            u, v = sc[i], sc[(i + 1) % p]
            j = tc.index(v)
            assert tc[(j + 1) % p] == u, "orientation mismatch"
            for m in range(1, p - 1):
                a_m = sc[(i + 1 + m) % p]
                b_m = tc[(j + 1 + (p - 1 - m)) % p]
                z = reflect(pos[a_m], pos[u], pos[v])
                if b_m in pos:
                    worst = max(worst, abs(pos[b_m] - z))
                else:
                    pos[b_m] = z
            placed.add(t)
            dq.append(t)
    return pos, worst


def to_hyperboloid(z):
    r2 = abs(z) ** 2
    return ((1 + r2) / (1 - r2), 2 * z.real / (1 - r2), 2 * z.imag / (1 - r2))


def from_hyperboloid(X):
    t, x, y = X
    return complex(x, y) / (1 + t)


def center(points):
    """Hyperbolic centre of a regular polygon: normalised Minkowski sum of its vertices."""
    S = [0.0, 0.0, 0.0]
    for z in points:
        X = to_hyperboloid(z)
        for k in range(3):
            S[k] += X[k]
    nrm = math.sqrt(S[0] ** 2 - S[1] ** 2 - S[2] ** 2)
    return from_hyperboloid(tuple(s / nrm for s in S))


def geodesic(a, b, n=24):
    """Points along the geodesic from a to b."""
    phi = lambda z: (z - a) / (1 - a.conjugate() * z)
    inv = lambda w: (w + a) / (1 + a.conjugate() * w)
    wb = phi(b)
    return [inv(wb * k / n) for k in range(n + 1)]


def polygon_path(vertices, n=16):
    pts = []
    m = len(vertices)
    for i in range(m):
        seg = geodesic(vertices[i], vertices[(i + 1) % m], n)
        pts.extend(seg[:-1])
    return pts
