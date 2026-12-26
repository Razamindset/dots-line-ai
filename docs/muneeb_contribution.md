# Muneeb Gulistan — GUI and integration contribution

## Assigned role

The team plan in [COLLABORATION.md](../COLLABORATION.md) describes Member 3 as
the GUI, integration and presentation lead. This contribution follows that
track. Its goal is to make the C++ game playable from a desktop interface and
prepare the shared project deliverables.

## What I implemented

### 1. Desktop game

The Tkinter application draws the dot grid, displays played edges and shades
captured boxes. It supports Human vs AI and Human vs Human on 2x2, 3x3 and
4x4 box boards. Players select the mode and size, press New Game, and click
near an available edge. The status bar displays scores, the current player
and the result when the game ends.

In AI mode the human is Player 1 and the engine is Player 2. Capturing a box
keeps the same player's turn, including when that player is the AI. The GUI
checks the engine's turn after each move to handle consecutive AI moves.

### 2. C++ integration

The GUI starts the compiled engine with the `--protocol` argument using
Python's subprocess module. Engine requests run on a single background worker
so the Tkinter event loop remains responsive.

| Command | Use in the GUI |
|---|---|
| `NEW rows cols` | Reset the engine for a new game |
| `MOVE H\|V row col` | Apply an edge chosen by a player |
| `GO depth 2` | Request a suggested AI move |
| `STATE` | Read scores, turn, winner and game-over status |

GO returns a suggestion. The client sends MOVE to apply it. STATE does not
include individual box owners, so the GUI records accepted moves locally and
marks boxes when their fourth edge is drawn. The engine remains authoritative
for legality, scores and turns.

The engine currently uses its existing greedy fallback. The requested depth
is passed through the protocol, but the fallback ignores it. The search lead
can connect the alpha-beta implementation through the existing SearchFunction
interface when that module is ready.

### 3. Files and responsibilities

| File | Purpose |
|---|---|
| [gui/app.py](../gui/app.py) | Tkinter controls, drawing, edge selection and turn handling |
| [gui/engine_client.py](../gui/engine_client.py) | Engine discovery, subprocess lifecycle and protocol requests |
| [gui/game_model.py](../gui/game_model.py) | Display-side edge validation and box ownership |
| [gui/requirements.txt](../gui/requirements.txt) | Dependency notes |
| [tests/test_gui.py](../tests/test_gui.py) | Headless model and engine integration tests |
| [docs/gui_guide.md](gui_guide.md) | Setup, usage, architecture and troubleshooting |
| [docs/gui_preview.png](gui_preview.png) | Screenshot of the running desktop application |
| [Project report](report/dots_and_lines_report.pdf) | Five-page report covering architecture, board, evaluation, protocol and testing |
| [Project presentation](presentation/dots_and_lines.pptx) | Eleven-slide editable PowerPoint presentation |

The report and slides describe the existing engine and mark alpha-beta search
and its benchmarks as pending. The team should update those sections after
the search module is merged and measured.

## Run the application

From the repository root, build the engine with CMake:

```bash
cmake -B build
cmake --build build
ctest --test-dir build --output-on-failure
python -m gui.app
```

Python 3.10+ and Tkinter are required. No pip packages are needed for the GUI.
The client searches common build directories. If the executable is elsewhere,
set `DOTS_ENGINE` to its full path before launching. For example, in
PowerShell:

```powershell
$env:DOTS_ENGINE = "C:\\path\\to\\dots_line_ai.exe"
python -m gui.app
```

## Testing and results

The C++ engine and the board, evaluator and protocol test executables were
compiled using g++ with C++17, -Wall, -Wextra and -Wpedantic. All three test
executables passed. The GUI was launched and the included screenshot was
captured from the running application.

Run the Python tests with:

```bash
python -m unittest discover -s tests -p test_gui.py -v
```

All four Python tests passed in the development environment. They cover
invalid or duplicate edges, double-box capture, rejection of an illegal
engine move and complete games on 2x2, 3x3 and 4x4 boards. The full-game
test compares the display model's box ownership with the engine's scores
after each move. Integration tests skip if the engine executable is absent.

The GUI was launched for a visual check. Full interactive playtesting of
both modes on every board size remains useful after the search module lands.

## Submission

The contribution is on the
[`feat/python-gui` branch](https://github.com/Muneebgulistan/dots-line-ai/tree/feat/python-gui)
of Muneeb's fork and submitted to the upstream repository in
[Pull Request #2](https://github.com/Razamindset/dots-line-ai/pull/2).
The pull request is for teammate review and merging into `main`.
