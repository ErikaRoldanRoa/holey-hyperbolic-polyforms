"""Table 2: the values M(n-2,h), M(n-1,h), M(n,h) for the entries n of Table 1, and the cells they certify.

For a {p,q}-polyform with n tiles and h holes (Sections 1 and 2),

    M_{p,q}(n,h) = (n(p-2) + 2 - P_min^{p,q}(n+h)) / p.

Lemma 2.1: a polyform with n tiles and h holes has h <= M(n,h) (for p = 3 by the
separate argument in its proof, which uses P_min(N) <= P_min(N+j) + 1, checked
here on the range used).  Corollary 2.2: if h > M(n,h), no polyform with
n tiles has h holes.  Lemma 2.4: M(n,h) is nondecreasing in n.  Hence
M(n-1,h) < h <= M(n,h) shows that no polyform with fewer than n tiles has h holes,
and a polyform with n tiles and h holes then has g_{p,q}(h) tiles (dark gray in
Table 2; this is how Theorem 1.5 is applied in Section 3).  Light gray in Table 2:
M(n-2,h) < h <= M(n-1,h).  The least n with M(n,h) >= h is a lower bound for
g_{p,q}(h), printed as n_M(h).

For q = 3 and p >= 7, Theorem 5.6 gives the stronger lower bound
n_3(h) = min{ n : M_3(n,h) >= h },  M_3(n,h) = ((p-2) n + 2 - P_min^{p,3}(n+h)) / (p+2);
n_3(2) = 12 certifies the entry g_{7,3}(2) = 12 of Table 1.

P_min is computed exactly from the spirals (tess.spiral_perimeters), and every M
is an exact fraction; the table shows them rounded to one decimal, as in the paper.

Usage:  python3 table2.py
"""
import sys
from fractions import Fraction

from tess import Tessellation, spiral_perimeters

# Table 1 of the paper: the number of tiles n of the polyforms found, for h = 1..5.
TABLE1 = {
    (3, 7): [11, 18, 25, 31, 38],
    (3, 8): [13, 22, 31, 40, 48],
    (4, 5): [10, 17, 23, 30, 36],
    (4, 6): [13, 23, 32, 42, 51],
    (5, 4): [9, 15, 21, 26, 32],
    (5, 5): [13, 23, 33, 42, 52],
    (6, 4): [11, 19, 27, 35, 42],
    (7, 3): [7, 12, 17, 22, 26],
}
# Table 1 in the first arXiv version (arXiv:2603.18638v1), from the program of Section 3 alone.
TABLE1_FIRST_VERSION = {
    (3, 7): [11, 18, 25, 31, 39],
    (3, 8): [13, 22, 31, 40, 48],
    (4, 5): [10, 17, 24, 31, 38],
    (4, 6): [13, 23, 33, 42, 52],
    (5, 4): [9, 15, 21, 27, 33],
    (5, 5): [13, 23, 33, 43, 53],
    (6, 4): [11, 19, 27, 35, 43],
    (7, 3): [7, 12, 17, 22, 26],
}
# The entries of Table 1 found by exact_g.py, smaller than in the first version, as (p, q, h).
FOUND_BY_EXACT_G = [(p, q, h) for (p, q), col in TABLE1.items() for h in range(1, 6)
                    if col[h - 1] < TABLE1_FIRST_VERSION[(p, q)][h - 1]]
# Table 2 as printed in the paper: M(n-2,h), M(n-1,h), M(n,h) rounded to one decimal, for h = 1..5.
PRINTED = {
    (3, 7): ["0.3 0.3 1.0", "1.3 1.3 2.0", "2.3 2.3 3.0", "3.3 3.3 4.0", "4.3 4.3 5.0"],
    (3, 8): ["0.3 0.3 1.0", "1.3 1.3 2.0", "2.3 2.3 3.0", "3.3 3.3 4.0", "4.3 4.3 5.0"],
    (4, 5): ["0.5 0.5 1.0", "1.5 2.0 2.0", "2.5 2.5 3.0", "3.5 4.0 4.0", "4.5 5.0 5.0"],
    (4, 6): ["0.5 0.5 1.0", "1.5 2.0 2.0", "2.5 2.5 3.0", "3.5 4.0 4.0", "4.5 5.0 5.0"],
    (5, 4): ["0.6 0.6 1.0", "1.6 2.0 2.0", "2.6 3.0 3.4", "3.6 4.0 4.0", "4.6 5.0 5.4"],
    (5, 5): ["0.6 0.6 1.0", "1.6 2.0 2.0", "2.6 3.0 3.0", "3.6 4.0 4.0", "4.6 5.0 5.0"],
    (6, 4): ["0.7 0.7 1.0", "1.7 2.0 2.0", "2.7 3.0 3.0", "3.7 4.0 4.3", "4.7 5.0 5.0"],
    (7, 3): ["0.4 0.7 1.3", "2.0 2.3 2.6", "3.6 3.9 4.1", "5.1 5.4 5.7", "6.4 6.7 7.0"],
}
# The shaded (exact) entries of Table 1, as (p, q, h).
SHADED = {(p, q, 1) for (p, q) in TABLE1} | {(3, 7, h) for h in (2, 3, 4, 5)} | \
         {(3, 8, h) for h in (2, 3, 4, 5)} | {(4, 5, 3), (4, 6, 3), (7, 3, 2), (5, 4, 2)}

_PMIN = {}


def pmin(p, q, N):
    """P_min^{p,q}(N), the least perimeter of a {p,q}-polyform with N tiles (from the spirals)."""
    table = _PMIN.get((p, q))
    if table is None or len(table) <= N:
        nmax = max(2 * N, 120)
        K = 2
        while True:
            T = Tessellation(p, q, K)
            if T.layer_count[K] - 1 >= nmax:
                break
            K += 1
        table = spiral_perimeters(T, nmax)
        _PMIN[(p, q)] = table
    assert table[N] is not None
    return table[N]


def M(p, q, n, h):
    """M_{p,q}(n,h), as an exact fraction."""
    return Fraction(n * (p - 2) + 2 - pmin(p, q, n + h), p)


def M3(p, n, h):
    """M_3(n,h) of Section 5.1, for {p,3} with p >= 7, as an exact fraction."""
    return Fraction((p - 2) * n + 2 - pmin(p, 3, n + h), p + 2)


def n_M(p, q, h):
    """The least n with M(n,h) >= h: by Corollary 2.2 no polyform with fewer tiles has h holes."""
    n = 1
    while M(p, q, n, h) < h:
        n += 1
    return n


def n_3(p, h):
    """n_3(h) of Theorem 5.6(1), for {p,3} with p >= 7: a lower bound for g_{p,3}(h)."""
    n = 1
    while M3(p, n, h) < h:
        n += 1
    return n


def lower_bound(p, q, h):
    """The best lower bound for g_{p,q}(h) among those stated in the paper, and its source."""
    b, src = n_M(p, q, h), "Corollary 2.2"
    if q == 3 and p >= 7:
        b3 = n_3(p, h)
        if b3 > b:
            b, src = b3, "Theorem 5.6"
    return b, src


def check_monotone(p, q, h, nmax):
    """Lemma 2.4 on the range used: M(n+1,h) >= M(n,h) for 1 <= n < nmax."""
    return all(M(p, q, n + 1, h) >= M(p, q, n, h) for n in range(1, nmax))


def check_p3(q, nmax):
    """The inequality P_min^{3,q}(N) <= P_min^{3,q}(N+j) + 1 of the proof of Lemma 2.1 for p = 3, N + j <= nmax."""
    return all(pmin(3, q, N) <= pmin(3, q, N + j) + 1 for N in range(1, nmax) for j in range(1, nmax - N + 1))


def fmt(x):
    """One decimal, followed by the exact fraction."""
    return ("%.1f (%s)" % (float(x), x)).ljust(12)


def main():
    print("Table 2: M(n-2,h), M(n-1,h), M(n,h) for the entries n of Table 1, rounded to one decimal as in")
    print("the paper, with the exact fractions.  Shade D (dark gray): M(n-1,h) < h <= M(n,h), so no polyform")
    print("with fewer than n tiles has h holes (Corollary 2.2 and Lemma 2.4) and g(h) = n.  Shade L (light")
    print("gray): M(n-2,h) < h <= M(n-1,h).  n_M(h) = min{n : M(n,h) >= h} and, for q = 3, n_3(h) of")
    print("Theorem 5.6 are lower bounds for g(h); an entry equal to its lower bound is certified.")
    certified = []
    for (p, q), col in TABLE1.items():
        print()
        print("{%d,%d}   h   n   M(n-2,h)    M(n-1,h)    M(n,h)      shade  n_M(h)%s" % (
            p, q, "  n_3(h)" if q == 3 else ""))
        for h in range(1, 6):
            n = col[h - 1]
            a, b, c = M(p, q, n - 2, h), M(p, q, n - 1, h), M(p, q, n, h)
            assert check_monotone(p, q, h, n + 20), "Lemma 2.4 fails"
            assert p != 3 or check_p3(q, n + h + 20), "the inequality of the proof of Lemma 2.1 fails"
            assert " ".join("%.1f" % float(x) for x in (a, b, c)) == PRINTED[(p, q)][h - 1], \
                "differs from Table 2 as printed"
            shade = "D" if b < h <= c else ("L" if a < h <= b else "-")
            line = "        %d  %2d   %s%s%s%-5s  %4d" % (h, n, fmt(a), fmt(b), fmt(c), shade, n_M(p, q, h))
            if q == 3:
                line += "  %6d" % n_3(p, h)
            lb, src = lower_bound(p, q, h)
            if lb == n:
                certified.append((p, q, h, n, src))
                line += "   certified (%s)" % src
            print(line)
    print()
    print("Entries of Table 1 certified by these bounds: %d" % len(certified))
    for p, q, h, n, src in certified:
        print("  g_{%d,%d}(%d) = %d  (%s)" % (p, q, h, n, src))
    print("Entry of Table 1 proved in Section 3, not by these bounds:")
    print("  g_{5,4}(2) = 15  (Proposition 3.4)")
    shaded = {(p, q, h) for p, q, h, n, src in certified} | {(5, 4, 2)}
    assert shaded == SHADED, "the certified entries are not the shaded entries of Table 1"
    print("Together these are exactly the shaded entries of Table 1, and every value above, rounded")
    print("to one decimal, is the value printed in Table 2.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
