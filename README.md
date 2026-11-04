# Inteligjenca Artificiale – Faza 1
**Teknikat e Painformuara të Kërkimit (Uninformed Search Techniques)**

- **Studentja:** Semine Muharremi
- **Programi:** MSc Inxhinieri Kompjuterike dhe Softuerike, FIEK – Universiteti i Prishtinës
- **Lënda:** Inteligjenca Artificiale

## Përmbajtja

| # | Detyra | Algoritmi | Folderi |
|---|---|---|---|
| 1 | Social Golfers Problem | Depth First Search (DFS) me Backtracking | [`SocialGolfersProblem/`](SocialGolfersProblem/) |
| 2 | Sudoku Solver (Easy, Medium, Hard) | Breadth First Search (BFS) me Backtracking | [`SudokuSolver/`](SudokuSolver/) |
| 3 | Latin Square | Iterative Deepening DFS (IDDFS) dhe Backtracking | [`LatinSquare/`](LatinSquare/) |
| 4 | Search Trees: 8-Puzzle, Missionaries and Cannibals, Rotating Workforce Scheduling | Konstruktimi i pemëve të kërkimit | [`SearchTrees/`](SearchTrees/) |

Për detyrat 1–3, README-ja e secilit folder përmban: modelimin e problemit, reprezentimin (variablat, domeni, kufizimet), funksionin objektiv, llogaritjen e landscape, shpjegimin e algoritmit dhe rezultatet.

## Përmbledhje e rezultateve

### 1. Social Golfers Problem (g = 8, p = 4, n = 32)
- **Variablat:** `X[java][grupi][pozita]`, me domen `{0 … 31}`.
- **Funksioni objektiv:** numri i çifteve që luajnë bashkë më shumë se një herë. Valid ⇔ `f = 0`.
- **Landscape:** ≈ 5.9 × 10¹⁹ ndarje për javë. Kufiri teorik është 10 javë.
- **Rezultati:** DFS gjen orar valid për **5 javë** menjëherë. Java 6 s'gjendet brenda limitit të kohës, sepse zgjedhjet e hershme i ndajnë lojtarët në dy gjysma (0–15 dhe 16–31). Në instancat e vogla (2-2, 3-3, 4-4) arrihet maksimumi teorik.

### 2. Sudoku Solver
- **Variablat:** qelizat bosh, me domen `{1 … 9}`. Kufizimet janë 27 njësi `AllDifferent`.
- **Funksioni objektiv:** qeliza bosh + çifte në konflikt. Zgjidhja ⇔ `f = 0`.

| Niveli | Qeliza të dhëna | Nyje të gjeneruara | Dead ends | Frontier maks. |
|---|---|---|---|---|
| Easy | 36 | 69 | 11 | 4 |
| Medium | 30 | 4 632 | 1 371 | 712 |
| Hard | 23 | 76 703 | 22 561 | 8 505 |

Të tri nivelet zgjidhen. Kufizimi kryesor i BFS është memoria `O(b^d)`.

### 3. Latin Square
- **Variablat:** `X[r][c]`, me domen `{1 … n}`. Kufizimet janë `AllDifferent` për çdo rresht dhe kolonë. Përdoret forma e reduktuar (thyerje simetrie).
- **Funksioni objektiv:** vlera që mungojnë ose përsëriten në rreshta dhe kolona. Valid ⇔ `f = 0`.

| n | IDDFS (nyje) | Backtracking (nyje) |
|---|---|---|
| 5 | 4 914 | 29 |
| 6 | 1 194 077 | 52 |
| 7 | > 133 milion (koha mbaroi) | 119 |

Të gjitha zgjidhjet janë në thellësinë `d`, prandaj IDDFS e rieksploron pemën në çdo iteracion dhe është shumë më i ngadaltë se backtracking-u.

### 4. Search Trees
Pemët e kërkimit për tri problemet janë vizatuar me dorë në fletë A4. Folderi përmban fotot e fletëve.

## Ekzekutimi

Kërkohet vetëm **Python 3**, pa librari të jashtme.

```bash
python SocialGolfersProblem/social_golfers_dfs.py            # 8-4, kërkon numrin maksimal të javëve
python SocialGolfersProblem/social_golfers_dfs.py -w 5       # orar për 5 javë

python SudokuSolver/sudoku_bfs.py                            # të tri nivelet
python SudokuSolver/sudoku_bfs.py -l hard --check            # vetëm Hard + verifikim i unicitetit

python LatinSquare/latin_square_iddfs.py -n 5                # IDDFS + Backtracking për n = 5
python LatinSquare/latin_square_iddfs.py -n 5 --cyclic       # edhe shembulli i detyrës
```

## Struktura e repos

```
├── README.md
├── SocialGolfersProblem/
│   ├── README.md
│   └── social_golfers_dfs.py
├── SudokuSolver/
│   ├── README.md
│   └── sudoku_bfs.py
├── LatinSquare/
│   ├── README.md
│   └── latin_square_iddfs.py
└── SearchTrees/
    ├── README.md
    ├── 8puzzle.png
    ├── missionariesandcannibals.png
    └── rotatingworkforcescheduling.png
```
