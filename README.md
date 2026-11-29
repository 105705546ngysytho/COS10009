# COS10009 — Introduction to Programming

Coursework repository for **COS10009 — Introduction to Programming** at **Swinburne University of Technology**, by **SY THO NGUYEN**. It brings together introductory exercises, Credit/Distinction/High Distinction tasks, a Pygame adventure game.

The repository contains independent programs rather than one application. Run the exercise you want to explore using the instructions below.

## Contents

- [Repository structure](#repository-structure)
- [Requirements and setup](#requirements-and-setup)
- [Maze Adventure — Treasure Hunt](#maze-adventure--treasure-hunt)
- [Exercises and coursework tasks](#exercises-and-coursework-tasks)
- [Reports and design documents](#reports-and-design-documents)
- [Verification and limitations](#verification-and-limitations)

## Repository structure

```text
COS10009/
├── README.md
├── week2.py                      Zoo food supply calculator
├── week5.py                      Empty exercise placeholder
├── binary_search.py              Iterative binary search function
├── housing_models.py             Property records and object-oriented exercises
├── track.py                      Read and display one track
├── track.txt                     Input for track.py
├── pygame_house.py               House and landscape drawing
├── pygame_maze_creation.py       Maze generation/search demonstration
├── hello_world.rb                Interactive name and age exercise
├── hello_world.c                 C Hello World program
├── Week6/                       Read multiple tracks from input.txt
├── TaskCredit/
│   ├── T8_2/                    Pygame game cycle and image asset
│   ├── week9/                   Console music player and recursive factorial
│   └── *.docx                   Custom program design documents
├── Distintion/
│   ├── T8_3/                    Button hover detection and screenshots
│   ├── 9.1.3/                   GUI music player, album art and audio
│   ├── 9.2/                     Keyboard-controlled shape in Pygame
│   └── 11.3/                    Moving shape in Ruby/Gosu
├── HighDistintion/
│   └── 9.4/                     Maze creation exercise
├── maze_adventure/
│   ├── main.py                  Game entry point
│   ├── game.py                  Game state, progression and scoring
│   ├── maze.py                  Procedural maze generation
│   ├── pathfinding.py           BFS and A* search
│   ├── player.py                Movement, collection and damage
│   ├── enemy.py                 Enemy behaviour and navigation
│   ├── powerups.py              Temporary buffs and lantern pulse
│   ├── render.py                Screens, buttons and HUD
│   ├── dungeon_art.py           Procedural dungeon artwork
│   ├── audio.py                 Audio playback and game sound events
│   ├── storage.py               Level configuration and JSON persistence
│   ├── assets/                  Images and sounds
│   ├── data/                    Levels, scores and progress
│   ├── tests/                   unittest suite
│   └── README.md                Game setup, controls and asset credits
└── report_revision/
    └── build_report.py          Learning summary report generator
```

The directory names `Distintion` and `HighDistintion` preserve the spelling used in this repository. Use those exact names in commands.

## Requirements and setup

| Component | Requirements |
| --- | --- |
| Basic Python exercises | Python 3; standard library only |
| Pygame exercises and Maze Adventure | Python and Pygame; a desktop display for interactive use |
| Ruby introduction | Ruby |
| Ruby shape exercise | Ruby and the `gosu` gem |
| C introduction | A C compiler such as GCC or Clang |
| Word report generators | `python-docx`, plus the input files expected by each script |

### Python environment

Python **3.11–3.13** is recommended for the game, which pins Pygame to **2.6.1**. Start in the repository root.

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r maze_adventure/requirements.txt
```

On Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r maze_adventure/requirements.txt
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` from the repository root. The commands below assume an activated environment. Pygame 2.6.1 also satisfies the GUI music player's declared dependency, `pygame>=2.5,<3`.

## Maze Adventure — Treasure Hunt

The main custom project is a procedural dungeon game with **five themed maps and ten stages per map**, for **50 stages** in total. Collect every required treasure and key, avoid ghosts, and reach the unlocked exit.


### Run

From the repository root:

```bash
python maze_adventure/main.py
```

### Features

- Random maze generation using depth-first backtracking, with extra corridor connections.
- Ghost patrol, chase, search and return behaviours, with A* navigation.
- Treasure collection, keys, health, shields, speed boosts and healing pickups.
- A lantern pulse that temporarily stuns nearby ghosts.
- Stage selection, sequential unlocks and increasing difficulty.
- Local JSON storage for completed-stage progress and the top ten scores.
- Menu screens, pause handling, generated dungeon art, music and sound effects.

| Control | Action |
| --- | --- |
| WASD / arrow keys | Move |
| Space | Use the lantern pulse |
| Esc | Pause/resume gameplay; return from stage selection |
| M | Mute/unmute audio |
| Enter on the main menu | Open stage selection |
| Mouse | Select buttons and unlocked stages |

Progress is stored in `maze_adventure/data/progress.json`, and scores in `maze_adventure/data/high_scores.json`. Completed stages are saved; an unfinished maze and its current attempt score cannot be resumed after quitting.

See the [game README](maze_adventure/README.md) for scoring, map settings, architecture, algorithm details and AI-generated asset credits.

## Exercises and coursework tasks

Unless a command explicitly changes directories, run it from the repository root. Execute each example independently.

### Introductory exercises

| File | Purpose | Command |
| --- | --- | --- |
| `week2.py` | Calculate a zoo's monthly food requirement | `python week2.py` |
| `housing_models.py` | Practice property objects, validation and methods | `python housing_models.py` |
| `track.py` | Read one track from `track.txt` | `python track.py` |
| `pygame_house.py` | Draw a house and landscape using Pygame | `python pygame_house.py` |
| `pygame_maze_creation.py` | Demonstrate maze creation and search | `python pygame_maze_creation.py` |
| `hello_world.rb` | Read and display a name and age | `ruby hello_world.rb` |

`binary_search.py` defines `binary_search_iterative(arr, target)` without an interactive entry point. The input list must be sorted in ascending order; the result is the matching index, or `-1` if no match exists.

```bash
python -c "from binary_search import binary_search_iterative; print(binary_search_iterative([1, 3, 5, 7], 5))"
```

`week5.py` is currently empty. To build and run the C exercise on macOS/Linux:

```bash
cc hello_world.c -o hello_world
./hello_world
```

### File handling and Credit tasks

The Week 6 exercise opens `input.txt` relative to the working directory:

```bash
cd Week6
python track_file_handling.py
cd ..
```

The game-cycle exercise and recursive factorial can be run directly:

```bash
python TaskCredit/T8_2/pygame_game_cycle.py
python TaskCredit/week9/recursive_factorial.py 5
```

The factorial program expects one non-negative integer argument. It uses recursion, so very large inputs can exceed Python's recursion limit.

For the console music player:

```bash
cd TaskCredit/week9
python music_player.py
cd ../..
```

This version reads album records, displays tracks and supports album updates. Audio playback uses macOS's `afplay` command and requires existing audio files at the locations in the album data. Its input helpers are in `input_functions.py`.

### Distinction and High Distinction exercises

| Task | Purpose | Command |
| --- | --- | --- |
| T8_3 | Button hover detection | `python Distintion/T8_3/hover_button_test.py` |
| 9.1.3 | Pygame GUI music player | `python Distintion/9.1.3/music_player.py` |
| 9.2 | Keyboard-controlled shape | `python Distintion/9.2/shape_moving-1.py` |
| 9.4 | Maze creation and traversal | `python HighDistintion/9.4/maze_creation.py` |
| 11.3 | Ruby/Gosu moving shape | `ruby Distintion/11.3/ruby_shape_moving.rb` |

The GUI music player has its own `albums.txt`, `images/`, `sounds/` and `requirements.txt`. Keep these assets with the program. The console and GUI music players use different album record formats; their data files are not interchangeable.

Install Gosu before running the Ruby graphics exercise:

```bash
gem install gosu
```

Gosu may also require platform-specific native dependencies.

## Reports and design documents

- `TaskCredit/` contains Word documents for custom program design, including the Study Task Planner design.
- `report_revision/build_report.py` generates a revised learning summary. Its output path is hard-coded to the original author's Downloads directory; update that path before using it on another computer.

The learning summary report generator requires `python-docx`.

## Verification and limitations

The Maze Adventure project includes `unittest` tests for maze generation, pathfinding, player behaviour, enemies, power-ups, levels, audio and GUI rendering. From the repository root:

```bash
cd maze_adventure
python -m unittest discover -s tests -v
python main.py --smoke-test
```

The smoke-test mode performs a short automated run. It does not replace interactive playtesting.

Some game tests retain assumptions from the earlier five-stage configuration and need updating for the current 50-stage campaign. See the [game README](maze_adventure/README.md) for current limitations.

Common setup issues:

- **`No module named pygame`:** activate the intended environment and install the game requirements using that environment's Python.
- **Missing `track.txt` or `input.txt`:** run the relevant exercise from the working directory shown above.
- **Console music does not play:** check the track paths and availability of macOS `afplay`.
- **GUI music assets fail to load:** preserve the music player's asset directories and the paths referenced in its album file.

These programs are coursework and learning examples. Individual exercises differ in validation, portability and completeness; the repository does not currently provide a single test suite covering every task.
