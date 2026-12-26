"""Run with python -m gui.app from the repository root."""

from concurrent.futures import ThreadPoolExecutor
import math
import tkinter as tk
from tkinter import messagebox, ttk

from gui.engine_client import EngineClient, Move, find_engine
from gui.game_model import GameModel


COLORS = {1: "#2563eb", 2: "#dc582d"}
FILLS = {1: "#dbeafe", 2: "#ffedd5"}


class GameApp:
    """Render the board and keep engine I/O off the Tk event loop."""

    def __init__(self, root: tk.Tk, client: EngineClient):
        self.root = root
        self.client = client
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.model = GameModel(3, 3)
        self.state = None
        self.busy = False
        self.closed = False
        self.hover = None
        self.mode = tk.StringVar(value="Human vs AI")
        self.active_mode = "Human vs AI"
        self.size = tk.StringVar(value="3x3")
        self.status = tk.StringVar(value="Starting game...")
        root.title("Dots and Lines")
        root.minsize(420, 450)
        root.geometry("660x690")
        controls = ttk.Frame(root, padding=12)
        controls.pack(fill="x")
        ttk.Label(controls, text="Mode").pack(side="left")
        self.mode_box = ttk.Combobox(controls, textvariable=self.mode, state="readonly",
                                     values=("Human vs AI", "Human vs Human"), width=16)
        self.mode_box.pack(side="left", padx=(6, 12))
        ttk.Label(controls, text="Size").pack(side="left")
        self.size_box = ttk.Combobox(controls, textvariable=self.size, state="readonly",
                                     values=("2x2", "3x3", "4x4"), width=5)
        self.size_box.pack(side="left", padx=6)
        self.new_button = ttk.Button(controls, text="New Game", command=self.new_game)
        self.new_button.pack(side="left", padx=8)
        self.canvas = tk.Canvas(root, background="#f8fafc", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=12)
        ttk.Label(root, textvariable=self.status, padding=12, anchor="center").pack(fill="x")
        self.canvas.bind("<Configure>", lambda _: self.draw())
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Leave>", self.on_leave)
        self.canvas.bind("<Button-1>", self.on_click)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.new_game()

    def set_busy(self, busy: bool) -> None:
        """Prevent overlapping commands while the worker is active."""
        self.busy = busy
        self.new_button.configure(state="disabled" if busy else "normal")
        for box in (self.mode_box, self.size_box):
            box.configure(state="disabled" if busy else "readonly")

    def submit(self, operation, done) -> None:
        self.set_busy(True)
        self.hover = None
        self.draw()
        future = self.worker.submit(operation)

        def poll():
            if self.closed:
                return
            if not future.done():
                self.root.after(30, poll)
                return
            self.set_busy(False)
            try:
                result = future.result()
            except Exception as exc:
                self.state = None
                self.status.set("Engine error. Restart the application if the engine stopped.")
                messagebox.showerror("Engine error", str(exc), parent=self.root)
                self.draw()
                return
            done(result)

        self.root.after(30, poll)

    def new_game(self) -> None:
        """Start a selected board size and clear the display mirror."""
        size = int(self.size.get().split("x")[0])
        self.status.set("Starting game...")

        def started(state):
            self.model = GameModel(size, size)
            self.active_mode = self.mode.get()
            self.state = state
            self.refresh()

        self.submit(lambda: self.client.new_game(size, size), started)

    def refresh(self) -> None:
        """Update the score and schedule the AI when it is due to move."""
        state = self.state
        if state is None:
            return
        if state.gameover:
            result = "Draw" if state.winner == 0 else f"Player {state.winner} wins"
            self.status.set(f"Blue {state.score1}   Orange {state.score2}   |   {result}")
        else:
            who = "AI thinking..." if self.ai_turn() else f"Player {state.turn} to move"
            self.status.set(f"Blue {state.score1}   Orange {state.score2}   |   {who}")
        self.draw()
        if self.ai_turn():
            self.submit(self.client.best_move, self.play)

    def ai_turn(self) -> bool:
        return (self.state is not None and not self.state.gameover
                and self.active_mode == "Human vs AI" and self.state.turn == 2)

    def play(self, move: Move) -> None:
        """Apply a suggested or clicked move to the engine before drawing it."""
        if self.state is None or not self.model.legal(move):
            return
        player = self.state.turn
        self.status.set("Applying move...")

        def played(state):
            self.model.record(move, player)
            self.state = state
            self.refresh()

        self.submit(lambda: self.client.play(move), played)

    def geometry(self):
        """Return the grid origin and spacing in canvas pixels."""
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        spacing = max(1, min((width - 56) / self.model.cols,
                             (height - 56) / self.model.rows))
        return ((width - spacing * self.model.cols) / 2,
                (height - spacing * self.model.rows) / 2, spacing)

    def endpoints(self, move: Move):
        x, y, step = self.geometry()
        x1, y1 = x + move.col * step, y + move.row * step
        return (x1, y1, x1 + (step if move.orientation == "H" else 0),
                y1 + (step if move.orientation == "V" else 0))

    def nearest(self, x: float, y: float):
        """Find the closest free edge within a small hit radius."""
        _, _, step = self.geometry()
        best, distance = None, min(18, step * 0.22)
        for orientation, rows, cols in (("H", self.model.rows + 1, self.model.cols),
                                        ("V", self.model.rows, self.model.cols + 1)):
            for row in range(rows):
                for col in range(cols):
                    move = Move(orientation, row, col)
                    if not self.model.legal(move):
                        continue
                    x1, y1, x2, y2 = self.endpoints(move)
                    px = min(max(x, x1), x2)
                    py = min(max(y, y1), y2)
                    d = math.hypot(x - px, y - py)
                    if d < distance:
                        best, distance = move, d
        return best

    def can_click(self) -> bool:
        return self.state is not None and not self.state.gameover and not self.busy and not self.ai_turn()

    def on_motion(self, event) -> None:
        move = self.nearest(event.x, event.y) if self.can_click() else None
        if move != self.hover:
            self.hover = move
            self.draw()

    def on_leave(self, _event) -> None:
        self.hover = None
        self.draw()

    def on_click(self, event) -> None:
        if self.can_click():
            move = self.nearest(event.x, event.y)
            if move:
                self.play(move)

    def draw(self) -> None:
        """Draw captured boxes, edges, dots and the hovered edge."""
        self.canvas.delete("all")
        x, y, step = self.geometry()
        for (row, col), player in self.model.owners.items():
            left, top = x + col * step, y + row * step
            self.canvas.create_rectangle(left, top, left + step, top + step,
                                         fill=FILLS[player], outline="")
            self.canvas.create_text(left + step / 2, top + step / 2,
                                    text=f"P{player}", fill=COLORS[player],
                                    font=("TkDefaultFont", max(12, int(step / 5)), "bold"))
        for orientation, rows, cols in (("H", self.model.rows + 1, self.model.cols),
                                        ("V", self.model.rows, self.model.cols + 1)):
            for row in range(rows):
                for col in range(cols):
                    move = Move(orientation, row, col)
                    drawn = move in self.model.edges
                    color = "#334155" if drawn else "#cbd5e1"
                    width = 5 if drawn else 2
                    if move == self.hover and self.can_click():
                        color, width = COLORS[self.state.turn], 5
                    self.canvas.create_line(*self.endpoints(move), fill=color, width=width,
                                            capstyle=tk.ROUND)
        for row in range(self.model.rows + 1):
            for col in range(self.model.cols + 1):
                cx, cy = x + col * step, y + row * step
                self.canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5,
                                        fill="#0f172a", outline="")

    def close(self) -> None:
        """Stop the engine and release the GUI worker."""
        self.closed = True
        self.client.close()
        self.worker.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


def main() -> None:
    """Launch the desktop game."""
    root = tk.Tk()
    root.withdraw()
    try:
        client = EngineClient(find_engine())
    except (OSError, RuntimeError) as exc:
        messagebox.showerror("Cannot start Dots and Lines", str(exc), parent=root)
        root.destroy()
        return
    root.deiconify()
    GameApp(root, client)
    root.mainloop()


if __name__ == "__main__":
    main()
