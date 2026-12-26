# AI Search Architecture (`search.h` / `search.cpp`)

This document describes the C++ game-tree search module for Dots and Lines.

## 1. Negamax Alpha-Beta with Extra Turns

In standard two-player games (like chess), turns strictly alternate, so Negamax always negates the child score and swaps `(-beta, -alpha)`.

In **Dots and Lines**, a player who completes at least one box **keeps their turn**. Because `evaluate(board, player)` is zero-sum (`evaluate(board, 1) == -evaluate(board, 2)`), `negamax()` handles extra turns cleanly by checking whether `board.currentPlayer()` changed after `makeMove()`:

- **Turn kept** (`board.currentPlayer() == current_player`):
  ```cpp
  score = negamax(board, depth - 1, alpha, beta, nodes_searched);
  ```
- **Turn switched** (`board.currentPlayer() != current_player`):
  ```cpp
  score = -negamax(board, depth - 1, -beta, -alpha, nodes_searched);
  ```

## 2. Move Ordering

Alpha-Beta pruning is significantly faster when strong moves are searched first. `orderMoves()` ranks legal moves using `scoreMoveForOrdering()`:

1. **PV Move (`10,000`)**: Best move found at the previous iterative-deepening depth.
2. **Capturing Moves (`1,000`)**: Edges adjacent to a 3-sided box (`countBoxEdges == 3`).
3. **Safe Moves (`100`)**: Edges that do not leave an adjacent box with 3 sides.
4. **Sacrifice Moves (`0`)**: Edges adjacent to a 2-sided box (`countBoxEdges == 2`), which hand a capture to the opponent.

## 3. Iterative Deepening & Protocol Integration

`searchBestMove(Board& board, int max_depth)` searches depths `1..max_depth`, feeding the previous depth's best move as the PV move for the next iteration. `findBestMove(Board& board, int depth)` wraps `searchBestMove()` for `dots_line::Protocol`, and `src/main.cpp --protocol` passes `dots_line::findBestMove` to `Protocol`.
