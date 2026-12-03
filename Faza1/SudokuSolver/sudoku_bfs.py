"""
Sudoku Solver - Breadth First Search me Backtracking
====================================================
Lënda: Inteligjenca Artificiale - Faza 1, Detyra 2
Teknikat e Painformuara të Kërkimit (Uninformed Search)

Problemi:
    Rrjetë 9x9 e ndarë në 9 blloqe 3x3. Disa qeliza janë të dhëna.
    Plotëso qelizat bosh me shifrat 1-9 ashtu që çdo rresht, çdo kolonë
    dhe çdo bllok 3x3 të përmbajë secilën shifër saktësisht një herë.

Përdorimi:
    python sudoku_bfs.py                    # zgjidh të tri nivelet (Easy, Medium, Hard)
    python sudoku_bfs.py -l hard            # vetëm një nivel
    python sudoku_bfs.py -f puzzle.txt      # sudoku nga file (81 shifra, 0 ose . = bosh)
    python sudoku_bfs.py -p "53..7....6..195..." # sudoku si string
    python sudoku_bfs.py --order mrv        # renditje e qelizave sipas MRV (krahasim)
"""

import argparse
import sys
import time
from collections import deque
from math import log10

# ---------------------------------------------------------------------------
# Sudoku për tri nivelet (0 = qelizë bosh)
#   Easy   : 36 qeliza të dhëna (45 bosh)
#   Medium : 30 qeliza të dhëna (51 bosh)
#   Hard   : 23 qeliza të dhëna (58 bosh)
# Të tre kanë zgjidhje unike (verifikuar nga programi me --check).
# ---------------------------------------------------------------------------
PUZZLES = {
    "easy": (
        "000260701"
        "680070090"
        "190004500"
        "820100040"
        "004602900"
        "050003028"
        "009300074"
        "040050036"
        "703018000"
    ),
    "medium": (
        "530070000"
        "600195000"
        "098000060"
        "800060003"
        "400803001"
        "700020006"
        "060000280"
        "000419005"
        "000080079"
    ),
    "hard": (
        "005300000"
        "800000020"
        "070010500"
        "400005300"
        "010070006"
        "003200080"
        "060500009"
        "004000030"
        "000009700"
    ),
}

# ---------------------------------------------------------------------------
# 1. REPREZENTIMI
# ---------------------------------------------------------------------------
#   Variablat : X[i], i = 0..80  (qeliza në rreshtin i//9, kolonën i%9)
#   Domeni    : D(X[i]) = {1..9} për qelizat bosh, {v} për qelizat e dhëna
#   Kufizimet : AllDifferent për 9 rreshta, 9 kolona, 9 blloqe (27 njësi)
#               -> çdo qelizë ka 20 "fqinjë" (peers) me të cilët duhet të ndryshojë
#   Gjendja   : string me 81 karaktere ('0' = bosh)
#   Veprimi   : vendos një shifër në qelizën e ardhshme bosh
#   Qëllimi   : asnjë qelizë bosh dhe të gjitha kufizimet plotësohen
# ---------------------------------------------------------------------------
ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [[(br * 3 + r) * 9 + bc * 3 + c for r in range(3) for c in range(3)]
         for br in range(3) for bc in range(3)]
UNITS = ROWS + COLS + BOXES
PEERS = [sorted({j for u in UNITS if i in u for j in u if j != i}) for i in range(81)]


def parse(text):
    digits = [ch for ch in text if ch in "0123456789."]
    if len(digits) != 81:
        raise ValueError(f"Sudoku duhet të ketë 81 qeliza, u gjetën {len(digits)}")
    return "".join("0" if ch == "." else ch for ch in digits)


def candidates(state, i):
    """Vlerat e domenit të qelizës i që nuk bien ndesh me fqinjët."""
    used = {state[j] for j in PEERS[i]}
    return [d for d in "123456789" if d not in used]


def is_valid_start(state):
    for i, ch in enumerate(state):
        if ch != "0" and any(state[j] == ch for j in PEERS[i]):
            return False
    return True


# ---------------------------------------------------------------------------
# 2. FUNKSIONI OBJEKTIV
# ---------------------------------------------------------------------------
def objective(state):
    """f(S) = numri i çifteve në konflikt (dy qeliza në të njëjtën njësi me të
    njëjtën shifër) + numri i qelizave bosh.
    Zgjidhje <=> f(S) = 0."""
    conflicts = 0
    for unit in UNITS:
        vals = [state[i] for i in unit if state[i] != "0"]
        for d in set(vals):
            k = vals.count(d)
            conflicts += k * (k - 1) // 2
    empty = state.count("0")
    return conflicts + empty


# ---------------------------------------------------------------------------
# 3. LANDSCAPE
# ---------------------------------------------------------------------------
def landscape(state):
    empty = [i for i, ch in enumerate(state) if ch == "0"]
    e = len(empty)
    raw = e * log10(9)                                     # 9^e
    cand = sum(log10(len(candidates(state, i))) for i in empty if candidates(state, i))
    # numri i nyjeve maksimale në pemën e BFS (pa krasitje): Σ 9^k
    tree = log10((9 ** (e + 1) - 1) // 8)
    print(f"  Qeliza të dhëna        : {81 - e}")
    print(f"  Qeliza bosh (variabla) : {e}")
    print(f"  Hapësira e plotë 9^{e:<3} : ≈ 10^{raw:.1f}")
    print(f"  Pas filtrimit fillestar Π|D(Xi)| : ≈ 10^{cand:.1f}")
    print(f"  Nyje në pemë pa krasitje Σ9^k    : ≈ 10^{tree:.1f}")


# ---------------------------------------------------------------------------
# 4. BFS ME BACKTRACKING
# ---------------------------------------------------------------------------
def bfs_solve(start, order="fixed", max_frontier=5_000_000):
    """Breadth First Search nivel pas niveli.
    Niveli k = gjendjet ku janë mbushur k qeliza bosh.
    Çdo gjendje zgjerohet duke vendosur në qelizën e ardhshme vetëm vlerat që
    nuk bien ndesh me fqinjët. Gjendjet pa asnjë vlerë të vlefshme hidhen
    (dead end) - ky është 'backtracking'-u në BFS: dega ndërpritet dhe kërkimi
    vazhdon me gjendjet e tjera të radhës (queue).

    order = "fixed" -> qelizat bosh merren me radhë (rresht pas rreshti):
                       kërkim i painformuar i pastër.
            "mrv"   -> qeliza me më pak vlera të mundshme (vetëm për krahasim).
    """
    stats = {"generated": 1, "expanded": 0, "dead_ends": 0,
             "max_frontier": 1, "levels": []}
    if not is_valid_start(start):
        return None, stats

    empty_cells = [i for i, ch in enumerate(start) if ch == "0"]
    queue = deque([start])
    level = 0

    while queue:
        # testi i qëllimit (të gjitha gjendjet në një nivel kanë të njëjtin numër qelizash bosh)
        if queue[0].count("0") == 0:
            return queue[0], stats
        stats["levels"].append(len(queue))

        next_queue = deque()
        while queue:
            state = queue.popleft()
            stats["expanded"] += 1

            if order == "mrv":
                best, best_c = None, None
                for i in empty_cells:
                    if state[i] == "0":
                        c = candidates(state, i)
                        if best_c is None or len(c) < len(best_c):
                            best, best_c = i, c
                            if len(c) <= 1:
                                break
                cell, vals = best, best_c
            else:
                cell = empty_cells[level]
                vals = candidates(state, cell)

            if not vals:                      # DEAD END -> backtrack (dega hidhet)
                stats["dead_ends"] += 1
                continue
            for d in vals:
                next_queue.append(state[:cell] + d + state[cell + 1:])
                stats["generated"] += 1

            if len(next_queue) > max_frontier:
                raise MemoryError(f"Kufiri i frontier-it ({max_frontier:,}) u tejkalua në nivelin {level}")

        stats["max_frontier"] = max(stats["max_frontier"], len(next_queue))
        queue = next_queue
        level += 1

    return None, stats


def count_solutions(start, limit=2):
    """DFS ndihmës vetëm për të verifikuar që sudoku ka zgjidhje unike."""
    s = list(start)
    found = 0

    def rec():
        nonlocal found
        best, best_c = None, None
        for i in range(81):
            if s[i] == "0":
                c = candidates(s, i)
                if best_c is None or len(c) < len(best_c):
                    best, best_c = i, c
        if best is None:
            found += 1
            return found >= limit
        for d in best_c:
            s[best] = d
            if rec():
                return True
        s[best] = "0"
        return False

    rec()
    return found


def print_grid(state, title=None):
    if title:
        print(title)
    for r in range(9):
        if r % 3 == 0:
            print("  +-------+-------+-------+")
        row = state[r * 9:(r + 1) * 9].replace("0", ".")
        print("  | " + " | ".join(" ".join(row[c:c + 3]) for c in (0, 3, 6)) + " |")
    print("  +-------+-------+-------+")


def run(name, puzzle, order, check):
    print("=" * 60)
    print(f"NIVELI: {name.upper()}")
    print("=" * 60)
    print_grid(puzzle, "Sudoku fillestar:")
    print(f"\nFunksioni objektiv f(S0) = {objective(puzzle)}")
    print("Landscape:")
    landscape(puzzle)
    if check:
        n = count_solutions(puzzle)
        print(f"  Zgjidhje unike?        : {'PO' if n == 1 else ('JO, ka më shumë' if n > 1 else 'NUK KA ZGJIDHJE')}")

    t0 = time.time()
    try:
        sol, st = bfs_solve(puzzle, order)
    except MemoryError as e:
        print(f"\nBFS u ndal: {e}")
        return
    dt = time.time() - t0

    print(f"\nBFS ({'renditje fikse' if order == 'fixed' else 'MRV'}):")
    print(f"  Nyje të gjeneruara : {st['generated']:,}")
    print(f"  Nyje të zgjeruara  : {st['expanded']:,}")
    print(f"  Dead ends (backtrack): {st['dead_ends']:,}")
    print(f"  Frontier maksimal  : {st['max_frontier']:,}")
    print(f"  Koha               : {dt:.3f}s")
    if sol:
        print()
        print_grid(sol, "Zgjidhja:")
        print(f"Funksioni objektiv f(S*) = {objective(sol)}")
    else:
        print("  Nuk u gjet zgjidhje.")
    print()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # për shkronjat ë, ç, ≈ në Windows
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Sudoku Solver - BFS me Backtracking")
    ap.add_argument("-l", "--level", choices=["easy", "medium", "hard", "all"], default="all")
    ap.add_argument("-f", "--file", help="file me sudoku (81 shifra, 0 ose . = bosh)")
    ap.add_argument("-p", "--puzzle", help="sudoku si string me 81 karaktere")
    ap.add_argument("--order", choices=["fixed", "mrv"], default="fixed",
                    help="renditja e qelizave (fixed = e painformuar)")
    ap.add_argument("--check", action="store_true", help="verifiko unicitetin e zgjidhjes")
    args = ap.parse_args()

    if args.file or args.puzzle:
        text = open(args.file, encoding="utf-8").read() if args.file else args.puzzle
        try:
            run("custom", parse(text), args.order, args.check)
        except ValueError as e:
            sys.exit(str(e))
        return

    levels = ["easy", "medium", "hard"] if args.level == "all" else [args.level]
    for lv in levels:
        run(lv, PUZZLES[lv], args.order, args.check)


if __name__ == "__main__":
    main()
