"""
Chess Endgame - MiniMax dhe MiniMax me Alpha-Beta Pruning
===========================================================
Lenda: Inteligjenca Artificiale - Faza 3
Teoria e Lojrave (Game Theory)

Pozicioni (FEN):
    8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1
    Mbret + Mbretereshe + Pe per secilin lojtar (endgame me mbreteresha).

Detyra:
    - Implementohet MiniMax dhe MiniMax + Alpha-Beta Pruning per kete pozicion.
    - Analizohen dy skenare: White to Move dhe Black to Move (e njejta renditje
      figurash, vetem radha e levizjes ndryshon).
    - Per secilin algoritem/skenar/thellesi (1-4) regjistrohen: Best Move,
      Nodes Explored, Execution Time, Principal Variation, Evaluation Score.
    - Krahasohet performanca MiniMax vs Alpha-Beta Pruning.

Perdorimi:
    python chess_minimax.py                          # benchmark i plote (depth 1-4, te dy algoritmet, te dy skenaret) + grafik
    python chess_minimax.py --board                  # shfaq vetem pozicionin fillestar ne tabele
    python chess_minimax.py --scenario white --depth 3 --algo alphabeta   # nje kerkim i vetem
    python chess_minimax.py --scenario black --depth 4 --algo minimax

Varesite:
    pip install -r requirements.txt   (python-chess, matplotlib)
"""

import argparse
import csv
import os
import time

import chess

DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(DIR, "results")

FEN_WHITE_TO_MOVE = "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1"
FEN_BLACK_TO_MOVE = "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 b - - 0 1"

INF = float("inf")
MATE_SCORE = 100_000

DEPTHS = (1, 2, 3, 4)
ALGORITHMS = ("minimax", "alphabeta")
SCENARIOS = {"white": FEN_WHITE_TO_MOVE, "black": FEN_BLACK_TO_MOVE}


# ---------------------------------------------------------------------------
# 1. Evaluation Function
#    E percaktuar nga perspektiva e te Bardhit: > 0 favorizon te Bardhin,
#    < 0 favorizon te Zezin.  Kater elementet e kerkuara nga detyra:
#      (1) vlera materiale, (2) pozicioni i figurave (PST), (3) siguria
#      e mbretit, (4) avantazhi pozicional (mobiliteti i secilit lojtar).
# ---------------------------------------------------------------------------

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# Piece-Square Tables (Simplified Evaluation Function, Tomasz Michniewski),
# shkruar nga rreshti a8-h8 (lart) deri a1-h1 (poshte), nga perspektiva e Bardhit.
# Per mbretin perdoret tabela e "endgame" sepse pozicioni ka pak figura
# (vetem mbreteresha + pe), dhe ne endgame mbreti duhet te centralizohet.
_PAWN_TABLE = [
    0, 0, 0, 0, 0, 0, 0, 0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5, 5, 10, 25, 25, 10, 5, 5,
    0, 0, 0, 20, 20, 0, 0, 0,
    5, -5, -10, 0, 0, -10, -5, 5,
    5, 10, 10, -20, -20, 10, 10, 5,
    0, 0, 0, 0, 0, 0, 0, 0,
]
_QUEEN_TABLE = [
    -20, -10, -10, -5, -5, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 5, 5, 5, 0, -10,
    -5, 0, 5, 5, 5, 5, 0, -5,
    0, 0, 5, 5, 5, 5, 0, -5,
    -10, 5, 5, 5, 5, 5, 0, -10,
    -10, 0, 5, 0, 0, 0, 0, -10,
    -20, -10, -10, -5, -5, -10, -10, -20,
]
_KING_ENDGAME_TABLE = [
    -50, -40, -30, -20, -20, -30, -40, -50,
    -30, -20, -10, 0, 0, -10, -20, -30,
    -30, -10, 20, 30, 30, 20, -10, -30,
    -30, -10, 30, 40, 40, 30, -10, -30,
    -30, -10, 30, 40, 40, 30, -10, -30,
    -30, -10, 20, 30, 30, 20, -10, -30,
    -30, -30, 0, 0, 0, 0, -30, -30,
    -50, -30, -30, -30, -30, -30, -30, -50,
]
_KNIGHT_TABLE = [
    -50, -40, -30, -30, -30, -30, -40, -50,
    -40, -20, 0, 0, 0, 0, -20, -40,
    -30, 0, 10, 15, 15, 10, 0, -30,
    -30, 5, 15, 20, 20, 15, 5, -30,
    -30, 0, 15, 20, 20, 15, 0, -30,
    -30, 5, 10, 15, 15, 10, 5, -30,
    -40, -20, 0, 5, 5, 0, -20, -40,
    -50, -40, -30, -30, -30, -30, -40, -50,
]
_BISHOP_TABLE = [
    -20, -10, -10, -10, -10, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 10, 10, 5, 0, -10,
    -10, 5, 5, 10, 10, 5, 5, -10,
    -10, 0, 10, 10, 10, 10, 0, -10,
    -10, 10, 10, 10, 10, 10, 10, -10,
    -10, 5, 0, 0, 0, 0, 5, -10,
    -20, -10, -10, -10, -10, -10, -10, -20,
]
_ROOK_TABLE = [
    0, 0, 0, 0, 0, 0, 0, 0,
    5, 10, 10, 10, 10, 10, 10, 5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    0, 0, 0, 5, 5, 0, 0, 0,
]


def _to_square_indexed(table_a8_to_a1):
    """Konverton nje tabele te shkruar a8->a1 (top-down) ne indeksim chess.square
    (ku chess.A1 = 0, rritet sipas file-it e pastaj rankut)."""
    out = [0] * 64
    for row in range(8):          # row=0 -> rank8, row=7 -> rank1
        rank = 7 - row
        for file in range(8):
            out[chess.square(file, rank)] = table_a8_to_a1[row * 8 + file]
    return out


PST = {
    chess.PAWN: _to_square_indexed(_PAWN_TABLE),
    chess.KNIGHT: _to_square_indexed(_KNIGHT_TABLE),
    chess.BISHOP: _to_square_indexed(_BISHOP_TABLE),
    chess.ROOK: _to_square_indexed(_ROOK_TABLE),
    chess.QUEEN: _to_square_indexed(_QUEEN_TABLE),
    chess.KING: _to_square_indexed(_KING_ENDGAME_TABLE),
}


def _material_and_position_score(board):
    """(1) Vlera materiale + (2) pozicioni i figurave (PST)."""
    score = 0
    for square, piece in board.piece_map().items():
        value = PIECE_VALUES[piece.piece_type]
        idx = square if piece.color == chess.WHITE else chess.square_mirror(square)
        positional = PST[piece.piece_type][idx]
        total = value + positional
        score += total if piece.color == chess.WHITE else -total
    return score


def _king_safety_score(board):
    """(3) Siguria e mbretit: numeron pet mbrojtese (shield) prane mbretit te
    secilit lojtar dhe penalizon mbretin qe eshte ne kolone te hapur (pa pe te vet).
    Kthen nje vlere nga perspektiva e Bardhit."""

    def shield_and_open_file(color):
        king_sq = board.king(color)
        if king_sq is None:
            return 0
        king_file = chess.square_file(king_sq)
        own_pawns = board.pieces(chess.PAWN, color)

        shield = 0
        for df in (-1, 0, 1):
            f = king_file + df
            if 0 <= f <= 7:
                for p_sq in own_pawns:
                    if chess.square_file(p_sq) == f:
                        shield += 1

        file_has_own_pawn = any(chess.square_file(p) == king_file for p in own_pawns)
        open_file_penalty = 0 if file_has_own_pawn else 1
        return shield * 10 - open_file_penalty * 20

    white_safety = shield_and_open_file(chess.WHITE)
    black_safety = shield_and_open_file(chess.BLACK)
    return white_safety - black_safety


def _mobility_score(board):
    """(4) Avantazhi pozicional: diferenca e mobilitetit (numri i levizjeve
    legale) te secilit lojtar. Perdoret nje 'null move' per te marre mobilitetin
    e lojtarit qe nuk eshte ne radhe, pa ndryshuar pozicionin real."""
    own_mobility = board.legal_moves.count()
    if board.is_check():
        opp_mobility = own_mobility  # null move nuk lejohet ne shah
    else:
        board.push(chess.Move.null())
        opp_mobility = board.legal_moves.count()
        board.pop()

    if board.turn == chess.WHITE:
        white_mob, black_mob = own_mobility, opp_mobility
    else:
        white_mob, black_mob = opp_mobility, own_mobility
    return (white_mob - black_mob) * 2


def evaluate(board):
    """Evaluation Function totale, nga perspektiva e te Bardhit."""
    if board.is_checkmate():
        # Lojtari qe eshte ne radhe eshte i matuar -> fitore per kundershtarin.
        return -MATE_SCORE if board.turn == chess.WHITE else MATE_SCORE
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score = _material_and_position_score(board)
    score += _king_safety_score(board)
    score += _mobility_score(board)
    return score


# ---------------------------------------------------------------------------
# 2. Renditja e levizjeve (move ordering) - MVV-LVA e thjeshte
#    Perdoret nga te dy algoritmet NE TE NJEJTEN menyre, qe krahasimi i
#    nyjeve te eksploruara te jete i drejte (te dyja shohin levizjet ne
#    te njejten renditje; Alpha-Beta thjesht shkurton dega).
# ---------------------------------------------------------------------------

def order_moves(board, moves):
    def move_score(move):
        if board.is_capture(move):
            victim = board.piece_type_at(move.to_square)
            if victim is None:
                victim = chess.PAWN  # en passant
            attacker = board.piece_type_at(move.from_square)
            return 10_000 + PIECE_VALUES[victim] * 10 - PIECE_VALUES[attacker]
        return 0

    return sorted(moves, key=move_score, reverse=True)


# ---------------------------------------------------------------------------
# 3. MiniMax dhe MiniMax + Alpha-Beta Pruning
#    Te dyja kthejne: (eval_score, principal_variation[list of chess.Move])
#    'stats' eshte nje dict qe numeron nyjet e eksploruara (nje nyje = nje
#    here qe funksioni minimax/alphabeta thirret, duke perfshire gjethet).
# ---------------------------------------------------------------------------

def minimax(board, depth, maximizing, stats):
    stats["nodes"] += 1

    if depth == 0 or board.is_game_over():
        return evaluate(board), []

    moves = order_moves(board, list(board.legal_moves))
    best_pv = []

    if maximizing:
        best_score = -INF
        for move in moves:
            board.push(move)
            score, pv = minimax(board, depth - 1, False, stats)
            board.pop()
            if score > best_score:
                best_score, best_pv = score, [move] + pv
        return best_score, best_pv
    else:
        best_score = INF
        for move in moves:
            board.push(move)
            score, pv = minimax(board, depth - 1, True, stats)
            board.pop()
            if score < best_score:
                best_score, best_pv = score, [move] + pv
        return best_score, best_pv


def alphabeta(board, depth, alpha, beta, maximizing, stats):
    stats["nodes"] += 1

    if depth == 0 or board.is_game_over():
        return evaluate(board), []

    moves = order_moves(board, list(board.legal_moves))
    best_pv = []

    if maximizing:
        best_score = -INF
        for move in moves:
            board.push(move)
            score, pv = alphabeta(board, depth - 1, alpha, beta, False, stats)
            board.pop()
            if score > best_score:
                best_score, best_pv = score, [move] + pv
            alpha = max(alpha, best_score)
            if alpha >= beta:
                break  # beta cutoff - degen e kundershtarit nuk do ta lejonte kurre kete linje
        return best_score, best_pv
    else:
        best_score = INF
        for move in moves:
            board.push(move)
            score, pv = alphabeta(board, depth - 1, alpha, beta, True, stats)
            board.pop()
            if score < best_score:
                best_score, best_pv = score, [move] + pv
            beta = min(beta, best_score)
            if alpha >= beta:
                break  # alpha cutoff
        return best_score, best_pv


# ---------------------------------------------------------------------------
# 4. Ekzekutimi i nje kerkimi te vetem + benchmarking
# ---------------------------------------------------------------------------

def run_search(fen, algorithm, depth):
    board = chess.Board(fen)
    maximizing = board.turn == chess.WHITE
    stats = {"nodes": 0}

    t0 = time.perf_counter()
    if algorithm == "minimax":
        score, pv = minimax(board, depth, maximizing, stats)
    elif algorithm == "alphabeta":
        score, pv = alphabeta(board, depth, -INF, INF, maximizing, stats)
    else:
        raise ValueError(f"Algoritem i panjohur: {algorithm}")
    elapsed_ms = (time.perf_counter() - t0) * 1000

    # SAN kerkon qe levizjet te luhen rradhazi mbi nje kopje te bordit.
    pv_board = chess.Board(fen)
    pv_san = []
    for move in pv:
        pv_san.append(pv_board.san(move))
        pv_board.push(move)

    return {
        "scenario": "white" if board.turn == chess.WHITE else "black",
        "algorithm": algorithm,
        "depth": depth,
        "nodes_explored": stats["nodes"],
        "time_ms": round(elapsed_ms, 3),
        "best_move": pv_san[0] if pv_san else None,
        "eval_score": score,
        "principal_variation": pv_san,
    }


def run_full_benchmark():
    results = []
    for scenario, fen in SCENARIOS.items():
        for depth in DEPTHS:
            for algorithm in ALGORITHMS:
                print(f"  -> skenari={scenario:5s}  thellesia={depth}  algoritmi={algorithm:10s} ...", end=" ", flush=True)
                res = run_search(fen, algorithm, depth)
                print(f"nodes={res['nodes_explored']:>8}  koha={res['time_ms']:>9.2f}ms  move={res['best_move']}")
                results.append(res)
    return results


def save_results_csv(results, path):
    fieldnames = ["scenario", "algorithm", "depth", "nodes_explored", "time_ms", "best_move", "eval_score", "principal_variation"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            row = dict(r)
            row["principal_variation"] = " ".join(r["principal_variation"])
            writer.writerow(row)


def verify_consistency(results):
    """Kontrollon qe MiniMax dhe Alpha-Beta japin te njejtin eval_score dhe
    best_move per te njejtin skenar/thellesi (sepse perdorin te njejten
    renditje levizjesh), dhe qe Alpha-Beta eksploron <= nyje se MiniMax."""
    by_key = {}
    for r in results:
        by_key.setdefault((r["scenario"], r["depth"]), {})[r["algorithm"]] = r

    print("\n== Verifikimi i konsistences (MiniMax vs Alpha-Beta) ==")
    all_ok = True
    for (scenario, depth), pair in sorted(by_key.items()):
        if "minimax" not in pair or "alphabeta" not in pair:
            continue
        mm, ab = pair["minimax"], pair["alphabeta"]
        same_eval = mm["eval_score"] == ab["eval_score"]
        same_move = mm["best_move"] == ab["best_move"]
        fewer_nodes = ab["nodes_explored"] <= mm["nodes_explored"]
        ok = same_eval and same_move and fewer_nodes
        all_ok = all_ok and ok
        status = "OK" if ok else "DESHTOI"
        print(f"  skenari={scenario:5s} depth={depth}: eval i njejte={same_eval}  "
              f"move i njejte={same_move}  AB<=MiniMax nodes={fewer_nodes}   [{status}]")
    print(f"Rezultati i pergjithshem: {'TE GJITHA TESTET KALUAN' if all_ok else 'DICKA DESHTOI'}")
    return all_ok


def print_comparison_table(results):
    print("\n== Tabela e Krahasimit (Search Depth | Algorithm | Nodes | Time(ms) | Best Move) ==")
    header = f"{'Scenario':8s} {'Depth':>5s} {'Algorithm':>10s} {'Nodes':>10s} {'Time(ms)':>10s} {'Best Move':>10s} {'Eval':>8s}"
    print(header)
    print("-" * len(header))
    for r in sorted(results, key=lambda r: (r["scenario"], r["depth"], r["algorithm"])):
        print(f"{r['scenario']:8s} {r['depth']:>5d} {r['algorithm']:>10s} "
              f"{r['nodes_explored']:>10d} {r['time_ms']:>10.2f} {str(r['best_move']):>10s} {r['eval_score']:>8d}")


def plot_results(results, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    for ax, metric, title, ylabel, logscale in [
        (axes[0], "nodes_explored", "Nyjet e Eksploruara (Nodes Explored)", "Nodes (log scale)", True),
        (axes[1], "time_ms", "Koha e Ekzekutimit (Execution Time)", "Koha (ms)", False),
    ]:
        for scenario in SCENARIOS:
            for algorithm in ALGORITHMS:
                xs, ys = [], []
                for depth in DEPTHS:
                    match = [r for r in results if r["scenario"] == scenario and r["algorithm"] == algorithm and r["depth"] == depth]
                    if match:
                        xs.append(depth)
                        ys.append(match[0][metric])
                style = "-o" if algorithm == "minimax" else "--s"
                ax.plot(xs, ys, style, label=f"{algorithm} ({scenario})")
        ax.set_title(title)
        ax.set_xlabel("Search Depth")
        ax.set_ylabel(ylabel)
        ax.set_xticks(list(DEPTHS))
        if logscale:
            ax.set_yscale("log")
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def show_board(fen):
    board = chess.Board(fen)
    print(f"FEN: {fen}")
    print(f"Radha per te levizur: {'White' if board.turn == chess.WHITE else 'Black'}\n")
    try:
        print(board.unicode(borders=True, empty_square="."))
    except UnicodeEncodeError:
        # Konsola (p.sh. cp1252 ne Windows) nuk mbeshtet simbolet unicode te shahut.
        print(str(board))


def main():
    parser = argparse.ArgumentParser(description="MiniMax / Alpha-Beta Pruning per pozicionin e dhene te shahut.")
    parser.add_argument("--board", action="store_true", help="Shfaq vetem pozicionin fillestar dhe dil.")
    parser.add_argument("--scenario", choices=list(SCENARIOS.keys()), help="Nje kerkim i vetem: 'white' ose 'black'.")
    parser.add_argument("--depth", type=int, choices=DEPTHS, help="Thellesia e kerkimit (1-4), perdoret me --scenario.")
    parser.add_argument("--algo", choices=ALGORITHMS, default="alphabeta", help="Algoritmi, perdoret me --scenario.")
    args = parser.parse_args()

    os.makedirs(RESULTS_DIR, exist_ok=True)

    if args.board:
        show_board(FEN_WHITE_TO_MOVE)
        return

    if args.scenario:
        depth = args.depth or 4
        res = run_search(SCENARIOS[args.scenario], args.algo, depth)
        print(f"Skenari:            {res['scenario']}")
        print(f"Algoritmi:          {res['algorithm']}")
        print(f"Thellesia:          {res['depth']}")
        print(f"Best Move:          {res['best_move']}")
        print(f"Evaluation Score:   {res['eval_score']}")
        print(f"Nodes Explored:     {res['nodes_explored']}")
        print(f"Execution Time:     {res['time_ms']} ms")
        print(f"Principal Variation:{' '.join(res['principal_variation'])}")
        return

    print("Pozicioni fillestar (White to Move):")
    show_board(FEN_WHITE_TO_MOVE)
    print()

    print("Duke ekzekutuar benchmark-un e plote (depth 1-4, MiniMax + Alpha-Beta, White/Black to Move)...")
    results = run_full_benchmark()

    csv_path = os.path.join(RESULTS_DIR, "benchmark_results.csv")
    save_results_csv(results, csv_path)
    print(f"\nRezultatet u ruajten ne: {csv_path}")

    print_comparison_table(results)
    verify_consistency(results)

    chart_path = os.path.join(RESULTS_DIR, "performance_chart.png")
    try:
        plot_results(results, chart_path)
        print(f"\nGrafiku i performances u ruajt ne: {chart_path}")
    except ImportError:
        print("\n[Paralajmerim] matplotlib nuk eshte instaluar, grafiku nuk u gjenerua.")


if __name__ == "__main__":
    main()
