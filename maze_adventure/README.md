# Maze Adventure — Treasure Hunt

A Python/Pygame dungeon game for **COS10009 — Introduction to Programming**, Swinburne University of Technology.

**Author:** SY THO NGUYEN

Explore randomly generated mazes, collect treasures and keys, avoid ghosts, and unlock the exit. The campaign contains **50 stages across five themed maps**.

## Installation and launch

Use Python **3.11–3.13** and Pygame **2.6.1**. Run the following commands from the `maze_adventure` directory.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

### Windows PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Interactive play requires a desktop display. Keep the `assets` and `data` directories alongside the Python files. If audio hardware is unavailable, the game can continue silently.

## How to play

1. Open **Choose Level** and select an unlocked stage.
2. Collect every treasure and key to unlock the exit.
3. Avoid ghosts and use pickups or the lantern pulse to survive.
4. Reach the exit, then choose **Next Level / Next Map** to continue.

| Control | Action |
| --- | --- |
| WASD / arrow keys | Move through the maze |
| Space | Use a lantern pulse to stun nearby ghosts |
| Esc | Pause/resume; return from menu subpages |
| M | Mute/unmute audio |
| Enter on the main menu | Open stage selection |
| Mouse | Select buttons and unlocked stages |

The player starts each stage with three HP. Shields provide temporary immunity, speed pickups increase movement speed, and healing pickups restore one HP. These optional pickups are not required to open the exit. Losing window focus pauses gameplay.

## Maps and difficulty

| Map | Theme | Maze size | Stages |
| --- | --- | --- | --- |
| 1 | Mosswood Ruins | 11 × 11 | 1–10 |
| 2 | Sunken Crypt | 15 × 15 | 11–20 |
| 3 | Ember Catacombs | 19 × 19 | 21–30 |
| 4 | Violet Abyss | 25 × 25 | 31–40 |
| 5 | Frost Citadel | 31 × 31 | 41–50 |

Each stage generates a new layout. Difficulty is configured in `data/levels.json`, including maze size, ghost count, treasure and key counts, detection radius, ghost movement interval, corridor loop density and an optional time limit. A smaller movement interval makes ghosts faster. The final map has timed stages.

Each treasure gives 100 points. Completing a stage gives 500 points plus 100 per remaining HP. Continuing to the next stage retains the score; restarting rolls the score back to its value at the start of that stage.

## How the game works

### Maze generation

`maze.py` creates a grid where `1` means wall and `0` means walkable floor. `generate_maze()` uses randomized depth-first search with a stack: choose an unvisited cell two tiles away, remove the wall between the cells, and continue. At a dead end, pop the stack and try another branch.

Every newly opened cell connects to the existing maze. After carving, `connect_corridors()` opens a configured fraction of eligible internal walls to create loops and alternative routes while preserving boundary walls.

`place_objects()` places the exit, treasures, keys and ghost spawn positions on walkable cells. Initial positions are distinct. BFS checks that ghosts spawn at least `max(6, detection_radius + 3)` walkable steps from the player. Insufficient placement space raises an error.

### Enemies and progression

Ghosts use patrol, chase, search and return states. Detection uses corridor distance, and A* finds routes through the maze. Three ghost types have different movement speeds.

`game.py` loads a stage's configuration, creates its maze and objects, and manages health, timers, score and screen transitions. A stage is complete only when all required collectibles are collected and the player reaches the exit. The next-stage action initializes the following configuration.

### Saved data

| File | Purpose |
| --- | --- |
| `data/levels.json` | Configuration for all 50 stages |
| `data/progress.json` | Highest consecutively completed stage, used to unlock stages |
| `data/high_scores.json` | Top ten recorded attempt scores |

`storage.py` reads JSON, validates loaded data and sorts scores. Progress and score writes use a temporary file before replacing the destination file.

Maze layouts, current positions and unfinished attempts are held in memory only. Quitting does not save a resumable maze. Saved scores record the stage reached, which is not necessarily a completed stage.

## Project structure

```text
maze_adventure/
├── main.py             Entry point, input and fixed-step game loop
├── game.py             Game state, stage setup, scoring and progression
├── maze.py             Maze generation and object placement
├── pathfinding.py      BFS and A* implementations
├── player.py           Movement, collection and damage
├── enemy.py            Ghost states, detection and movement
├── powerups.py         Pickups and lantern pulse
├── render.py           Screens, interface and game rendering
├── dungeon_art.py      Procedural tiles, objects and ghost artwork
├── audio.py            Music and sound-effect playback
├── make_sounds.py      WAV music and sound-effect generator
├── storage.py          JSON loading, validation and saving
├── assets/
│   ├── images/         Ember character and menu background
│   └── sounds/         Music and sound effects
├── data/               Stage configurations, progress and high scores
├── tests/              Automated checks
├── requirements.txt    Pygame dependency
└── README.md
```

## AI-generated assets and assistance

Character artwork, map/background visuals and audio were created with **AI generation or AI-assisted code generation**:

- **Character image:** `assets/images/ember.png` was generated using AI ImageGen.
- **Map/background image:** `assets/images/menu_background.png` was generated using AI ImageGen. Playable maze layouts and dungeon tiles are generated and drawn at runtime by AI-assisted Python/Pygame code, rather than loaded as fixed map images.
- **Music and sound effects:** the WAV assets were generated using the AI-assisted `make_sounds.py` synthesizer. It creates tones, noise, rhythms and melodies programmatically using Python's standard library; the audio was not generated through an external text-to-audio model.


To regenerate the bundled audio from this directory:

```bash
python make_sounds.py
```

This overwrites the generated WAV files in `assets/sounds/`.

## Checks and known limitations

Run the short headless startup/rendering check:

```bash
python main.py --smoke-test
```

Run the existing automated tests:

```bash
python -m unittest discover -s tests -v
```

Some tests still contain expectations from an earlier five-stage configuration and need updating for the current 50-stage campaign. They should not be treated as proof that every current stage is validated. A startup check also does not replace manual gameplay and difficulty testing.

Other limitations include a fixed-size window, small tiles on larger maps, no unfinished-game save/resume, and no multiplayer. Ghosts can overlap. High scores and unlocks are local JSON files, not an online leaderboard.

## Screenshots of the five map types

The [screenshots folder](screenshots/README.md) contains direct captures from the game renderer for the first stage of each map. All captures are 1000 × 700; larger maze grids use smaller tiles. These images illustrate the rendering limitations, while the folder README explains the code evidence for saving, single-player behaviour, ghost overlap and local records.

### Map 1 — Mosswood Ruins

Stage 1: 11 × 11 maze, 48 px tiles.

![Map 1: Mosswood Ruins](screenshots/map-1-mosswood-ruins.png)

### Map 2 — Sunken Crypt

Stage 11: 15 × 15 maze, 35 px tiles.

![Map 2: Sunken Crypt](screenshots/map-2-sunken-crypt.png)

### Map 3 — Ember Catacombs

Stage 21: 19 × 19 maze, 28 px tiles.

![Map 3: Ember Catacombs](screenshots/map-3-ember-catacombs.png)

### Map 4 — Violet Abyss

Stage 31: 25 × 25 maze, 21 px tiles.

![Map 4: Violet Abyss](screenshots/map-4-violet-abyss.png)

### Map 5 — Frost Citadel

Stage 41: 31 × 31 maze, 17 px tiles.

![Map 5: Frost Citadel](screenshots/map-5-frost-citadel.png)
