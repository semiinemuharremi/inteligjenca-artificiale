# Inteligjenca Artificiale

- **Studentja:** Semine Muharremi
- **Programi:** MSc Inxhinieri Kompjuterike dhe Softuerike, FIEK – Universiteti i Prishtinës
- **Lënda:** Inteligjenca Artificiale

## Përmbajtja

| Faza | Tema | Detyrat | Folderi |
|---|---|---|---|
| **Faza 1** | Teknikat e Painformuara të Kërkimit (Uninformed Search) | Social Golfers Problem (DFS), Sudoku Solver (BFS), Latin Square (IDDFS), Search Trees | [`Faza1/`](Faza1/) |
| **Faza 2** | Kërkimi i Informuar, CSP, SAT, Metaheuristics | Blocked N-Queens (A*), SAT – ulja në aheng, Killer Sudoku (CSP), Torso Decompositions – ESA SpOC 3 (Local Search) | [`Faza2/`](Faza2/) |
| **Faza 3** | Teoria e Lojërave | MiniMax dhe Alpha-Beta Pruning për një endgame të shahut | [`Faza3/`](Faza3/) |

Secila fazë ka README-në e vet me përmbledhjen e rezultateve, dhe çdo detyrë ka README të detajuar: modelimi i problemit, algoritmi, rezultatet dhe udhëzimet për ekzekutim.

## Ekzekutimi

```bash
pip install -r Faza2/requirements.txt
python Faza1/SudokuSolver/sudoku_bfs.py
python Faza2/BlockedNQueens/blocked_nqueens_astar.py
python Faza2/SAT_Ahengu/aheng_sat.py
python Faza2/KillerSudoku/killer_sudoku_csp.py
python Faza2/TorsoDecompositions/main.py

pip install -r Faza3/ChessMiniMax/requirements.txt
python Faza3/ChessMiniMax/chess_minimax.py
```
