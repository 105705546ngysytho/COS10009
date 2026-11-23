# COS10009 — Introduction to Programming

Coursework repository for **COS10009 — Introduction to Programming** at **Swinburne University of Technology**, by **SY THO NGUYEN**. It brings together introductory exercises, Credit/Distinction/High Distinction tasks, a Pygame adventure game, and an experimental comparison of BFS and A*.

The repository contains independent programs rather than one application. Run the exercise you want to explore using the instructions below.

## Contents

- [Repository structure](#repository-structure)
- [Requirements and setup](#requirements-and-setup)
- [Maze Adventure — Treasure Hunt](#maze-adventure--treasure-hunt)
- [Exercises and coursework tasks](#exercises-and-coursework-tasks)
- [BFS and A* research](#bfs-and-a-research)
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
│   ├── docs/                    Artwork, previews and verification notes
│   ├── tools/                   Sprite utility
│   └── research/                Benchmark, analysis, data and research report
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
| Research benchmark | Python standard library; Python 3.13.5 was used for the recorded measurements |
| Research analysis | NumPy and Matplotlib from the analysis requirements file |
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

![Maze Adventure preview](maze_adventure/docs/level-1-preview.png)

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

See the [game README](maze_adventure/README.md) for scoring, map settings, architecture and algorithm details, and [artwork notes](maze_adventure/docs/ARTWORK.md) for visual assets. The preview above is an existing repository image, not evidence of a new verification run.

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

## BFS and A* research

The [research package](maze_adventure/research/README.md) compares BFS and A* using saved snapshots of the game's maze and search implementations. It includes **450 generated grids**, **900 paired queries**, raw timing data, analysis scripts, figures and a Word report.

The benchmark uses only the Python standard library and does not require Pygame or a display. To collect a new dataset, start from the repository root:

```bash
cd maze_adventure/research
python benchmark.py --output rerun_data
```

Use a new output directory for each run: the benchmark refuses to overwrite a directory containing metadata. To analyze the new dataset using the active environment:

```bash
python -m pip install -r requirements-analysis.txt
python analyze.py --data rerun_data --output rerun_analysis
```

To analyze the supplied dataset without rerunning the benchmark:

```bash
python analyze.py --data data --output reproduced_analysis
```

Timing results depend on the machine, interpreter, maze layout and query type. This experiment measures the included implementations; it does not establish that one algorithm is universally faster or validate the game's campaign balance.

Read the [protocol](maze_adventure/research/PROTOCOL.md) for the method and the [walkthrough](maze_adventure/research/WALKTHROUGH.md) for explanations of the results.

## Reports and design documents

- `TaskCredit/` contains Word documents for custom program design, including the Study Task Planner design.
- `maze_adventure/research/COS10009_HD_Band2_Research_SY_THO_NGUYEN.docx` contains the research report.
- `maze_adventure/research/build_report.py` rebuilds that report from the saved research outputs and expects the original directory layout.
- `report_revision/build_report.py` generates a revised learning summary. Its output path is hard-coded to the original author's Downloads directory; update that path before using it on another computer.

The report generators require `python-docx`. Research authorship and assistance are documented in the [research README](maze_adventure/research/README.md#authorship-and-submission).

## Verification and limitations

The Maze Adventure project includes `unittest` tests for maze generation, pathfinding, player behaviour, enemies, power-ups, levels, audio and GUI rendering. From the repository root:

```bash
cd maze_adventure
python -m unittest discover -s tests -v
python main.py --smoke-test
```

The smoke-test mode performs a short automated run. It does not replace interactive playtesting.

The existing game documentation records that the 50-stage expansion was implemented without rerunning the game or test suite, and some tests retain assumptions from the earlier five-level version. Historical passing results should therefore not be treated as verification of the current campaign. See [verification notes](maze_adventure/docs/VERIFICATION.md) for the recorded checks and manual checklist.

Some status text in the game README predates the separate research package and still describes research as absent. The research directory and its own README document the later experiment.

Common setup issues:

- **`No module named pygame`:** activate the intended environment and install the game requirements using that environment's Python.
- **Missing `track.txt` or `input.txt`:** run the relevant exercise from the working directory shown above.
- **Console music does not play:** check the track paths and availability of macOS `afplay`.
- **GUI music assets fail to load:** preserve the music player's asset directories and the paths referenced in its album file.

These programs are coursework and learning examples. Individual exercises differ in validation, portability and completeness; the repository does not currently provide a single test suite covering every task.
