"""
vleresues.py - Vleresues i shpejte i nje permutacioni (me bitset).

Ideja: per cdo pozite p ruajme nje numer te plote Python (int) si "bitset":
biti q eshte 1 nese kulmi ne poziten p eshte fqinj me kulmin ne poziten q.
Operacionet mbi int-et e medhenj (|, &, >>, bit_count) behen ne C, prandaj
nje vleresim i plote kerkon vetem rreth n operacione:

    per p = 0 .. n-1:
        dalese = A[p] >> (p+1)            # fqinjet qe vijne PAS p
        out_deg[p] = numri i bitave
        q = biti me i ulet (fqinji dales me i hershem)
        A[q] |= dalese pa q               # fill-in (si te torso.py)

Krahasuar me versionin me set-e (torso.shkallet_dalese) jep te njejtin rezultat,
por eshte ~3 here me i shpejte per 'easy' dhe ~190 here per 'hard'.
Swap-i i dy pozitave perditeson vetem maskat e fqinjeve te dy kulmeve.
"""


class Vleresues:
    def __init__(self, fqinjet, perm):
        self.fq = [list(s) for s in fqinjet]
        self.n = len(perm)
        self.vendos(perm)

    def vendos(self, perm):
        """Ndertimi i maskave per nje permutacion te ri."""
        self.perm = list(perm)
        self.pos = [0] * self.n
        for p, v in enumerate(self.perm):
            self.pos[v] = p
        pos = self.pos
        self.A = [0] * self.n
        for v in range(self.n):
            m = 0
            for w in self.fq[v]:
                m |= 1 << pos[w]
            self.A[pos[v]] = m

    def shkallet(self):
        """Kthen out_deg[p] (shkalla dalese me fill-in) per cdo pozite p."""
        A = self.A[:]
        n = self.n
        od = [0] * n
        for p in range(n):
            o = A[p] >> (p + 1)
            if o:
                d = o.bit_count()
                od[p] = d
                if d >= 2:
                    low = o & -o
                    q = low.bit_length() - 1 + p + 1
                    A[q] |= (o ^ low) << (p + 1)
        return od

    def swap(self, i, j):
        """Ndrro kulmet ne pozitat i dhe j (perditeson vetem fqinjet e tyre)."""
        if i == j:
            return
        u, v = self.perm[i], self.perm[j]
        both = (1 << i) | (1 << j)
        A, pos = self.A, self.pos
        prekura = {pos[w] for w in self.fq[u]} | {pos[w] for w in self.fq[v]}
        for k in prekura:
            m = A[k]
            if ((m >> i) ^ (m >> j)) & 1:      # vetem nese bitat ndryshojne
                A[k] = m ^ both
        A[i], A[j] = A[j], A[i]
        self.perm[i], self.perm[j] = v, u
        pos[u], pos[v] = j, i
