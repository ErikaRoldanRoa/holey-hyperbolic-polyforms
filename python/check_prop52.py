"""Checks of Proposition 5.2 and Lemma 5.3 (punctured polyforms, Section 5).

1. The example of Figure 8: in {8,4}, the 16 tiles meeting a tile C, minus one
   tile E sharing an edge with C.  It has 15 tiles, no holes and one chord (the
   edge between C and E), and its punctured polyform has 16 holes.  It is the
   counterexample to the first version of Proposition 5.2.
2. Proposition 5.2:  h(A~) = |A| + h(A) + c(A),  c(A) = number of chords
   (tessellation edges joining two vertices of A that are not edges of A),
   on random polyforms with and without holes in {8,4}, {10,5} and {12,6}.
3. Lemma 5.3: extremal polyforms have no holes and no chords, so h(A~) = |A|,
   every hole of A~ is a single tile, and |A~| = V_min(|A|): the step used in
   the proof of Theorem 1.8.

Usage:  python3 check_prop52.py
"""
import random
import sys

from tess import Tessellation, spiral_perimeters
from puncture import Punctured, chords


def extremal_polyform(T, n):
    """A polyform with n tiles and perimeter P_min(n): A(k) plus a best spiral prefix."""
    N = T.layer_count
    k = max(i for i in range(1, len(N)) if N[i] <= n)
    base = list(range(N[k]))
    if n == N[k]:
        return set(base)
    lay = list(range(N[k], N[k + 1]))
    L = len(lay)
    target = None
    best = None
    for s in range(L):
        S = set(base) | set(lay[(s + i) % L] for i in range(n - N[k]))
        if not T.is_connected(S):
            continue
        P = T.perimeter(S)
        if best is None or P < best:
            best, target = P, S
    return target


def random_polyform(T, n, rng, kmax):
    """Random edge-connected growth inside A(kmax)."""
    S = {0}
    frontier = set(T.adj[0])
    while len(S) < n:
        cand = [t for t in frontier if T.layer[t] <= kmax and t not in S]
        t = rng.choice(cand)
        S.add(t)
        frontier |= T.adj[t]
    return S


def eroded_polyform(T, rng, kmax, keep):
    """Delete random tiles from A(kmax), keeping edge-connectivity: holes and chords appear."""
    S = set(t for t in range(len(T.tiles)) if T.layer[t] <= kmax)
    order = list(S)
    rng.shuffle(order)
    for t in order:
        if len(S) <= keep:
            break
        S.discard(t)
        if not T.is_connected(S):
            S.add(t)
    return S


def main():
    out = []
    # ---- 1. the example of Figure 8 --------------------------------------------
    T = Tessellation(8, 4, 4)
    C = 0
    ring = [t for t in range(len(T.tiles)) if T.layer[t] == 2]   # the 16 tiles meeting C
    edge_nbrs = [t for t in ring if t in T.adj[C]]
    assert len(ring) == 16 and len(edge_nbrs) == 8
    A = set(ring) - {edge_nbrs[0]}
    PA = Punctured(T, A)
    ch = chords(T, A)
    out.append("Figure 8, {8,4}: |A|=%d, holes(A)=%d, chords=%d, |A~|=%d, h(A~)=%d, hole sizes=%s"
               % (len(A), len(T.holes(A)), len(ch), PA.n_tiles, PA.n_holes, PA.hole_sizes()))
    assert PA.n_holes == 16 == len(A) + len(ch)

    # ---- 2. Proposition 5.2 on random polyforms ---------------------------------
    rng = random.Random(9)
    for (p, q, K, kmax, sizes) in [(8, 4, 4, 3, range(2, 60)), (10, 5, 3, 2, range(2, 31)),
                                   (12, 6, 3, 2, range(2, 46))]:
        T = Tessellation(p, q, K)
        checked = 0
        with_holes = with_chords = 0
        samples = [random_polyform(T, n, rng, kmax) for n in sizes for _ in range(10)]
        NA = T.layer_count[kmax]
        samples += [eroded_polyform(T, rng, kmax, rng.randrange(2, NA)) for _ in range(400)]
        for A in samples:
            hA = len(T.holes(A))
            cA = len(chords(T, A))
            PA = Punctured(T, A)
            assert PA.n_tiles == len(T.vertices_of(A))
            assert PA.n_holes == len(A) + hA + cA, (p, q, len(A), hA, cA, PA.n_holes)
            checked += 1
            with_holes += hA > 0
            with_chords += cA > 0
        out.append("Proposition 5.2, {%d,%d}: h(A~) = |A| + h(A) + c(A) on %d random polyforms "
                   "(%d with holes, %d with chords): all agree" % (p, q, checked, with_holes, with_chords))

    # ---- 3. Lemma 5.3: extremal polyforms have no holes, no chords, h(A~) = |A| ---
    failed = False
    for (p, q, K, nmax) in [(8, 4, 4, 170), (10, 5, 3, 30), (12, 6, 3, 48)]:
        T = Tessellation(p, q, K)
        P = spiral_perimeters(T, nmax)
        bad = []
        for n in range(1, nmax + 1):
            A = extremal_polyform(T, n)
            assert T.perimeter(A) == P[n]
            hA = len(T.holes(A))
            cA = len(chords(T, A))
            PA = Punctured(T, A)
            Vmin = (P[n] + (p - 2) * n) // 2 + 1
            if not (hA == 0 and cA == 0 and PA.n_holes == n and PA.n_tiles == Vmin
                    and PA.hole_sizes() == [1] * n):
                bad.append((n, hA, cA, PA.n_holes, PA.n_tiles, Vmin))
        out.append("Lemma 5.3, {%d,%d}: extremal polyforms n=1..%d: no holes, no chords, h(A~)=n with size-1 holes, "
                   "|A~|=V_min(n): %s" % (p, q, nmax, "all" if not bad else "FAIL %s" % bad[:5]))
        failed = failed or bool(bad)
    print("\n".join(out))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
