"""
simulated_annealing.py - Simulated Annealing (SA) per nje prag t te fiksuar.

Ndryshimi nga Hill Climbing: SA pranon edhe fqinje MË TË KËQIJ me probabilitet
    P = exp(-delta / T)
ku T ("temperatura") zvogelohet gradualisht nga T0 ne T1 (ftohje gjeometrike).
Ne fillim (T e larte) algoritmi eksploron dhe del nga optimumet lokale; ne fund
(T e ulet) sillet si hill climbing.

Kostoja qe minimizohet:
    kosto = width + 0.5 * (sa kulme e kane shkallen maksimale) / |torso|
                  + 0.4 * sum(d^2) / (|torso| * width^2)
Pjeset e vogla (< 1) nuk e ndryshojne kurre renditjen sipas width-it, por e ndihmojne
algoritmin kur width-i qendron i njejte (te pakten nje kulm me pak ne maksimum = progres).

Fqinji: swap i dy pozitave; me probabilitet `fokus` njera prej tyre eshte nje kulm
qe e ka shkallen maksimale (aty ku "dhemb").
"""
import math
import random

from vleresues import Vleresues


def kosto(od, t):
    torso = od[t:]
    w = max(torso) if torso else 0
    if w == 0:
        return 0.0, 0
    return w + 0.5 * torso.count(w) / len(torso) + 0.4 * sum(d * d for d in torso) / (len(torso) * w * w), w


def simulated_annealing(fq, perm, t, iterime=2000, T0=2.0, T1=0.05, seed=0,
                        arkiva=None, histori=None, fokus=0.7):
    """Kthen (width_me_i_mire, permutacioni_me_i_mire). `histori` merr width-in me te
    mire pas cdo iterimi (per grafikun e konvergjences)."""
    rng = random.Random(seed)
    V = Vleresues(fq, perm)
    n = V.n
    od = V.shkallet()
    c, w = kosto(od, t)
    best_c, best_w, best_perm = c, w, list(V.perm)
    if arkiva is not None:
        arkiva.perditeso(od, V.perm)
    for it in range(iterime):
        T = T0 * (T1 / T0) ** (it / max(1, iterime - 1))
        if rng.random() < fokus:
            kand = [p for p in range(t, n) if od[p] == w]
            i = rng.choice(kand) if kand else rng.randrange(t, n)
        else:
            i = rng.randrange(t, n)
        j = rng.randrange(n)
        if i != j:
            V.swap(i, j)
            od2 = V.shkallet()
            c2, w2 = kosto(od2, t)
            if c2 <= c or rng.random() < math.exp(-(c2 - c) / T):
                c, w, od = c2, w2, od2
                if arkiva is not None:
                    arkiva.perditeso(od, V.perm)
                if c < best_c:
                    best_c, best_w, best_perm = c, w, list(V.perm)
            else:
                V.swap(i, j)                      # refuzohet -> kthe mbrapsht
        if histori is not None:
            histori.append(best_w)
    return best_w, best_perm
