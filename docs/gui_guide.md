# Python GUI and integration guide

## Setup

Build the C++17 engine from the repository root:

```bash
cmake -B build
cmake --build build
ctest --test-dir build --output-on-failure
python -m gui.app
```

Python 3.10 or newer and Tkinter are required. No pip packages are needed.
On Linux, install the distribution's Tkinter package if it is not already present.
The client looks for the executable in `build/`, `build/Release/` and
`build/Debug/`. Set `DOTS_ENGINE` to the executable path to override discovery.
For example, in PowerShell use `$env:DOTS_ENGINE = "C:\\path\\dots_line_ai.exe"`.

## Playing

Choose Human vs AI or Human vs Human and select 2x2, 3x3 or 4x4 boxes.
Press **New Game** to apply the selections. Click near an undrawn edge to draw
it. Blue marks Player 1 and orange marks Player 2. The status line shows the
scores and whose turn it is. Completing a box grants another turn. In AI mode
the human plays first and the engine plays Player 2. The AI may therefore make
several consecutive moves. The current engine uses a one-ply greedy fallback
until the search module is connected.

## Architecture

```text
Tkinter canvas and controls (gui/app.py)
       | user move / suggested move
       v
Single background worker -> EngineClient (gui/engine_client.py)
       | NEW / MOVE / GO / STATE over stdin
       v
C++ engine --protocol
       | OK / BESTMOVE / STATE over stdout
       v
Tk event loop -> display mirror (gui/game_model.py)
```

The engine owns the authoritative game state. The GUI records each accepted
move and its player to display box ownership, because STATE only returns scores
and turn information. GO suggests a move without applying it. The GUI sends
MOVE to apply the suggestion and reads STATE to determine the next turn.
Engine requests run on one worker so the Tk event loop stays responsive.
New Game and input are disabled while a request is in progress.

## Testing

```bash
python -m unittest discover -s tests -p test_gui.py -v
```

The tests cover edge bounds, duplicate moves, double-box capture, illegal
engine moves and complete 2x2, 3x3 and 4x4 games. Engine integration tests are
skipped if the executable cannot be found. The full-game tests compare the
display mirror's box counts with the engine's scores after every move.
For a manual check, play both modes and verify that a capture retains the turn.

## Troubleshooting

If the engine cannot be found, build it or set `DOTS_ENGINE`. If Tkinter cannot
be imported, install Tk support for the Python distribution in use. If the
engine exits unexpectedly, restart the application and check the executable
from a terminal using `--protocol`.
