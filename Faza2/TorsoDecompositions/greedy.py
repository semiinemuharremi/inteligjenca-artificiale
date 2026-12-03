"""
greedy.py - Heuristikat lakmitare (greedy) te eliminimit: min-degree dhe min-fill.

Lidhja me problemin: procesi i ESA-s (kalo permutacionin, lidh fqinjet dales)
eshte saktesisht "eliminimi i kulmeve" nga teoria e grafeve. Shkalla dalese e
kulmit u = numri i fqinjeve qe ka u ne momentin kur eliminohet.

    min-degree: elimino gjithmone kulmin me me pak fqinje
    min-fill:   elimino kulmin qe shton me pak brinje te reja (fill)

Keto jane heuristikat klasike per "treewidth" dhe japin direkt nje renditje te mire
(p.sh. per grafin 'easy' width 19-21 per 0.1 s, kurse hill climbing nga e
rastesishmja arrin vetem ~37).

Funksioni `renditja_greedy(fq, S, ...)` lejon qe nje bashkesi S kulmesh te eliminohet
PARA te tjereve: keto jane kulmet jashte torsos (pozitat 0..t-1). Renditja e tyre
nuk ndikon ne torso, sepse dy kulme te torsos lidhen nese ka rruge mes tyre neper S,
pavaresisht rendit te eliminimit.
"""
import heapq
import random


def maskat(fq):
    """Lista e fqinjeve -> lista e bitset-eve (biti w = 1 nese w eshte fqinj)."""
    adj = []
    for s in fq:
        m = 0
        for w in s:
            m |= 1 << w
        adj.append(m)
    return adj


def bitat(x):
    """Iteron mbi indekset e bitave te ndezur."""
    while x:
        low = x & -x
        yield low.bit_length() - 1
        x ^= low


def elimino(adj, v):
    """Elimino kulmin v: fqinjet e tij behen klike, v hiqet nga grafi.
    Kthen listen e fqinjeve te v."""
    N = adj[v]
    bv = 1 << v
    fq = []
    for u in bitat(N):
        fq.append(u)
        adj[u] = (adj[u] | N) & ~((1 << u) | bv)
    adj[v] = 0
    return fq


def fill(adj, v):
    """Sa brinje te reja do te shtoheshin nese eliminohet v."""
    N = adj[v]
    f = 0
    for u in bitat(N):
        f += (N & ~adj[u] & ~(1 << u)).bit_count()
    return f // 2


def renditja_greedy(fq, S=(), kriteri="degree", adj0=None, seed=0):
    """Permutacioni = S + (pjesa tjeter e renditur me min-degree ose min-fill).
    Kthen (permutacionin, width-in e torsos qe fillon pas S)."""
    n = len(fq)
    adj = list(adj0) if adj0 is not None else maskat(fq)
    hequr = [False] * n
    for v in S:
        elimino(adj, v)
        hequr[v] = True
    rng = random.Random(seed)
    barazim = [rng.random() for _ in range(n)]     # thyerje e rastesishme e barazimeve

    def piket(v):
        return (fill(adj, v) if kriteri == "fill" else 0, adj[v].bit_count(), barazim[v])

    pike = {v: piket(v) for v in range(n) if not hequr[v]}
    heap = [(pike[v], v) for v in pike]
    heapq.heapify(heap)
    rendi, width = list(S), 0
    while heap:
        s, v = heapq.heappop(heap)
        if hequr[v] or s != pike[v]:
            continue                                  # hyrje e vjeter ne heap
        hequr[v] = True
        rendi.append(v)
        width = max(width, adj[v].bit_count())
        fqinjet = elimino(adj, v)
        prekura = set(fqinjet)
        if kriteri == "fill":                         # fill ndryshon edhe per fqinjet e fqinjeve
            for u in fqinjet:
                prekura.update(bitat(adj[u]))
        for u in prekura:
            if not hequr[u]:
                pike[u] = piket(u)
                heapq.heappush(heap, (pike[u], u))
    return rendi, width
