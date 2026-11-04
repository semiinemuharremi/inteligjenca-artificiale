"""
Social Golfers Problem (SGP) - Depth First Search me Backtracking
=================================================================
Lënda: Inteligjenca Artificiale - Faza 1, Detyra 1
Teknikat e Painformuara të Kërkimit (Uninformed Search)

Problemi:
    n = g * p lojtarë luajnë çdo javë në g grupe me nga p lojtarë.
    Gjej një orar për w javë ashtu që asnjë çift lojtarësh të mos
    jetë në të njëjtin grup më shumë se një herë.
    Rasti klasik: g = 8, p = 4, n = 32.

Përdorimi:
    python social_golfers_dfs.py                     # 8-4, kërkon w maksimal (limit kohe 60s për javë)
    python social_golfers_dfs.py -g 8 -p 4 -w 5      # gjen orar për saktësisht 5 javë
    python social_golfers_dfs.py -g 3 -p 3           # instancë e vogël (max = 4 javë)
    python social_golfers_dfs.py --landscape         # vetëm llogaritja e landscape
"""

import argparse
import sys
import time
from itertools import combinations
from math import comb, factorial, log10


# ---------------------------------------------------------------------------
# 1. REPREZENTIMI I PROBLEMIT
# ---------------------------------------------------------------------------
#   Variablat : X[w][k][s]  -> lojtari në javën w, grupin k, pozitën s
#               w ∈ {0..W-1}, k ∈ {0..g-1}, s ∈ {0..p-1}
#   Domeni    : D(X[w][k][s]) = {0, 1, ..., n-1}
#   Kufizimet :
#     C1 (partition)  - çdo lojtar shfaqet saktësisht një herë në çdo javë
#     C2 (socializim) - për çdo çift (a, b): a dhe b janë bashkë në grup
#                       në të shumtën 1 javë
#   Gjendja   : orar i pjesshëm (slotet e mbushura deri tani, sipas rendit
#               java -> grupi -> pozita)
#   Gjendja fillestare : orar bosh
#   Veprimi   : vendos një lojtar në slotin e ardhshëm të lirë
#   Testi i qëllimit   : të gjitha W*g*p slotet janë mbushur dhe C1, C2 vlejnë
# ---------------------------------------------------------------------------


class SocialGolfers:
    def __init__(self, g, p, w):
        self.g, self.p, self.w = g, p, w
        self.n = g * p
        # schedule[week][group] = list e lojtarëve
        self.schedule = [[[] for _ in range(g)] for _ in range(w)]
        # met[i] = bitmask i lojtarëve që i ka takuar lojtari i (C2)
        self.met = [0] * self.n
        # used[week] = bitmask i lojtarëve të vendosur në atë javë (C1)
        self.used = [0] * w
        self.nodes = 0          # numri i nyjeve të vizituara
        self.backtracks = 0     # numri i kthimeve prapa
        self.deadline = None

    # ------------------------------------------------------------------ DFS
    def solve(self, time_limit=None):
        """Nis DFS. Kthen True nëse gjendet zgjidhje, False nëse nuk ka,
        None nëse mbaron koha."""
        self.deadline = time.time() + time_limit if time_limit else None
        self._fix_first_week()
        try:
            return self._dfs(1, 0, 0)
        except TimeoutError:
            return None

    def _fix_first_week(self):
        """Thyerje simetrie: java 1 fiksohet si {0..p-1}, {p..2p-1}, ...
        (çdo orar valid mund të riemërtohet që java e parë të duket kështu)."""
        for k in range(self.g):
            for s in range(self.p):
                self._place(0, k, k * self.p + s)

    def _place(self, wk, k, player):
        grp = self.schedule[wk][k]
        for other in grp:
            self.met[other] |= 1 << player
            self.met[player] |= 1 << other
        grp.append(player)
        self.used[wk] |= 1 << player

    def _unplace(self, wk, k):
        grp = self.schedule[wk][k]
        player = grp.pop()
        self.used[wk] &= ~(1 << player)
        for other in grp:
            self.met[other] &= ~(1 << player)
            self.met[player] &= ~(1 << other)

    def _consistent(self, wk, k, player):
        """Kontrollon kufizimet për vendosjen e lojtarit në (wk, k)."""
        if self.used[wk] >> player & 1:                 # C1
            return False
        grp = self.schedule[wk][k]
        for other in grp:                               # C2
            if self.met[player] >> other & 1:
                return False
        return True

    def _candidates(self, wk, k, s):
        """Gjeneron vlerat e domenit për slotin (wk, k, s), në rend rritës
        (DFS i painformuar - pa heuristikë). Përfshin thyerje simetrie:
          - brenda grupit lojtarët janë në rend rritës
          - lojtari i parë i grupit = lojtari më i vogël ende i pavendosur
            në atë javë (grupet renditen sipas elementit të parë)
          - në javën 2+, lojtarët 0..p-1 (bashkë në javën 1) duhet të jenë
            në grupe të ndryshme; pa humbje përgjithësie lojtari j shkon në
            grupin j (kjo del automatikisht nga rregulli i mësipërm)."""
        if s == 0:
            free = ~self.used[wk]
            first = (free & -free).bit_length() - 1     # lojtari më i vogël i lirë
            return [first]
        start = self.schedule[wk][k][-1] + 1
        return range(start, self.n)

    def _dfs(self, wk, k, s):
        if wk == self.w:                                # testi i qëllimit
            return True
        self.nodes += 1
        if self.deadline and (self.nodes & 0x3FFF) == 0 and time.time() > self.deadline:
            raise TimeoutError

        # slotin e ardhshëm
        nk, ns, nw = k, s + 1, wk
        if ns == self.p:
            nk, ns = k + 1, 0
            if nk == self.g:
                nw, nk = wk + 1, 0

        # krasitje: nuk mbeten mjaft lojtarë për të mbushur grupin
        remaining_slots = self.p - s
        for player in self._candidates(wk, k, s):
            if self.n - player < remaining_slots:
                break
            if not self._consistent(wk, k, player):
                continue
            self._place(wk, k, player)
            if self._dfs(nw, nk, ns):
                return True
            self._unplace(wk, k)                        # BACKTRACK
            self.backtracks += 1
        return False

    # ------------------------------------------------------- funksioni objektiv
    def objective(self):
        """f(S) = numri i 'konflikteve' = Σ_{a<b} max(0, takime(a,b) - 1).
        Zgjidhje valide <=> f(S) = 0. Qëllimi i plotë: maksimizo W me f = 0."""
        meet = {}
        for week in self.schedule:
            for grp in week:
                for a, b in combinations(sorted(grp), 2):
                    meet[(a, b)] = meet.get((a, b), 0) + 1
        return sum(max(0, c - 1) for c in meet.values())

    def verify(self):
        for week in self.schedule:
            players = sorted(x for grp in week for x in grp)
            if players != list(range(self.n)):
                return False
            if any(len(grp) != self.p for grp in week):
                return False
        return self.objective() == 0

    def print_schedule(self):
        width = max(len(",".join(map(str, grp))) for wk in self.schedule for grp in wk)
        width = max(width, len(f"Group {self.g}"))
        header = "        " + " ".join(f"{'Group ' + str(k + 1):<{width}}" for k in range(self.g))
        print(header)
        for i, week in enumerate(self.schedule):
            row = " ".join(f"{','.join(map(str, grp)):<{width}}" for grp in week)
            print(f"Week {i + 1:<3}{row}")


# ---------------------------------------------------------------------------
# 2. LANDSCAPE (madhësia e hapësirës së kërkimit)
# ---------------------------------------------------------------------------
def landscape(g, p, w):
    n = g * p
    pairs = comb(n, 2)
    pairs_per_week = g * comb(p, 2)
    upper_w = (n - 1) // (p - 1)            # kufiri i sipërm teorik
    upper_w_pairs = pairs // pairs_per_week

    raw = w * n * log10(n)                                            # n^(n*w)
    perms = w * log10(factorial(n))                                   # (n!)^w
    partitions = factorial(n) // (factorial(p) ** g * factorial(g))   # ndarje / javë
    part = w * log10(partitions)
    part_fixed = (w - 1) * log10(partitions)

    print(f"=== LANDSCAPE për g={g}, p={p}, n={n}, w={w} ===")
    print(f"Variabla (slote)                     : w*g*p = {w * n}")
    print(f"Madhësia e domenit                   : n = {n}")
    print(f"Çifte gjithsej C(n,2)                : {pairs}")
    print(f"Çifte që 'konsumohen' në javë        : g*C(p,2) = {pairs_per_week}")
    print(f"Kufiri i sipërm i javëve             : floor((n-1)/(p-1)) = {upper_w}"
          f"  (ose floor({pairs}/{pairs_per_week}) = {upper_w_pairs})")
    print()
    print("Madhësia e hapësirës (log10):")
    print(f"  a) çdo slot çdo vlerë, n^(n*w)              ≈ 10^{raw:.1f}")
    print(f"  b) çdo javë permutacion, (n!)^w             ≈ 10^{perms:.1f}")
    print(f"  c) ndarje të parenditura, P^w               ≈ 10^{part:.1f}")
    print(f"     ku P = n!/((p!)^g * g!) = {partitions:,}")
    print(f"  d) me javën 1 të fiksuar, P^(w-1)           ≈ 10^{part_fixed:.1f}")
    print()


# ---------------------------------------------------------------------------
# 3. MAIN
# ---------------------------------------------------------------------------
def run_once(g, p, w, time_limit):
    solver = SocialGolfers(g, p, w)
    t0 = time.time()
    res = solver.solve(time_limit)
    dt = time.time() - t0
    return solver, res, dt


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # për shkronjat ë, ç, ≈ në Windows
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Social Golfers Problem - DFS me Backtracking")
    ap.add_argument("-g", type=int, default=8, help="numri i grupeve (default 8)")
    ap.add_argument("-p", type=int, default=4, help="lojtarë për grup (default 4)")
    ap.add_argument("-w", type=int, default=None, help="numri i javëve; pa -w kërkon maksimumin")
    ap.add_argument("-t", "--time", type=float, default=60, help="limit kohe për çdo w (sekonda)")
    ap.add_argument("--landscape", action="store_true", help="shfaq vetëm landscape")
    args = ap.parse_args()

    g, p = args.g, args.p
    if g < 1 or p < 2:
        sys.exit("Duhet g >= 1 dhe p >= 2")

    if args.landscape:
        landscape(g, p, args.w or (g * p - 1) // (p - 1))
        return

    weeks = [args.w] if args.w else range(1, (g * p - 1) // (p - 1) + 1)
    best = None
    for w in weeks:
        solver, res, dt = run_once(g, p, w, args.time)
        status = {True: "U GJET", False: "NUK EKZISTON", None: "KOHA MBAROI"}[res]
        print(f"w={w:<3} {status:<13} nyje={solver.nodes:<12,} backtrack={solver.backtracks:<12,} koha={dt:.2f}s")
        if res:
            best = solver
        else:
            break

    if best:
        print()
        landscape(g, p, best.w)
        print(f"=== ORARI MË I MIRË I GJETUR: {best.w} javë ===")
        best.print_schedule()
        print(f"\nFunksioni objektiv f(S) = {best.objective()} (0 = asnjë çift nuk përsëritet)")
        print(f"Verifikimi: {'VALID' if best.verify() else 'JO VALID'}")
    else:
        print("Nuk u gjet asnjë orar.")


if __name__ == "__main__":
    main()
