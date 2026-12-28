# Search benchmark results

## Method

The results below were captured with:

```bash
python benchmark.py --depth 3 --repeats 1 --output benchmark_results.csv
```

All four variants searched three fixed positions to the same depth (3 plies). Each trial started from a fresh game state. The reported node count is the number of recursive search-function calls, including root and leaf calls.

The benchmark variants are Minimax, Negamax, alpha-beta without move ordering, and alpha-beta with move ordering. The two alpha-beta variants use the same pruning logic; only the ordering of moves differs.

## Nodes visited

| Position | Minimax | Negamax | Alpha-beta, plain | Alpha-beta, ordered | Ordered alpha-beta reduction vs Minimax |
|---|---:|---:|---:|---:|---:|
| Starting position | 9,323 | 9,323 | 1,298 | 1,298 | 86.1% |
| Italian Game | 31,506 | 31,506 | 3,623 | 1,641 | 94.8% |
| Queen's Gambit | 35,748 | 35,748 | 1,852 | 1,385 | 96.1% |

## Why do the node counts follow this pattern?

| Observed pattern | Reason |
|---|---|
| **Minimax and Negamax have identical node counts in every position.** | They search the same full-width game tree. Negamax is an algebraic reformulation of Minimax for zero-sum games: instead of separate maximizing and minimizing routines, it changes the score's sign at each ply. It does not reduce the search tree by itself, so the number of visited nodes is expected to match. Small timing differences are implementation/runtime noise, not a search-efficiency advantage. |
| **Both alpha-beta versions visit far fewer nodes than Minimax/Negamax.** | Alpha-beta keeps bounds (`alpha` and `beta`) on the score that can still affect the choice. Once `alpha >= beta`, the remaining sibling moves cannot change the decision at that point, so the search cuts off that branch. The result is fewer recursive calls while preserving the Minimax result, assuming the same evaluation and depth. |
| **Ordered alpha-beta is much better than plain alpha-beta in the Italian Game.** | In this run, ordering reduced nodes from 3,623 to 1,641 (about **54.7% fewer** than plain alpha-beta). Searching promising moves earlier tends to establish useful alpha/beta bounds sooner, which creates more cutoffs. The move-ordering heuristic prioritizes captures (using victim/attacker values), promotions, and castling. |
| **The improvement from ordering is smaller in the Queen's Gambit.** | Here, ordering reduced nodes from 1,852 to 1,385 (about **25.2% fewer**). Move ordering only helps when it changes which branches are searched early enough to trigger extra cutoffs. Its benefit therefore depends on the position and the move sequence; it is not a fixed percentage. |
| **Ordered and plain alpha-beta tie in the starting position.** | At this depth of 3 plies, the ordering heuristic did not produce additional cutoffs for this position, so both variants visited 1,298 nodes. This is a result for this position and depth, not evidence that move ordering is generally useless in the opening. |
| **The plain alpha-beta node count differs substantially between positions.** | Alpha-beta's effectiveness depends on the tree's branching structure, move sequence, and how early useful bounds are found. For example, the Queen's Gambit has the largest full-width Minimax tree here (35,748 nodes), but plain alpha-beta visits fewer nodes there (1,852) than in the Italian Game (3,623). A larger full-width tree does not necessarily mean alpha-beta will visit more nodes: the position may offer more opportunities for early cutoffs. |

The table shows the measured pattern; node totals alone do not identify exactly which ply or move caused each cutoff. Per-ply cutoff statistics would be needed for a more detailed causal breakdown.

## Elapsed time in this run

| Position | Minimax (ms) | Negamax (ms) | Alpha-beta, plain (ms) | Alpha-beta, ordered (ms) |
|---|---:|---:|---:|---:|
| Starting position | 1,237.127 | 1,204.546 | 155.457 | 140.670 |
| Italian Game | 3,814.919 | 3,891.603 | 474.254 | 236.350 |
| Queen's Gambit | 4,618.265 | 4,537.272 | 219.223 | 164.298 |

The timing pattern broadly follows the node counts, but not perfectly. Runtime also includes Python overhead, move generation, evaluation, sorting, and machine load. In particular, the ordered version may spend extra time sorting moves; this overhead can be worthwhile when the sorting saves enough recursive searches.

All four variants selected the same best move for each of these three positions in this run. This is a useful consistency check, not a proof that their choices will always agree at every depth or position.

## Important interpretation notes

- The counts are from one run per algorithm and position. They are deterministic for the same code, position, depth, and move-ordering settings; the elapsed times are not.
- Timing depends on CPU, Python version, operating-system load, and background processes. Treat the measured milliseconds as a sample from the execution environment that produced this CSV, not as a promise for another computer.
- For a more stable local timing comparison, run at least three repetitions:

  ```bash
  python benchmark.py --depth 3 --repeats 3
  ```

  The script prints medians and writes all raw samples to `benchmark_results.csv`.
- The game itself uses iterative deepening with a five-second budget. The benchmark intentionally uses fixed depth so all algorithms search a comparable tree.
- `getBestMove()` is not included because it is a separate shallow reply-scoring routine rather than one of the fixed-depth recursive algorithms being compared.

The raw measurements from the run documented above are in [`../benchmark_results.csv`](../benchmark_results.csv).
