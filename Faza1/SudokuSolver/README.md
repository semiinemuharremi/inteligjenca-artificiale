# Detyra 2 – Sudoku Solver
**Teknikat e Painformuara të Kërkimit – Breadth First Search me Backtracking**

## 1. Modelimi i problemit

Sudoku është një rrjetë 9×9 e ndarë në 9 blloqe 3×3. Disa qeliza janë të dhëna. Duhet t'i plotësojmë qelizat bosh me shifrat 1–9 ashtu që **çdo rresht, çdo kolonë dhe çdo bllok 3×3 ta përmbajë secilën shifër saktësisht një herë**.

E modelojmë si **problem me kufizime (CSP)** dhe e zgjidhim si kërkim në hapësirën e gjendjeve:

| Elementi | Përkufizimi |
|---|---|
| **Gjendja** | Rrjeta e pjesshme 9×9 (string me 81 karaktere, `0` = bosh) |
| **Gjendja fillestare** | Sudoku i dhënë (Easy / Medium / Hard) |
| **Veprimi / operatori** | Vendos shifrën `d ∈ {1..9}` në qelizën e ardhshme bosh |
| **Testi i qëllimit** | Asnjë qelizë bosh dhe të gjitha kufizimet plotësohen |
| **Kostoja** | Çdo veprim ka kosto 1. Të gjitha zgjidhjet janë në thellësinë `e` (= numri i qelizave bosh) |

Programi përmban tri nivele:

| Niveli | Qeliza të dhëna | Qeliza bosh |
|---|---|---|
| Easy | 36 | 45 |
| Medium | 30 | 51 |
| Hard | 23 | 58 |

Të treja kanë zgjidhje unike. Programi e verifikon këtë me opsionin `--check`.

## 2. Reprezentimi i problemit

**Variablat:** `X[i]`, `i = 0 … 80`, ku qeliza `i` është në rreshtin `i // 9` dhe kolonën `i % 9`. Variablat e vërteta të kërkimit janë vetëm qelizat bosh.

**Domeni:**
- `D(X[i]) = {1, 2, …, 9}` për qelizat bosh
- `D(X[i]) = {v}` për qelizat e dhëna me vlerë `v`

**Kufizimet:** 27 kufizime `AllDifferent`:
- 9 rreshta: `AllDifferent(X[r,0], …, X[r,8])`
- 9 kolona: `AllDifferent(X[0,c], …, X[8,c])`
- 9 blloqe 3×3

Prej kësaj, çdo qelizë ka **20 fqinjë (peers)** me të cilët duhet të ketë vlerë të ndryshme: 8 në rresht, 8 në kolonë dhe 4 të tjerë në bllok. Në kod: `ROWS`, `COLS`, `BOXES`, `UNITS`, `PEERS`.

## 3. Funksioni objektiv (Objective function)

```
konflikte(S) = Σ_{njësi u} Σ_{shifër d} C(k_{u,d}, 2)
               ku k_{u,d} = sa herë shfaqet d në njësinë u

f(S) = konflikte(S) + bosh(S)
```

- `bosh(S)` është numri i qelizave të paplotësuara.
- `f(S) ≥ 0` për çdo gjendje, dhe **zgjidhje ⇔ f(S) = 0**.
- Qëllimi: **minimizo f(S)**, pra gjej `S*` me `f(S*) = 0`.

Në BFS nuk krijohen kurrë konflikte, sepse vendosen vetëm vlera të vlefshme. Prandaj gjatë kërkimit `f` = numri i qelizave bosh, dhe zvogëlohet me 1 në çdo nivel. Në kod: funksioni `objective()`. Për Hard, `f(S0) = 58` dhe `f(S*) = 0`.

## 4. Landscape (madhësia e hapësirës së kërkimit)

**Sudoku në përgjithësi:**
- Rrjeta 9×9 pa kufizime: `9^81 ≈ 1.97 × 10^77`
- Numri i rrjetave valide të plota të Sudoku: `6 670 903 752 021 072 936 960 ≈ 6.67 × 10^21` (Felgenhauer & Jarvis, 2005)
- Pas simetrive (rrotullime, pasqyrime, permutime shifrash etj.): `5 472 730 538` rrjeta thelbësisht të ndryshme

**Për sudoku-të e programit** (`e` = numri i qelizave bosh):

| Niveli | e | Hapësira e plotë `9^e` | Pas filtrimit fillestar `Π \|D(Xi)\|` |
|---|---|---|---|
| Easy | 45 | ≈ 10^42.9 | ≈ 10^11.1 |
| Medium | 51 | ≈ 10^48.7 | ≈ 10^22.6 |
| Hard | 58 | ≈ 10^55.3 | ≈ 10^32.6 |

- `9^e` tregon numrin e mbushjeve të mundshme nëse çdo qelizë bosh merr çdo vlerë.
- `Π |D(Xi)|` tregon numrin e mbushjeve kur çdo qelizë merr vetëm vlerat që nuk bien ndesh me qelizat e dhëna.
- **Faktori i degëzimit:** maksimum `b = 9`. **Thellësia:** `d = e`. Pema e plotë ka `Σ_{k=0}^{e} 9^k ≈ 9^e` nyje.
- **Kompleksiteti i BFS:** koha dhe memoria janë `O(b^d)`. Memoria është problemi kryesor, sepse BFS mban në memorie të gjithë nivelin aktual.

## 5. BFS me Backtracking

Algoritmi (`bfs_solve` në kod):
1. Fut gjendjen fillestare në radhë (queue, FIFO).
2. Përpunoje nivelin `k` (të gjitha gjendjet me `k` qeliza të mbushura). Për çdo gjendje:
   - merr qelizën e ardhshme bosh (rresht pas rreshti, pa heuristikë: **kërkim i painformuar**);
   - gjenero një gjendje fëmijë për çdo shifër që nuk bie ndesh me 20 fqinjët;
   - nëse **asnjë shifër nuk është e vlefshme**, gjendja është **dead end** dhe hidhet. Ky është backtracking-u në BFS: dega ndërpritet dhe kërkimi vazhdon me gjendjet e tjera në radhë.
3. Fëmijët formojnë nivelin `k + 1`, dhe procesi përsëritet.
4. Kur arrihet niveli ku nuk ka më qeliza bosh, gjendja e parë është zgjidhja (`f = 0`).

Ndryshimi nga DFS: DFS kthehet prapa në një degë dhe mban vetëm rrugën aktuale (memorie `O(d)`). BFS i eksploron **të gjitha degët paralelisht, nivel pas niveli**, dhe i krasit menjëherë degët e pavlefshme (memorie `O(b^d)`).

## 6. Rezultatet

| Niveli | Nyje të gjeneruara | Dead ends (backtrack) | Frontier maksimal | Koha |
|---|---|---|---|---|
| Easy | 69 | 11 | 4 | < 0.01 s |
| Medium | 4 632 | 1 371 | 712 | < 0.01 s |
| Hard | 76 703 | 22 561 | 8 505 | ≈ 0.1 s |

Zgjidhja e nivelit Hard:

```
  +-------+-------+-------+        +-------+-------+-------+
  | . . 5 | 3 . . | . . . |        | 1 4 5 | 3 2 7 | 6 9 8 |
  | 8 . . | . . . | . 2 . |        | 8 3 9 | 6 5 4 | 1 2 7 |
  | . 7 . | . 1 . | 5 . . |        | 6 7 2 | 9 1 8 | 5 4 3 |
  +-------+-------+-------+        +-------+-------+-------+
  | 4 . . | . . 5 | 3 . . |   →    | 4 9 6 | 1 8 5 | 3 7 2 |
  | . 1 . | . 7 . | . . 6 |        | 2 1 8 | 4 7 3 | 9 5 6 |
  | . . 3 | 2 . . | . 8 . |        | 7 5 3 | 2 9 6 | 4 8 1 |
  +-------+-------+-------+        +-------+-------+-------+
  | . 6 . | 5 . . | . . 9 |        | 3 6 7 | 5 4 2 | 8 1 9 |
  | . . 4 | . . . | . 3 . |        | 9 8 4 | 7 6 1 | 2 3 5 |
  | . . . | . . 9 | 7 . . |        | 5 2 1 | 8 3 9 | 7 6 4 |
  +-------+-------+-------+        +-------+-------+-------+
```

**Analiza:**
- Numri i nyjeve rritet shumë shpejt me vështirësinë: rreth 70 herë nga Easy në Medium dhe rreth 16 herë nga Medium në Hard. Kjo përputhet me landscape-in: sa më pak qeliza të dhëna, aq më të mëdha domenet dhe faktori i degëzimit.
- Krasitja (dead ends) e redukton hapësirën nga ≈ 10^55 në rreth 77 mijë nyje për Hard. Pa kontrollin e kufizimeve, BFS do ishte i pamundur.
- **Kufizimi i BFS:** për sudoku "minimal" me 17 qeliza të dhëna, frontier-i kalon **5 milion gjendje** te niveli i 27-të, dhe programi ndalet që të mos e mbushë memorien. Kjo e tregon qartë problemin e memories `O(b^d)` te kërkimi në gjerësi.
- **Krahasim** (`--order mrv`): nëse zgjedhim qelizën me më pak vlera të mundshme (heuristika MRV, pra kërkim i informuar), Hard zgjidhet me vetëm 1 861 nyje dhe frontier maksimal 70, rreth 40 herë më pak. Kjo tregon pse teknikat e informuara janë kaq më efikase.

## 7. Ekzekutimi

```bash
python sudoku_bfs.py                    # të tri nivelet
python sudoku_bfs.py -l hard            # vetëm një nivel
python sudoku_bfs.py --check            # verifiko edhe unicitetin e zgjidhjes
python sudoku_bfs.py --order mrv        # krahasim me renditje MRV
python sudoku_bfs.py -p "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
python sudoku_bfs.py -f sudoku.txt      # nga file (81 shifra, 0 ose . = bosh)
```

Kërkon vetëm Python 3 (pa librari të jashtme).
