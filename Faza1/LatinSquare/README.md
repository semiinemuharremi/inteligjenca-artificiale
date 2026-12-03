# Detyra 3 – Latin Square
**Teknikat e Painformuara të Kërkimit – Iterative Deepening DFS (IDDFS) dhe Backtracking**

## 1. Modelimi i problemit

Një **katror latin** i rendit `n` është një matricë `n × n` e mbushur me numrat `1 … n`, ku secili numër shfaqet **saktësisht një herë në çdo rresht dhe çdo kolonë**. Për një `n` të dhënë, programi duhet ta ndërtojë dhe ta printojë një katror të tillë.

> Shënim: shembulli në detyrë për `n = 5` tregon vetëm 4 rreshta. Rreshti i 5-të që mungon është `1 2 3 4 5`. Programi e rindërton këtë shembull me opsionin `--cyclic`.

E modelojmë si **problem me kufizime (CSP)** dhe e zgjidhim si kërkim në hapësirën e gjendjeve:

| Elementi | Përkufizimi |
|---|---|
| **Gjendja** | Matricë e pjesshme `n × n` (qelizat mbushen rresht pas rreshti, `0` = bosh) |
| **Gjendja fillestare** | Matricë bosh, ose në formë të reduktuar: rreshti i parë dhe kolona e parë = `1 … n` |
| **Veprimi / operatori** | Vendos vlerën `v ∈ {1..n}` në qelizën e ardhshme bosh |
| **Testi i qëllimit** | Të gjitha qelizat janë mbushur dhe kufizimet plotësohen |
| **Thellësia e qëllimit** | `d = n²` (hapësira e plotë) ose `d = (n−1)²` (forma e reduktuar) |
| **Kostoja** | Çdo veprim ka kosto 1 |

## 2. Reprezentimi i problemit

**Variablat:** `X[r][c]`, `r, c ∈ {0 … n−1}`, pra `n²` variabla.

**Domeni:** `D(X[r][c]) = {1, 2, …, n}`, pra `|D| = n`.

**Kufizimet:** `2n` kufizime `AllDifferent`:
- **C1:** `AllDifferent(X[r][0], …, X[r][n−1])` për çdo rresht `r`
- **C2:** `AllDifferent(X[0][c], …, X[n−1][c])` për çdo kolonë `c`

**Thyerja e simetrisë: katrori latin i reduktuar.** Çdo katror latin mund të kthehet në formë të reduktuar duke ndërruar kolonat dhe rreshtat, pra me rreshtin e parë dhe kolonën e parë `1, 2, …, n`. Kështu fiksohen `2n − 1` qeliza dhe mbeten vetëm `(n − 1)²` variabla të lira. Në kod kjo është forma e paracaktuar. Me `--full` kërkohet në hapësirën e plotë.

**Struktura e të dhënave:**
- `grid[r][c]` – matrica
- `row_used[r]`, `col_used[c]` – bitmask i vlerave të përdorura, që kufizimet të kontrollohen në `O(1)`

## 3. Funksioni objektiv (Objective function)

```
f(S) = Σ_{rreshta r} (n − |vlera të ndryshme në r|)  +  Σ_{kolona c} (n − |vlera të ndryshme në c|)
```

- Qelizat bosh nuk numërohen si vlerë. Prandaj matrica bosh ka `f = 2n²`.
- Çdo përsëritje ose qelizë bosh në një rresht a kolonë e rrit `f`.
- `f(S) ≥ 0`, dhe **katror latin ⇔ f(S) = 0**.
- Qëllimi: **minimizo f(S)**, pra gjej `S*` me `f(S*) = 0`.

Në kod: funksioni `objective()`.

## 4. Landscape (madhësia e hapësirës së kërkimit)

| n | `n^(n²)` (çdo qelizë çdo vlerë) | `(n!)^n` (çdo rresht permutacion) | `n^((n−1)²)` (e reduktuar) | Zgjidhje `L(n)` | Të reduktuara `R(n)` |
|---|---|---|---|---|---|
| 3 | ≈ 10^4.3 | ≈ 10^2.3 | ≈ 10^1.9 | 12 | 1 |
| 4 | ≈ 10^9.6 | ≈ 10^5.5 | ≈ 10^5.4 | 576 | 4 |
| 5 | ≈ 10^17.5 | ≈ 10^10.4 | ≈ 10^11.2 | 161 280 | 56 |
| 6 | ≈ 10^28.0 | ≈ 10^17.1 | ≈ 10^19.5 | 812 851 200 | 9 408 |
| 7 | ≈ 10^41.4 | ≈ 10^25.9 | ≈ 10^30.4 | ≈ 6.15 × 10^13 | 16 942 080 |
| 8 | ≈ 10^57.8 | ≈ 10^36.8 | ≈ 10^44.3 | ≈ 1.09 × 10^20 | ≈ 5.35 × 10^11 |
| 10 | 10^100 | ≈ 10^65.6 | ≈ 10^81 | ≈ 9.98 × 10^36 | ≈ 7.58 × 10^24 |

- Vlerat `L(n)` dhe `R(n)` janë nga OEIS A002860 dhe A000315. Lidhja mes tyre është `L(n) = n! · (n−1)! · R(n)`, dhe programi e verifikon këtë.
- **Dendësia e zgjidhjeve** `L(n) / n^(n²)`: për `n = 5` është ≈ 10^−12. Pra vetëm 1 në një trilion mbushje të rastësishme është katror latin.
- **Faktori i degëzimit:** `b ≤ n`. Në praktikë është shumë më i vogël, sepse kufizimet i heqin vlerat e përdorura në rresht dhe kolonë.
- **Kompleksiteti:** IDDFS ka kohë `O(b^d)` dhe memorie `O(d)`. Backtracking (DFS) ka kohë `O(b^d)` në rastin më të keq dhe memorie `O(d)`.

Ekzekuto `python latin_square_iddfs.py -n 7 --landscape` për vlerat e një `n` të caktuar.

## 5. Algoritmet

### 5.1 Depth Limited Search (DLS) me backtracking

`_dls(depth, limit)` në kod:
1. Nëse `depth = d`, e gjetëm zgjidhjen (**found**).
2. Nëse `depth = limit`, ndalemi (**cutoff**).
3. Përndryshe, për çdo vlerë `v = 1 … n` në rend rritës (pa heuristikë: **kërkim i painformuar**):
   - nëse `v` është përdorur në rresht ose kolonë, kalo te vlera tjetër;
   - vendose `v` dhe thirr rekursivisht `_dls(depth + 1, limit)`;
   - nëse dështon, **hiqe `v` (backtrack)** dhe provo vlerën tjetër.
4. Kthe **cutoff** nëse ndonjë degë u ndal te kufiri, përndryshe **failure**.

### 5.2 IDDFS

```
for limit = 0, 1, 2, …, d:
    rezultati = DLS(0, limit)
    if rezultati == found:   return zgjidhja
    if rezultati == failure: return "nuk ka zgjidhje"
```

IDDFS i kombinon përparësitë e BFS dhe DFS:
- është **i plotë** (complete) dhe gjen zgjidhjen më të cekët, si BFS;
- përdor vetëm memorie `O(d)`, si DFS.

### 5.3 Backtracking (DFS)

Për krahasim, programi ekzekuton edhe backtracking-un klasik, pra DLS me `limit = d` që në fillim (`solve_backtracking`).

## 6. Rezultatet

Me formën e reduktuar dhe limit 60–120 s:

| n | d | IDDFS: iteracione | IDDFS: nyje | IDDFS: koha | Backtracking: nyje | Backtracking: koha |
|---|---|---|---|---|---|---|
| 3 | 4 | 5 | 19 | < 0.01 s | 6 | < 0.01 s |
| 4 | 9 | 10 | 161 | < 0.01 s | 10 | < 0.01 s |
| 5 | 16 | 17 | 4 914 | < 0.01 s | 29 | < 0.01 s |
| 6 | 25 | 26 | 1 194 077 | ≈ 1.2 s | 52 | < 0.01 s |
| 7 | 36 | koha mbaroi (> 133 milion nyje / 120 s) | – | – | 119 | < 0.01 s |
| 10 | 81 | – | – | – | 1 446 | < 0.01 s |
| 15 | 196 | – | – | – | 18 763 535 | ≈ 30 s |
| 20 | 361 | – | – | – | koha mbaroi (60 s) | – |

Në hapësirën e plotë (`--full`): për `n = 4` IDDFS viziton 24 861 nyje, dhe për `n = 5` viziton **13.5 milion nyje** (≈ 12.5 s). Kjo është rreth 2 750 herë më shumë se me formën e reduktuar, gjë që tregon sa e rëndësishme është thyerja e simetrisë.

Dalja për `n = 5` (IDDFS):

```
1 2 3 4 5
2 1 4 5 3
3 4 5 1 2
4 5 2 3 1
5 3 1 2 4

f(S) = 0  ->  VALID
```

**Analiza:**
- **Të gjitha zgjidhjet janë në thellësinë `d`.** Prandaj çdo iteracion me `limit < d` vetëm sa e rieksploron pemën dhe kthen *cutoff*. Iteracioni para të fundit (`limit = d − 1`) i numëron pothuajse të gjithë katrorët latinë të pjesshëm, dhe kjo e bën IDDFS shumë më të ngadaltë se backtracking-u. Për `n = 6`, IDDFS viziton rreth 1.2 milion nyje, kurse backtracking-u vetëm 52.
- IDDFS ka përparësi kur zgjidhja mund të jetë në thellësi të ndryshme dhe duam më të cekëtën, si në enigma me numër minimal hapash. Këtu çdo zgjidhje ka saktësisht `d` hapa, prandaj ajo përparësi nuk vlen. Ky është rezultati kryesor i detyrës.
- Edhe **backtracking-u i painformuar** ka kufizim: për `n ≥ 20` një vendim i gabuar herët (në rreshtat e parë) zbulohet vetëm shumë më vonë, dhe kërkimi "ngec" (thrashing). Teknikat e informuara, si MRV dhe propagimi i kufizimeve, ose ndërtimi ciklik `X[r][c] = ((c − r − 1) mod n) + 1`, e zgjidhin problemin menjëherë për çdo `n`.

## 7. Ekzekutimi

```bash
python latin_square_iddfs.py                  # kërkon n nga tastiera
python latin_square_iddfs.py -n 5             # IDDFS + Backtracking, me tabelë krahasimi
python latin_square_iddfs.py -n 5 --cyclic    # shfaq edhe shembullin e detyrës
python latin_square_iddfs.py -n 5 --full      # pa thyerje simetrie
python latin_square_iddfs.py -n 6 -q          # pa printuar çdo iteracion të IDDFS
python latin_square_iddfs.py -n 10 -a backtracking
python latin_square_iddfs.py -n 8 --landscape
```

Opsione: `-a iddfs|backtracking|both` (default `both`), `-t` limit kohe në sekonda për çdo algoritëm (default 60).

Kërkon vetëm Python 3 (pa librari të jashtme).
