"""
torso.py - Leximi i grafit dhe vleresimi i nje zgjidhjeje per problemin
"Torso Decompositions" (ESA SpOC 3).

Zgjidhja = nje permutacion i kulmeve + pragu t.
  - Kulmet e fundit (n - t) ne permutacion jane "torso".
  - size  = n - t                          (duam sa me te madh)
  - width = shkalla dalese (outdegree) maksimale brenda torsos,
            pasi te shtohen brinjet e reja (fill-in)   (duam sa me te vogel)

Rregulla zyrtare (README e ESA):
  Brinja {u,v} orientohet u -> v nese u del para v ne permutacion.
  Kalojme permutacionin nga e majta ne te djathte: per cdo kulm u,
  te gjithe fqinjet e tij "dales" (me vone ne liste) lidhen me njeri-tjetrin.

Vleresimi zyrtar i ESA-s (kodi i publikuar ne platformen Optimise,
spoc-3-torso-decompositions-*-graph.py):
  - fitness(x) = [width, t]  (te dy minimizohen)
  - nese NDONJE kulm i permutacionit (edhe jashte torsos) ka shkalle > 500,
    width = 501
  - score = -hypervolume(pikat [width, t], pika referuese (n, n))
    pra score me negativ = me mire
"""

WIDTH_LIMIT = 501  # ESA: nese ndonje shkalle > 500, width = 501


def lexo_grafin(path):
    """Lexon skedarin .gr (nje brinje per rresht: 'u v').
    Kthen (n, lista_e_fqinjeve) ku lista_e_fqinjeve[v] = set i fqinjeve te v."""
    brinjet = []
    max_kulm = 0
    with open(path) as f:
        for rresht in f:
            pjeset = rresht.split()
            if len(pjeset) != 2:
                continue
            u, v = int(pjeset[0]), int(pjeset[1])
            if u == v:
                continue
            brinjet.append((u, v))
            max_kulm = max(max_kulm, u, v)
    n = max_kulm + 1
    fqinjet = [set() for _ in range(n)]
    for u, v in brinjet:
        fqinjet[u].add(v)
        fqinjet[v].add(u)
    return n, fqinjet


def shkallet_dalese(fqinjet, permutacioni):
    """Kryen procesin e eliminimit (fill-in) dhe kthen nje liste:
    out_deg[i] = shkalla dalese e kulmit qe ndodhet ne pozicionin i te permutacionit.

    Truku per shpejtesi (i njohur nga 'elimination orderings'):
    ne vend qe t'i lidhim te gjithe fqinjet dales te u me njeri-tjetrin,
    ia japim ato vetem fqinjit me te hershem (v). Kur te vije radha e v,
    ai i lidh me tej. Rezultati (grafi i plotesuar) eshte i njejte.
    """
    n = len(permutacioni)
    pozita = [0] * n
    for i, v in enumerate(permutacioni):
        pozita[v] = i

    # dalese[v] = fqinjet qe vijne PAS v ne permutacion
    dalese = [None] * n
    for v in range(n):
        pv = pozita[v]
        dalese[v] = {w for w in fqinjet[v] if pozita[w] > pv}

    out_deg = [0] * n
    for i, u in enumerate(permutacioni):
        D = dalese[u]
        d = len(D)
        out_deg[i] = d
        if d >= 2:
            # fqinji dales me i hershem
            v = min(D, key=pozita.__getitem__)
            dalese[v] |= D
            dalese[v].discard(v)
        dalese[u] = None  # liro memorien
    return out_deg


def width_per_cdo_t(out_deg):
    """Nje permutacion jep width-in per TE GJITHA vlerat e t njekohesisht:
    width(t) = max(out_deg[t:]).  Kthen listen w ku w[t] = width per pragun t.
    Si te ESA: nese ndonje shkalle ne GJITHE permutacionin kalon 500, width = 501."""
    n = len(out_deg)
    if max(out_deg) > WIDTH_LIMIT - 1:
        return [WIDTH_LIMIT] * n
    w = [0] * n
    m = 0
    for i in range(n - 1, -1, -1):
        m = max(m, out_deg[i])
        w[i] = m
    return w


def vlereso(fqinjet, permutacioni, t):
    """Kthen (size, width) per zgjidhjen (permutacioni, t)."""
    out_deg = shkallet_dalese(fqinjet, permutacioni)
    n = len(permutacioni)
    return n - t, width_per_cdo_t(out_deg)[t]


def fronti_pareto(pikat):
    """Merr nje liste (t, width, permutacioni) dhe mban vetem ato qe nuk dominohen
    (t me i vogel = torso me e madhe; width me i vogel = me mire)."""
    pikat = sorted(pikat, key=lambda p: (p[0], p[1]))
    fronti = []
    best_w = float("inf")
    for p in pikat:
        if p[1] < best_w:
            fronti.append(p)
            best_w = p[1]
    return fronti


def hypervolume(fronti, n):
    """Hypervolume 2D si te ESA (te dy objektivat minimizohen: t dhe width).
    Pika referuese: (n, n). Sa me i madh, aq me mire.  Score i ESA-s = -hypervolume."""
    ref_t, ref_w = n, n
    pikat = sorted((p[0], p[1]) for p in fronti)
    hv = 0.0
    prev_w = ref_w
    for t, w in pikat:
        if t >= ref_t or w >= prev_w:
            continue
        hv += (ref_t - t) * (prev_w - w)
        prev_w = w
    return hv


def score_esa(fronti, n):
    """Score-i qe shfaq platforma e ESA-s: -hypervolume (sa me negativ, aq me mire)."""
    return -hypervolume(fronti, n)


def zgjidh_20_pikat(fronti, k=20, n=None):
    """ESA lejon te shumten 20 zgjidhje. Nese fronti ka me shume pika,
    zgjedhim ne menyre lakmitare ato qe japin hypervolume (zyrtar) me te madh."""
    if len(fronti) <= k:
        return fronti
    zgjedhura = []
    mbetura = list(fronti)
    n_ref = n if n is not None else max(p[0] for p in fronti) + 1
    while len(zgjedhura) < k:
        best = max(mbetura, key=lambda p: hypervolume(zgjedhura + [p], n_ref))
        zgjedhura.append(best)
        mbetura.remove(best)
    return sorted(zgjedhura, key=lambda p: p[0])
