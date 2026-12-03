# Detyra 1 – Blocked N-Queens
**Teknikat e Informuara të Kërkimit – A\* (A Star) me heuristika**

Përshkrimi: [ASP Competition – Blocked N-Queens](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)

## 1. Problemi

Kemi një tabelë `N × N` dhe `N` mbretëresha. **Disa katrorë janë të bllokuar** dhe në ta nuk mund të vendoset mbretëreshë. Duhet që:
- të vendosen të `N` mbretëreshat, të shumtën një për katror;
- asnjë mbretëreshë të mos jetë në katror të bllokuar;
- asnjë dy mbretëresha të mos jenë në të njëjtin **rresht, kolonë ose diagonale**.

Shembull nga faqja (4 × 4, të bllokuar `(1,1)`, `(2,2)`, `(4,3)`), me zgjidhje `queen(2,1). queen(4,2). queen(1,3). queen(3,4).`

## 2. Modelimi për A\*

Te A\* kemi `f(n) = g(n) + h(n)`, ku `g(n)` është kostoja e deritanishme dhe çdo lëvizje e rrit për 1. Që `g`, `h` dhe *admissibility* të kenë kuptim të vërtetë, problemin e modelojmë me **gjendje të plotë** (complete-state formulation):

| Elementi | Përkufizimi |
|---|---|
| **Gjendja** | `N` mbretëresha, **një në çdo rresht**: `S = (c₀, c₁, …, c_{N−1})`, ku `c_r` është kolona e mbretëreshës në rreshtin `r` (gjithmonë katror i lirë) |
| **Gjendja fillestare** | një vendosje e dhënë (në file: `start(r,c).`), zakonisht me konflikte |
| **Veprimi** | lëviz mbretëreshën e një rreshti në një **kolonë tjetër të lirë** të të njëjtit rresht |
| **Kostoja** | çdo lëvizje = 1, pra `g(n)` = numri i lëvizjeve |
| **Testi i qëllimit** | asnjë çift mbretëreshash nuk sulmohet (kolona dhe diagonalet janë të gjitha të ndryshme) |

Kështu **A\* gjen numrin minimal të lëvizjeve** që e kthejnë konfigurimin fillestar në zgjidhje. Kjo vlen vetëm nëse heuristika është *admissible*, dhe pikërisht këtë e tregojnë eksperimentet.

> Pse jo vendosja rresht pas rreshti? Aty çdo zgjidhje ka kosto `N` dhe `h = N − k` është gjithmonë e saktë, kështu që të gjitha heuristikat admissible bëhen të njëjta dhe krahasimi humbet kuptimin. Me gjendje të plotë, heuristikat dallojnë qartë.

## 3. Reprezentimi i problemit

- **Variablat:** `X_r`, për `r = 1 … N` (kolona e mbretëreshës në rreshtin `r`).
- **Domeni:** `D(X_r) = { c | katrori (r, c) nuk është i bllokuar }`.
- **Kufizimet:**
  - `X_i ≠ X_j` (kolona të ndryshme)
  - `|X_i − X_j| ≠ |i − j|` (diagonale të ndryshme)
  - rreshtat janë të ndryshëm vetvetiu (një mbretëreshë për rresht).
- **Struktura e të dhënave:** gjendja ruhet si `tuple`, që të përdoret si çelës në `dict` (`best_g`, `prind`).

## 4. Landscape (madhësia e hapësirës së gjendjeve)

Numri i gjendjeve = `∏_r |D(X_r)|`. Faktori i degëzimit = `∑_r (|D(X_r)| − 1)`.

| Instanca | N | Të bllokuar | Gjendje gjithsej | Degëzimi `b` | Zgjidhje valide |
|---|---|---|---|---|---|
| `n4_shembulli.lp` | 4 | 3 | 108 ≈ 10^2.0 | 9 | 1 |
| `n6.lp` | 6 | 3 | 27 000 ≈ 10^4.4 | 27 | 3 |
| `n8.lp` | 8 | 6 | ≈ 7.1 × 10^6 | 50 | 32 |
| `n10.lp` | 10 | 13 | ≈ 2.4 × 10^9 | 77 | 142 |
| `n12.lp` | 12 | 24 | ≈ 9.6 × 10^11 | 108 | 1 483 |

Instancat 6–12 janë gjeneruar rastësisht (rreth 15% katrorë të bllokuar, me seed fiks). Para ruajtjes, me backtracking u kontrollua që secila ka zgjidhje.

## 5. Heuristikat

### H1 – Numri i çifteve sulmuese
`H1(S) = |{ (i, j) : i < j, mbretëreshat i dhe j sulmohen }|`

- Heuristika klasike për N-Queens. Merr parasysh kolonat dhe diagonalet.
- **NUK është admissible.** Një lëvizje e vetme mund të zgjidhë deri në `N − 1` çifte. Shembull: në `n4_shembulli.lp`, `H1(start) = 4`, por zgjidhja optimale ka vetëm **3** lëvizje.

### H2 – Numri i mbretëreshave në konflikt
`H2(S) = |{ i : mbretëresha i sulmohet nga të paktën një tjetër }|`

- Ide: çdo mbretëreshë në konflikt "duhet të lëvizet".
- **NUK është admissible.** Nëse një mbretëreshë i sulmon tre të tjera që nuk sulmohen mes vete, `H2 = 4`, por mjafton **1** lëvizje (e mbretëreshës në mes).

### H3 – Teprica e kolonave
`H3(S) = ∑_c max(0, n_c − 1)`, ku `n_c` është numri i mbretëreshave në kolonën `c`.

- **Është admissible.** Një lëvizje e ndryshon kolonën vetëm të një mbretëreshe, kështu që `H3` zvogëlohet **të shumtën 1** për lëvizje. Pra duhen të paktën `H3` lëvizje.
- Dobësia: **i injoron diagonalet.** Një gjendje me shumë konflikte diagonale merr `H3 = 0`.

Për krahasim përdoret edhe `H0 = 0`, ku A\* bëhet *Uniform Cost Search* (pa informacion).

## 6. Rezultatet (pika #2)

Limiti: 200 000 nyje të zgjeruara ose 60 sekonda për ekzekutim.

| Instanca | Heuristika | Admissible | h(start) | Lëvizje | Nyje të zgjeruara | Nyje të gjeneruara | Koha (s) |
|---|---|---|---|---|---|---|---|
| n4 | H0 (UCS) | po | 0 | **3** | 54 | 96 | 0.00 |
| n4 | H1 çifte sulmuese | jo | 4 | 4 ✗ | 11 | 60 | 0.00 |
| n4 | H2 mbretëresha në konflikt | jo | 4 | 4 ✗ | 14 | 76 | 0.00 |
| n4 | H3 teprica e kolonave | po | 2 | **3** | 27 | 100 | 0.00 |
| n6 | H0 (UCS) | po | 0 | **3** | 470 | 2 912 | 0.00 |
| n6 | H1 | jo | 5 | 3 | 5 | 115 | 0.00 |
| n6 | H2 | jo | 6 | 3 | 5 | 115 | 0.00 |
| n6 | H3 | po | 2 | **3** | 72 | 1 205 | 0.00 |
| n8 | H0 (UCS) | po | 0 | **4** | 49 191 | 346 954 | 1.02 |
| n8 | H1 | jo | 7 | 5 ✗ | 54 | 2 171 | 0.01 |
| n8 | H2 | jo | 8 | 6 ✗ | 12 | 510 | 0.00 |
| n8 | H3 | po | 4 | **4** | 313 | 10 869 | 0.02 |
| n10 | H0 (UCS) | po | 0 | limit | 200 001 | 2 508 378 | 8.8 |
| n10 | H1 | jo | 8 | 6 ✗ | 11 | 756 | 0.00 |
| n10 | H2 | jo | 10 | 5 | 7 | 488 | 0.00 |
| n10 | H3 | po | 4 | **5** | 2 017 | 105 974 | 0.19 |
| n12 | H0 (UCS) | po | 0 | limit | 200 001 | 4 229 792 | 12.5 |
| n12 | H1 | jo | 13 | 9 ✗ | 99 | 9 367 | 0.06 |
| n12 | H2 | jo | 12 | 10 ✗ | 41 | 3 995 | 0.03 |
| n12 | H3 | po | 2 | limit | 187 606 | 10 574 237 | 60.0 |

✗ = zgjidhje valide, por **jo optimale** (më shumë lëvizje se minimumi). Tabela e plotë, bashkë me HA, krijohet automatikisht te `rezultatet.md`.

**Çfarë tregojnë rezultatet:**
1. **H1 dhe H2 janë shumë të shpejta** (zgjerojnë dhjetëra nyje), sepse e udhëheqin kërkimin drejt gjendjeve me pak konflikte. Por **e mbivlerësojnë koston**: `h(start)` është më i madh se optimumi (p.sh. n12: `H1 = 13`, optimumi 7). Prandaj A\* kthen zgjidhje **jo optimale** (n12: 9 dhe 10 lëvizje në vend të 7).
   Në 150 gjendje të rastësishme të `n6`, `H1 > optimumi` në 107 raste dhe `H2 > optimumi` në 117 raste.
2. **H3 jep gjithmonë optimumin, por është e dobët.** Vlera e saj është shumë më e vogël se kostoja reale (n12: `H3 = 2`, optimumi 7), kështu që A\* zgjeron shumë nyje dhe n12 nuk zgjidhet brenda limitit.
3. **H0 (pa heuristikë)** ngec që nga N = 10. Kjo tregon sa e nevojshme është heuristika.

Pra **H1 dhe H2 kanë informacionin e duhur (konfliktet në diagonale) por e numërojnë dyfish, kurse H3 është e saktë por pa informacion për diagonalet.** Kjo na çon te heuristika e propozuar.

## 7. Heuristika admissible e propozuar – HA (pika #3)

Ideja: ta mbajmë informacionin që i bën H1 dhe H2 të shpejta, por ta numërojmë në mënyrë që **të mos e kalojë kurrë koston reale**. Numri i lëvizjeve kufizohet nga poshtë me pesë terma:

| Termi | Pse është kufi i poshtëm |
|---|---|
| `T_kol = ∑ max(0, n_c − 1)` (kolonat) | lëvizja ndryshon kolonën e 1 mbretëreshe, pra −1 të shumtën |
| `T_d1 = ∑ max(0, n_d − 1)` (diagonalet `r − c`) | lëvizja ndryshon diagonalen e 1 mbretëreshe, pra −1 të shumtën |
| `T_d2 = ∑ max(0, n_d − 1)` (diagonalet `r + c`) | njësoj |
| `T_match` = matching në grafin e konflikteve | çdo çift në konflikt kërkon që të paktën njëra mbretëreshë të lëvizë. Çiftet e matching-ut nuk ndajnë mbretëresha, pra secili kërkon lëvizje më vete |
| `T_shk` = kufiri i shkallëve (i nxjerrë nga **H1**) | lëvizja e mbretëreshës `q` zgjidh të shumtën `deg(q)` çifte, kështu që duhen të paktën `k` lëvizje, ku `k` është numri më i vogël i shkallëve më të mëdha që mbulojnë të gjitha `H1` çiftet |

**HA(S) = max(T_kol, T_d1, T_d2, T_match, T_shk)**

**Prova e admissibility:** secili term është ≤ numri minimal i lëvizjeve `h*(S)`, prandaj edhe maksimumi i tyre është ≤ `h*(S)`. Gjithashtu `HA ≥ H3` gjithmonë, që do të thotë që **HA dominon H3**: është të paktën po aq informative dhe po aq e sigurt.

**Rezultatet me HA:**

| Instanca | HA(start) | Lëvizje | Nyje të zgjeruara | vs. H3 | vs. H0 |
|---|---|---|---|---|---|
| n4 | 2 | **3** (optimale) | 15 | 27 | 54 |
| n6 | 2 | **3** (optimale) | 9 | 72 | 470 |
| n8 | 4 | **4** (optimale) | 19 | 313 | 49 191 |
| n10 | 5 | **5** (optimale) | 23 | 2 017 | > 200 000 |
| n12 | 5 | **7** (optimale) | 1 721 | > 187 606 (limit) | > 200 000 |

- HA gjen **gjithmonë zgjidhjen optimale** dhe është **shumë herë më e shpejtë** se H3 (n8: 16 herë më pak nyje; n12 zgjidhet për 1.7 s, kurse H3 nuk e zgjidh fare).
- **Verifikim empirik:** në 150 gjendje të rastësishme të `n6`, optimumi u llogarit me UCS (H0). HA nuk e kaloi kurrë optimumin (0 raste), dhe A\* me HA gjeti gjithmonë koston optimale.

## 8. Algoritmi A\* (implementimi)

```
frontier ← min-heap me (f, h, numërues, gjendja)
best_g[start] ← 0
përsërit:
    hiq nga frontier nyjen me f më të vogël (në barazim: h më të vogël)
    nëse hyrja është e vjetër (u gjet rrugë më e mirë më pas) → kapërce
    nëse gjendja është qëllim → kthe rrugën
    për çdo rresht r dhe çdo kolonë të lirë c ≠ kolona aktuale:
        t ← gjendja me mbretëreshën e rreshtit r në kolonën c
        nëse g + 1 < best_g[t]: ruaj, vendos prindin, shto në frontier me f = g + 1 + h(t)
```

- **Barazimi (tie-breaking):** kur dy nyje kanë `f` të njëjtë, zgjidhet ajo me `h` më të vogël, pra më afër qëllimit. Kjo nuk e prish optimalitetin.
- **Rihapja (reopening):** nëse një gjendje arrihet me `g` më të vogël, futet sërish në frontier. Kështu optimaliteti garantohet edhe për heuristika që janë vetëm admissible (jo domosdoshmërisht konsistente).
- **Statistikat:** nyjet e zgjeruara, nyjet e gjeneruara, madhësia maksimale e frontier-it dhe koha.

## 9. Si ekzekutohet

```bash
python blocked_nqueens_astar.py                          # të gjitha instancat + rezultatet.md
python blocked_nqueens_astar.py -i instancat/n8.lp       # një instancë
python blocked_nqueens_astar.py -i instancat/n12.lp -H ha,h1
python blocked_nqueens_astar.py --gjenero 10 --bllok 0.2 --seed 7   # instancë e re
```

Nuk nevojitet asnjë librari e jashtme (vetëm Python 3).

**Formati i instancës** (si në ASP Competition, plus gjendja fillestare):
```
num(1). num(2). num(3). num(4).
block(1,1). block(2,2). block(4,3).
start(1,2). start(2,1). start(3,1). start(4,1).
```
Nëse mungon `start(...)`, merret kolona e parë e lirë në çdo rresht. Zgjidhja printohet si tabelë dhe në formatin ASP: `queen(1,3). queen(2,1). …`

## 10. Përfundime

- Heuristikat **jo admissible** (H1, H2) janë të shpejta, por nuk garantojnë zgjidhjen optimale.
- Heuristikat **admissible** garantojnë optimumin. Shpejtësia e tyre varet nga sa afër kostos reale janë: H3 është e dobët, HA e fortë.
- **HA** bashkon të dyja: ka informacionin për diagonalet (si H1 dhe H2) pa e mbivlerësuar koston. Është shembull i parimit që **maksimumi i disa heuristikave admissible është admissible dhe më informativ**.
