# Automatic Chess Bot

A playable chess game built with **Python and Pygame**, featuring a custom chess engine and an AI opponent. The bot uses Minimax, Negamax, and Negamax with alpha-beta pruning, together with a hand-written position evaluation function.

## Features

- Interactive 8×8 chessboard with legal-move highlighting and move animations.
- Custom chess rules engine with castling, en passant, and automatic queen promotion.
- Check, checkmate, stalemate, threefold repetition, fifty-move, and insufficient-material draw detection.
- AI search using Minimax, Negamax, alpha-beta pruning, move ordering, and iterative deepening.
- Position evaluation using piece-square tables, king safety, pawn structure, passed-pawn bonuses, and opening/endgame principles.
- Benchmarking tools to compare search algorithms by visited nodes and execution time.

## Contents

| File | Role |
|---|---|
| `ChessEngine.py` | The rules. Board state, legal move generation, make/undo, check and pin detection, and draw rules. |
| `ChessAI.py` | The bot. Minimax, Negamax, alpha-beta search, move ordering, and position evaluation. |
| `ChessMain.py` | The Pygame front end. Board drawing, input, move animation, and sound playback. |
| `Images/` | The 12 local chess-piece PNG sprites loaded by `ChessMain.py`. |
| `sounds/` | Optional MP3 sound effects. The game runs silently when these files are absent. |
| `benchmark.py` | Runs fixed-depth comparisons of the search algorithms. |
| `benchmark_results.csv` | Example raw measurements from a benchmark run. |
| `tests/` | Unit tests for move generation and search-state restoration. |
| `docs/` | Architecture notes and benchmark methodology/results. |
| `.github/workflows/` | GitHub Actions workflow for compile checks, tests, and a benchmark smoke test. |

## Running it

Requires **Python 3.10 or newer** and the 12 PNG image files in `Images/`.

Clone the repository and enter its folder:

```bash
git clone https://github.com/Gnanakousikreddy/Automatic-chess-bot.git
cd Automatic-chess-bot
```

Create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Make sure the following files are inside `Images/`:

```text
Images/
├── bR.png
├── bN.png
├── bB.png
├── bQ.png
├── bK.png
├── bp.png
├── wR.png
├── wN.png
├── wB.png
├── wQ.png
├── wK.png
└── wp.png
```

The `Images/` folder must be placed directly beside `ChessMain.py`. No image downloader or separate setup script is required; `ChessMain.py` loads these files from the project folder using paths relative to the Python file.

Start the game:

```bash
python3 ChessMain.py
```

### Sound assets

Sound effects are optional. Place the following MP3 files inside `sounds/` to enable them:

- `game-start.mp3`
- `move-self.mp3`
- `move-opponent.mp3`
- `capture.mp3`
- `move-check.mp3`
- `castle.mp3`
- `promote.mp3`
- `game-end.mp3`

The game continues silently when a sound file is missing.

## Controls

| Input | Action |
|---|---|
| Click a piece, then click a destination | Move the selected piece. Click the same square again to deselect it. |
| `Z` | Undo the last move. |
| `R` | Reset to the starting position. |
| Close the game window | Exit the application. |

By default, the **AI plays White** and the human plays Black. Change `PlayerOne` and `PlayerTwo` in `ChessMain.py` to change which side is controlled by a human.

## AI search algorithms

The project implements four benchmark variants:

1. **Minimax** — recursively maximizes White's score and minimizes Black's score.
2. **Negamax** — expresses the same zero-sum search using one maximizing routine and a sign change at each ply.
3. **Alpha-beta without move ordering** — prunes branches that cannot change the final decision, using the engine's generated move order.
4. **Alpha-beta with move ordering** — searches promising captures, promotions, and castling moves earlier to improve pruning.

The game uses Negamax with alpha-beta pruning and iterative deepening. It searches progressively deeper until its configured time budget expires, retaining the best move from the last completed depth.

The evaluation function considers material and piece-square values, king safety, pawn structure, passed pawns, opening development/central control, and king activity in the endgame. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for implementation details.

## Benchmarking

Run the four search variants at a fixed depth and repeat each test position:

```bash
python benchmark.py --depth 3 --repeats 3
```

The benchmark uses the same positions and search depth for every algorithm. It reports recursive nodes visited and elapsed time, then writes the raw measurements to `benchmark_results.csv`.

Useful options:

```bash
# Benchmark only the initial position
python benchmark.py --positions starting_position --depth 3 --repeats 5

# Run a deeper search (runtime increases quickly)
python benchmark.py --depth 4 --repeats 1 --output depth4_results.csv
```

A **node** is one call to a recursive search function, including the root and leaf calls. Node counts at a fixed depth and position are deterministic for the same implementation; elapsed time depends on hardware, Python version, and system load. The benchmark uses fixed-depth searches rather than the game's time-limited iterative-deepening wrapper so the algorithms can be compared fairly.

### What the results tell us

- **Minimax and Negamax visit the same nodes** because Negamax is a sign-adjusted formulation of the same full-width search; it changes the implementation, not the size of the search tree.
- **Alpha-beta visits fewer nodes** because it stops exploring branches once they cannot affect the final decision (`alpha >= beta`).
- **Move ordering can make alpha-beta prune earlier.** In these measurements it cut the Italian Game node count by about 54.7% compared with plain alpha-beta, and the Queen's Gambit count by about 25.2%. In the starting position at depth 3, it made no difference to the node count because it did not create additional cutoffs in that particular search.
- **The benefit depends on the position.** The same ordering heuristic does not guarantee the same reduction in every position; branching structure and the order in which useful bounds are discovered both matter.

See [`docs/BENCHMARK_RESULTS.md`](docs/BENCHMARK_RESULTS.md) for the full position-by-position explanation, methodology, timings, and interpretation notes.

## Tests

Run the tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests include known starting-position move-tree counts through depth 3 and search-state restoration checks. They are regression checks, not a complete formal verification of every chess rule or position.

## Known limitations

- Pawn promotion is automatic to a queen; there is no promotion-choice dialog.
- There is no FEN/PGN import/export, opening book, transposition table, quiescence search, or external chess-engine protocol.
- This is an educational/custom chess engine and is not intended to match established tournament engines.
- The 12 chess-piece PNG files must be present in `Images/`; sound files are optional.
