# Knight's Shortest Path Planner

A Python project that finds the shortest path for a chess knight on an 8x8 board
using **BFS** and **DFS**. All algorithms are implemented from scratch —
standard library only, no third-party dependencies.

![Shortest path from a1 to h8 found with BFS](assets/bfs_path_example.png)

## Features

- **Tkinter GUI** — live BFS/DFS visualization, a step-by-step trace table, and a result card.
- **BFS vs. DFS comparison** — run both algorithms on the same board and compare their results side by side.

## How the Knight Moves

The knight is the only piece that jumps — in an **L-shape**: two squares in one
direction, then one square perpendicular to it. From a central square it has
exactly **8 legal moves**:

![The 8 legal knight moves from e4](assets/knight_moves.png)

## Example: Shortest Path

Running BFS from `a1` to `h8` returns a path of **6 moves**:

```text
a1 → b3 → a5 → b7 → d8 → f7 → h8
```

## Requirements

- Python 3.10+ (standard library only; `tkinter` ships with most Python installations)

> On Linux, if `tkinter` is missing, install it with your package manager, e.g. `sudo apt install python3-tk`.

## Run

```bash
python main.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

Run from the project root so that the `board` and `algorithms` modules can be imported.

## Project Structure

```text
.
├── board.py                 # Knight moves and board rules
├── algorithms.py            # BFS, DFS and their step-by-step generators
├── main.py                  # Tkinter GUI
├── assets/                  # Images used by this README
│   ├── knight_moves.png
│   └── bfs_path_example.png
└── tests/                   # Unit tests for board, algorithms and live search
```

## How It Works

- **BFS** explores the board level by level, so the first path it finds to the target is guaranteed to be the shortest one.
- **DFS** goes as deep as possible before backtracking, so the first path it finds is not necessarily the shortest — which is what makes the side-by-side comparison interesting to watch.
