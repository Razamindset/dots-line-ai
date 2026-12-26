"""Synchronous client for the C++ line protocol. Call from one worker at a time."""

from dataclasses import dataclass
from pathlib import Path
import os
import subprocess


@dataclass(frozen=True)
class Move:
    orientation: str
    row: int
    col: int

    def command(self) -> str:
        return f"MOVE {self.orientation} {self.row} {self.col}"


@dataclass(frozen=True)
class State:
    score1: int
    score2: int
    turn: int
    gameover: bool
    winner: int


def find_engine() -> Path:
    """Find the engine in common CMake build locations or DOTS_ENGINE."""
    root = Path(__file__).resolve().parents[1]
    candidates = []
    if os.environ.get("DOTS_ENGINE"):
        candidates.append(Path(os.environ["DOTS_ENGINE"]))
    for folder in (root / "build", root / "build" / "Release", root / "build" / "Debug"):
        for name in ("dots_line_ai.exe", "dots_line_ai"):
            candidates.append(folder / name)
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError("Engine not found. Build with CMake or set DOTS_ENGINE to its path.")


class EngineClient:
    """Own the engine process and exchange one line per command."""

    def __init__(self, executable: Path):
        self.process = subprocess.Popen(
            [str(executable), "--protocol"], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, text=True, encoding="utf-8", bufsize=1,
        )

    def _request(self, command: str) -> str:
        if self.process.stdin is None or self.process.stdout is None:
            raise RuntimeError("Engine pipes are unavailable.")
        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()
        response = self.process.stdout.readline()
        if not response:
            raise RuntimeError("The engine stopped unexpectedly.")
        response = response.strip()
        if response.startswith("ERROR "):
            raise ValueError(response[6:])
        return response

    def _ok(self, command: str) -> None:
        if self._request(command) != "OK":
            raise RuntimeError("Unexpected engine response.")

    def new_game(self, rows: int, cols: int) -> State:
        """Reset the engine and return its initial state."""
        self._ok(f"NEW {rows} {cols}")
        return self.state()

    def play(self, move: Move) -> State:
        """Apply a move and fetch the resulting state."""
        self._ok(move.command())
        return self.state()

    def state(self) -> State:
        """Read the current scores and player to move."""
        parts = self._request("STATE").split()
        if len(parts) != 11 or parts[0] != "STATE" or parts[1::2] != [
            "score1", "score2", "turn", "gameover", "winner"
        ]:
            raise RuntimeError("Malformed STATE response.")
        values = list(map(int, parts[2::2]))
        return State(values[0], values[1], values[2], bool(values[3]), values[4])

    def best_move(self, depth: int = 2) -> Move:
        """Ask for a suggestion without applying it."""
        parts = self._request(f"GO depth {depth}").split()
        if len(parts) != 4 or parts[0] != "BESTMOVE" or parts[1] not in ("H", "V"):
            raise RuntimeError("Malformed BESTMOVE response.")
        return Move(parts[1], int(parts[2]), int(parts[3]))

    def close(self) -> None:
        """Stop the process, including any search still in progress."""
        if self.process.poll() is None:
            self.process.terminate()
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        for pipe in (self.process.stdin, self.process.stdout):
            if pipe:
                pipe.close()
