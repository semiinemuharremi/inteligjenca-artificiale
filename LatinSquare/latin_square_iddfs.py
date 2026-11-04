"""
Latin Square - Iterative Deepening Depth First Search (IDDFS) me Backtracking
=============================================================================
Lënda: Inteligjenca Artificiale - Faza 1, Detyra 3
Teknikat e Painformuara të Kërkimit (Uninformed Search)

Problemi:
    Për një n të dhënë, ndërto një matricë n x n me numrat 1..n ashtu që
    secili numër shfaqet saktësisht një herë në çdo rresht dhe çdo kolonë.

Përdorimi:
    python latin_square_iddfs.py               # kërkon n nga tastiera
    python latin_square_iddfs.py -n 5          # n = 5
    python latin_square_iddfs.py -n 4 --full   # IDDFS pa thyerje simetrie (hapësira e plotë)
    python latin_square_iddfs.py -n 5 --landscape
    python latin_square_iddfs.py -n 5 --cyclic # ndërtim ciklik (si shembulli i detyrës), për krahasim
    python latin_square_iddfs.py -n 10 -a backtracking   # vetëm backtracking (IDDFS praktik deri n=6)
    python latin_square_iddfs.py -n 6 -t 120   # limit kohe 120 s për çdo algoritëm
"""

import argparse
import sys
import time
from math import factorial, log10

# ---------------------------------------------------------------------------
# 1. REPREZENTIMI
# ---------------------------------------------------------------------------
#   Variablat : X[r][c], r, c ∈ {0..n-1}   (n² variabla)
#   Domeni    : D(X[r][c]) = {1, 2, ..., n}
#   Kufizimet : C1 - AllDifferent(X[r][0..n-1]) për çdo rresht r
#               C2 - AllDifferent(X[0..n-1][c]) për çdo kolonë c
#   Gjendja   : matricë e pjesshme (qelizat mbushen rresht pas rreshti)
#   Veprimi   : vendos një vlerë v ∈ {1..n} në qelizën e ardhshme bosh
#   Qëllimi   : të gjitha n² qelizat janë mbushur dhe C1, C2 plotësohen
#               (thellësia e qëllimit d = numri i qelizave të lira)
#
#   Thyerje simetrie (opsionale, default PO): katror latin "i reduktuar",
#   rreshti i parë = 1..n dhe kolona e parë = 1..n. Çdo katror latin mund
#   të kthehet në formë të reduktuar duke ndërruar rreshtat dhe kolonat,
#   pra nuk humbet asnjë zgjidhje thelbësore. Variabla të lira: (n-1)².
# ---------------------------------------------------------------------------


class LatinSquareIDDFS:
    def __init__(self, n, reduced=True):
        self.n = n
        self.reduced = reduced
        self.grid = [[0] * n for _ in range(n)]
        self.row_used = [0] * n     # bitmask i vlerave të përdorura në rresht
        self.col_used = [0] * n     # bitmask i vlerave të përdorura në kolonë
        if reduced:
            for i in range(n):
                self._set(0, i, i + 1)
                if i > 0:
                    self._set(i, 0, i + 1)
        # qelizat e lira (variablat e kërkimit), rresht pas rreshti
        self.cells = [(r, c) for r in range(n) for c in range(n) if self.grid[r][c] == 0]
        self.goal_depth = len(self.cells)
        self.nodes = 0
        self.backtracks = 0
        self.iterations = []        # (limit, nyje në atë iteracion)
        self.deadline = None

    def _set(self, r, c, v):
        self.grid[r][c] = v
        self.row_used[r] |= 1 << v
        self.col_used[c] |= 1 << v

    def _unset(self, r, c):
        v = self.grid[r][c]
        self.grid[r][c] = 0
        self.row_used[r] &= ~(1 << v)
        self.col_used[c] &= ~(1 << v)

    # ----------------------------------------------- Depth Limited Search (DLS)
    def _dls(self, depth, limit):
        """Kthen 'found', 'cutoff' ose 'failure'."""
        self.nodes += 1
        if self.deadline and (self.nodes & 0xFFFF) == 0 and time.time() > self.deadline:
            raise TimeoutError
        if depth == self.goal_depth:            # testi i qëllimit
            return "found"
        if depth == limit:                      # arritëm kufirin e thellësisë
            return "cutoff"
        r, c = self.cells[depth]
        used = self.row_used[r] | self.col_used[c]
        cutoff = False
        for v in range(1, self.n + 1):          # vlerat në rend rritës (pa heuristikë)
            if used >> v & 1:                   # kontroll i kufizimeve C1, C2
                continue
            self._set(r, c, v)
            res = self._dls(depth + 1, limit)
            if res == "found":
                return "found"
            if res == "cutoff":
                cutoff = True
            self._unset(r, c)                   # BACKTRACK
            self.backtracks += 1
        return "cutoff" if cutoff else "failure"

    # ----------------------------------------------------------------- IDDFS
    def solve(self, verbose=True, time_limit=None):
        """IDDFS: ekzekuton DLS me limit = 0, 1, 2, ... deri në thellësinë e qëllimit.
        Kthen True / False, ose None nëse mbaron koha."""
        sys.setrecursionlimit(max(1000, self.goal_depth + 100))
        self.deadline = time.time() + time_limit if time_limit else None
        for limit in range(self.goal_depth + 1):
            before = self.nodes
            t0 = time.time()
            try:
                res = self._dls(0, limit)
            except TimeoutError:
                if verbose:
                    print(f"  limit={limit:<4} nyje={self.nodes - before:<12,} KOHA MBAROI")
                return None
            nodes_it = self.nodes - before
            self.iterations.append((limit, nodes_it))
            if verbose:
                print(f"  limit={limit:<4} nyje={nodes_it:<12,} rezultati={res:<8} ({time.time() - t0:.3f}s)")
            if res == "found":
                return True
            if res == "failure":                # nuk ka zgjidhje në asnjë thellësi
                return False
        return False

    # ------------------------------------------------- Backtracking (DFS i thjeshtë)
    def solve_backtracking(self, time_limit=None):
        """Backtracking klasik: DFS pa kufi thellësie (= DLS me limit = d).
        Mban vetëm rrugën aktuale në memorie dhe kthehet prapa sa herë që
        një qelizë nuk ka asnjë vlerë të vlefshme."""
        sys.setrecursionlimit(max(1000, self.goal_depth + 100))
        self.deadline = time.time() + time_limit if time_limit else None
        try:
            res = self._dls(0, self.goal_depth)
        except TimeoutError:
            return None
        self.iterations.append((self.goal_depth, self.nodes))
        return res == "found"

    # ------------------------------------------------------- funksioni objektiv
    def objective(self, grid=None):
        return objective(grid or self.grid, self.n)


def objective(grid, n):
    """f(S) = Σ_rreshta (n - #vlera të ndryshme) + Σ_kolona (n - #vlera të ndryshme)
    (qelizat bosh nuk numërohen si vlerë). Matrica bosh ka f = 2n²,
    dhe f(S) = 0 <=> S është katror latin."""
    rows = sum(n - len({v for v in row if v}) for row in grid)
    cols = sum(n - len({grid[r][c] for r in range(n) if grid[r][c]}) for c in range(n))
    return rows + cols


def is_latin(grid, n):
    full = set(range(1, n + 1))
    return all(set(row) == full for row in grid) and \
        all({grid[r][c] for r in range(n)} == full for c in range(n))


def cyclic(n):
    """Ndërtimi ciklik i shembullit të detyrës: X[r][c] = ((c - r - 1) mod n) + 1."""
    return [[(c - r - 1) % n + 1 for c in range(n)] for r in range(n)]


# ---------------------------------------------------------------------------
# 2. LANDSCAPE
# ---------------------------------------------------------------------------
# Numri i katrorëve latinë L(n) dhe i atyre të reduktuar R(n) (OEIS A002860, A000315)
LATIN = {1: 1, 2: 2, 3: 12, 4: 576, 5: 161280, 6: 812851200, 7: 61479419904000,
         8: 108776032459082956800, 9: 5524751496156892842531225600,
         10: 9982437658213039871725064756920320000,
         11: 776966836171770144107444346734230682311065600000}
REDUCED = {1: 1, 2: 1, 3: 1, 4: 4, 5: 56, 6: 9408, 7: 16942080, 8: 535281401856,
           9: 377597570964258816, 10: 7580721483160132811489280,
           11: 5363937773277371298119673540771840}


def lg(x):
    return log10(x) if x > 0 else 0.0


def landscape(n):
    print(f"=== LANDSCAPE për n = {n} ===")
    print(f"Variabla                      : n² = {n * n}")
    print(f"Domeni                        : {{1..{n}}}  (|D| = {n})")
    print(f"Kufizime AllDifferent         : 2n = {2 * n}")
    print("Madhësia e hapësirës:")
    print(f"  a) çdo qelizë çdo vlerë n^(n²)          ≈ 10^{n * n * log10(n):.2f}")
    print(f"  b) çdo rresht permutacion (n!)^n        ≈ 10^{n * lg(factorial(n)):.2f}")
    print(f"  c) formë e reduktuar n^((n-1)²)         ≈ 10^{(n - 1) ** 2 * log10(n):.2f}")
    if n in LATIN:
        print(f"Zgjidhje (katrorë latinë) L({n})        = {LATIN[n]:,}")
        print(f"Zgjidhje të reduktuara R({n})           = {REDUCED[n]:,}")
        print(f"  L(n) = n!·(n-1)!·R(n)               -> {factorial(n) * factorial(n - 1) * REDUCED[n] == LATIN[n]}")
        print(f"Dendësia e zgjidhjeve L(n)/n^(n²)     ≈ 10^{lg(LATIN[n]) - n * n * log10(n):.2f}")
    print()


def print_grid(grid):
    w = len(str(len(grid)))
    for row in grid:
        print(" ".join(f"{v:>{w}}" for v in row))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # për shkronjat ë, ç, ≈ në Windows
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Latin Square - IDDFS me Backtracking")
    ap.add_argument("-n", type=int, help="madhësia e katrorit")
    ap.add_argument("--full", action="store_true",
                    help="pa thyerje simetrie (kërkim në hapësirën e plotë, vetëm për n të vogël)")
    ap.add_argument("--landscape", action="store_true", help="shfaq vetëm landscape")
    ap.add_argument("--cyclic", action="store_true", help="shfaq edhe ndërtimin ciklik të shembullit")
    ap.add_argument("-q", "--quiet", action="store_true", help="mos shfaq çdo iteracion")
    ap.add_argument("-a", "--algo", choices=["iddfs", "backtracking", "both"], default="both",
                    help="algoritmi (default: të dy, për krahasim)")
    ap.add_argument("-t", "--time", type=float, default=60, help="limit kohe për çdo algoritëm (s)")
    args = ap.parse_args()

    n = args.n
    if n is None:
        try:
            n = int(input("Jep n: "))
        except ValueError:
            sys.exit("n duhet të jetë numër i plotë")
    if n < 1:
        sys.exit("n duhet të jetë >= 1")

    landscape(n)
    if args.landscape:
        return

    mode = "formë e reduktuar" if not args.full else "hapësirë e plotë"
    results = []
    if args.algo in ("iddfs", "both"):
        s1 = LatinSquareIDDFS(n, reduced=not args.full)
        print(f"--- IDDFS ({mode}), thellësia e qëllimit d = {s1.goal_depth} ---")
        t0 = time.time()
        ok = s1.solve(verbose=not args.quiet, time_limit=args.time)
        results.append(("IDDFS", s1, ok, time.time() - t0))
        print()
    if args.algo in ("backtracking", "both"):
        s2 = LatinSquareIDDFS(n, reduced=not args.full)
        print(f"--- Backtracking / DFS ({mode}), thellësia e qëllimit d = {s2.goal_depth} ---")
        t0 = time.time()
        ok = s2.solve_backtracking(time_limit=args.time)
        results.append(("Backtracking", s2, ok, time.time() - t0))
        print()

    print(f"{'Algoritmi':<14}{'Rezultati':<14}{'Iteracione':>11}{'Nyje':>16}{'Backtrack':>16}{'Koha':>10}")
    for name, sv, ok, dt in results:
        status = {True: "U GJET", False: "NUK KA", None: "KOHA MBAROI"}[ok]
        print(f"{name:<14}{status:<14}{len(sv.iterations):>11}{sv.nodes:>16,}{sv.backtracks:>16,}{dt:>9.3f}s")

    found = [(name, sv) for name, sv, ok, _ in results if ok]
    print()
    if found:
        name, sv = found[0]
        print(f"=== KATRORI LATIN {n} x {n} (nga {name}) ===")
        print_grid(sv.grid)
        print(f"\nFunksioni objektiv f(S) = {sv.objective()}  (0 = katror latin valid)")
        print(f"Verifikimi              : {'VALID' if is_latin(sv.grid, n) else 'JO VALID'}")
    else:
        print("Nuk u gjet zgjidhje brenda limitit të kohës.")

    if args.cyclic:
        g = cyclic(n)
        print(f"\nNdërtimi ciklik (si në shembullin e detyrës), f(S) = {objective(g, n)}:")
        print_grid(g)


if __name__ == "__main__":
    main()
