"""
peeling.py - "Qerimi" (peeling) i pengeses: ndertimi i te gjithe frontit Pareto.

Problemi me nje permutacion te vetem: width-i i torsos se plote percaktohet nga nje
pjese e dendur e grafit (p.sh. ne 'hard' ka nje klike me 500 kulme -> width >= 499).
Per torso me te vogla, greedy jep vetem pikat "triviale" (madhesia w+1, width w).

Ideja: nxirr jashte torsos (ne S, ne fillim te permutacionit) pikerisht kulmet qe e
shkaktojne width-in maksimal, por pa krijuar brinje te reja ne torso.

Ne cdo hap:
  1. Rendit torson aktuale me min-degree dhe gjej "pengesen": kulmin ku shkalla
     arrin maksimumin W, bashke me fqinjet e tij ne ate moment (nje klike me W+1 kulme).
  2. Regjistro piken (madhesia e torsos, W).
  3. Nga pengesa hiq ne S:
       - te gjithe kulmet "simplicial" (fqinjet e tyre jane tashme klike -> fill = 0),
         keto hiqen falas, pa shtuar asnje brinje ne torso;
       - nese s'ka asnje, kulmin me fill me te vogel (dhe shkalle me te madhe).
  4. Perserit derisa torso te zbrazet.

Shembull ne 'hard': nga klika K500 vetem 125 kulme kane fqinje jashte saj; 375 te
tjerat jane simplicial. Duke i hequr keto, torso me 2051 kulme ka width 399 (pengesa
e re eshte klika K400). Greedy i thjeshte jepte per width 399 vetem 400 kulme.
"""
import heapq
import random
import time

from greedy import maskat, elimino, bitat, fill


def _min_degree_me_pengese(adj_T, gjalle, seed=0):
    """Min-degree mbi torson. Kthen (rendi, W, kulmi_pengese, maska_e_fqinjeve_te_tij)."""
    adj = adj_T[:]
    rng = random.Random(seed)
    heap = [(adj[v].bit_count(), rng.random(), v) for v in gjalle]
    heapq.heapify(heap)
    kryer = set()
    rendi, W, pengesa, maska = [], -1, None, 0
    while heap:
        d, _, v = heapq.heappop(heap)
        if v in kryer or d != adj[v].bit_count():
            continue
        kryer.add(v)
        rendi.append(v)
        if d > W:
            W, pengesa, maska = d, v, adj[v]
        for u in elimino(adj, v):
            heapq.heappush(heap, (adj[u].bit_count(), rng.random(), u))
    return rendi, W, pengesa, maska


def peeling(fq, koha_maks=600, batch=0.004, log=False):
    """Kthen listen e pikave (t, width, permutacioni), nje per cdo hap.
    batch = pjesa e torsos qe hiqet njeheresh kur s'ka kulme simplicial (shpejtesi)."""
    n = len(fq)
    adj = maskat(fq)
    gjalle = set(range(n))
    S, pikat = [], []
    t0 = time.time()
    while gjalle and time.time() - t0 < koha_maks:
        rendi, W, pengesa, maska = _min_degree_me_pengese(adj, gjalle)
        pikat.append((len(S), W, S + rendi))
        if W <= 0:
            break
        B = [pengesa] + list(bitat(maska))
        fills = {b: fill(adj, b) for b in B}
        simplicial = [b for b in B if fills[b] == 0]
        if simplicial:
            hiq = simplicial
        else:
            k = max(1, int(batch * len(gjalle)))
            hiq = sorted(B, key=lambda b: (fills[b], -adj[b].bit_count()))[:k]
        for b in hiq:
            elimino(adj, b)
            gjalle.discard(b)
            S.append(b)
        if log and len(pikat) % 50 == 0:
            print(f"    peeling hapi {len(pikat)}: torso={len(gjalle)} width={W}", flush=True)
    return pikat
