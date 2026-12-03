"""
Blocked N-Queens - A* (A Star) me heuristika te ndryshme
=========================================================
Lenda: Inteligjenca Artificiale - Faza 2, Detyra 1
Teknikat e Informuara te Kerkimit (Informed Search)

Problemi (https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml):
    Tabele NxN me N mbretëresha. Disa katrore jane te bllokuara dhe aty nuk
    mund te vendoset mbretëreshe. Asnje dy mbretëresha nuk guxojne ta ndajne
    rreshtin, kolonen ose diagonalen.

Formulimi per A* (gjendje e plote / complete-state):
    - Gjendja: N mbretëresha, nje ne cdo rresht -> tuple (c_0, ..., c_{N-1}),
      ku c_r eshte kolona e mbretëreshes ne rreshtin r (gjithmone katror i lire).
    - Veprimi: leviz mbretëreshen e nje rreshti ne nje kolone tjeter te lire.
    - Kostoja: cdo levizje kushton 1   ->   g(n) = numri i levizjeve.
    - Qellimi: asnje cift mbretëreshash nuk sulmohet.
    A* gjen numrin MINIMAL te levizjeve nga konfigurimi fillestar deri te zgjidhja
    (nese heuristika eshte admissible).

Perdorimi:
    python blocked_nqueens_astar.py                       # te gjitha instancat + tabela krahasuese
    python blocked_nqueens_astar.py -i instancat/n8.lp    # nje instance (formati ASP)
    python blocked_nqueens_astar.py -i instancat/n8.lp -H ha
    python blocked_nqueens_astar.py --gjenero 10 --bllok 0.15 --seed 3   # krijo instance te re
"""

import argparse
import heapq
import itertools
import os
import random
import re
import time

DIR = os.path.dirname(os.path.abspath(__file__))
INF = float("inf")


# ---------------------------------------------------------------------------
# Leximi / shkrimi i instancave ne formatin ASP:  num(i).  block(i,j).
# (indekset ne file jane 1..N; brenda programit perdorim 0..N-1)
# ---------------------------------------------------------------------------
def lexo_instancen(path):
    text = open(path).read()
    nums = [int(x) for x in re.findall(r"num\((\d+)\)", text)]
    N = max(nums)
    blocked = set()
    for i, j in re.findall(r"block\((\d+)\s*,\s*(\d+)\)", text):
        blocked.add((int(i) - 1, int(j) - 1))
    # gjendja fillestare (opsionale):  start(r,c).
    start = {}
    for i, j in re.findall(r"start\((\d+)\s*,\s*(\d+)\)", text):
        start[int(i) - 1] = int(j) - 1
    start = tuple(start[r] for r in range(N)) if len(start) == N else None
    return N, blocked, start


def shkruaj_instancen(path, N, blocked, start):
    with open(path, "w") as f:
        f.write(" ".join(f"num({i})." for i in range(1, N + 1)) + "\n")
        f.write(" ".join(f"block({i+1},{j+1})." for i, j in sorted(blocked)) + "\n")
        f.write("% gjendja fillestare per A* (nje mbretëreshe per rresht)\n")
        f.write(" ".join(f"start({r+1},{c+1})." for r, c in enumerate(start)) + "\n")


# ---------------------------------------------------------------------------
# Konfliktet
# ---------------------------------------------------------------------------
def sulmohen(r1, c1, r2, c2):
    return c1 == c2 or abs(r1 - r2) == abs(c1 - c2)


def grafi_konflikteve(state):
    """Lista e cifteve (r1, r2) qe sulmohen. Rreshtat jane gjithmone te ndryshem."""
    N = len(state)
    return [(a, b) for a in range(N) for b in range(a + 1, N)
            if sulmohen(a, state[a], b, state[b])]


def eshte_qellim(state):
    N = len(state)
    return (len(set(state)) == N
            and len({r + c for r, c in enumerate(state)}) == N
            and len({r - c for r, c in enumerate(state)}) == N)


# ---------------------------------------------------------------------------
# HEURISTIKAT
# ---------------------------------------------------------------------------
def h1_ciftet_sulmuese(state):
    """H1 - numri i cifteve te mbretëreshave qe sulmojne njera-tjetren.
    NUK eshte admissible: nje levizje e vetme mund te zgjidhe deri ne N-1 cifte."""
    return len(grafi_konflikteve(state))


def h2_mbreteresha_ne_konflikt(state):
    """H2 - numri i mbretëreshave qe sulmohen nga te pakten nje tjeter.
    NUK eshte admissible: nese nje mbretëreshe i sulmon 3 te tjera (qe s'sulmohen
    mes vete), H2 = 4, por mjafton 1 levizje."""
    s = set()
    for a, b in grafi_konflikteve(state):
        s.add(a)
        s.add(b)
    return len(s)


def _teprica(values):
    """Sa mbretëresha "te teperta" ka ne te njejten linje: sum(max(0, n_linje - 1))."""
    cnt = {}
    for v in values:
        cnt[v] = cnt.get(v, 0) + 1
    return sum(k - 1 for k in cnt.values() if k > 1)


def h3_teprica_kolonave(state):
    """H3 - teprica e kolonave: sum_c max(0, n_c - 1).
    ADMISSIBLE: nje levizje e ndryshon kolonen e vetem nje mbretëreshe, prandaj
    kjo vlere zvogelohet me te shumten 1 per levizje. Por i injoron diagonalet."""
    return _teprica(state)


def _matching_lakmitar(state, edges):
    """Matching maksimal (lakmitar) ne grafin e konflikteve."""
    perdorur = set()
    m = 0
    for a, b in edges:
        if a not in perdorur and b not in perdorur:
            perdorur.add(a)
            perdorur.add(b)
            m += 1
    return m


def _kufiri_shkalleve(edges, N):
    """Kufi i nxjerre nga H1: levizja e mbretëreshes q zgjidh te shumten deg(q) cifte.
    Pra duhen te pakten k levizje, ku k = numri me i vogel i shkalleve me te medha
    qe se bashku mbulojne te gjitha ciftet."""
    if not edges:
        return 0
    deg = [0] * N
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    deg.sort(reverse=True)
    total, k = 0, 0
    for d in deg:
        total += d
        k += 1
        if total >= len(edges):
            return k
    return k


def ha_admissible(state):
    """HA - heuristika admissible e propozuar (shih README, seksioni 5).
    HA = max( teprica e kolonave,
              teprica e diagonaleve '\\',
              teprica e diagonaleve '/',
              matching ne grafin e konflikteve,
              kufiri i shkalleve (nga H1) )
    Secili term eshte kufi i poshtem i numrit te levizjeve, prandaj edhe maksimumi."""
    N = len(state)
    edges = grafi_konflikteve(state)
    return max(
        _teprica(state),
        _teprica([r - c for r, c in enumerate(state)]),
        _teprica([r + c for r, c in enumerate(state)]),
        _matching_lakmitar(state, edges),
        _kufiri_shkalleve(edges, N),
    )


def h0_zero(state):
    """H0 = 0 -> A* behet Uniform Cost Search (vetem per krahasim)."""
    return 0


HEURISTIKAT = {
    "h0": ("H0 = 0 (UCS, pa heuristike)", h0_zero, True),
    "h1": ("H1 cifte sulmuese", h1_ciftet_sulmuese, False),
    "h2": ("H2 mbretëresha ne konflikt", h2_mbreteresha_ne_konflikt, False),
    "h3": ("H3 teprica e kolonave", h3_teprica_kolonave, True),
    "ha": ("HA admissible e propozuar", ha_admissible, True),
}


# ---------------------------------------------------------------------------
# A*
# ---------------------------------------------------------------------------
def astar(N, blocked, start, h, limit_nyjesh=200_000, limit_kohe=60.0):
    """A* me f(n) = g(n) + h(n).
    - Prioriteti: f me i vogel; ne barazim, h me i vogel (me afer qellimit).
    - Nese nje gjendje arrihet me g me te vogel, rifutet ne frontier
      (ripahapja garanton optimalitet edhe kur h eshte vetem admissible).
    Kthen fjalor me rezultatin dhe statistikat."""
    lire = [[c for c in range(N) if (r, c) not in blocked] for r in range(N)]
    t0 = time.time()
    counter = itertools.count()
    h0 = h(start)
    frontier = [(h0, h0, next(counter), start)]
    best_g = {start: 0}
    prind = {start: None}
    zgjeruara = 0
    gjeneruara = 1
    max_frontier = 1

    while frontier:
        f, hv, _, s = heapq.heappop(frontier)
        g = best_g[s]
        if f > g + hv:          # hyrje e vjeter (u gjet rruge me e mire me vone)
            continue
        if eshte_qellim(s):
            rruga = []
            while s is not None:
                rruga.append(s)
                s = prind[s]
            return dict(status="zgjidhje", kosto=g, rruga=rruga[::-1],
                        zgjeruara=zgjeruara, gjeneruara=gjeneruara,
                        max_frontier=max_frontier, koha=time.time() - t0)
        zgjeruara += 1
        if zgjeruara > limit_nyjesh or time.time() - t0 > limit_kohe:
            return dict(status="limit", kosto=None, rruga=None, zgjeruara=zgjeruara,
                        gjeneruara=gjeneruara, max_frontier=max_frontier,
                        koha=time.time() - t0)
        # sukcesoret: leviz mbretëreshen e rreshtit r ne kolonen c (katror i lire)
        for r in range(N):
            cur = s[r]
            for c in lire[r]:
                if c == cur:
                    continue
                t = s[:r] + (c,) + s[r + 1:]
                g2 = g + 1
                if g2 < best_g.get(t, INF):
                    best_g[t] = g2
                    prind[t] = s
                    h2 = h(t)
                    heapq.heappush(frontier, (g2 + h2, h2, next(counter), t))
                    gjeneruara += 1
        max_frontier = max(max_frontier, len(frontier))

    return dict(status="pa zgjidhje", kosto=None, rruga=None, zgjeruara=zgjeruara,
                gjeneruara=gjeneruara, max_frontier=max_frontier, koha=time.time() - t0)


# ---------------------------------------------------------------------------
# Ndihmese: gjenerimi i instancave, kontrolli i zgjidhshmerise, shtypja
# ---------------------------------------------------------------------------
def ka_zgjidhje(N, blocked):
    """Backtracking i shpejte per te kontrolluar qe instanca ka te pakten nje zgjidhje."""
    cols, d1, d2 = set(), set(), set()

    def bt(r):
        if r == N:
            return True
        for c in range(N):
            if (r, c) in blocked or c in cols or (r - c) in d1 or (r + c) in d2:
                continue
            cols.add(c); d1.add(r - c); d2.add(r + c)
            if bt(r + 1):
                return True
            cols.discard(c); d1.discard(r - c); d2.discard(r + c)
        return False

    return bt(0)


def gjenero_instance(N, perqindja, seed):
    rng = random.Random(seed)
    while True:
        blocked = {(r, c) for r in range(N) for c in range(N) if rng.random() < perqindja}
        if all(any((r, c) not in blocked for c in range(N)) for r in range(N)) \
                and ka_zgjidhje(N, blocked):
            break
    start = tuple(rng.choice([c for c in range(N) if (r, c) not in blocked])
                  for r in range(N))
    return blocked, start


def shtyp_tabelen(N, blocked, state):
    rreshta = []
    for r in range(N):
        rr = []
        for c in range(N):
            if state is not None and state[r] == c:
                rr.append("Q")
            elif (r, c) in blocked:
                rr.append("X")
            else:
                rr.append(".")
        rreshta.append(" ".join(rr))
    return "\n".join(rreshta)


def ne_formatin_asp(state):
    return " ".join(f"queen({r+1},{c+1})." for r, c in enumerate(state))


def zgjidh_nje(path, kodet, limit, limit_kohe, verbose=True):
    N, blocked, start = lexo_instancen(path)
    if start is None:   # nese file s'ka start(), merr kolonen e pare te lire ne cdo rresht
        start = tuple(next(c for c in range(N) if (r, c) not in blocked) for r in range(N))
    if verbose:
        print(f"\n=== {os.path.basename(path)}: N={N}, katrore te bllokuar={len(blocked)} ===")
        print("Gjendja fillestare (Q = mbretëreshe, X = bllokuar):")
        print(shtyp_tabelen(N, blocked, start))
        print(f"H1={h1_ciftet_sulmuese(start)}  H2={h2_mbreteresha_ne_konflikt(start)}  "
              f"H3={h3_teprica_kolonave(start)}  HA={ha_admissible(start)}")
    rezultatet = []
    for k in kodet:
        emri, h, adm = HEURISTIKAT[k]
        r = astar(N, blocked, start, h, limit, limit_kohe)
        r.update(instanca=os.path.basename(path), N=N, heuristika=emri, kodi=k,
                 admissible=adm, h_start=h(start))
        rezultatet.append(r)
        if verbose:
            kosto = r["kosto"] if r["kosto"] is not None else "-"
            print(f"  {emri:32s} status={r['status']:9s} levizje={kosto!s:>3}  "
                  f"zgjeruara={r['zgjeruara']:>7}  gjeneruara={r['gjeneruara']:>8}  "
                  f"koha={r['koha']:.2f}s")
    zgj = next((r for r in rezultatet if r["status"] == "zgjidhje" and r["kodi"] == "ha"),
               next((r for r in rezultatet if r["status"] == "zgjidhje"), None))
    if verbose and zgj:
        final = zgj["rruga"][-1]
        assert eshte_qellim(final) and all((r, c) not in blocked for r, c in enumerate(final))
        print(f"Zgjidhja ({zgj['heuristika']}, {zgj['kosto']} levizje):")
        print(shtyp_tabelen(N, blocked, final))
        print("Formati ASP:", ne_formatin_asp(final))
    return rezultatet


def main():
    ap = argparse.ArgumentParser(description="Blocked N-Queens me A*")
    ap.add_argument("-i", "--instanca", help="file ne formatin ASP (num/block/start)")
    ap.add_argument("-H", "--heuristika", default="h0,h1,h2,h3,ha",
                    help="lista e heuristikave: h0,h1,h2,h3,ha")
    ap.add_argument("--limit", type=int, default=200_000, help="maks. nyje te zgjeruara")
    ap.add_argument("--limit_kohe", type=float, default=60.0, help="maks. sekonda per ekzekutim")
    ap.add_argument("--gjenero", type=int, metavar="N", help="gjenero instance te re NxN")
    ap.add_argument("--bllok", type=float, default=0.15, help="perqindja e katroreve te bllokuar")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    kodet = [k.strip() for k in args.heuristika.split(",")]

    if args.gjenero:
        blocked, start = gjenero_instance(args.gjenero, args.bllok, args.seed)
        path = os.path.join(DIR, "instancat", f"n{args.gjenero}_s{args.seed}.lp")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        shkruaj_instancen(path, args.gjenero, blocked, start)
        print("U krijua:", path)
        zgjidh_nje(path, kodet, args.limit, args.limit_kohe)
        return

    if args.instanca:
        zgjidh_nje(args.instanca, kodet, args.limit, args.limit_kohe)
        return

    # te gjitha instancat ne folderin instancat/
    folder = os.path.join(DIR, "instancat")
    files = sorted(os.listdir(folder), key=lambda f: (int(re.findall(r"\d+", f)[0]), f))
    te_gjitha = []
    for f in files:
        if f.endswith(".lp"):
            te_gjitha += zgjidh_nje(os.path.join(folder, f), kodet,
                                    args.limit, args.limit_kohe)

    # tabela permbledhese (markdown) -> rezultatet.md
    rreshta = ["| Instanca | Heuristika | Admissible | h(start) | Statusi | Levizje | "
               "Nyje te zgjeruara | Nyje te gjeneruara | Koha (s) |",
               "|---|---|---|---|---|---|---|---|---|"]
    for r in te_gjitha:
        rreshta.append(
            f"| {r['instanca']} | {r['heuristika']} | {'po' if r['admissible'] else 'jo'} | "
            f"{r['h_start']} | {r['status']} | {r['kosto'] if r['kosto'] is not None else '-'} | "
            f"{r['zgjeruara']:,} | {r['gjeneruara']:,} | {r['koha']:.2f} |")
    out = os.path.join(DIR, "rezultatet.md")
    with open(out, "w") as fh:
        fh.write("\n".join(rreshta) + "\n")
    print("\nTabela u ruajt ne", out)


if __name__ == "__main__":
    main()
