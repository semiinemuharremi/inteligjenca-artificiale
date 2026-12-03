# Inteligjenca Artificiale – Faza 2
**Teknikat e Informuara të Kërkimit, CSP Problems, SAT Problems, Metaheuristics**

- **Studentja:** Semine Muharremi
- **Programi:** MSc Inxhinieri Kompjuterike dhe Softuerike, FIEK – Universiteti i Prishtinës
- **Lënda:** Inteligjenca Artificiale
- **Afati:** 03/12/2026

## Përmbajtja

| # | Detyra | Teknika | Folderi |
|---|---|---|---|
| 1 | Blocked N-Queens | A\* me 3 heuristika + heuristikë admissible e propozuar | [`BlockedNQueens/`](BlockedNQueens/) |
| 2 | Ulja e mysafirëve në aheng | Formula SAT (CNF / DIMACS) + SAT solver | [`SAT_Ahengu/`](SAT_Ahengu/) |
| 3 | Killer Sudoku | Constraint Programming (CSP): BT, FC, MAC | [`KillerSudoku/`](KillerSudoku/) |
| 4 | Torso Decompositions (ESA SpOC 3) | Metaheuristics – Local Search: Hill Climbing, Greedy, Peeling, Simulated Annealing | [`TorsoDecompositions/`](TorsoDecompositions/) |

README-ja e secilit folder përmban modelimin e problemit, reprezentimin, landscape, shpjegimin e algoritmit, rezultatet dhe udhëzimet për ekzekutim.

## Përmbledhje e rezultateve

### 1. Blocked N-Queens – A\*
- **Modelimi:** gjendje e plotë (një mbretëreshë për rresht). Veprimi është lëvizja e një mbretëreshe në katror të lirë dhe çdo lëvizje kushton 1, pra `g(n)` = numri i lëvizjeve.
- **Heuristikat:** H1 çifte sulmuese (jo admissible), H2 mbretëresha në konflikt (jo admissible), H3 teprica e kolonave (admissible).
- **Heuristika e propozuar:** `HA = max(teprica e kolonave, teprica e dy diagonaleve, matching në grafin e konflikteve, kufiri i shkallëve nga H1)`. Është admissible, me provë dhe verifikim empirik.

| Instanca | Optimumi | H1 | H2 | H3 (nyje) | **HA (nyje)** |
|---|---|---|---|---|---|
| N = 8 | 4 lëvizje | 5 ✗ | 6 ✗ | 4 (313) | **4 (19)** |
| N = 10 | 5 lëvizje | 6 ✗ | 5 | 5 (2 017) | **5 (23)** |
| N = 12 | 7 lëvizje | 9 ✗ | 10 ✗ | limit | **7 (1 721)** |

H1 dhe H2 janë të shpejta, por japin zgjidhje jo optimale (✗). HA është gjithmonë optimale dhe shumë herë më e shpejtë se H3.

### 2. SAT – Ahengu
- **Variablat:** `x(g,t)` = mysafiri g në tavolinën t, gjithsej **1 000**.
- **Kushtet në CNF:** saktësisht një tavolinë për mysafir; ≤ 10 për tavolinë (bashkë me K1 kjo jep saktësisht 10, pigeonhole); "jo bashkë" `¬x(a,t) ∨ ¬x(b,t)`; "bashkë" `x(a,t) ↔ x(b,t)`; gjinia `|M − F| ≤ 3 ⇔ M ≤ 6 ∧ F ≤ 6`.
- **Kardinaliteti** kodohet me Sequential Counter: rreth 33 000 klauzola në vend të ~10¹⁴ me kodimin naiv.
- **Rezultati:** 16 780 variabla, 40 311 klauzola. **SAT për ~0.3 s**, zgjidhja e verifikuar. Shembulli kontradiktor del **UNSAT**.

### 3. Killer Sudoku – CSP
- **CSP:** 81 variabla, domen {1…9}, AllDifferent (rreshta, kolona, blloqe, kafaze) dhe kufizimet e shumës.

| Enigma | Backtracking | Forward Checking | **MAC (propagim)** |
|---|---|---|---|
| sudoku.com Easy (me shifra të dhëna) | 82 nyje | 52 nyje | **0 nyje** |
| sudoku.com, pa shifra të dhëna | 1 231 875 nyje | 814 038 nyje | **5 nyje** |
| E lehtë | 14 997 nyje | 23 380 nyje | **0 nyje** (vetëm propagim) |
| E mesme | 951 199 nyje | 859 486 nyje | **6 nyje** |
| E vështirë | 5 458 664 nyje | 1 828 626 nyje | **251 nyje** (0.08 s) |

Përfshihet një enigmë reale nga sudoku.com (e transkriptuar nga screenshot) dhe 3 enigma të gjeneruara. Zgjidhjet janë unike dhe përputhen me Google OR-Tools CP-SAT.

### 4. Torso Decompositions – Metaheuristics
- **Pipeline-i me 5 faza:** Hill Climbing (baseline), Greedy (min-degree / min-fill), Peeling i pengesës (nxjerr jashtë torsos kulmet simplicial të klikave), min-fill brenda torsos, Simulated Annealing. Në fund zgjidhen 20 zgjidhjet me hypervolume maksimal.
- **Vlerësues me bitset:** deri në 190× më i shpejtë.

Score-i i ESA-s (−hypervolume me pikë referuese (n, n), sipas kodit zyrtar të vlerësimit; sa më negativ, aq më mirë):

| Grafi | Hill Climbing | Greedy | **Finale** | Vendi në leaderboard-in e ESA-s | Width i torsos së plotë |
|---|---|---|---|---|---|
| easy | −1 795 067 | −1 816 420 | **−1 824 360** | rreth i 7-ti nga 14 | 39 → **19** |
| medium | −1 256 302 | −1 608 572 | **−1 640 309** | rreth i 8-ti nga 10 | 501 → **261** |
| hard | −4 670 050 | −4 793 112 | **−5 473 582** | **rreth i 4-ti nga 11** | 501 → **499** (optimale) |

Skedarët e dorëzimit për ESA janë te `TorsoDecompositions/results/submission_*.json`.

## Si ekzekutohet

```bash
pip install -r requirements.txt      # python-sat (Detyra 2), ortools (opsionale, Detyra 3), matplotlib (Detyra 4)

python BlockedNQueens/blocked_nqueens_astar.py
python SAT_Ahengu/aheng_sat.py
python KillerSudoku/killer_sudoku_csp.py
python TorsoDecompositions/main.py
```

Detyrat 1 dhe 3 nuk kërkojnë asnjë librari të jashtme (vetëm Python 3).
