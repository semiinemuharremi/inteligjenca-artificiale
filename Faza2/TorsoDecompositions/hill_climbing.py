"""
hill_climbing.py - Algoritmi Hill Climbing per Torso Decompositions.

Ideja:
  1. Fillojme me nje permutacion te rastesishem.
  2. Fqinji = ndrrojme vendet e dy kulmeve te rastesishme (swap).
  3. Nese fqinji NUK eshte me i keq, e pranojme; perndryshe e kthejme mbrapsht.
  4. Perserisim per nje numer iterimesh.

Pragu t (pra madhesia e torsos) mbahet FIKS gjate nje ekzekutimi.
Per te marre frontin Pareto, e ekzekutojme per disa vlera te t.

Objektivi qe minimizohet eshte cifti (width, shuma):
  - width = shkalla dalese maksimale ne torso      (objektivi kryesor)
  - shuma = shuma e shkalleve dalese ne torso      (vetem per barazime)
Pse "shuma"? Width ndryshon rralle (shume fqinje kane te njejtin width),
keshtu algoritmi s'do te dinte ku te shkoje. Shuma tregon nese torso
po behet "me pak e ngaterruar" edhe kur width ende nuk ka rene.
"""

import random
import time

from torso import width_per_cdo_t, WIDTH_LIMIT
from vleresues import Vleresues


def kosto(out_deg, t):
    """Kthen (width, shuma) per torson qe fillon ne pozicionin t."""
    torso = out_deg[t:]
    return min(max(torso), WIDTH_LIMIT), sum(torso)


def hill_climbing(fqinjet, t, iterime=3000, seed=0, arkiva=None, histori_hv=None):
    """
    Ekzekuton hill climbing per nje prag t te fiksuar.

    fqinjet  : grafi (lista e set-eve)
    t        : pragu; torso = (n - t) kulmet e fundit
    iterime  : sa fqinje provohen
    arkiva   : (opsionale) objekt Arkiva qe ruan width-in me te mire per CDO t
               te pare ndonjehere; perdoret per frontin Pareto dhe hypervolume.

    Kthen fjalor me: permutacionin me te mire, width-in, historine e width-it
    me te mire sipas iterimeve (= "upper bound" qe zbret) dhe kohen.
    """
    rng = random.Random(seed)
    n = len(fqinjet)

    # 1) zgjidhje fillestare e rastesishme
    perm = list(range(n))
    rng.shuffle(perm)
    V = Vleresues(fqinjet, perm)          # vleresuesi i shpejte (bitset)
    perm = V.perm
    out_deg = V.shkallet()
    kosto_aktuale = kosto(out_deg, t)
    if arkiva is not None:
        arkiva.perditeso(out_deg, perm)

    histori = [kosto_aktuale[0]]   # width me i mire pas cdo iterimi
    fillimi = time.time()

    for it in range(1, iterime + 1):
        # 2) krijo fqinjin: ndrro dy pozicione te rastesishme
        i, j = rng.sample(range(n), 2)
        V.swap(i, j)

        out_deg_ri = V.shkallet()
        kosto_re = kosto(out_deg_ri, t)

        # 3) prano nese nuk eshte me keq (lejojme edhe levizje "anash")
        if kosto_re <= kosto_aktuale:
            kosto_aktuale = kosto_re
            if arkiva is not None:
                arkiva.perditeso(out_deg_ri, perm)
        else:
            V.swap(i, j)                          # kthe mbrapsht

        histori.append(kosto_aktuale[0])
        if histori_hv is not None and arkiva is not None and it % 50 == 0:
            histori_hv.append(arkiva.hypervolume())

    return {
        "t": t,
        "size": n - t,
        "width": kosto_aktuale[0],
        "width_fillestar": histori[0],
        "permutacioni": list(perm),
        "histori": histori,
        "koha_s": time.time() - fillimi,
    }


class Arkiva:
    """Ruan, per cdo prag t, width-in me te mire te gjetur ndonjehere dhe
    permutacionin perkates. Meqe nje permutacion jep width per te gjitha t,
    cdo zgjidhje e vleresuar mund te permiresoje shume pika te frontit."""

    def __init__(self, n):
        self.n = n
        self.best_w = [WIDTH_LIMIT + 1] * n
        self.best_perm = [None] * n

    def perditeso(self, out_deg, perm):
        w = width_per_cdo_t(out_deg)
        kopje = None
        for t in range(self.n):
            if w[t] < self.best_w[t]:
                if kopje is None:
                    kopje = tuple(perm)
                self.best_w[t] = w[t]
                self.best_perm[t] = kopje

    def pikat(self):
        return [(t, self.best_w[t], self.best_perm[t])
                for t in range(self.n) if self.best_perm[t] is not None]

    def hypervolume(self):
        from torso import fronti_pareto, hypervolume
        return hypervolume(fronti_pareto(self.pikat()), self.n)
