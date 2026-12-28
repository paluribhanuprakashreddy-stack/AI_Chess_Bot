"""Compare chess search algorithms at an identical fixed depth.

The benchmark deliberately excludes the Pygame UI and does not use the
five-second iterative-deepening gameplay wrapper. This keeps the comparison
repeatable and measures only the recursive search functions.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import time
from pathlib import Path
from typing import Callable

import ChessAI
import ChessEngine


POSITIONS: dict[str, tuple[str, ...]] = {
    "starting_position": (),
    "italian_game": (
        "e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "g8f6",
    ),
    "queens_gambit": (
        "d2d4", "d7d5", "c2c4", "e7e6", "b1c3", "g8f6",
    ),
}


# Each benchmark starts from a fresh game state and replays a fixed opening.
def build_position(move_sequence: tuple[str, ...]) -> ChessEngine.GameState:
    """Create a fresh position by applying a sequence of legal coordinate moves."""
    game_state = ChessEngine.GameState()

    for notation in move_sequence:
        legal_moves = game_state.getValidMoves()
        selected_move = next(
            (move for move in legal_moves if move.getChessNotation() == notation),
            None,
        )
        if selected_move is None:
            raise ValueError(f"Benchmark move {notation!r} is not legal.")
        game_state.makeMove(selected_move)

    return game_state


# Each runner measures one algorithm under the same fixed-depth conditions.
def run_minimax(game_state: ChessEngine.GameState, depth: int) -> str:
    legal_moves = game_state.getValidMoves()
    move = ChessAI.bestMinMaxMove(game_state, legal_moves, depth)
    return move.getChessNotation() if move else "-"


def run_negamax(game_state: ChessEngine.GameState, depth: int) -> str:
    legal_moves = game_state.getValidMoves()
    move = ChessAI.bestnegaMaxMove(game_state, legal_moves, depth)
    return move.getChessNotation() if move else "-"


def run_alpha_beta_unordered(game_state: ChessEngine.GameState, depth: int) -> str:
    legal_moves = game_state.getValidMoves()
    move = ChessAI.bestnegaMaxAlphaBetaFixedDepthMove(
        game_state, legal_moves, depth, order_moves=False
    )
    return move.getChessNotation() if move else "-"


def run_alpha_beta_ordered(game_state: ChessEngine.GameState, depth: int) -> str:
    legal_moves = game_state.getValidMoves()
    move = ChessAI.bestnegaMaxAlphaBetaFixedDepthMove(
        game_state, legal_moves, depth, order_moves=True
    )
    return move.getChessNotation() if move else "-"


ALGORITHMS: tuple[tuple[str, Callable[[ChessEngine.GameState, int], str]], ...] = (
    ("Minimax", run_minimax),
    ("Negamax", run_negamax),
    ("Alpha-beta (plain)", run_alpha_beta_unordered),
    ("Alpha-beta (ordered)", run_alpha_beta_ordered),
)


# Run every algorithm on every position and collect nodes, time, and best move.
def run_benchmarks(
    depth: int,
    repeats: int,
    selected_positions: list[str],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []

    for position_name in selected_positions:
        move_sequence = POSITIONS[position_name]

        for algorithm_name, search_function in ALGORITHMS:
            for repetition in range(1, repeats + 1):
                game_state = build_position(move_sequence)
                start = time.perf_counter()
                best_move = search_function(game_state, depth)
                elapsed_seconds = time.perf_counter() - start

                rows.append({
                    "position": position_name,
                    "depth_plies": depth,
                    "algorithm": algorithm_name,
                    "repetition": repetition,
                    "nodes": ChessAI.nodes,
                    "elapsed_ms": elapsed_seconds * 1000,
                    "nodes_per_second": (
                        ChessAI.nodes / elapsed_seconds
                        if elapsed_seconds > 0 else 0.0
                    ),
                    "best_move": best_move,
                })

    return rows


# Save raw measurements so results can be checked or plotted later.
def write_csv(rows: list[dict[str, object]], output_path: Path) -> None:
    fieldnames = [
        "position", "depth_plies", "algorithm", "repetition", "nodes",
        "elapsed_ms", "nodes_per_second", "best_move",
    ]
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


# Print a compact comparison, including node reductions against Minimax.
def print_summary(rows: list[dict[str, object]]) -> None:
    grouped: dict[tuple[str, str], list[dict[str, object]]] = {}
    for row in rows:
        key = (str(row["position"]), str(row["algorithm"]))
        grouped.setdefault(key, []).append(row)

    print()
    print(
        f"{'Position':<19} {'Algorithm':<13} {'Nodes (median)':>15} "
        f"{'Time ms (median)':>17} {'Nodes/sec':>13} {'Best move':>11}"
    )
    print("-" * 94)

    for position_name in POSITIONS:
        position_rows = [key for key in grouped if key[0] == position_name]
        for key in position_rows:
            samples = grouped[key]
            median_nodes = int(statistics.median(float(r["nodes"]) for r in samples))
            median_ms = statistics.median(float(r["elapsed_ms"]) for r in samples)
            median_nps = statistics.median(
                float(r["nodes_per_second"]) for r in samples
            )
            moves = sorted({str(r["best_move"]) for r in samples})
            move_label = moves[0] if len(moves) == 1 else "varies"
            print(
                f"{key[0]:<19} {key[1]:<13} {median_nodes:>15,} "
                f"{median_ms:>17.3f} {median_nps:>13,.0f} {move_label:>11}"
            )
        print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark Minimax, Negamax and Alpha-beta chess search."
    )
    parser.add_argument(
        "--depth", type=int, default=3,
        help="Search depth in plies (default: 3).",
    )
    parser.add_argument(
        "--repeats", type=int, default=3,
        help="Runs per algorithm and position (default: 3).",
    )
    parser.add_argument(
        "--positions", nargs="+", choices=tuple(POSITIONS),
        default=list(POSITIONS),
        help="Positions to benchmark (default: all).",
    )
    parser.add_argument(
        "--output", type=Path, default=Path("benchmark_results.csv"),
        help="CSV output path (default: benchmark_results.csv).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.depth < 1:
        raise SystemExit("--depth must be at least 1.")
    if args.repeats < 1:
        raise SystemExit("--repeats must be at least 1.")

    rows = run_benchmarks(args.depth, args.repeats, args.positions)
    write_csv(rows, args.output)
    print_summary(rows)
    print(f"Raw benchmark samples written to: {args.output.resolve()}")
    print("Node count = recursive search calls, including root and leaf calls.")


if __name__ == "__main__":
    main()
