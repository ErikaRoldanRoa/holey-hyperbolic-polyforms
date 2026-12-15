# Holey Hyperbolic Polyforms

**Paper:** [arXiv:2603.18638](https://arxiv.org/abs/2603.18638), accepted by *The Electronic Journal
of Combinatorics*.

---

## Authors

| Author | Institution | Email |
|---|---|---|
| **Summer Eldridge** | Department of Mathematics, Graduate Center, City University of New York | seldridge@gradcenter.cuny.edu |
| **Adithya Prabha** | University of California, Berkeley | adithya_prabha@berkeley.edu |
| **Aiden Roger** | Department of Mathematics, George Mason University | aroger29@gmu.edu |
| **Cooper Roger** | Department of Mathematics, George Mason University | croger20@gmu.edu |
| **Érika Roldán** | Max Planck Institute for Mathematics in the Sciences, Leipzig; Department of Statistical Learning, ScaDS.AI, Leipzig University; and Université de Genève | erika.roldan@unige.ch |
| **Rosemberg Toalá-Enríquez** | Departamento de Matemáticas y Física, Universidad Autónoma de Aguascalientes | rosemberg.toala@edu.uaa.mx |

Authors listed alphabetically.

---

## Overview

The paper asks for the fewest tiles of a polyform with a given number of holes in a hyperbolic
tessellation. This repository holds the computations behind its tables and figures:

- **The original search** (`megl-polyforms/`): the Java program of our project that found the
  polyforms of Table 1 in the first version of the paper.
- **An exact search in a region** (`python/exact_g.py`): the fewest tiles with $h$ holes inside a
  region, for every entry of Table 1 and for $h = 6, 7, 8$. It improves eleven entries of Table 1,
  and a second, independent implementation (`python/check_region_minima.py`) confirms 61 of its 64
  minima.
- **The other computations** (`python/`): scripts that check the computational statements of
  Sections 4 and 5, print Tables 2 and 3, and draw Figures 8 and 9 and the eleven new panels of
  Figure 2.

Statement, table and figure numbers follow the journal version. Some differ in the first arXiv
version, whose Table 1 does not yet contain the eleven improved entries.

## Quick start

```
python3 python/table2.py
python3 python/check_prop52.py
```

The first prints Table 2, in about a second; the second checks Proposition 5.2, the example of
Figure 8 and Lemma 5.3, in under a minute. Both need only Python 3. For the other scripts, run
`pip install -r requirements.txt`, then see [How to run](#how-to-run), which lists every script with
its runtime and expected output.

---

## The mathematics

A $\lbrace p,q\rbrace$-tessellation tiles the hyperbolic plane with regular $p$-gons, $q$ of them at each
vertex, where $(p-2)(q-2) > 4$. A polyform is a finite set of tiles whose interior is connected, and
a hole is a bounded connected component of its complement. The paper studies $g_{p,q}(h)$, the
fewest tiles of a polyform with exactly $h$ holes; a polyform with $h$ holes and $g_{p,q}(h)$ tiles
is called crystallized. It proves $g_{p,q}(1) = pq - 2p - q + 3$ and lists upper bounds for
$h \le 5$ in eight tessellations, exact in the shaded entries (Theorem 1.2, Table 1); it gives a
sufficient condition for crystallization (Theorem 1.5) and linear lower and upper bounds when
$q > 3$ (Theorem 1.6). For $p = 2k$ even and $q = 3$, puncturing extremal $\lbrace 2k,k\rbrace$-polyforms gives
an upper bound (Theorem 1.8), and a counting identity gives a lower bound (Section 5.1) that proves
the conjectured exact value (Conjecture 5.4) for several small $h$ (Corollary 5.7).

---

## What this repository computes

| Claim of the paper | Script | How |
|---|---|---|
| Table 1 in the first arXiv version: polyforms with $h$ holes and the tabulated numbers of tiles, found by the program of Section 3 | `megl-polyforms/SimplePolyformChecker.java`, run by `table1_java.sh` | Search inside $A_{p,q}(3)$, adding each tile next to the previous one (Section 3). With these settings it reaches the whole first row, $g_{p,q}(1)$, in all eight tessellations, and every entry of $\lbrace 4,5\rbrace$ and $\lbrace 5,4\rbrace$; every run is in [Table 1 with the MEGL program](#table-1-with-the-megl-program). Every entry of Table 1 in the journal version is reproduced by the exact search of `python/exact_g.py` |
| Lemma 4.4: $\epsilon(N) \ge 2 + 2/\beta$, with equality only for $N = 1$; the identity $\beta_{p,q} = q - 2 - 1/\beta_{q,p}$ of its proof | `python/check_error_term.py` | $P_{min}(N)$ computed exactly from the spirals for every $N$ from 2 up to a bound between 690 and 6000, depending on the tessellation, in 25 tessellations; the smallest margin $\epsilon(N) - 2 - 2/\beta$ is $0.0421$, in $\lbrace 4,50\rbrace$ |
| Proposition 5.2: $h(\tilde A) = \lvert A \rvert + h(A) + c(A)$ | `python/check_prop52.py` | Punctured polyforms built exactly and their holes counted from scratch, on 2,510 random polyforms in $\lbrace 8,4\rbrace$, $\lbrace 10,5\rbrace$ and $\lbrace 12,6\rbrace$ (140 of them with holes, 318 with chords) |
| Figure 8: a $\lbrace 8,4\rbrace$-polyform with 15 tiles, no holes and one chord, whose punctured polyform has 16 holes | `python/check_prop52.py`, `python/fig_chord.py` | Counted exactly; drawn from the exact tessellation |
| Lemma 5.3, as used in the proof of Theorem 1.8: an extremal polyform $A$ has no holes and no chords, so $\tilde A$ has $\lvert A \rvert$ holes, all single tiles, and $\mathcal{V}_{min}(\lvert A \rvert)$ tiles | `python/check_prop52.py` | One extremal polyform for each number of tiles (a complete layered polyform plus a best spiral prefix), $n \le 170$ in $\lbrace 8,4\rbrace$, $n \le 30$ in $\lbrace 10,5\rbrace$ and $n \le 48$ in $\lbrace 12,6\rbrace$ |
| Theorem 5.6 and Table 3: the lower bound $n_3(h)$ and the punctured spirals $\mathcal{V}_{min}^{2k,k}(h)$, $k = 4, 5, 6$ | `python/q3_bounds.py` | Exact $P_{min}$; both printed for $h \le 30$ |
| Corollary 5.7: Conjecture 5.4 holds for $h \in \lbrace 1,2,4\rbrace$ ($k = 4$), $\lbrace 1,2,3,5\rbrace$ ($k = 5$) and $\lbrace 1,2,3,4,6,7\rbrace$ ($k = 6$); the constants $5.309$ and $5.449$, $7.536$ and $7.651$, $9.648$ and $9.743$ | `python/q3_bounds.py` | $n_3(h) = \mathcal{V}_{min}^{2k,k}(h)$ for exactly these $h$ among $h \le 120$ |
| Figure 9 | `python/fig_q3_bounds.py` | The series of `q3_bounds.py`, $h \le 120$ |
| Table 3, row "search", and the slack bound that justifies it (Section 5.1) | `python/exact_holes.py` | Integer program (HiGHS): the fewest tiles of a polyform with $h$ single-tile holes inside $A_{2k,3}(4)$ ($A_{8,3}(5)$ for $6 \le h \le 10$), one hole at the center. It equals $`\mathcal{V}_{min}^{2k,k}(h)`$ in all 24 cases, and the slack of a polyform with $`\mathcal{V}_{min}^{2k,k}(h) - 1`$ tiles and $h$ holes is at most 2 |
| Table 1, column $\lbrace 7,3\rbrace$: 7, 12, 17, 22, 26 | `python/exact_holes.py` | The same search inside $A_{7,3}(4)$ |
| Table 2: $M(n-2,h)$, $M(n-1,h)$, $M(n,h)$ for the entries $n$ of Table 1, and the shaded entries of Table 1 they certify; $n_3(2) = 12$ for $\lbrace 7,3\rbrace$ (Section 5.1) | `python/table2.py` | Exact fractions from $P_{min}$; all the values of Table 2 agree with the paper. The 20 shaded entries are exactly the 19 that equal the lower bound $n_M(h)$ of Corollary 2.2, or $n_3(h)$ of Theorem 5.6 for $\lbrace 7,3\rbrace$, and $g_{5,4}(2) = 15$, proved in Proposition 3.4 |
| Table 1 and Section 3: the fewest tiles of a polyform with $h$ holes inside a region, for the 40 entries; the eleven improved entries, among them $g_{3,7}(5) = 38$, $g_{4,5}(3) = 23$, $g_{4,6}(3) = 32$; $g_{p,q}(1) = pq - 2p - q + 3$ (Theorem 1.2) | `python/exact_g.py` | Integer program (HiGHS) built on the Euler characteristic, exact among the polyforms that contain the central tile and lie inside a region $A_{p,q}(K)$; see [the exact search below](#computing-g-in-a-region). It finds polyforms with fewer tiles than the first version in 11 entries, three of which are then exact, confirms the other 29 entries, and gives $g_{p,q}(1)$ in 18 tessellations; with $6 \le h \le 8$ it gives seven more exact values |
| Section 3: the region minima of `exact_g.py`, recomputed by a second implementation with a second solver | `python/check_region_minima.py` | CP-SAT (OR-Tools), a constraint-programming solver on integer variables; written independently of `exact_g.py`, with which it shares only the tessellation. It minimizes the number of tiles in the region and proves the minimum, or, where the minimum equals the paper's lower bound, finds a polyform with that many tiles. It confirms 61 of the 64 region minima, the 40 entries of Table 1 and the 24 entries with $6 \le h \le 8$, all but $\lbrace 7,3\rbrace$ with $h = 3, 4, 5$ inside $A_{7,3}(7)$, not settled within four hours each |
| Figure 2: the eleven new panels | `python/fig_panels.py` | Drawn from `data/` (and `data/symmetric/`, polyforms with as few tiles that are invariant under a symmetry, found by `exact_g.py --symmetric`) in the style of the other panels |

**Scope.** A search, however exhaustive within its region, gives upper bounds for $g_{p,q}(h)$; an
exact value also needs a lower bound valid for every polyform. The values certified here are those
where the fewest tiles found equal the lower bound $n_M(h)$ of Corollary 2.2, or $n_3(h)$ of
Theorem 5.6 when $q = 3$, computed by `python/table2.py` from $P_{min}$. Table 1 has one other exact
entry, $g_{5,4}(2) = 15$, proved in Proposition 3.4: there the fewest tiles found exceed
$n_M(2) = 14$ by one.

---

## Files

```
megl-polyforms/                The MEGL polyforms package (Java, GPL-3.0)
  SimplePolyformChecker.java   The search used for Table 1 (command line)
  PolyformDisplayRunner.java   Interactive display of a tessellation and a polyform (Swing)
  megl/polyforms/              Tessellations, tiles, polyforms, hole counting, the search
  polyforms.jar                Precompiled classes (they need Java 24 or later) and sources
  LICENSE.txt                  The package's license (GPL-3.0)
build_java.sh                  Compiles megl-polyforms/ from source into build/classes
table1_java.sh                 Runs SimplePolyformChecker on 36 entries of Table 1 (first version)
python/
  tess.py                      Exact {p,q}-tessellations A_{p,q}(k): holes, perimeters, P_min from spirals
  geometry.py                  Poincaré-disk coordinates, for the figures
  puncture.py                  The punctured polyform of Section 5, its holes, chords
  check_error_term.py          Lemma 4.4
  check_prop52.py              Proposition 5.2, the example of Figure 8, Lemma 5.3
  q3_bounds.py                 Section 5.1: n_3(h) against V_min^{2k,k}(h), Corollary 5.7, Table 3
  exact_holes.py               The integer-programming search of Section 5.1 (Table 3, row "search")
  table2.py                    Table 2, and the lower bounds n_M(h) and n_3(h) of the paper
  exact_g.py                   The fewest tiles with h holes inside A_{p,q}(K): integer program, checks
  check_region_minima.py       The minima of exact_g.py recomputed by a second implementation (CP-SAT)
  fig_chord.py                 Draws Figure 8
  fig_q3_bounds.py             Draws Figure 9
  fig_exact.py                 Draws polyforms of data/, after counting their holes from the geometry
  fig_panels.py                Draws the eleven new panels of Figure 2
figures/
  chord_counterexample.pdf     Figure 8
  q3_bounds.pdf                Figure 9
  exact_polyforms.pdf          The polyforms of exact_g.py with fewer tiles than in the first version
  figure2/                     The eleven new panels of Figure 2 (P,Q,Hh_crystal.png)
data/                          The polyforms found by exact_g.py, one file per entry (g_P_Q_hH.txt)
  symmetric/                   Two polyforms with as few tiles, invariant under a symmetry (Figure 2)
expected_output/               What each program prints, one file per program
requirements.txt               Python dependencies
CITATION.cff                   Citation metadata
LICENSE                        Licenses by part: MIT, CC BY 4.0, GPL-3.0
README.md                      This file
```

---

## How to run

Run everything from the repository root. The runtimes below were measured on an Apple M5 Pro laptop
under macOS 26.7.1.

### The MEGL program (Java)

It needs a Java Development Kit, version 16 or later, with `javac` and `java` on the `PATH` (tested
with OpenJDK 26.0.1).

```
./build_java.sh                  # compiles megl-polyforms/ into build/classes, under a second
./table1_java.sh > run.txt       # the 36 runs of the table below, about 3.5 minutes
diff run.txt expected_output/SimplePolyformChecker.txt
```

A single run is

```
java -cp build/classes SimplePolyformChecker P Q RINGS TILES
```

for the $\lbrace P,Q\rbrace$-tessellation, inside the central tile and RINGS rings of tiles around it (RINGS = 2
is the region $A_{p,q}(3)$ of Section 3), with at most TILES tiles. It prints the largest number of
holes among the polyforms it reaches, then the fewest tiles with which it reaches that number, and
those tiles as (ring, position) pairs. For instance:

```
$ java -cp build/classes SimplePolyformChecker 5 4 2 9
In the {5,4} tessellation with 2 rings, the best result with up to 9 tiles had 1 holes.
A minimal animal that met this result had 9 tiles: (0,0), (1,0), (1,2), (2,3), (2,4), (2,5), (2,6), (2,7), (2,8)
```

### Table 1 with the MEGL program

The table gives each entry $n$ of Table 1 in the first arXiv version, found by this program, in row
$h$, with the result of the run with RINGS = 2 and TILES = $n$. **Bold**: the program finds $h$ holes
with exactly $n$ tiles. "$`n`$: $`m`$": it first reaches $h$ holes with $m$ tiles (seen
in the run for the next entry of the column). "fewer holes": within $n$ tiles it reaches fewer than
$h$ holes. "over 3 min": stopped after 3 minutes. "not run": the entry above was stopped.

| $h$ | $\lbrace 3,7\rbrace$ | $\lbrace 3,8\rbrace$ | $\lbrace 4,5\rbrace$ | $\lbrace 4,6\rbrace$ | $\lbrace 5,4\rbrace$ | $\lbrace 5,5\rbrace$ | $\lbrace 6,4\rbrace$ | $\lbrace 7,3\rbrace$ |
|---|---|---|---|---|---|---|---|---|
| 1 | **11** | **13** | **10** | **13** | **9** | **13** | **11** | **7** |
| 2 | 18: 19 | 22: 23 | **17** | **23** | **15** | **23** | **19** | **12** |
| 3 | 25: 26 | 31: 32 | **24** | **33** | **21** | **33** | **27** | **17** |
| 4 | 31: 33 | 40: 41 | **31** | 42: 43 | **27** | 43: over 3 min | 35: over 3 min | 22: fewer holes |
| 5 | 39: fewer holes | 48: fewer holes | **38** | 52: fewer holes | **33** | 53: not run | 43: not run | 26: fewer holes |

Runs with $h \le 3$ take at most 21 s each; the longest finished run, $\lbrace 4,6\rbrace$ with 52 tiles, takes
89 s. The four entries left out of `table1_java.sh` are the runs `SimplePolyformChecker 5 5 2 43`,
`5 5 2 53`, `6 4 2 35` and `6 4 2 43`, not run here to the end.

Section 3 of the paper explains that the search is not exhaustive: it starts from a fixed tile and
adds each new tile next to the most recently added one, which can miss the smallest polyforms,
especially when $p = 3$. Within RINGS = 2 a $\lbrace 7,3\rbrace$-polyform has at most three holes (a hole cannot
contain a tile of the outer ring, and the central tile and the seven tiles around it contain at most
three pairwise non-adjacent tiles); the integer-programming search of `python/exact_holes.py` finds
the whole $\lbrace 7,3\rbrace$ column. With RINGS = 3, the runs for $\lbrace 3,7\rbrace$ with 18 tiles and $\lbrace 3,8\rbrace$ with
22 tiles still reach only one hole, and those for $\lbrace 4,6\rbrace$ with 42 tiles and $\lbrace 7,3\rbrace$ with 22 tiles
did not finish within 3 minutes. The exhaustive search of `python/exact_g.py` among the polyforms that
contain the central tile finds, already inside $A_{p,q}(3)$, polyforms with fewer tiles than ten of
these entries, and inside $A_{5,4}(4)$ an eleventh; these smaller values are the entries of Table 1 in the
journal version (see [the exact search below](#computing-g-in-a-region)).

### The Python scripts

```
pip install -r requirements.txt
python3 python/check_error_term.py                             # Lemma 4.4                         2 min
python3 python/check_prop52.py                                 # Prop. 5.2, Figure 8, Lemma 5.3    41 s
python3 python/q3_bounds.py                                    # Thm 5.6, Cor. 5.7, Table 3        2 s
python3 python/exact_holes.py                                  # Table 3 search, {7,3} column      97 s
python3 python/fig_chord.py figures/chord_counterexample.pdf   # Figure 8                          1 s
python3 python/fig_q3_bounds.py figures/q3_bounds.pdf          # Figure 9                          3 s
python3 python/table2.py                                       # Table 2                           1 s
python3 python/exact_g.py --selftest                           # checks of the integer program     53 s
python3 python/exact_g.py --table1                             # Table 1 in regions, data/         41 min
python3 python/exact_g.py --beyond                             # h = 6, 7, 8, data/                33 min
python3 python/exact_g.py --check data/*.txt data/symmetric/*.txt  # re-verifies the polyforms     2 s
python3 python/fig_exact.py figures/exact_polyforms.pdf        # the eleven improved entries       3 s
python3 python/fig_panels.py figures/figure2                   # the new panels of Figure 2        3 s
python3 python/check_region_minima.py --table1 --workers 16 --time-limit 14400   # second solver, Table 1       12 h 33 min
python3 python/check_region_minima.py --beyond --workers 16 --time-limit 14400   # second solver, h = 6, 7, 8   48 min
```

The two polyforms of `data/symmetric/` are written by

```
python3 python/exact_g.py 4 5 4 --symmetric --save data/symmetric/g_4_5_h4.txt     # 51 s
python3 python/exact_g.py 4 6 5 --symmetric --save data/symmetric/g_4_6_h5.txt     # 4 min
```

and `expected_output/exact_g_symmetric.txt` is the output of `python3 python/exact_g.py P Q H --symmetric`
for the eleven improved entries, in the order of Table 1 (about 40 minutes in all).

Tested with Python 3.11.5, numpy 1.26.4, scipy 1.17.1 and matplotlib 3.7.2. `tess.py`, `geometry.py`
and `puncture.py` are modules used by the other scripts. `check_error_term.py`, `check_prop52.py`,
`q3_bounds.py` and `table2.py` use only the standard library; `exact_holes.py` and `exact_g.py` need
numpy and scipy (1.9 or later, for `scipy.optimize.milp`), and the four figure scripts need
matplotlib. `check_region_minima.py` needs OR-Tools (`pip install ortools`) in addition to numpy and
scipy; it was run with OR-Tools 9.15, which requires numpy 2 (numpy 2.3.5, scipy 1.17.1), with 16 workers
on a laptop with 18 cores (`--workers`, default 8; with very few workers CP-SAT can be much slower). `q3_bounds.py` and `fig_q3_bounds.py` take the largest $h$ as an optional argument
(default 120), and `python3 python/exact_holes.py P LAYERS H ...` runs the search in one region (see
its docstring).

`python3 python/exact_g.py P Q H [-K LAYERS] [--time-limit SECONDS] [--save FILE] [--larger-holes]`
computes one entry: the fewest tiles of a $\lbrace P,Q\rbrace$-polyform with $H$ holes containing the central
tile inside $A_{P,Q}(\mathrm{LAYERS})$ (by default the region used for Table 1), with a time limit of
600 seconds by default; with `--larger-holes` it then looks, in the same region, for a polyform with as
few tiles and $H$ holes, one of which has two or more tiles. `--table1` and `--beyond` run the entries
of Table 1 and those with $6 \le h \le 8$, print a summary table, and write each polyform found to
`data/` (another directory with `--data DIR`). The time of each solve is printed on the standard error
stream, so the standard output is the same on every run with the same versions of scipy and HiGHS;
another version may return another polyform with the same number of tiles when several attain the
minimum, and then the tile lists and their hole sizes, interior vertices and perimeters in
`expected_output/` may differ.

A failed check stops a script with an `AssertionError` or ends it with a non-zero exit status (so do
not run them with `python3 -O`, which removes assertions). What each script prints is in
`expected_output/`; the random polyforms of `check_prop52.py` come from a fixed seed, so every output
is the same on every run:

```
python3 python/check_prop52.py | diff - expected_output/check_prop52.txt
```

`figures/chord_counterexample.pdf` and `figures/q3_bounds.pdf` are Figures 8 and 9 as printed in the
paper, and `figures/figure2/` holds the eleven panels of Figure 2 that show the polyforms found by
`exact_g.py`, as printed in the paper; `figures/exact_polyforms.pdf` is drawn by `fig_exact.py` from
`data/`.

---

<a id="computing-g-in-a-region"></a>

## Computing $g_{p,q}(h)$ in a region

`python/exact_g.py` computes, for a tessellation $\lbrace p,q\rbrace$, a number of holes $h$ and a number of
layers $K$, the fewest tiles of a polyform with exactly $h$ holes among the polyforms that contain the
central tile of $A_{p,q}(K)$ (Definition 3.1) and lie inside $A_{p,q}(K)$, and proves that no polyform
of this kind has fewer tiles. We call this number the region minimum. Since the symmetries of the
tessellation act transitively on its tiles, every polyform is congruent to one that contains the
central tile, although that one may not lie inside $A_{p,q}(K)$. The region minimum is therefore an
upper bound for $g_{p,q}(h)$, attained by the polyform found, and it is $g_{p,q}(h)$ when it equals a
lower bound proved in the paper.

### The method

A polyform $A$ is a finite set of tiles whose dual graph is connected (its interior is connected
exactly when its dual graph is). As a closed subset of the plane it is a connected finite 2-complex,
made of its tiles and of their edges and vertices, and by Alexander duality its first Betti number is
the number of bounded components of its complement, that is, its number of holes $h(A)$. Hence

$$1 - h(A) = \chi(A) = V(A) - E(A) + |A|,$$

where $V(A)$ and $E(A)$ are the numbers of vertices and edges of the tiles of $A$. The Euler
characteristic is a sum of local terms. If $k \ge 1$ of the $q$ tiles at a vertex $v$ belong to $A$
and form $r$ maximal runs in the cyclic order around $v$ ($r = 0$ when $k = q$), then $v$ lies on
$k + r$ edges of $A$. Counting each vertex once, each edge half at each of its endpoints and each tile
$1/p$ at each of its vertices gives

$$h(A) - 1 = \sum_v \varphi_v, \qquad \varphi_v = \frac{k + r}{2} - \frac{k}{p} - 1 \ \text{ if } k \ge 1, \qquad \varphi_v = 0 \ \text{ if } k = 0 .$$

The integer program has a binary variable $x_t$ for each tile $t$ of the region ($x_t = 1$ when
$t \in A$; tile 0 is the central tile) and, for each vertex $v$ of the region and each set $S$ of
tiles of the region at $v$, a variable $\lambda_{v,S} \ge 0$, meaning that the tiles of $A$ at $v$ are
exactly those of $S$:

$$\sum_S \lambda_{v,S} = 1, \qquad \sum_{S \ni t} \lambda_{v,S} = x_t, \qquad \sum_v \sum_S \varphi(S) \ \lambda_{v,S} = h - 1, \qquad x_0 = 1 .$$

For each edge $e$ between two tiles $a, b$ of the region, a variable $u_e$ equals the sum of
$\lambda_{v,S}$ over the sets $S$ that contain $a$ and $b$, at each endpoint $v$ of $e$; a flow from the
central tile, which delivers one unit to every other tile of $A$ through edges with $u_e = 1$, makes
$A$ edge-connected. The objective is $\sum_t x_t$. When $x$ is integral, each $\lambda_{v,\cdot}$ is the
indicator of the set of tiles of $A$ at $v$, so the constraints say exactly that $A$ is a polyform with
$h$ holes that contains the central tile, and the optimum is the region minimum. The variables
$\lambda_{v,S}$ make the linear relaxation strong enough for HiGHS, through `scipy.optimize.milp`, to
prove optimality within minutes in regions of several hundred tiles.

**Checks.** `python3 python/exact_g.py --selftest` compares $1 + \sum_v \varphi_v$ with the flood fill
of `tess.py` on 3,300 polyforms, obtained from $A_{p,q}(3)$ in 11 tessellations by deleting random
tiles while keeping edge-connectivity, which have up to five holes, holes of several tiles and vertices
where the polyform meets itself; and it checks that the region minimum for $h = 1$ inside
$A_{p,q}(3)$ is $pq - 2p - q + 3$, the value of $g_{p,q}(1)$ in Theorem 1.2, in 18 tessellations.
Every polyform the program returns is checked again from its list of tiles alone, with the routines of
`tess.py`: its edge-connectivity (`Tessellation.is_connected`) and its holes, by a flood fill of the
complement (`Tessellation.holes`) in a tessellation with one more layer than the region.
`python/fig_exact.py` counts the holes of the polyforms it draws once more, from their boundary curves
in the Klein model.

**Certification.** `python/table2.py` computes the lower bounds of the paper from $P_{min}$: the least
$n$ with $M(n,h) \ge h$, written $n_M(h)$, since no polyform with $n$ tiles has $h$ holes when
$M(n,h) < h$ (Corollary 2.2; for $p = 3$, Lemma 2.1 is proved separately in the paper), and, for
$q = 3$ and $p \ge 7$, the bound $n_3(h)$ of Theorem 5.6. When the region minimum equals the larger
of the two, it is $g_{p,q}(h)$.

### Results for Table 1

`python3 python/exact_g.py --table1` solves the 40 entries of Table 1, in the regions $A_{3,7}(4)$,
$A_{3,8}(4)$, $A_{4,5}(4)$, $A_{4,6}(4)$, $A_{5,4}(5)$, $A_{5,5}(4)$, $A_{6,4}(4)$ and $A_{7,3}(7)$,
chosen so that every entry is solved to optimality within the time limit of 600 seconds (inside
$A_{4,5}(5)$ and $A_{6,4}(5)$ the entry $h = 5$ was not solved within the limit in our runs; the best
polyforms found had 36 and 42 tiles, as in the smaller regions). Its output is
`expected_output/exact_g_table1.txt`, and the polyforms are in `data/`. The region minima are the
entries of Table 1 in the journal version. In the table, the column "First version" gives the entry of
Table 1 in the first arXiv version, found by the program of Section 3, and a bold region minimum is
smaller than it; the lower bound is $n_M(h)$ of Corollary 2.2, or $n_3(h)$ of Theorem 5.6 for
$\lbrace 7,3\rbrace$; the column $g_{p,q}(h)$ is filled when the region minimum
equals the lower bound, and for $\lbrace 5,4\rbrace$ with $h = 2$, where Proposition 3.4 proves it; the holes are the numbers of tiles of the holes of the polyform found, and
$p_o$ is its outer perimeter. Time: the solve, model construction included, on the laptop of
[How to run](#how-to-run), while the run for $h = 6, 7, 8$ below went on at the same time.

| $\lbrace p,q\rbrace$ | $h$ | First version | Region minimum | Region (tiles) | Time | Lower bound | $g_{p,q}(h)$ | Holes | $p_o$, $P_{min}(n+h)$ |
|---|---|---|---|---|---|---|---|---|---|
| $\lbrace 3,7\rbrace$ | 1 | 11 | 11 | $A(4)$, 181 | 11 s | 11 (Cor. 2.2) | 11 | 1 | 10, 10 |
| $\lbrace 3,7\rbrace$ | 2 | 18 | 18 | $A(4)$, 181 | 16 s | 18 (Cor. 2.2) | 18 | 1,1 | 14, 14 |
| $\lbrace 3,7\rbrace$ | 3 | 25 | 25 | $A(4)$, 181 | 20 s | 25 (Cor. 2.2) | 25 | 1,1,1 | 18, 18 |
| $\lbrace 3,7\rbrace$ | 4 | 31 | 31 | $A(4)$, 181 | 19 s | 31 (Cor. 2.2) | 31 | 1,1,1,1 | 21, 21 |
| $\lbrace 3,7\rbrace$ | 5 | 39 | **38** | $A(4)$, 181 | 12 s | 38 (Cor. 2.2) | 38 | 1,1,1,1,1 | 25, 25 |
| $\lbrace 3,8\rbrace$ | 1 | 13 | 13 | $A(4)$, 361 | 54 s | 13 (Cor. 2.2) | 13 | 1 | 12, 12 |
| $\lbrace 3,8\rbrace$ | 2 | 22 | 22 | $A(4)$, 361 | 68 s | 22 (Cor. 2.2) | 22 | 1,1 | 18, 18 |
| $\lbrace 3,8\rbrace$ | 3 | 31 | 31 | $A(4)$, 361 | 59 s | 31 (Cor. 2.2) | 31 | 1,1,1 | 24, 24 |
| $\lbrace 3,8\rbrace$ | 4 | 40 | 40 | $A(4)$, 361 | 77 s | 40 (Cor. 2.2) | 40 | 1,1,1,1 | 30, 30 |
| $\lbrace 3,8\rbrace$ | 5 | 48 | 48 | $A(4)$, 361 | 63 s | 48 (Cor. 2.2) | 48 | 1,1,1,1,1 | 35, 35 |
| $\lbrace 4,5\rbrace$ | 1 | 10 | 10 | $A(4)$, 241 | 12 s | 10 (Cor. 2.2) | 10 | 1 | 18, 18 |
| $\lbrace 4,5\rbrace$ | 2 | 17 | 17 | $A(4)$, 241 | 11 s | 16 (Cor. 2.2) |  | 1,1 | 28, 28 |
| $\lbrace 4,5\rbrace$ | 3 | 24 | **23** | $A(4)$, 241 | 21 s | 23 (Cor. 2.2) | 23 | 1,1,1 | 36, 36 |
| $\lbrace 4,5\rbrace$ | 4 | 31 | **30** | $A(4)$, 241 | 21 s | 29 (Cor. 2.2) |  | 1,1,1,1 | 46, 46 |
| $\lbrace 4,5\rbrace$ | 5 | 38 | **36** | $A(4)$, 241 | 8.6 s | 35 (Cor. 2.2) |  | 1,1,1,1,1 | 54, 54 |
| $\lbrace 4,6\rbrace$ | 1 | 13 | 13 | $A(4)$, 673 | 57 s | 13 (Cor. 2.2) | 13 | 1 | 24, 24 |
| $\lbrace 4,6\rbrace$ | 2 | 23 | 23 | $A(4)$, 673 | 71 s | 22 (Cor. 2.2) |  | 1,1 | 40, 40 |
| $\lbrace 4,6\rbrace$ | 3 | 33 | **32** | $A(4)$, 673 | 92 s | 32 (Cor. 2.2) | 32 | 1,1,1 | 54, 54 |
| $\lbrace 4,6\rbrace$ | 4 | 42 | 42 | $A(4)$, 673 | 149 s | 41 (Cor. 2.2) |  | 1,1,1,1 | 70, 70 |
| $\lbrace 4,6\rbrace$ | 5 | 52 | **51** | $A(4)$, 673 | 111 s | 50 (Cor. 2.2) |  | 1,1,1,1,1 | 84, 84 |
| $\lbrace 5,4\rbrace$ | 1 | 9 | 9 | $A(5)$, 761 | 60 s | 9 (Cor. 2.2) | 9 | 1 | 24, 24 |
| $\lbrace 5,4\rbrace$ | 2 | 15 | 15 | $A(5)$, 761 | 86 s | 14 (Cor. 2.2) | 15 (Prop. 3.4) | 1,1 | 37, 37 |
| $\lbrace 5,4\rbrace$ | 3 | 21 | 21 | $A(5)$, 761 | 90 s | 20 (Cor. 2.2) |  | 1,1,1 | 50, 48 |
| $\lbrace 5,4\rbrace$ | 4 | 27 | **26** | $A(5)$, 761 | 83 s | 25 (Cor. 2.2) |  | 1,1,1,1 | 60, 60 |
| $\lbrace 5,4\rbrace$ | 5 | 33 | **32** | $A(5)$, 761 | 175 s | 31 (Cor. 2.2) |  | 1,1,1,1,1 | 73, 71 |
| $\lbrace 5,5\rbrace$ | 1 | 13 | 13 | $A(4)$, 841 | 35 s | 13 (Cor. 2.2) | 13 | 1 | 36, 36 |
| $\lbrace 5,5\rbrace$ | 2 | 23 | 23 | $A(4)$, 841 | 58 s | 22 (Cor. 2.2) |  | 1,1 | 61, 61 |
| $\lbrace 5,5\rbrace$ | 3 | 33 | 33 | $A(4)$, 841 | 63 s | 32 (Cor. 2.2) |  | 1,1,1 | 86, 86 |
| $\lbrace 5,5\rbrace$ | 4 | 43 | **42** | $A(4)$, 841 | 64 s | 41 (Cor. 2.2) |  | 1,1,1,1 | 108, 108 |
| $\lbrace 5,5\rbrace$ | 5 | 53 | **52** | $A(4)$, 841 | 32 s | 51 (Cor. 2.2) |  | 1,1,1,1,1 | 133, 133 |
| $\lbrace 6,4\rbrace$ | 1 | 11 | 11 | $A(4)$, 505 | 16 s | 11 (Cor. 2.2) | 11 | 1 | 40, 40 |
| $\lbrace 6,4\rbrace$ | 2 | 19 | 19 | $A(4)$, 505 | 20 s | 18 (Cor. 2.2) |  | 1,1 | 66, 66 |
| $\lbrace 6,4\rbrace$ | 3 | 27 | 27 | $A(4)$, 505 | 18 s | 26 (Cor. 2.2) |  | 1,1,1 | 92, 92 |
| $\lbrace 6,4\rbrace$ | 4 | 35 | 35 | $A(4)$, 505 | 32 s | 34 (Cor. 2.2) |  | 1,1,1,1 | 118, 116 |
| $\lbrace 6,4\rbrace$ | 5 | 43 | **42** | $A(4)$, 505 | 39 s | 41 (Cor. 2.2) |  | 1,1,1,1,1 | 140, 140 |
| $\lbrace 7,3\rbrace$ | 1 | 7 | 7 | $A(7)$, 1625 | 82 s | 7 (Cor. 2.2) | 7 | 1 | 28, 28 |
| $\lbrace 7,3\rbrace$ | 2 | 12 | 12 | $A(7)$, 1625 | 107 s | 12 (Thm 5.6) | 12 | 1,1 | 44, 44 |
| $\lbrace 7,3\rbrace$ | 3 | 17 | 17 | $A(7)$, 1625 | 120 s | 16 (Thm 5.6) |  | 1,1,1 | 60, 58 |
| $\lbrace 7,3\rbrace$ | 4 | 22 | 22 | $A(7)$, 1625 | 166 s | 20 (Thm 5.6) |  | 1,1,1,1 | 74, 72 |
| $\lbrace 7,3\rbrace$ | 5 | 26 | 26 | $A(7)$, 1625 | 122 s | 24 (Thm 5.6) |  | 1,1,1,1,1 | 85, 83 |

### Findings

**The entries shaded in the first version.** In each of these 15 entries the region minimum equals the
entry, which is the lower bound of the paper.

**Eleven improved entries.** In 11 of the 25 entries left unshaded in the first version, the region
contains a polyform with fewer tiles. Table 1 of the journal version gives these smaller values, and
shades the three that meet the lower bound:

| $\lbrace p,q\rbrace$, $h$ | $\lbrace 3,7\rbrace$, 5 | $\lbrace 4,5\rbrace$, 3 | $\lbrace 4,5\rbrace$, 4 | $\lbrace 4,5\rbrace$, 5 | $\lbrace 4,6\rbrace$, 3 | $\lbrace 4,6\rbrace$, 5 | $\lbrace 5,4\rbrace$, 4 | $\lbrace 5,4\rbrace$, 5 | $\lbrace 5,5\rbrace$, 4 | $\lbrace 5,5\rbrace$, 5 | $\lbrace 6,4\rbrace$, 5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| First version | 39 | 24 | 31 | 38 | 33 | 52 | 27 | 33 | 43 | 53 | 43 |
| Region minimum (journal version) | **38** | **23** | 30 | 36 | **32** | 51 | 26 | 32 | 42 | 52 | 42 |
| Lower bound $n_M(h)$ | 38 | 23 | 29 | 35 | 32 | 50 | 25 | 31 | 41 | 51 | 41 |

In the three entries in bold the region minimum equals the lower bound of Corollary 2.2, so

$$g_{3,7}(5) = 38, \qquad g_{4,5}(3) = 23, \qquad g_{4,6}(3) = 32 .$$

The eleven polyforms are drawn in `figures/exact_polyforms.pdf`, and in Figure 2 (`figures/figure2/`;
for $\lbrace 4,5\rbrace$ with $h = 4$ and $\lbrace 4,6\rbrace$ with $h = 5$ the panel shows the symmetric polyform of
`data/symmetric/`, see below). For all of them except $\lbrace 5,4\rbrace$ with $h = 5$, a polyform with the same
number of tiles and holes already lies inside $A_{p,q}(3)$, the region of the search of Section 3, and
contains its central tile (`python3 python/exact_g.py P Q H -K 3`, under three seconds each); inside
$A_{5,4}(3)$ the minimum for $h = 5$ is 36.

**The other entries.** In the 14 other entries unshaded in the first version, the region minimum equals
the entry, unchanged in the journal version, which shades two of them, $g_{7,3}(2) = 12$
(Theorem 5.6) and $g_{5,4}(2) = 15$ (Proposition 3.4). For $q > 3$, each of the 17 entries whose value is still open exceeds the lower
bound $n_M(h)$ by exactly one tile, so $g_{p,q}(h)$ is one of two consecutive numbers there. For $\lbrace 7,3\rbrace$ the region
minima 17, 22 and 26 for $h = 3, 4, 5$, now among polyforms with holes of any shape inside
$A_{7,3}(7)$, agree with the search of `exact_holes.py`, which allows only single-tile holes; they
exceed the lower bound $n_3(h)$ of Theorem 5.6 by 1, 2 and 2.

**Structure of the polyforms found.** Every polyform found has only single-tile holes. Whether
another polyform with as few tiles has a larger hole is a separate question, which
`python3 python/exact_g.py P Q H --larger-holes` answers inside the same region. There is none for
$h \le 2$ in all eight tessellations, for $\lbrace 3,7\rbrace$ with $h = 3, 4$, $\lbrace 4,5\rbrace$ with $h = 3, 4, 5$,
$\lbrace 4,6\rbrace$ with $h = 3, 5$, $\lbrace 5,4\rbrace$ and $\lbrace 5,5\rbrace$ with $h = 4$, and $\lbrace 6,4\rbrace$ with $h = 3, 4, 5$:
there, every polyform of the region with the region minimum of tiles has only single-tile holes. For
$\lbrace 3,7\rbrace$ with $h = 5$, $\lbrace 3,8\rbrace$ with $h = 3, 4, 5$, $\lbrace 4,6\rbrace$ with $h = 4$, and $\lbrace 5,4\rbrace$ and
$\lbrace 5,5\rbrace$ with $h = 3, 5$, the check did not finish within 600 seconds. For $\lbrace 7,3\rbrace$ the answer is
the same for every polyform, not only inside a region, by the remark after Theorem 5.6: a polyform
whose slack $(p+2)(M_3(n,h) - h)$ is less than $p - 2 = 5$ has only single-tile holes, and the slack
is 0, 0, 2, 4, 4 for the region minima with $h = 1, \dots, 5$.

For $q > 3$, the dual graph of every polyform found is a tree, so it has no interior vertex, and its
outer perimeter is $P_{min}(n+h)$, except for $\lbrace 5,4\rbrace$ with $h = 3$ and 5 and for $\lbrace 6,4\rbrace$ with
$h = 4$, where it is $P_{min}(n+h) + 2$. In the other 32 entries with $q > 3$ the polyform found is
therefore efficiently structured (Definition 1.3), so $M(n,h) = h$ by Lemma 2.3; in the 17
entries of Table 1 with $q > 3$ shaded by the lower bound, the three new exact values among them, it
is minimally efficiently structured (Definition 1.4), so Theorem 1.5 applies to it. The one other
shaded entry with $q > 3$, $g_{5,4}(2) = 15$, is proved in Proposition 3.4: with $h = 2$, no
$\lbrace 5,4\rbrace$-polyform is minimally efficiently structured, although crystallized ones exist, so the
converse of Theorem 1.5 fails there. For $\lbrace 7,3\rbrace$, whose polyforms with holes always have
cycles in their dual graphs, the polyforms found for $h = 3, 4, 5$ have an outer perimeter that exceeds
$P_{min}(n+h)$ by 2, and those for $h = 4$ and 5 have one interior vertex.

**The central tile.** A polyform inside $A_{p,q}(K)$ that does not contain the central tile is
congruent to one that does, but the latter may lie only in a larger region. For instance, the
polyform with 33 tiles and five holes that the program of Section 3 finds inside $A_{5,4}(3)$ has the
central tile as one of its holes, while the region minimum inside $A_{5,4}(3)$ is 36; inside
$A_{5,4}(4)$ it is 32.

**A second computation.** `python3 python/check_region_minima.py --table1` recomputes the 40 region
minima with a second implementation and a second solver: CP-SAT, from OR-Tools, a solver of a
different kind (constraint programming with clause learning, on integer variables, where HiGHS solves
linear relaxations in floating point). It shares with `exact_g.py` only the
tessellation of `tess.py`: the cyclic order of the tiles around a vertex comes from the geometry
(`geometry.embed`), the Euler characteristic is written both locally, counting the edges at each
vertex one by one, and globally as $V(A) - E(A) + |A|$, and connectivity is again a flow. For an entry
with region minimum $n$ and lower bound $L$ (no polyform at all has fewer than $L$ tiles, by Corollary
2.2 or Theorem 5.6), it minimizes the number of tiles over the polyforms of the region with $h$ holes
and at most $n$ tiles, and either proves that this minimum is $n$ or, when $n = L$, stops at the first
polyform with $n$ tiles, which is then a minimum; the holes of every polyform found are counted by the
flood fill of `tess.py`. With 16 workers and a limit of four hours for each entry, it confirms 61 of
the 64 region minima: the 24 entries with $6 \le h \le 8$, and 37 of the 40 entries of Table 1; 26 of
these 61 minima meet the lower bound $L$, and CP-SAT proves the other 35. The three entries it does
not confirm are $\lbrace 7,3\rbrace$ with $h = 3, 4, 5$, inside $A_{7,3}(7)$ (1625 tiles): within four hours, it
found no polyform with at most 17 tiles for $h = 3$, and for $h = 4$ and $h = 5$ it found polyforms
with 22 and 26 tiles, the region minima of `exact_g.py`, without proving that there are none with
fewer (its lower bounds were 13 and 25). These three region minima rest on `exact_g.py` alone; in
Table 1 they are upper bounds for $g_{7,3}(h)$, above the lower bounds 16, 20 and 24 of Theorem 5.6.
Output: `expected_output/check_region_minima.txt` (the run with `--table1`, then the run with
`--beyond`). The entries that reach the time limit may end with other bounds on another machine, and
another polyform with the same number of tiles may be found when several attain the minimum.

**Symmetric polyforms.** `python3 python/exact_g.py P Q H --symmetric` looks, once the region minimum
$n$ is proved, for a polyform of the region with $n$ tiles that is invariant under a symmetry of the
tessellation fixing the central tile: a reflection in a line through its centre and one of its vertices
or the midpoint of one of its edges, or a rotation about its centre. Among the eleven improved entries
there is one for $\lbrace 4,5\rbrace$ with $h = 4$, invariant under a reflection in a line through the midpoint of
an edge, and one for $\lbrace 4,6\rbrace$ with $h = 5$, invariant under a reflection in a line through a vertex;
there is none for the other nine (output: `expected_output/exact_g_symmetric.txt`). These two polyforms,
in `data/symmetric/`, are the ones drawn in Figure 2; like the polyforms of `data/` for these entries,
they have only single-tile holes, their dual graphs are trees, and their outer perimeter is
$P_{min}(n+h)$.

### Beyond $h = 5$

`python3 python/exact_g.py --beyond` solves the entries with $h = 6, 7, 8$ in the same
tessellations, inside $A_{3,7}(4)$, $A_{3,8}(4)$, $A_{4,5}(4)$, $A_{4,6}(4)$, $A_{5,4}(5)$,
$A_{5,5}(4)$, $A_{6,4}(4)$ and $A_{7,3}(6)$; every entry is solved to optimality (output:
`expected_output/exact_g_beyond.txt`, polyforms in `data/`). The columns are those of the table
above, without Table 1.

| $\lbrace p,q\rbrace$ | $h$ | Region minimum | Region (tiles) | Time | Lower bound | $g_{p,q}(h)$ | Holes | $p_o$, $P_{min}(n+h)$ |
|---|---|---|---|---|---|---|---|---|
| $\lbrace 3,7\rbrace$ | 6 | 44 | $A(4)$, 181 | 26 s | 44 (Cor. 2.2) | 44 | 1,1,1,1,1,1 | 28, 28 |
| $\lbrace 3,7\rbrace$ | 7 | 51 | $A(4)$, 181 | 36 s | 51 (Cor. 2.2) | 51 | 1,1,1,1,1,1,1 | 32, 32 |
| $\lbrace 3,7\rbrace$ | 8 | 57 | $A(4)$, 181 | 10 s | 57 (Cor. 2.2) | 57 | 1,1,1,1,1,1,1,1 | 35, 35 |
| $\lbrace 3,8\rbrace$ | 6 | 57 | $A(4)$, 361 | 102 s | 57 (Cor. 2.2) | 57 | 1,1,1,1,1,1 | 41, 41 |
| $\lbrace 3,8\rbrace$ | 7 | 65 | $A(4)$, 361 | 96 s | 65 (Cor. 2.2) | 65 | 1,1,1,1,1,1,1 | 46, 46 |
| $\lbrace 3,8\rbrace$ | 8 | 74 | $A(4)$, 361 | 131 s | 74 (Cor. 2.2) | 74 | 1,1,1,1,1,1,1,1 | 52, 52 |
| $\lbrace 4,5\rbrace$ | 6 | 42 | $A(4)$, 241 | 20 s | 41 (Cor. 2.2) |  | 1,1,1,1,1,1 | 62, 62 |
| $\lbrace 4,5\rbrace$ | 7 | 48 | $A(4)$, 241 | 20 s | 47 (Cor. 2.2) |  | 1,1,1,1,1,1,1 | 70, 70 |
| $\lbrace 4,5\rbrace$ | 8 | 55 | $A(4)$, 241 | 22 s | 53 (Cor. 2.2) |  | 1,1,1,1,1,1,1,1 | 80, 80 |
| $\lbrace 4,6\rbrace$ | 6 | 60 | $A(4)$, 673 | 119 s | 60 (Cor. 2.2) | 60 | 1,1,1,1,1,1 | 98, 98 |
| $\lbrace 4,6\rbrace$ | 7 | 70 | $A(4)$, 673 | 99 s | 69 (Cor. 2.2) |  | 1,1,1,1,1,1,1 | 114, 114 |
| $\lbrace 4,6\rbrace$ | 8 | 79 | $A(4)$, 673 | 130 s | 78 (Cor. 2.2) |  | 1,1,1,1,1,1,1,1 | 128, 128 |
| $\lbrace 5,4\rbrace$ | 6 | 37 | $A(5)$, 761 | 117 s | 36 (Cor. 2.2) |  | 1,1,1,1,1,1 | 83, 83 |
| $\lbrace 5,4\rbrace$ | 7 | 43 | $A(5)$, 761 | 133 s | 41 (Cor. 2.2) |  | 1,1,1,1,1,1,1 | 96, 94 |
| $\lbrace 5,4\rbrace$ | 8 | 48 | $A(5)$, 761 | 60 s | 47 (Cor. 2.2) |  | 1,1,1,1,1,1,1,1 | 106, 104 |
| $\lbrace 5,5\rbrace$ | 6 | 62 | $A(4)$, 841 | 156 s | 60 (Cor. 2.2) |  | 1,1,1,1,1,1 | 158, 158 |
| $\lbrace 5,5\rbrace$ | 7 | 71 | $A(4)$, 841 | 38 s | 70 (Cor. 2.2) |  | 1,1,1,1,1,1,1 | 180, 180 |
| $\lbrace 5,5\rbrace$ | 8 | 81 | $A(4)$, 841 | 107 s | 79 (Cor. 2.2) |  | 1,1,1,1,1,1,1,1 | 205, 205 |
| $\lbrace 6,4\rbrace$ | 6 | 50 | $A(4)$, 505 | 25 s | 49 (Cor. 2.2) |  | 1,1,1,1,1,1 | 166, 164 |
| $\lbrace 6,4\rbrace$ | 7 | 58 | $A(4)$, 505 | 44 s | 56 (Cor. 2.2) |  | 1,1,1,1,1,1,1 | 192, 190 |
| $\lbrace 6,4\rbrace$ | 8 | 65 | $A(4)$, 505 | 39 s | 64 (Cor. 2.2) |  | 1,1,1,1,1,1,1,1 | 214, 214 |
| $\lbrace 7,3\rbrace$ | 6 | 30 | $A(6)$, 617 | 92 s | 29 (Thm 5.6) |  | 1,1,1,1,1,1 | 96, 94 |
| $\lbrace 7,3\rbrace$ | 7 | 35 | $A(6)$, 617 | 74 s | 33 (Thm 5.6) |  | 1,1,1,1,1,1,1 | 110, 108 |
| $\lbrace 7,3\rbrace$ | 8 | 40 | $A(6)$, 617 | 270 s | 37 (Thm 5.6) |  | 1,1,1,1,1,1,1,1 | 126, 120 |

Seven of these 24 entries meet the lower bound of the paper, which gives the new values

$$g_{3,7}(6) = 44, \quad g_{3,7}(7) = 51, \quad g_{3,7}(8) = 57, \quad g_{3,8}(6) = 57, \quad g_{3,8}(7) = 65, \quad g_{3,8}(8) = 74, \quad g_{4,6}(6) = 60 .$$

In $\lbrace 3,7\rbrace$ and $\lbrace 3,8\rbrace$ the region minimum equals $n_M(h)$ for every $h \le 8$. All the polyforms
found have only single-tile holes, and for $q > 3$ their dual graphs are trees.

---

## The MEGL polyforms package

`megl-polyforms/` is the program described in Section 3 of the paper, developed by the authors in the
Visualizing Holey Hyperbolic Polyforms project of the Mason Experimental Geometry Lab at George Mason
University, in Fall 2024 and Spring 2025. `build_java.sh` and `table1_java.sh` are additions beside
it. On Java versions: compiling the sources needs Java 16 or later, because they use pattern matching
in `instanceof`, and the classes in `polyforms.jar` are compiled for Java 24 (class-file version 68).
The package also contains an interactive display of tessellations and polyforms, `java -cp
build/classes PolyformDisplayRunner`; it is not used for the results above.

---

## License

By part (see [LICENSE](LICENSE)): the Python code and the two shell scripts under the MIT License;
this README, the other documentation, the figures, the polyforms in `data/` and the expected outputs
under the Creative Commons Attribution 4.0 International License (CC BY 4.0); the MEGL polyforms
package in `megl-polyforms/` under the GNU General Public License, version 3
([megl-polyforms/LICENSE.txt](megl-polyforms/LICENSE.txt)).

---

## How to cite

**The paper.** It has been accepted by *The Electronic Journal of Combinatorics*; until it appears,
please cite the preprint:

```bibtex
@misc{eldridge2026holey,
  title         = {Holey Hyperbolic Polyforms},
  author        = {Summer Eldridge and Adithya Prabha and Aiden Roger and Cooper Roger and
                   {\'E}rika Rold{\'a}n and Rosemberg Toal{\'a}-Enr{\'\i}quez},
  year          = {2026},
  eprint        = {2603.18638},
  archivePrefix = {arXiv},
  primaryClass  = {math.CO},
  note          = {Accepted by The Electronic Journal of Combinatorics},
  url           = {https://arxiv.org/abs/2603.18638}
}
```

**This repository.** Please cite the repository URL,
https://github.com/ErikaRoldanRoa/holey-hyperbolic-polyforms, together with the commit you ran
(`git rev-parse HEAD`); [CITATION.cff](CITATION.cff) holds the metadata.
