"""
SAT Problem - Ulja e mysafireve ne aheng
=========================================
Lenda: Inteligjenca Artificiale - Faza 2, Detyra 2

Problemi:
    100 mysafire duhet te ulen ne 10 tavolina me nga 10 karrige.
      (K1) cdo mysafir ulet ne saktesisht nje tavoline;
      (K2) cdo tavoline ka saktesisht 10 mysafire;
      (K3) ciftet ne listen "nuk mund te ulen bashke" nuk jane ne te njejten tavoline;
      (K4) ciftet ne listen "duhet te ulen bashke" jane ne te njejten tavoline;
      (K5) ne cdo tavoline |meshkuj - femra| <= 3.

Programi:
    1. ndertoi formulen SAT ne CNF (Conjunctive Normal Form);
    2. e ruan ne formatin standard DIMACS (aheng.cnf) - mund te jepet cdo SAT solver-i;
    3. e zgjidh me nje SAT solver (Glucose, nga libraria PySAT) nese eshte i instaluar;
    4. e verifikon zgjidhjen ne menyre te pavarur dhe e printon uljen.

Perdorimi:
    python aheng_sat.py                         # instanca e dhene (instanca_aheng.json)
    python aheng_sat.py -i instanca_unsat.json  # instance pa zgjidhje (shembull)
    python aheng_sat.py --gjenero --seed 5      # gjenero instance te re te rastesishme
    python aheng_sat.py --pa_simetri            # pa thyerjen e simetrise

Kerkon (vetem per zgjidhje, jo per ndertimin e formules):  pip install python-sat
"""

import argparse
import json
import os
import random
import time
from itertools import combinations

DIR = os.path.dirname(os.path.abspath(__file__))
TAVOLINA = 10
KARRIGE = 10


# ---------------------------------------------------------------------------
# Formula CNF: lista klauzolash; cdo klauzole = liste literalesh (int, negativ = mohim)
# ---------------------------------------------------------------------------
class CNF:
    def __init__(self):
        self.n_vars = 0
        self.klauzolat = []
        self.komente = []          # per DIMACS: kuptimi i variablave
        self.statistika = {}       # sa klauzola per secilin kufizim

    def var_e_re(self):
        self.n_vars += 1
        return self.n_vars

    def shto(self, klauzola, grupi):
        self.klauzolat.append(list(klauzola))
        self.statistika[grupi] = self.statistika.get(grupi, 0) + 1

    # ----- kodimet e kardinalitetit -----
    def at_most_one_pairwise(self, lits, grupi):
        """Te shumten nje: per cdo cift (a, b): (-a v -b)."""
        for a, b in combinations(lits, 2):
            self.shto([-a, -b], grupi)

    def at_most_k(self, lits, k, grupi):
        """Te shumten k literale te verteta - Sequential Counter (Sinz, 2005).
        s[i][j] = "ndermjet x_1..x_i jane te pakten j te verteta" (variabla ndihmese).
        Gjeneron O(n*k) klauzola dhe variabla, ne vend te C(n, k+1) klauzolave."""
        n = len(lits)
        if k >= n:
            return
        if k == 0:
            for x in lits:
                self.shto([-x], grupi)
            return
        s = [[self.var_e_re() for _ in range(k)] for _ in range(n - 1)]
        x = lits
        # i = 1
        self.shto([-x[0], s[0][0]], grupi)
        for j in range(1, k):
            self.shto([-s[0][j]], grupi)
        # 1 < i < n
        for i in range(1, n - 1):
            self.shto([-x[i], s[i][0]], grupi)
            self.shto([-s[i - 1][0], s[i][0]], grupi)
            for j in range(1, k):
                self.shto([-x[i], -s[i - 1][j - 1], s[i][j]], grupi)
                self.shto([-s[i - 1][j], s[i][j]], grupi)
            self.shto([-x[i], -s[i - 1][k - 1]], grupi)
        # i = n
        self.shto([-x[n - 1], -s[n - 2][k - 1]], grupi)

    def at_least_k(self, lits, k, grupi):
        """Te pakten k te verteta  <=>  te shumten (n - k) te rreme."""
        self.at_most_k([-l for l in lits], len(lits) - k, grupi)

    def ruaj_dimacs(self, path):
        with open(path, "w") as f:
            for k in self.komente:
                f.write(f"c {k}\n")
            f.write(f"p cnf {self.n_vars} {len(self.klauzolat)}\n")
            for cl in self.klauzolat:
                f.write(" ".join(map(str, cl)) + " 0\n")


# ---------------------------------------------------------------------------
# Ndertimi i formules per ahengun
# ---------------------------------------------------------------------------
def x(g, t):
    """Variabla x_{g,t}: mysafiri g (0..99) ulet ne tavolinen t (0..9). Numrat 1..1000."""
    return g * TAVOLINA + t + 1


def nderto_formulen(inst, thyej_simetrine=True):
    n = len(inst["gjinia"])
    assert n == TAVOLINA * KARRIGE, "numri i mysafireve duhet te jete 100"
    cnf = CNF()
    cnf.n_vars = n * TAVOLINA          # variablat x_{g,t} jane 1..1000
    cnf.komente += [
        "Ulja e mysafireve ne aheng - SAT (CNF, DIMACS)",
        f"Variabla x(g,t) = g*{TAVOLINA} + t + 1 :  mysafiri M(g+1) ulet ne tavolinen T(t+1)",
        f"Variablat 1..{n * TAVOLINA} jane x(g,t); te tjerat jane ndihmese (sequential counter)",
    ]
    meshkuj = [g for g in range(n) if inst["gjinia"][g] == "M"]
    femra = [g for g in range(n) if inst["gjinia"][g] == "F"]

    # (K1) cdo mysafir ne saktesisht nje tavoline
    for g in range(n):
        cnf.shto([x(g, t) for t in range(TAVOLINA)], "K1 te pakten nje tavoline")
        cnf.at_most_one_pairwise([x(g, t) for t in range(TAVOLINA)],
                                 "K1 te shumten nje tavoline")

    # (K2) cdo tavoline te shumten 10 mysafire.
    #      Bashke me K1 (100 mysafire, 10 tavolina) kjo detyron SAKTESISHT 10.
    for t in range(TAVOLINA):
        cnf.at_most_k([x(g, t) for g in range(n)], KARRIGE, "K2 kapaciteti i tavolines")

    # (K3) ciftet qe NUK mund te ulen bashke
    for a, b in inst["jo_bashke"]:
        for t in range(TAVOLINA):
            cnf.shto([-x(a - 1, t), -x(b - 1, t)], "K3 jo bashke")

    # (K4) ciftet qe DUHET te ulen bashke:  x_{a,t} <-> x_{b,t}
    for a, b in inst["bashke"]:
        for t in range(TAVOLINA):
            cnf.shto([-x(a - 1, t), x(b - 1, t)], "K4 bashke")
            cnf.shto([x(a - 1, t), -x(b - 1, t)], "K4 bashke")

    # (K5) gjinia: |M - F| <= 3 me M + F = 10  =>  4 <= M <= 6  dhe  4 <= F <= 6.
    #      Meqe M + F = 10:  M >= 4  <=>  F <= 6.  Mjaftojne dy kufizime "te shumten 6".
    for t in range(TAVOLINA):
        cnf.at_most_k([x(g, t) for g in meshkuj], 6, "K5 gjinia (meshkuj <= 6)")
        cnf.at_most_k([x(g, t) for g in femra], 6, "K5 gjinia (femra <= 6)")

    # Thyerja e simetrise: tavolinat jane te njejta, pra mysafiri i pare mund
    # te fiksohet ne tavolinen 1 pa humbur asnje zgjidhje.
    if thyej_simetrine:
        cnf.shto([x(0, 0)], "Simetria (M1 ne T1)")
    return cnf


# ---------------------------------------------------------------------------
# Verifikimi i pavarur (pa SAT) - kontrollon te gjitha kushtet direkt
# ---------------------------------------------------------------------------
def verifiko(inst, tavolina_e):
    n = len(inst["gjinia"])
    gabime = []
    for t in range(TAVOLINA):
        ulur = [g for g in range(n) if tavolina_e[g] == t]
        if len(ulur) != KARRIGE:
            gabime.append(f"T{t+1} ka {len(ulur)} mysafire")
        m = sum(inst["gjinia"][g] == "M" for g in ulur)
        if abs(m - (len(ulur) - m)) > 3:
            gabime.append(f"T{t+1}: meshkuj={m}, femra={len(ulur) - m}")
    for a, b in inst["jo_bashke"]:
        if tavolina_e[a - 1] == tavolina_e[b - 1]:
            gabime.append(f"M{a} dhe M{b} jane bashke (s'lejohet)")
    for a, b in inst["bashke"]:
        if tavolina_e[a - 1] != tavolina_e[b - 1]:
            gabime.append(f"M{a} dhe M{b} jane ndare (duhet bashke)")
    return gabime


# ---------------------------------------------------------------------------
# Gjenerimi i nje instance
# ---------------------------------------------------------------------------
def gjenero_instance(seed, n_jo=200, n_bashke=20):
    rng = random.Random(seed)
    n = TAVOLINA * KARRIGE
    n_m = rng.randint(45, 55)
    gjinia = ["M"] * n_m + ["F"] * (n - n_m)
    rng.shuffle(gjinia)
    ciftet = set()
    bashke = []
    while len(bashke) < n_bashke:
        a, b = sorted(rng.sample(range(1, n + 1), 2))
        if (a, b) not in ciftet:
            ciftet.add((a, b))
            bashke.append([a, b])
    jo = []
    while len(jo) < n_jo:
        a, b = sorted(rng.sample(range(1, n + 1), 2))
        if (a, b) not in ciftet:
            ciftet.add((a, b))
            jo.append([a, b])
    return {"pershkrimi": f"Instance e gjeneruar rastesisht (seed={seed})",
            "gjinia": gjinia, "jo_bashke": jo, "bashke": bashke}


# ---------------------------------------------------------------------------
def zgjidh(cnf):
    try:
        from pysat.solvers import Glucose4
    except ImportError:
        return None, None
    t0 = time.time()
    with Glucose4(bootstrap_with=cnf.klauzolat) as s:
        sat = s.solve()
        model = s.get_model() if sat else None
    return (sat, model, time.time() - t0), True


def main():
    ap = argparse.ArgumentParser(description="Aheng - SAT")
    ap.add_argument("-i", "--instanca", default=os.path.join(DIR, "instanca_aheng.json"))
    ap.add_argument("--gjenero", action="store_true", help="gjenero instance te re")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--pa_simetri", action="store_true", help="mos e thyej simetrine")
    ap.add_argument("--cnf", default=None, help="ku te ruhet file DIMACS")
    args = ap.parse_args()

    if args.gjenero:
        inst = gjenero_instance(args.seed)
        args.instanca = os.path.join(DIR, f"instanca_seed{args.seed}.json")
        with open(args.instanca, "w") as f:
            json.dump(inst, f, indent=1)
        print("U krijua instanca:", args.instanca)
    else:
        inst = json.load(open(args.instanca))

    n = len(inst["gjinia"])
    print(f"Instanca: {os.path.basename(args.instanca)}")
    print(f"  {n} mysafire ({inst['gjinia'].count('M')} M, {inst['gjinia'].count('F')} F), "
          f"{len(inst['jo_bashke'])} cifte 'jo bashke', {len(inst['bashke'])} cifte 'bashke'")

    t0 = time.time()
    cnf = nderto_formulen(inst, not args.pa_simetri)
    t_build = time.time() - t0
    cnf_path = args.cnf or os.path.splitext(args.instanca)[0] + ".cnf"
    cnf.ruaj_dimacs(cnf_path)

    print(f"\nFormula CNF: {cnf.n_vars} variabla ({n * TAVOLINA} kryesore + "
          f"{cnf.n_vars - n * TAVOLINA} ndihmese), {len(cnf.klauzolat)} klauzola "
          f"(ndertuar per {t_build:.2f}s)")
    for grupi, k in cnf.statistika.items():
        print(f"  {grupi:32s} {k:7d} klauzola")
    print(f"U ruajt ne formatin DIMACS: {cnf_path}")

    res, ok = zgjidh(cnf)
    if ok is None:
        print("\nPySAT nuk eshte i instaluar (pip install python-sat). "
              "File DIMACS mund te zgjidhet me cdo SAT solver (p.sh. minisat).")
        return
    sat, model, t_solve = res
    print(f"\nSAT solver (Glucose 4): {'SATISFIABLE' if sat else 'UNSATISFIABLE'} "
          f"per {t_solve:.2f}s")
    if not sat:
        print("Nuk ekziston asnje ulje qe i ploteson te gjitha kushtet.")
        return

    vertete = set(l for l in model if l > 0)
    tavolina_e = [next(t for t in range(TAVOLINA) if x(g, t) in vertete) for g in range(n)]
    gabime = verifiko(inst, tavolina_e)
    print("Verifikimi i pavarur:", "OK - te gjitha kushtet plotesohen" if not gabime
          else f"GABIME: {gabime}")

    print("\nUlja ne tavolina ([M] = mashkull, [F] = femer; karriget 1-10 sipas radhes):")
    rezultati = {}
    for t in range(TAVOLINA):
        ulur = [g for g in range(n) if tavolina_e[g] == t]
        m = sum(inst["gjinia"][g] == "M" for g in ulur)
        print(f"  T{t+1:<2} (meshkuj {m}, femra {len(ulur)-m}): " +
              ", ".join(f"M{g+1}[{inst['gjinia'][g]}]" for g in ulur))
        rezultati[f"T{t+1}"] = {f"karrigia_{i+1}": f"M{g+1}" for i, g in enumerate(ulur)}
    out = os.path.splitext(args.instanca)[0] + "_zgjidhja.json"
    with open(out, "w") as f:
        json.dump(rezultati, f, indent=1)
    print(f"\nZgjidhja u ruajt ne: {out}")


if __name__ == "__main__":
    main()
