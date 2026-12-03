"""
Killer Sudoku - Constraint Programming (CSP)
=============================================
Lenda: Inteligjenca Artificiale - Faza 2, Detyra 3

Problemi (https://sudoku.com/killer):
    Rrjete 9x9. Qelizat jane te ndara ne "kafaze" (cages); per cdo kafaz jepet shuma.
      - cdo rresht, kolone dhe bllok 3x3 permban shifrat 1-9 saktesisht nje here;
      - shifrat ne nje kafaz jane te ndryshme dhe mbledhja e tyre = shuma e kafazit.
    Zakonisht NUK jepet asnje shifer fillestare - vetem kafazet.

Modeli CSP:
    Variablat:  X[r][c], r,c = 0..8           (81 variabla)
    Domeni:     {1, ..., 9}
    Kufizimet:  AllDifferent(rresht), AllDifferent(kolone), AllDifferent(bllok)
                per cdo kafaz K:  AllDifferent(K)  dhe  sum(K) = S_K

Zgjidhesi (tre nivele, per krahasim):
    bt   - Backtracking i thjeshte (renditje statike, kontrollohen vetem kufizimet)
    fc   - Backtracking + Forward Checking + MRV
    mac  - Backtracking + MRV + propagim i plote (arc consistency per AllDifferent
           dhe "kombinimet e lejuara" per shumat e kafazeve) deri ne pike fikse

Perdorimi:
    python killer_sudoku_csp.py                          # zgjidh te gjitha enigmat ne enigmat/
    python killer_sudoku_csp.py -f enigmat/3_veshtire.json
    python killer_sudoku_csp.py -m bt,fc,mac              # krahaso nivelet
    python killer_sudoku_csp.py --gjenero --seed 7        # gjenero enigme te re me zgjidhje unike
    python killer_sudoku_csp.py --ortools                 # verifikim edhe me Google OR-Tools (opsionale)

Formati i enigmes (JSON) - shih README:
    "harta":  9 rreshta me nga 9 karaktere; e njejta shkronje = i njejti kafaz
    "shumat": shuma per cdo shkronje
    "dhenat": (opsionale) 9 rreshta, shifra e dhene ose '.' per qelize bosh
"""

import argparse
import json
import os
import random
import time
from itertools import combinations

DIR = os.path.dirname(os.path.abspath(__file__))
ALL = 0b1111111110            # bitat 1..9 (biti 0 nuk perdoret)


def bit(v):
    return 1 << v


def vlerat(mask):
    return [v for v in range(1, 10) if mask >> v & 1]


def popcount(m):
    return bin(m).count("1")


# kombinimet e shifrave te ndryshme: KOMB[(madhesia, shuma)] = lista e maskave
KOMB = {}
for k in range(1, 10):
    for c in combinations(range(1, 10), k):
        KOMB.setdefault((k, sum(c)), []).append(sum(bit(v) for v in c))


# ---------------------------------------------------------------------------
# Enigma
# ---------------------------------------------------------------------------
class Enigma:
    def __init__(self, harta, shumat, emri="", dhenat=None):
        self.emri = emri
        self.harta = harta
        # shifrat e dhena (opsionale): 9 rreshta, shifer ose '.' per qelize bosh
        self.dhenat = [0] * 81
        if dhenat:
            for r in range(9):
                for c in range(9):
                    ch = dhenat[r][c]
                    self.dhenat[r * 9 + c] = int(ch) if ch.isdigit() else 0
        ids = {}
        for r in range(9):
            for c in range(9):
                ids.setdefault(harta[r][c], []).append(r * 9 + c)
        self.kafazet = [(cells, int(shumat[k])) for k, cells in ids.items()]
        self.etiketat = list(ids.keys())
        self.kafazi_i = [0] * 81
        for ki, (cells, _) in enumerate(self.kafazet):
            for i in cells:
                self.kafazi_i[i] = ki
        # njesite AllDifferent: 9 rreshta, 9 kolona, 9 blloqe
        self.njesite = ([[r * 9 + c for c in range(9)] for r in range(9)] +
                        [[r * 9 + c for r in range(9)] for c in range(9)] +
                        [[(br + dr) * 9 + bc + dc for dr in range(3) for dc in range(3)]
                         for br in (0, 3, 6) for bc in (0, 3, 6)])
        # fqinjet (peers): qelizat qe s'mund te kene te njejten vlere
        self.fqinjet = []
        for i in range(81):
            p = set()
            for u in self.njesite:
                if i in u:
                    p.update(u)
            p.update(self.kafazet[self.kafazi_i[i]][0])
            p.discard(i)
            self.fqinjet.append(sorted(p))

    def valido(self):
        gabime = []
        tot = sum(s for _, s in self.kafazet)
        if tot != 405:
            gabime.append(f"shuma e te gjitha kafazeve = {tot} (duhet 405 = 9 x 45)")
        for cells, s in self.kafazet:
            if (len(cells), s) not in KOMB:
                gabime.append(f"kafaz me {len(cells)} qeliza s'mund te kete shumen {s}")
        return gabime

    @staticmethod
    def nga_file(path):
        d = json.load(open(path, encoding="utf-8"))
        return Enigma(d["harta"], d["shumat"], os.path.basename(path), d.get("dhenat"))


# ---------------------------------------------------------------------------
# Zgjidhesi CSP
# ---------------------------------------------------------------------------
class Zgjidhesi:
    def __init__(self, enigma, metoda="mac", limit_kohe=60.0, max_zgjidhje=1):
        self.e = enigma
        self.metoda = metoda
        self.limit_kohe = limit_kohe
        self.max_zgjidhje = max_zgjidhje
        self.nyje = 0            # sa vlera u provuan (caktime)
        self.backtracks = 0      # sa here u kthye mbrapa
        self.zgjidhjet = []
        self.timeout = False

    # ---------- kontrolli i shumes se kafazit (per bt dhe fc) ----------
    def _kafazi_ok(self, d, ki):
        cells, S = self.e.kafazet[ki]
        shuma, te_lira = 0, 0
        for i in cells:
            if popcount(d[i]) == 1:
                shuma += d[i].bit_length() - 1
            else:
                te_lira += 1
        if te_lira == 0:
            return shuma == S
        # kufijte: te lirat marrin te pakten 1+2+..., te shumten 9+8+...
        mn = te_lira * (te_lira + 1) // 2
        mx = sum(range(10 - te_lira, 10))
        return shuma + mn <= S <= shuma + mx

    # ---------- propagimi (mac) ----------
    def _propago(self, d):
        """Arc consistency deri ne pike fikse. Kthen False nese ndonje domen zbrazet."""
        ndryshim = True
        while ndryshim:
            ndryshim = False
            # (1) AllDifferent: vlera e nje qelize te caktuar hiqet nga fqinjet
            for i in range(81):
                if popcount(d[i]) == 1:
                    v = d[i]
                    for j in self.e.fqinjet[i]:
                        if d[j] & v:
                            d[j] &= ~v
                            if d[j] == 0:
                                return False
                            ndryshim = True
            # (2) "hidden single": nese nje vlere mund te shkoje vetem ne nje qelize te njesise
            for u in self.e.njesite:
                for v in range(1, 10):
                    b = bit(v)
                    vendet = [i for i in u if d[i] & b]
                    if not vendet:
                        return False
                    if len(vendet) == 1 and d[vendet[0]] != b:
                        d[vendet[0]] = b
                        ndryshim = True
            # (3) shuma e kafazit: mbaj vetem shifrat qe dalin ne ndonje kombinim te lejuar
            for cells, S in self.e.kafazet:
                fikse = 0
                lira = []
                bashkimi = 0
                for i in cells:
                    if popcount(d[i]) == 1:
                        fikse |= d[i]
                    else:
                        lira.append(i)
                        bashkimi |= d[i]
                if not lira:
                    if fikse not in KOMB.get((len(cells), S), []) :
                        return False
                    continue
                lejuara = 0
                for m in KOMB.get((len(cells), S), []):
                    if m & fikse == fikse and (m & ~fikse) & ~bashkimi == 0:
                        lejuara |= m & ~fikse
                if lejuara == 0:
                    return False
                for i in lira:
                    if d[i] & ~lejuara:
                        d[i] &= lejuara
                        if d[i] == 0:
                            return False
                        ndryshim = True
        return True

    # ---------- kerkimi ----------
    def zgjidh(self):
        self.t0 = time.time()
        d = [ALL] * 81
        self._ass = [False] * 81
        self._val = [0] * 81
        self._caktuar = set()
        for i, v in enumerate(self.e.dhenat):
            if v:
                d[i] = bit(v)
                if self.metoda == "fc":
                    self._ass[i] = True
                    for j in self.e.fqinjet[i]:
                        d[j] &= ~bit(v)
                if self.metoda == "bt":
                    self._val[i] = v
                    self._caktuar.add(i)
        if self.metoda == "mac" and not self._propago(d):
            return []
        self._kerko(d)
        self.koha = time.time() - self.t0
        return self.zgjidhjet

    def _zgjidh_qelizen(self, d):
        """MRV (Minimum Remaining Values): qeliza me me pak vlera te mbetura ne domen.
        Te fc zgjidhen qelizat qe s'jane caktuar ende (edhe nese domeni ka 1 vlere);
        te mac qelizat me domen 1-vlere jane tashme te propaguara."""
        if self.metoda == "fc":
            kand = [i for i in range(81) if not self._ass[i]]
        else:
            kand = [i for i in range(81) if popcount(d[i]) > 1]
        if not kand:
            return None
        return min(kand, key=lambda i: popcount(d[i]))

    def _kerko(self, d):
        if len(self.zgjidhjet) >= self.max_zgjidhje:
            return
        if time.time() - self.t0 > self.limit_kohe:
            self.timeout = True
            return
        if self.metoda == "bt":
            return self._kerko_bt(d)
        i = self._zgjidh_qelizen(d)
        if i is None:
            self.zgjidhjet.append([d[k].bit_length() - 1 for k in range(81)])
            return
        for v in vlerat(d[i]):
            self.nyje += 1
            d2 = d[:]
            d2[i] = bit(v)
            ok = True
            if self.metoda == "fc":
                # forward checking: hiq v nga fqinjet e qelizes i
                for j in self.e.fqinjet[i]:
                    if d2[j] & bit(v):
                        d2[j] &= ~bit(v)
                        if d2[j] == 0:
                            ok = False
                            break
                ok = ok and self._kafazi_ok(d2, self.e.kafazi_i[i])
            else:  # mac
                ok = self._propago(d2)
            if ok:
                self._ass[i] = True
                self._kerko(d2)
                self._ass[i] = False
                if len(self.zgjidhjet) >= self.max_zgjidhje or self.timeout:
                    return
            self.backtracks += 1

    # backtracking i thjeshte: renditje statike, kontrollohen vetem qelizat e caktuara
    def _kerko_bt(self, d):
        if len(self._caktuar) == 81:
            self.zgjidhjet.append(self._val[:])
            return
        i = next(k for k in range(81) if k not in self._caktuar)   # renditje statike
        for v in range(1, 10):
            if time.time() - self.t0 > self.limit_kohe:
                self.timeout = True
                return
            if any(self._val[j] == v for j in self.e.fqinjet[i] if j in self._caktuar):
                continue
            self.nyje += 1
            self._val[i] = v
            self._caktuar.add(i)
            cells, S = self.e.kafazet[self.e.kafazi_i[i]]
            caktuar = [self._val[j] for j in cells if j in self._caktuar]
            shuma, te_lira = sum(caktuar), len(cells) - len(caktuar)
            if (te_lira == 0 and shuma == S) or (te_lira > 0 and shuma + te_lira <= S
                                                 and shuma + 9 * te_lira >= S):
                self._kerko_bt(d)
                if len(self.zgjidhjet) >= self.max_zgjidhje or self.timeout:
                    return
            self._caktuar.discard(i)
            self._val[i] = 0
            self.backtracks += 1


# ---------------------------------------------------------------------------
# Verifikimi, shtypja, gjenerimi
# ---------------------------------------------------------------------------
def verifiko(enigma, z):
    for u in enigma.njesite:
        if sorted(z[i] for i in u) != list(range(1, 10)):
            return False
    for cells, S in enigma.kafazet:
        vals = [z[i] for i in cells]
        if len(set(vals)) != len(vals) or sum(vals) != S:
            return False
    return True


def shtyp(z):
    out = []
    for r in range(9):
        if r % 3 == 0:
            out.append("+-------+-------+-------+")
        rr = "| "
        for c in range(9):
            rr += f"{z[r * 9 + c] if z else '.'} "
            if c % 3 == 2:
                rr += "| "
        out.append(rr.rstrip())
    out.append("+-------+-------+-------+")
    return "\n".join(out)


def shtyp_kafazet(enigma):
    rreshta = ["  ".join(enigma.harta[r]) for r in range(9)]
    shumat = ", ".join(f"{k}={s}" for k, (_, s) in zip(enigma.etiketat, enigma.kafazet))
    return "\n".join(rreshta) + "\nShumat: " + shumat


SIMBOLET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def gjenero(seed, max_madhesia=4):
    """Gjeneron nje Killer Sudoku me zgjidhje UNIKE:
    1) nje sudoku i plote i rastesishem;  2) kafaze te rastesishme (qeliza fqinje,
    shifra te ndryshme);  3) kontrollohet unikiteti me zgjidhesin (max 2 zgjidhje)."""
    rng = random.Random(seed)
    # 1) sudoku i plote: backtracking me vlera ne rend te rastesishem
    g = [0] * 81

    def ok(i, v):
        r, c = divmod(i, 9)
        b = (r // 3) * 3 * 9 + (c // 3) * 3
        return all(g[r * 9 + k] != v and g[k * 9 + c] != v for k in range(9)) and \
            all(g[b + dr * 9 + dc] != v for dr in range(3) for dc in range(3))

    def fill(i):
        if i == 81:
            return True
        for v in rng.sample(range(1, 10), 9):
            if ok(i, v):
                g[i] = v
                if fill(i + 1):
                    return True
        g[i] = 0
        return False

    fill(0)
    # 2) kafazet
    while True:
        cage = [-1] * 81
        kafazet = []
        rendi = list(range(81))
        rng.shuffle(rendi)
        for start in rendi:
            if cage[start] != -1:
                continue
            madh = min(rng.choice([1, 2, 2, 3, 3, 3, 4, 4, 5, 6]), max_madhesia)
            cells = [start]
            cage[start] = len(kafazet)
            while len(cells) < madh:
                kand = []
                for i in cells:
                    r, c = divmod(i, 9)
                    for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        j = rr * 9 + cc
                        if 0 <= rr < 9 and 0 <= cc < 9 and cage[j] == -1 and \
                                g[j] not in [g[k] for k in cells]:
                            kand.append(j)
                if not kand:
                    break
                j = rng.choice(kand)
                cage[j] = len(kafazet)
                cells.append(j)
            kafazet.append(cells)
        if len(kafazet) > len(SIMBOLET):
            continue
        harta = ["".join(SIMBOLET[cage[r * 9 + c]] for c in range(9)) for r in range(9)]
        shumat = {SIMBOLET[k]: sum(g[i] for i in cells) for k, cells in enumerate(kafazet)}
        e = Enigma(harta, shumat)
        z = Zgjidhesi(e, "mac", limit_kohe=30, max_zgjidhje=2)
        if len(z.zgjidh()) == 1 and not z.timeout:
            return harta, shumat, g


def zgjidh_me_ortools(enigma):
    """Verifikim i pavarur me Google OR-Tools CP-SAT (opsionale: pip install ortools)."""
    from ortools.sat.python import cp_model
    m = cp_model.CpModel()
    X = [m.NewIntVar(1, 9, f"x{i}") for i in range(81)]
    for u in enigma.njesite:
        m.AddAllDifferent([X[i] for i in u])
    for cells, S in enigma.kafazet:
        m.AddAllDifferent([X[i] for i in cells])
        m.Add(sum(X[i] for i in cells) == S)
    s = cp_model.CpSolver()
    t0 = time.time()
    st = s.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return [s.Value(X[i]) for i in range(81)], time.time() - t0
    return None, time.time() - t0


# ---------------------------------------------------------------------------
def zgjidh_enigmen(path, metodat, limit_kohe, ortools):
    e = Enigma.nga_file(path)
    print(f"\n=== {e.emri}: {len(e.kafazet)} kafaze, madhesia maks. "
          f"{max(len(c) for c, _ in e.kafazet)} ===")
    gab = e.valido()
    if gab:
        print("Enigma e pavlefshme:", gab)
        return []
    print(shtyp_kafazet(e))
    rez = []
    zgjidhja = None
    for m in metodat:
        z = Zgjidhesi(e, m, limit_kohe)
        sol = z.zgjidh()
        status = "zgjidhje" if sol else ("timeout" if z.timeout else "pa zgjidhje")
        print(f"  {m:4s}: {status:11s} nyje={z.nyje:>10,}  backtracks={z.backtracks:>10,}  "
              f"koha={z.koha:.3f}s")
        rez.append(dict(enigma=e.emri, metoda=m, status=status, nyje=z.nyje,
                        backtracks=z.backtracks, koha=z.koha))
        if sol and zgjidhja is None:
            zgjidhja = sol[0]
            assert verifiko(e, zgjidhja)
    # unikiteti
    z2 = Zgjidhesi(e, "mac", limit_kohe, max_zgjidhje=2)
    n_sol = len(z2.zgjidh())
    print("  Unikiteti:", "zgjidhje unike" if n_sol == 1 else
          ("te pakten 2 zgjidhje" if n_sol >= 2 else "pa zgjidhje"))
    if zgjidhja:
        print("Zgjidhja (e verifikuar):")
        print(shtyp(zgjidhja))
    if ortools:
        try:
            sol, t = zgjidh_me_ortools(e)
            print(f"  OR-Tools CP-SAT: {'e njejta zgjidhje' if sol == zgjidhja else 'ZGJIDHJE TJETER'}"
                  f" ({t:.3f}s)")
        except ImportError:
            print("  OR-Tools nuk eshte i instaluar (pip install ortools)")
    return rez


def main():
    ap = argparse.ArgumentParser(description="Killer Sudoku - CSP")
    ap.add_argument("-f", "--file", help="enigma JSON")
    ap.add_argument("-m", "--metodat", default="bt,fc,mac", help="bt,fc,mac")
    ap.add_argument("--limit_kohe", type=float, default=60.0)
    ap.add_argument("--gjenero", action="store_true")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--madhesia", type=int, default=4, help="madhesia maks. e kafazeve (gjenerim)")
    ap.add_argument("--ortools", action="store_true", help="verifiko edhe me OR-Tools")
    args = ap.parse_args()
    metodat = [m.strip() for m in args.metodat.split(",")]

    if args.gjenero:
        harta, shumat, _ = gjenero(args.seed, args.madhesia)
        path = os.path.join(DIR, "enigmat", f"gjeneruar_s{args.seed}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump({"pershkrimi": f"gjeneruar (seed={args.seed})", "harta": harta,
                   "shumat": shumat}, open(path, "w", encoding="utf-8"), indent=1)
        print("U krijua:", path)
        zgjidh_enigmen(path, metodat, args.limit_kohe, args.ortools)
        return

    files = [args.file] if args.file else sorted(
        os.path.join(DIR, "enigmat", f) for f in os.listdir(os.path.join(DIR, "enigmat"))
        if f.endswith(".json"))
    te_gjitha = []
    for p in files:
        te_gjitha += zgjidh_enigmen(p, metodat, args.limit_kohe, args.ortools)

    if not args.file:
        rr = ["| Enigma | Metoda | Statusi | Nyje | Backtracks | Koha (s) |",
              "|---|---|---|---|---|---|"]
        for r in te_gjitha:
            rr.append(f"| {r['enigma']} | {r['metoda']} | {r['status']} | {r['nyje']:,} | "
                      f"{r['backtracks']:,} | {r['koha']:.3f} |")
        with open(os.path.join(DIR, "rezultatet.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(rr) + "\n")
        print("\nTabela u ruajt ne rezultatet.md")


if __name__ == "__main__":
    main()
