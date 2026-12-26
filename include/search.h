#ifndef DOTS_LINE_SEARCH_H
#define DOTS_LINE_SEARCH_H

#include "board.h"
#include "move.h"

#include <cstdint>

namespace dots_line {

/**
 * @brief Result and diagnostics returned by searchBestMove().
 */
struct SearchResult {
    Move best_move{};
    int score = 0;
    int depth_reached = 0;
    uint64_t nodes_searched = 0;
};

/**
 * @brief Find the best move for board.currentPlayer() using iterative deepening
 *        and Negamax Alpha-Beta pruning with move ordering.
 *
 * Handles Dots and Lines extra-turn rules (when a move captures a box, the
 * same player continues to move without negating the search window).
 *
 * @param board Board state to search (restored via undoMove before returning).
 * @param max_depth Maximum search depth in plies (clamped to >= 1).
 * @return SearchResult containing the best move, evaluation score, and stats.
 */
SearchResult searchBestMove(Board& board, int max_depth);

/**
 * @brief SearchFunction-compatible wrapper around searchBestMove() for Protocol.
 */
Move findBestMove(Board& board, int depth);

}  // namespace dots_line

#endif  // DOTS_LINE_SEARCH_H
