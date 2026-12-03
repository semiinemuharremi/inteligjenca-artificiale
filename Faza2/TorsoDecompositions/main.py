"""
main.py - Zgjidhja e plote e Torso Decompositions (ESA SpOC 3) me faza.

Fazat (cdo faze shton zgjidhje ne nje "arkive" qe mban width-in me te mire per cdo t):
    0. Hill Climbing nga permutacion i rastesishem   (baseline, local search i thjeshte)
    1. Greedy: min-degree dhe min-fill                (zgjidhje fillestare e zgjuar)
    2. Peeling i pengeses                            (ndertimi i te gjithe frontit)
    3. Min-fill brenda torsos se pikave te peeling   (rirenditje me e mire)
    4. Simulated Annealing ne 20 pikat e zgjedhura   (local search metaheuristik)
Ne fund zgjidhen 20 pikat qe japin hypervolume me te madh (kufiri i ESA-s).

Perdorimi:
    python main.py                        # easy (rreth 1 minute)
    python main.py --instanca medium      # rreth 5 minuta (min-fill eshte i ngadalte)
    python main.py --instanca hard        # rreth 2 minuta
    python main.py --instanca te_gjitha
    python main.py --instanca medium --shpejt   # pa fazen 3 (shume me shpejt)
    python main.py --instanca medium --seeds_minfill 22   # kerkim me i gjere (~15 min)

Rezultatet ne results/:
    pareto_<inst>.png, fazat_<inst>.png, konvergjenca_<inst>.png
    zgjidhjet_<inst>.csv  (20 zgjidhjet: madhesia, width)
    submission_<inst>.json (formati i ESA-s)
    rezultatet.csv        (score-i i ESA-s pas cdo faze)

Score-i llogaritet si te ESA: -hypervolume i pikave [width, t] me pike referuese (n, n).
"""
import argparse
import csv
import json
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from torso import lexo_grafin, fronti_pareto, hypervolume, zgjidh_20_pikat, width_per_cdo_t
from hill_climbing import hill_climbing, Arkiva
from vleresues import Vleresues
from greedy import renditja_greedy, maskat
from peeling import peeling
from simulated_annealing import simulated_annealing

DIR = os.path.dirname(os.path.abspath(__file__))
ID_ESA = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}


def hv20(arkiva, n):
    return hypervolume(zgjidh_20_pikat(fronti_pareto(arkiva.pikat()), 20, n), n)


def shkalla(pikat, n):
    """Pikat (t, w) -> koordinatat e grafikut shkalle (madhesia, width)."""
    pikat = sorted(pikat, key=lambda p: p[0])
    return [n - p[0] for p in pikat], [p[1] for p in pikat]


def zgjidh(instanca, args):
    path = os.path.join(DIR, "data", f"{instanca}.gr")
    n, fq = lexo_grafin(path)
    m = sum(len(s) for s in fq) // 2
    print(f"\n=== Grafi '{instanca}': {n} kulme, {m} brinje ===")
    arkiva = Arkiva(n)
    fazat = []           # (emri, HV(20), W0, koha)
    t_start = time.time()

    def regjistro(emri, t0):
        hv = hv20(arkiva, n)
        fazat.append((emri, hv, arkiva.best_w[0], time.time() - t0))
        print(f"  {emri:38s} score ESA = {-hv:>12,.0f}   width(torso e plote) = {arkiva.best_w[0]:3d}   "
              f"({time.time() - t0:.0f}s)", flush=True)

    def shto(perm):
        arkiva.perditeso(Vleresues(fq, perm).shkallet(), perm)

    # ---- Faza 0: Hill Climbing (baseline) --------------------------------
    t0 = time.time()
    arkiva_hc = Arkiva(n)
    histori_hc = {}
    for k, p in enumerate([0.1, 0.25, 0.5, 0.75, 1.0]):
        size = max(1, round(p * n))
        r = hill_climbing(fq, n - size, iterime=args.hc_iterime, seed=k, arkiva=arkiva_hc)
        histori_hc[size] = r["histori"]
    for t, w, perm in arkiva_hc.pikat():
        arkiva.best_w[t], arkiva.best_perm[t] = w, perm
    fronti_hc = fronti_pareto(arkiva_hc.pikat())
    regjistro("0. Hill Climbing (nga e rastesishmja)", t0)

    # ---- Faza 1: Greedy ---------------------------------------------------
    t0 = time.time()
    adj0 = maskat(fq)
    kriteret = ["degree"] if instanca == "hard" else ["degree", "fill"]
    fronti_greedy_pika = []
    for kr in kriteret:
        rendi, w = renditja_greedy(fq, [], kr, adj0, seed=0)
        shto(rendi)
        fronti_greedy_pika.append(rendi)
    regjistro("1. Greedy (min-degree / min-fill)", t0)
    ark_g = Arkiva(n)
    for r in fronti_greedy_pika:
        ark_g.perditeso(Vleresues(fq, r).shkallet(), r)
    fronti_greedy = fronti_pareto(ark_g.pikat())

    # ---- Faza 2: Peeling ----------------------------------------------------
    t0 = time.time()
    # hard: heqim 0.4% te torsos njeheresh (shpejtesi); easy/medium: nje kulm ne hap (me sakte)
    pikat_peel = peeling(fq, koha_maks=args.koha_peeling, batch=0.004 if instanca == "hard" else 0.0)
    for t, w, perm in pikat_peel:
        shto(perm)
    regjistro("2. Peeling i pengeses", t0)

    # ---- Faza 3: Min-fill brenda torsos ------------------------------------
    t0 = time.time()
    if instanca != "hard" and not args.shpejt:
        for t, w, perm in fronti_pareto(pikat_peel):
            rendi, _ = renditja_greedy(fq, perm[:t], "fill", adj0)
            shto(rendi)
        # seed-e shtese (thyerje e ndryshme e barazimeve) per pikat me torso me te madhe
        for s in range(1, args.seeds_minfill):
            for t, w, perm in fronti_pareto(pikat_peel)[:3]:
                rendi, _ = renditja_greedy(fq, perm[:t], "fill", adj0, seed=s)
                shto(rendi)
        regjistro("3. Min-fill brenda torsos", t0)

    # ---- Faza 4: Simulated Annealing ne 20 pikat ---------------------------
    t0 = time.time()
    histori_sa = {}
    for t, w, perm in zgjidh_20_pikat(fronti_pareto(arkiva.pikat()), 20, n):
        if n - t < 3:
            continue
        h = []
        simulated_annealing(fq, perm, t, iterime=args.sa_iterime, seed=t, arkiva=arkiva, histori=h)
        histori_sa[n - t] = h
    regjistro("4. Simulated Annealing (20 pikat)", t0)

    # ---- Faza 5: bashkimi me zgjidhjet me te mira te ekzekutimeve te meparshme ----
    # (submission i meparshem ne results/; keshtu rezultati final nuk perkeqesohet kurre,
    #  p.sh. nga eksperimentet me shume seed-e te min-fill)
    out = os.path.join(DIR, "results")
    sub_path = os.path.join(out, f"submission_{instanca}.json")
    if os.path.exists(sub_path):
        t0 = time.time()
        for x in json.load(open(sub_path))[0]["decisionVector"]:
            shto(x[:-1])
        regjistro("5. Bashkimi me ekzekutimet e meparshme", t0)

    # ---- Zgjedhja finale ----------------------------------------------------
    fronti = fronti_pareto(arkiva.pikat())
    f20 = zgjidh_20_pikat(fronti, 20, n)
    hv = hypervolume(f20, n)
    # verifikim i pavarur i cdo zgjidhjeje
    for t, w, perm in f20:
        assert sorted(perm) == list(range(n))
        assert width_per_cdo_t(Vleresues(fq, perm).shkallet())[t] == w   # si te ESA
    print(f"  -> 20 zgjidhjet finale: score ESA = {-hv:,.0f}  (koha gjithsej {time.time() - t_start:.0f}s)")

    os.makedirs(out, exist_ok=True)

    # grafiku 1: fronti Pareto
    plt.figure(figsize=(9, 6))
    for fr, lbl, st in [(fronti_hc, "Hill Climbing (nga e rastesishmja)", ":"),
                        (fronti_greedy, "Greedy (min-degree / min-fill)", "--")]:
        x, y = shkalla(fr, n)
        plt.step(x, y, where="post", linestyle=st, label=lbl)
    x, y = shkalla(f20, n)
    plt.step(x, y, where="post", color="C3", label="Finale: peeling + min-fill + SA")
    plt.scatter(x, y, color="C3", zorder=3, s=18)
    plt.xlabel("Madhesia e torsos (n - t)  ->  me e madhe = me mire")
    plt.ylabel("Width  ->  me i vogel = me mire")
    plt.title(f"Fronti Pareto - {instanca} (score ESA {-hv:,.0f})")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(out, f"pareto_{instanca}.png"), dpi=150)
    plt.close()

    # grafiku 2: hypervolume pas cdo faze
    plt.figure(figsize=(9, 4.8))
    emrat = [f[0].split(" (")[0] for f in fazat]
    vlerat = [f[1] for f in fazat]
    bars = plt.bar(range(len(vlerat)), vlerat, color=["C7"] + ["C0"] * (len(vlerat) - 1))
    for b, v in zip(bars, vlerat):
        plt.text(b.get_x() + b.get_width() / 2, v, f"{-v:,.0f}", ha="center", va="bottom", fontsize=8)
    plt.xticks(range(len(vlerat)), emrat, rotation=15, fontsize=8)
    plt.ylabel("Hypervolume (20 zgjidhje) = -score ESA")
    plt.title(f"Si permiresohet score-i i ESA-s me cdo faze - {instanca} (etiketat = score)")
    plt.tight_layout()
    plt.savefig(os.path.join(out, f"fazat_{instanca}.png"), dpi=150)
    plt.close()

    # grafiku 3: konvergjenca HC dhe SA
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
    for size, h in histori_hc.items():
        ax[0].plot(h, label=f"size {size}")
    ax[0].set_title("Hill Climbing nga e rastesishmja")
    ax[0].set_xlabel("Iterimi")
    ax[0].set_ylabel("Width me i mire")
    ax[0].legend(fontsize=7)
    ax[0].grid(alpha=0.3)
    for size, h in sorted(histori_sa.items(), reverse=True)[:6]:
        ax[1].plot(h, label=f"size {size}")
    ax[1].set_title("Simulated Annealing (nga zgjidhjet e peeling)")
    ax[1].set_xlabel("Iterimi")
    ax[1].legend(fontsize=7)
    ax[1].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(out, f"konvergjenca_{instanca}.png"), dpi=150)
    plt.close()

    # zgjidhjet dhe submission
    with open(os.path.join(out, f"zgjidhjet_{instanca}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["madhesia_e_torsos", "t", "width"])
        for t, wd, _ in f20:
            w.writerow([n - t, t, wd])
    sub = [{"decisionVector": [list(p) + [t] for t, _, p in f20],
            "problem": ID_ESA[instanca], "challenge": "spoc-3-torso-decompositions"}]
    with open(os.path.join(out, f"submission_{instanca}.json"), "w") as f:
        json.dump(sub, f)
    return [(instanca, *fz) for fz in fazat]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instanca", default="easy", choices=["easy", "medium", "hard", "te_gjitha"])
    ap.add_argument("--hc_iterime", type=int, default=2000)
    ap.add_argument("--sa_iterime", type=int, default=1500)
    ap.add_argument("--koha_peeling", type=float, default=600)
    ap.add_argument("--shpejt", action="store_true", help="pa fazen 3 (min-fill brenda torsos)")
    ap.add_argument("--seeds_minfill", type=int, default=1,
                    help="sa seed-e te min-fill per torsot me te medha (medium: 22 -> width 261)")
    args = ap.parse_args()
    inst = ["easy", "medium", "hard"] if args.instanca == "te_gjitha" else [args.instanca]
    rreshta = []
    for i in inst:
        rreshta += zgjidh(i, args)
    path = os.path.join(DIR, "results", "rezultatet.csv")
    ekzistuese = []
    if os.path.exists(path):
        with open(path) as f:
            ekzistuese = [r for r in csv.reader(f)][1:]
        ekzistuese = [r for r in ekzistuese if r[0] not in inst]
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["instanca", "faza", "score_esa", "width_torso_e_plote", "koha_s"])
        for r in ekzistuese:
            w.writerow(r)
        for ins, emri, hv, w0, koha in rreshta:
            w.writerow([ins, emri, -round(hv), w0, round(koha, 1)])


if __name__ == "__main__":
    main()
