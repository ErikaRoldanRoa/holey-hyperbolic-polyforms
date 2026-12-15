"""Lemma 4.4: the error term of the isoperimetric formula is at least 2 + 2/beta.

Write P_min(N) = (p-2-2/beta) N + eps(N), as in the isoperimetric formula of
[Roldan-Toala, Thm 1].  Lemma 4.4 states  eps(N) >= 2 + 2/beta  for every N >= 1,
with equality only for N = 1; this sharpens the bound eps(N) > 0 of
[Roldan-Toala, Thm 2].  Its consequence  eps(N) > 2  for N >= 2 is used in the
proofs of the lower bounds of Theorem 1.6 and Theorem 5.6.
The proof uses the dual spiral: the interior vertices of S_{p,q}(N) are the tiles
of the spiral S_{q,p}(I) (Malen-Roldan-Toala, Section 4), whose vertices are tiles
of S_{p,q}(N); with eps_{q,p} > 0 and the duality beta_{p,q} = q - 2 - 1/beta_{q,p},
this gives I < (N-1)/beta_{p,q}.
Here the inequality for N >= 2 (with P_min computed from the spirals) and the
duality relation are checked numerically on 25 tessellations.

Usage:  python3 check_error_term.py
"""
import math
import sys

from tess import Tessellation, spiral_perimeters


def beta(p, q):
    return ((p - 2) * (q - 2) + math.sqrt((p - 2) ** 2 * (q - 2) ** 2 - 4 * (p - 2) * (q - 2))) / (2 * (p - 2))


def main():
    worst = None
    for (p, q, K) in [(3, 7, 7), (3, 8, 6), (3, 10, 5), (3, 20, 4), (3, 50, 3), (4, 5, 6), (4, 6, 5), (4, 7, 4),
                      (4, 10, 4), (4, 20, 3), (4, 50, 3), (5, 4, 6), (5, 5, 5), (5, 10, 3), (6, 4, 5), (6, 8, 3),
                      (7, 3, 7), (7, 4, 4), (8, 3, 6), (8, 4, 4), (10, 3, 5), (10, 5, 3), (12, 6, 3), (20, 4, 3), (30, 3, 4)]:
        b, bd = beta(p, q), beta(q, p)
        assert abs(b - (q - 2 - 1 / bd)) < 1e-12, (p, q)
        T = Tessellation(p, q, K)
        nmax = min(6000, T.layer_count[K] - 1)
        P = spiral_perimeters(T, nmax)
        margin = min(P[N] - (p - 2 - 2 / b) * N - (2 + 2 / b) for N in range(2, nmax + 1))
        print("{%d,%d}: N=2..%d  min eps - (2+2/beta) = %.4f   beta_pq = q-2-1/beta_qp: ok" % (p, q, nmax, margin))
        worst = margin if worst is None else min(worst, margin)
    print("smallest margin over all tilings: %.4f (positive means eps > 2 + 2/beta everywhere tested)" % worst)
    return 0 if worst > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
