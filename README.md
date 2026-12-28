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
git clone https://github.com/paluribhanupakashreddy-stack/AI_Chess_Bot.git
cd AI_Chess_Bot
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

## How it works

The project is divided into three main parts. They work together whenever a move is made:

1. **The interface (`ChessMain.py`)** starts Pygame, loads the piece images from `Images/`, reads mouse and keyboard input, draws the board, and plays optional sounds. It decides whether the human or the AI should make the next move.
2. **The chess engine (`ChessEngine.py`)** stores the board and whose turn it is. It generates possible moves, filters out moves that leave the moving side's king in check, and handles special rules such as castling, en passant, and promotion. `makeMove()` applies a move and `undoMove()` restores the previous position so the AI can explore alternatives without permanently changing the game.
3. **The AI (`ChessAI.py`)** searches the legal moves, estimates the resulting positions, and returns the move with the best score. The selected move is then applied by `ChessMain.py` through the chess engine, and the interface redraws the board.

### What happens when the AI thinks?

The normal game uses **Negamax with alpha-beta pruning and iterative deepening**:

1. The AI receives the current position and its legal moves from the engine.
2. It orders promising moves first using a move-scoring heuristic. This helps alpha-beta find cutoffs earlier.
3. It explores a move by calling `makeMove()`, asks the engine for the opponent's legal replies, recursively searches those replies, and calls `undoMove()` before trying another move.
4. At a leaf position (or a terminal position such as checkmate or stalemate), it gets a score. Positive scores are good for the side being evaluated; negative scores are bad. Negamax changes the score perspective at each ply by negating the recursive result.
5. Alpha and beta track bounds on the score. When `alpha >= beta`, the remaining moves in that branch cannot improve the decision, so the search skips them.
6. Iterative deepening searches depth 1, then depth 2, then depth 3, and continues while the time budget allows. If the time limit interrupts a deeper search, the AI keeps the best move from the last fully completed depth.

### How does the AI evaluate a position?

When the search reaches its depth limit, `scoreBoard()` in `ChessAI.py` evaluates the position. It combines several factors rather than looking only at material:

- **Material and piece-square values:** rewards having valuable pieces and placing pieces on useful squares.
- **King safety:** considers king exposure and whether the position is in the opening or endgame.
- **Pawn structure:** evaluates pawn weaknesses and support.
- **Passed pawns:** rewards pawns that have a clear path toward promotion.
- **Opening principles:** considers development and central control in the opening.
- **Endgame activity:** gives more importance to active king placement when major material has been exchanged.

The search compares these scores across possible move sequences and chooses the move that leads to the strongest evaluated position, assuming both sides respond optimally within the searched depth.

### How the benchmark works

`benchmark.py` creates the same predefined positions for each algorithm and searches each position to the same fixed depth. It records the number of recursive search nodes and elapsed time, then writes the measurements to CSV. Fixed-depth testing is used instead of the game's time-limited iterative deepening so that the algorithms can be compared under the same search conditions.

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
