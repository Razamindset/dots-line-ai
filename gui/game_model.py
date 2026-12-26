"""A display mirror of accepted moves, including captured box ownership."""

from gui.engine_client import Move


class GameModel:
    """Track edges and owners because STATE returns only aggregate scores."""

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.edges: set[Move] = set()
        self.owners: dict[tuple[int, int], int] = {}

    def legal(self, move: Move) -> bool:
        """Check bounds and whether an edge is still free."""
        r, c = move.row, move.col
        if move.orientation == "H":
            in_bounds = 0 <= r <= self.rows and 0 <= c < self.cols
        elif move.orientation == "V":
            in_bounds = 0 <= r < self.rows and 0 <= c <= self.cols
        else:
            return False
        return in_bounds and move not in self.edges

    def record(self, move: Move, player: int) -> None:
        """Record an engine-confirmed move and claim completed boxes."""
        if not self.legal(move) or player not in (1, 2):
            raise ValueError("Invalid move or player.")
        self.edges.add(move)
        r, c = move.row, move.col
        adjacent = ((r - 1, c), (r, c)) if move.orientation == "H" else ((r, c - 1), (r, c))
        for row, col in adjacent:
            if 0 <= row < self.rows and 0 <= col < self.cols:
                sides = (Move("H", row, col), Move("H", row + 1, col),
                         Move("V", row, col), Move("V", row, col + 1))
                if all(side in self.edges for side in sides):
                    self.owners[row, col] = player
