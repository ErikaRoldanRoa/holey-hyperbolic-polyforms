"""Section 5.1: the lower bound n3(h) for g_{p,3}(h), against the upper bound of Theorem 1.8.

For a {p,3}-polyform with n tiles, h holes H_1..H_h and i_v interior vertices
(vertices of the tessellation whose three tiles all belong to the polyform), the
nerve of its tiles gives b = n + h + i_v - 1, hence (Lemma 5.5)

    (p-2) n = (p+2) h - 2 + p_o + 2 i_v + sum_j (per(H_j) - p).

With p_o >= P_min(n+h) and per(H_j) >= p this gives  h <= M3(n,h), where

    M3(n,h) = ((p-2) n + 2 - P_min^{p,3}(n+h)) / (p+2),

with equality iff i_v = 0, every hole is a single tile and the filled
polyform is extremal.  M3 is strictly increasing in n, so
g_{p,3}(h) >= n3(h) := min{ n : M3(n,h) >= h }  (Theorem 5.6).

For p = 2k this is compared with the upper bound of Theorem 1.8,
V_min^{2k,k}(h) = (P_min^{2k,k}(h) + (2k-2) h)/2 + 1; where they agree,
Conjecture 5.4 holds for that h (Corollary 5.7, Table 3).  The script also
prints the two constants of Corollary 5.7, p*beta_{p,3} - 1 and
2k - 2 - 1/beta_{2k,k}, which bound g_{2k,3}(h)/h asymptotically (Figure 9).

Usage:  python3 q3_bounds.py [hmax]
"""
import math
import sys

from tess import Tessellation, spiral_perimeters


def beta(p, q):
    return ((p - 2) * (q - 2) + math.sqrt((p - 2) ** 2 * (q - 2) ** 2 - 4 * (p - 2) * (q - 2))) / (2 * (p - 2))


def pmin_table(p, q, nmax):
    K = 2
    while True:
        T = Tessellation(p, q, K)
        if T.layer_count[K] - 1 >= nmax:
            break
        K += 1
    return spiral_perimeters(T, nmax)


def main(hmax=120):
    rows = []
    for k in (4, 5, 6):
        p = 2 * k
        Pk = pmin_table(p, k, hmax + 1)
        V = [None] + [(Pk[h] + (p - 2) * h) // 2 + 1 for h in range(1, hmax + 1)]
        N3 = V[hmax] + hmax + 5
        P3 = pmin_table(p, 3, N3)
        b3 = beta(p, 3)
        bk = beta(p, k)
        first_gap = None
        agree = []
        for h in range(1, hmax + 1):
            n = 1
            while ((p - 2) * n + 2 - P3[n + h]) < (p + 2) * h:
                n += 1
            gap = V[h] - n
            if gap == 0:
                agree.append(h)
            elif first_gap is None:
                first_gap = h
            rows.append((p, h, n, V[h], gap))
        lo = p * b3 - 1
        hi = 2 * k - 2 - 1 / bk
        print("{%d,3}: Corollary 5.7 constants: lower p*beta_{p,3}-1 = %.4f, upper 2k-2-1/beta_{2k,k} = %.4f "
              "(relative gap %.2f%%)" % (p, lo, hi, 100 * (hi - lo) / hi))
        print("   n3(h) = V_min(h), so Conjecture 5.4 holds, for h in %s (h <= %d)" % (compress(agree), hmax))
        print("   first h with a gap: %s; at h=%d: n3=%d, V_min=%d" % (first_gap, hmax, rows[-1][2], rows[-1][3]))
        print("   h:n3(h)/V_min(h) for h <= 30: " + " ".join("%d:%d/%d" % (r[1], r[2], r[3])
                                                         for r in rows if r[0] == p and r[1] <= 30))
    return rows


def compress(xs):
    if not xs:
        return "[]"
    out = []
    start = prev = xs[0]
    for x in xs[1:]:
        if x == prev + 1:
            prev = x
            continue
        out.append("%d-%d" % (start, prev) if start != prev else "%d" % start)
        start = prev = x
    out.append("%d-%d" % (start, prev) if start != prev else "%d" % start)
    return ", ".join(out)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 120)
