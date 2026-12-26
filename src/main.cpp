#include "board.h"
#include "protocol.h"
#include "search.h"

#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

using dots_line::Board;
using dots_line::Move;
using dots_line::Orientation;
using dots_line::UndoInfo;

namespace {

uint64_t perft(Board& board, int depth) {
    if (depth == 0 || board.isGameOver()) {
        return 1;
    }

    uint64_t nodes = 0;
    const std::vector<Move> moves = board.generateMoves();
    for (const Move& move : moves) {
        UndoInfo undo;
        board.makeMove(move, undo);
        nodes += perft(board, depth - 1);
        board.undoMove(undo);
    }
    return nodes;
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc == 2 && std::string(argv[1]) == "--protocol") {
        dots_line::Protocol protocol(dots_line::findBestMove);
        protocol.run(std::cin, std::cout);
        return 0;
    }

    Board board(2, 2);
    std::cout << "=== Dots and Lines (2x2 Boxes / 3x3 Dots) ===\n";
    std::cout << "Total edges: " << board.totalEdges() << "\n";
    std::cout << "Initial legal moves: " << board.generateMoves().size() << "\n\n";
    board.print(std::cout);

    // Play a few moves to demonstrate box capture and extra turns
    const std::vector<Move> sample_moves = {
        {Orientation::Horizontal, 0, 0},  // P1
        {Orientation::Horizontal, 1, 0},  // P2
        {Orientation::Vertical, 0, 0},    // P1
        {Orientation::Vertical, 0, 1},    // P2 completes box (0,0) -> keeps turn!
        {Orientation::Horizontal, 0, 1}   // P2 plays again
    };

    for (const Move& m : sample_moves) {
        const int player = board.currentPlayer();
        board.makeMove(m);
        std::cout << "\nPlayer " << player << " plays " << m.toString()
                  << " | Next turn: Player " << board.currentPlayer()
                  << " | Score: P1=" << board.score(1)
                  << " P2=" << board.score(2) << "\n";
        board.print(std::cout);
    }

    // Verify move generation + make/undo with a quick perft on an empty 2x2 board (depth 4)
    Board perft_board(2, 2);
    const uint64_t nodes_d4 = perft(perft_board, 4);
    std::cout << "\nPerft(depth=4) on 2x2 board (12 * 11 * 10 * 9 = 11880): "
              << nodes_d4 << "\n";

    return 0;
}
