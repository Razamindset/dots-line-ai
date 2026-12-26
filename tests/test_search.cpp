#include "board.h"
#include "protocol.h"
#include "search.h"

#include <cassert>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>

using dots_line::Board;
using dots_line::Move;
using dots_line::Orientation;
using dots_line::Protocol;
using dots_line::SearchResult;
using dots_line::findBestMove;
using dots_line::searchBestMove;

namespace {

void testTakesImmediateCapture() {
    Board board(2, 2);
    board.makeMove({Orientation::Horizontal, 0, 0});
    board.makeMove({Orientation::Horizontal, 1, 0});
    board.makeMove({Orientation::Vertical, 0, 0});

    // Box (0,0) has 3 edges; V(0,1) completes it.
    const SearchResult res = searchBestMove(board, 3);
    assert((res.best_move == Move{Orientation::Vertical, 0, 1}));
    assert(res.depth_reached == 3);
    assert(res.nodes_searched > 0);
    // Board must remain unmodified after search.
    assert(board.edgesRemaining() == 9);
}

void testPrefersDoubleBoxCapture() {
    // 1x2 board where V(0,1) captures two boxes simultaneously.
    Board board(1, 2);
    board.makeMove({Orientation::Horizontal, 0, 0});
    board.makeMove({Orientation::Horizontal, 1, 0});
    board.makeMove({Orientation::Vertical, 0, 0});
    board.makeMove({Orientation::Horizontal, 0, 1});
    board.makeMove({Orientation::Horizontal, 1, 1});

    // Remaining moves: V(0,1) (captures 2 and wins) and V(0,2) (gives away both).
    const Move best = findBestMove(board, 4);
    assert((best == Move{Orientation::Vertical, 0, 1}));
}

void testAvoidsGivingAwayThreeSidedBox() {
    Board board(2, 2);
    // Draw 2 sides of box (0,0): H(0,0) and V(0,0).
    // H(1,0) or V(0,1) would create a 3-sided box for the opponent;
    // safe moves exist elsewhere on the 2x2 board.
    board.makeMove({Orientation::Horizontal, 0, 0});
    board.makeMove({Orientation::Vertical, 0, 0});

    const Move best = findBestMove(board, 3);
    assert(board.isLegalMove(best));
    assert(!(best == Move{Orientation::Horizontal, 1, 0}));
    assert(!(best == Move{Orientation::Vertical, 0, 1}));
}

void testThrowsOnGameOver() {
    Board board(1, 1);
    board.makeMove({Orientation::Horizontal, 0, 0});
    board.makeMove({Orientation::Horizontal, 1, 0});
    board.makeMove({Orientation::Vertical, 0, 0});
    board.makeMove({Orientation::Vertical, 0, 1});
    assert(board.isGameOver());

    bool threw = false;
    try {
        searchBestMove(board, 2);
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    assert(threw);
}

void testProtocolIntegrationWithSearch() {
    Protocol protocol(findBestMove);
    std::istringstream input("NEW 2 2\nGO depth 4\nQUIT\n");
    std::ostringstream output;
    protocol.run(input, output);

    const std::string text = output.str();
    assert(text.find("OK\n") != std::string::npos);
    assert(text.find("BESTMOVE ") != std::string::npos);
}

}  // namespace

int main() {
    testTakesImmediateCapture();
    testPrefersDoubleBoxCapture();
    testAvoidsGivingAwayThreeSidedBox();
    testThrowsOnGameOver();
    testProtocolIntegrationWithSearch();

    std::cout << "All search tests passed!\n";
    return 0;
}
