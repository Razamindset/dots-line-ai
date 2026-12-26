#include "search.h"

#include "evaluator.h"

#include <algorithm>
#include <stdexcept>
#include <vector>

namespace dots_line {

namespace {

constexpr int kInfinity = 1'000'000;
constexpr int kWinBonus = 100'000;

/// Check whether playing move completes at least one box immediately.
bool wouldCaptureBox(const Board& board, const Move& move) {
    if (move.orientation == Orientation::Horizontal) {
        if (move.row > 0 && board.countBoxEdges(move.row - 1, move.col) == 3) {
            return true;
        }
        if (move.row < board.boxRows() && board.countBoxEdges(move.row, move.col) == 3) {
            return true;
        }
    } else {
        if (move.col > 0 && board.countBoxEdges(move.row, move.col - 1) == 3) {
            return true;
        }
        if (move.col < board.boxCols() && board.countBoxEdges(move.row, move.col) == 3) {
            return true;
        }
    }
    return false;
}

/// Check whether playing move leaves an adjacent box with 3 edges (a giveaway).
bool createsThreeSidedBox(const Board& board, const Move& move) {
    if (move.orientation == Orientation::Horizontal) {
        if (move.row > 0 && board.countBoxEdges(move.row - 1, move.col) == 2) {
            return true;
        }
        if (move.row < board.boxRows() && board.countBoxEdges(move.row, move.col) == 2) {
            return true;
        }
    } else {
        if (move.col > 0 && board.countBoxEdges(move.row, move.col - 1) == 2) {
            return true;
        }
        if (move.col < board.boxCols() && board.countBoxEdges(move.row, move.col) == 2) {
            return true;
        }
    }
    return false;
}

/// Assign a static priority key for move ordering (higher is searched earlier).
int scoreMoveForOrdering(const Board& board, const Move& move, const Move* pv_move) {
    if (pv_move != nullptr && move == *pv_move) {
        return 10'000;
    }
    if (wouldCaptureBox(board, move)) {
        return 1'000;
    }
    if (!createsThreeSidedBox(board, move)) {
        return 100;
    }
    return 0;
}

void orderMoves(const Board& board, std::vector<Move>& moves, const Move* pv_move) {
    std::stable_sort(moves.begin(), moves.end(), [&](const Move& a, const Move& b) {
        return scoreMoveForOrdering(board, a, pv_move) > scoreMoveForOrdering(board, b, pv_move);
    });
}

int evaluateTerminal(const Board& board, int player, int depth) {
    const int opponent = (player == 1) ? 2 : 1;
    const int diff = board.score(player) - board.score(opponent);
    const int win = board.winner();
    if (win == player) {
        return kWinBonus + diff * kBoxWeight + depth;
    }
    if (win == opponent) {
        return -kWinBonus + diff * kBoxWeight - depth;
    }
    return 0;
}

int negamax(Board& board, int depth, int alpha, int beta, uint64_t& nodes_searched) {
    ++nodes_searched;

    if (board.isGameOver()) {
        return evaluateTerminal(board, board.currentPlayer(), depth);
    }
    if (depth <= 0) {
        return evaluate(board, board.currentPlayer());
    }

    const int current_player = board.currentPlayer();
    std::vector<Move> moves = board.generateMoves();
    orderMoves(board, moves, nullptr);

    int best_score = -kInfinity;
    for (const Move& move : moves) {
        UndoInfo undo;
        board.makeMove(move, undo);

        // If the player captured a box, they keep the turn, so do not negate.
        int score = 0;
        if (board.currentPlayer() == current_player) {
            score = negamax(board, depth - 1, alpha, beta, nodes_searched);
        } else {
            score = -negamax(board, depth - 1, -beta, -alpha, nodes_searched);
        }

        board.undoMove(undo);

        if (score > best_score) {
            best_score = score;
        }
        if (score > alpha) {
            alpha = score;
        }
        if (alpha >= beta) {
            break;
        }
    }

    return best_score;
}

}  // namespace

SearchResult searchBestMove(Board& board, int max_depth) {
    if (board.isGameOver()) {
        throw std::invalid_argument("Cannot search when the game is already over.");
    }

    const int clamped_depth = std::max(1, max_depth);
    SearchResult result;
    Move pv_move{};
    bool has_pv = false;

    for (int depth = 1; depth <= clamped_depth; ++depth) {
        std::vector<Move> moves = board.generateMoves();
        orderMoves(board, moves, has_pv ? &pv_move : nullptr);

        const int current_player = board.currentPlayer();
        int alpha = -kInfinity;
        const int beta = kInfinity;
        int best_score = -kInfinity;
        Move best_move = moves.front();
        ++result.nodes_searched;

        for (const Move& move : moves) {
            UndoInfo undo;
            board.makeMove(move, undo);

            int score = 0;
            if (board.currentPlayer() == current_player) {
                score = negamax(board, depth - 1, alpha, beta, result.nodes_searched);
            } else {
                score = -negamax(board, depth - 1, -beta, -alpha, result.nodes_searched);
            }

            board.undoMove(undo);

            if (score > best_score) {
                best_score = score;
                best_move = move;
            }
            if (score > alpha) {
                alpha = score;
            }
        }

        pv_move = best_move;
        has_pv = true;
        result.best_move = best_move;
        result.score = best_score;
        result.depth_reached = depth;
    }

    return result;
}

Move findBestMove(Board& board, int depth) {
    return searchBestMove(board, depth).best_move;
}

}  // namespace dots_line
