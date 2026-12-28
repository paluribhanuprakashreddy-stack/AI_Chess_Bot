# Architecture and implementation notes

## 1. Module responsibilities

### `ChessMain.py` — presentation and input

The Pygame application owns the display, event loop, board drawing, piece images, move animation, and sound playback. It creates a `GameState`, requests the legal moves, and forwards human or AI moves to the engine. It does not implement chess movement rules itself.

The board is rendered as an 8×8 grid in a 512×512 window. A square is selected with the mouse; legal destination squares for the selected piece are highlighted. The current game loop configures the AI as White and the human as Black.

### `ChessEngine.py` — rules and state

`GameState` stores the board as an 8×8 list. A piece is represented by a two-character string: the first character is the color (`w` or `b`) and the second is the piece type (`K`, `Q`, `R`, `B`, `N`, or `p`). Empty squares are represented by `--`.

The engine is responsible for:

- Generating moves for each piece.
- Filtering moves that leave the moving side's king in check, using check and pin information.
- Handling castling rights, en passant, and pawn promotion.
- Applying moves and undoing moves so the search can explore branches without copying the whole board.
- Tracking position history and repetition counts.
- Detecting checkmate and stalemate, while exposing state used by the draw checks.

`Move` stores the start and end squares, the moved/captured pieces, and special-move flags. `getChessNotation()` returns coordinate notation such as `e2e4`; this is not full algebraic chess notation (SAN).

### `ChessAI.py` — search and evaluation

This module selects moves by exploring legal continuations produced by `ChessEngine`. Search repeatedly calls `makeMove()`, obtains the next legal moves, recursively evaluates the child position, and calls `undoMove()` before examining the next branch.

The evaluator uses a positive score for White and a negative score for Black. Its terms include:

- Piece values and piece-square tables for pawns, knights, bishops, rooks, queens, and kings.
- A separate king table for endgames.
- A small king-safety term based on castling placement and nearby friendly pawns.
- Pawn-structure terms for doubled, isolated, connected, and supported pawns.
- A passed-pawn advancement bonus.
- Opening-development and central-control terms.

The values are hand-authored heuristics. They are not trained weights.

## 2. Search algorithms

### Minimax

Minimax alternates between White maximizing the evaluation and Black minimizing it. At depth zero, the evaluator scores the current board. With branching factor `b` and search depth `d`, its time complexity is approximately `O(b^d)` and its recursive stack depth is `O(d)`.

### Negamax

Negamax relies on the zero-sum property of chess evaluation. Instead of implementing separate maximizing and minimizing branches, each node maximizes the negated score returned by its child. It explores essentially the same full-width tree as Minimax, so the node counts should match at the same depth and starting position. Its main benefit is simpler search code, not fewer nodes.

### Alpha-beta pruning

Alpha-beta is a Negamax search with an alpha/beta window. If a branch cannot improve the current result, the remaining moves in that branch are skipped. Its worst-case time complexity remains `O(b^d)`, while ideal move ordering can approach `O(b^(d/2))`.

The ordered implementation uses `scoreMove()` to prioritize captures, promotions, and castling. The gameplay wrapper also carries a previous best move between iterative-deepening iterations so that it can be searched first at the root.

### Iterative deepening in the game

`bestnegaMaxAlphaBetaMove()` starts at depth 1 and increases the depth after each completed search. The gameplay search has a five-second deadline (`THINK_TIME`). If a search iteration times out, the move selected by the last completed iteration is retained. This is the function currently called by `ChessMain.py`.

The fixed-depth helper `bestnegaMaxAlphaBetaFixedDepthMove()` exists for benchmarking. It does not use the gameplay deadline and searches exactly the requested depth.

## 3. Benchmark design

`benchmark.py` creates a fresh `GameState` for each trial and reconstructs each test position from legal coordinate moves. All algorithms are run at the same depth and on the same positions:

- Starting position.
- Italian Game after `e2e4 e7e5 g1f3 b8c6 f1c4 g8f6`.
- Queen's Gambit after `d2d4 d7d5 c2c4 e7e6 b1c3 g8f6`.

The script records recursive node calls, elapsed milliseconds, nodes per second, best move, and repetition index. The console summary uses medians across repetitions. Raw samples are written to CSV.

A search node is defined as one invocation of a recursive search function, including root and leaf invocations. Move generation and static evaluation calls are not separately counted. Alpha-beta with move ordering and alpha-beta without move ordering are both included so the effect of ordering can be examined separately from pruning.

## 4. Validation

The test suite includes a perft-style test for the standard initial position. It expects 20 legal positions at depth 1, 400 at depth 2, and 8,902 at depth 3. It also verifies that a search call restores the board, side to move, and move log after exploring candidate moves.

These checks are a useful regression baseline. They do not prove that every special-rule edge case is correct; additional curated positions for castling, en passant, checks, promotions, and repetition should be added as the engine grows.

## 5. Current limitations

- Promotion always creates a queen.
- There is no FEN/PGN interface, opening book, transposition table, quiescence search, or UCI protocol.
- The evaluator is deliberately lightweight and does not include advanced positional concepts such as mobility maps, king attack maps, or endgame tablebases.
- The GUI depends on external PNG and MP3 assets that must be present in the expected directories.


## Asset loading

`ChessMain.LoadImages()` loads the twelve PNG files directly from the `Images/` directory beside `ChessMain.py`. The required filenames are `bR.png`, `bN.png`, `bB.png`, `bQ.png`, `bK.png`, `bp.png`, `wR.png`, `wN.png`, `wB.png`, `wQ.png`, `wK.png`, and `wp.png`. Paths are resolved relative to the script file, so the game can be launched from the project root or another working directory. If a required sprite is missing, the loader raises a `FileNotFoundError` that identifies the expected path.

Sound effects are optional. `ChessMain.LoadSounds()` loads any MP3s present in `sounds/` and substitutes a no-op sound object for missing or unavailable files, so missing audio assets do not prevent the game from starting.
