# Maze Adventure – Treasure Hunt

A playable, procedural Python/Pygame dungeon adventure for COS10009. Explore five themed maps with ten procedurally generated stages each (50 stages total), collect every treasure and key, avoid ghosts and unlock the exit. This delivery covers **Phases 1–4**. Phase 5 research, benchmarks and research reports are intentionally absent.

## Author & Academic Information

| Field | Information |
| --- | --- |
| **Project Title** | Maze Adventure – Treasure Hunt |
| **Student Name** | SY THO NGUYEN |
| **Student ID** | 105705546 |
| **Course Code** | COS10009 |
| **Course Name** | Introduction to Programming |
| **University** | Swinburne University of Technology |
| **Assessment** | Custom Code D/HD |
| **Programming Language** | Python |
| **Framework** | Pygame |

## Quick start on this Mac

The project has its own Python 3.13 virtual environment with Pygame installed:

```bash
cd /Users/ngysytho/workspace/Class_Projects/COS10009/maze_adventure
.venv/bin/python main.py
```

## Install on another computer

Python 3.11–3.13 is recommended for compatibility with the pinned Pygame wheel. The game uses Pygame 2.6.1 and the Python standard library. No external image or audio files are needed to run it.

macOS / Linux (from the project directory):

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows PowerShell (from the project directory):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

A desktop session is required for interactive play. Linux systems may need their distribution's Python venv package. If the system Python is newer than the versions supported by the Pygame wheel, use a compatible interpreter rather than changing the system Python.

## Features and controls

- 1000 × 700 window; frame limiting and a fixed 60 Hz simulation driven by measured delta time.
- WASD or arrow keys move one tile; holding a key repeats movement. Walls and boundaries block movement.
- ESC pauses/resumes; loss of window focus automatically pauses gameplay.
- Click **Choose Level**, or press Enter on the main menu, to open all 50 stages. Green means completed, gold means the next unlocked stage, and grey means locked. Hover over a stage to inspect its ghost and objective counts. Click an unlocked stage to start; ESC returns to the menu.
- Stage unlocks are saved automatically on completion. Selecting a stage starts a fresh score; **Next Level / Next Map** continues the current score. Choose Level is also available on completion, defeat and victory screens.
- Bronze panels, varied beveled stone, cracked floors, moss, wall shadows, animated torches, treasure chests, carved portals, detailed hooded guardians and a sidebar HUD inspired by the supplied reference.
- Subtle idle motion, left-facing hero rendering, treasure sparkles, open-portal particles and floating pickup/damage feedback. Decorative motion uses simulation time and freezes while paused.
- Original character **Ember**, the lantern scout, appears in the menu, HUD and maze.
- Original 30-second, 128 BPM synth/chiptune groove with bass, kick, snare, arpeggios, fills and four sections, plus gameplay effects; press **M** to mute/unmute. Music becomes quieter while paused.
- All required treasures and keys must be collected before the green exit opens.
- Three HP per level; a hit gives 1.5 seconds of invulnerability, shown by blinking.
- Ghosts patrol, chase, search the last seen location, then return home. Cyan ghosts use the base interval; coral hunters use 0.8× the interval; violet wraiths use 1.2×. All stay within corridors.
- **Space: lantern pulse.** Stun ghosts within five walkable steps for three seconds; eight-second cooldown. Stunned ghosts cannot move or damage the player.
- Optional pickups: blue shield grants six seconds of immunity, gold lightning grants five seconds of speed, pink cross restores one HP (maximum three). Maps 1–2 have one of each; Maps 3–5 have two of each. Pickups are consumed automatically and are not required to unlock the exit.
- Buff timers, ghost stun and pulse cooldown freeze on pause and reset on restart.
- JSON leaderboard retains the top ten attempt scores.

## Five maps, ten stages each

The campaign has **50 sequential stages**, grouped into five themed maps. Each stage generates a fresh random maze; a map is a theme/difficulty group, not a fixed background image. The HUD shows the map number and local stage (for example, `Map 2 | 3 / 10`).

| Map | Theme | Maze size | Ghosts, stages 1–10 | Treasures, stages 1–10 | Keys | Timer |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Mosswood Ruins — moss green | 11 × 11 | 2–5 | 3–5 | 0 | None |
| 2 | Sunken Crypt — blue | 15 × 15 | 5–8 | 4–6 | 1 | None |
| 3 | Ember Catacombs — warm orange | 19 × 19 | 8–11 | 5–7 | 1 | None |
| 4 | Violet Abyss — violet | 25 × 25 | 11–14 | 6–8 | 2 | None |
| 5 | Frost Citadel — ice blue | 31 × 31 | 14–17 | 8–10 | 2 | 240–186 seconds |

Ghost counts increase every three stages; treasure counts increase every four. Ghost movement intervals shorten at each stage, and detection increases at stage seven. The three ghost type multipliers still apply. Loop density increases within and between maps. Maps 1–2 have one of each optional pickup; Maps 3–5 have two of each.

`data/levels.json` holds all 50 records, including global `level`, `map`, local `stage`, `map_name`, theme RGB tint and difficulty settings. The loader validates five ordered groups of ten. Enemy spawn protection uses the final connected maze. Themes tint cached wall/floor artwork; they do not change collision rules.

Stage 10 displays **Map Complete** and **Next Map**. Completing Map 5, Stage 10 triggers final victory. Restart retries the current stage with a new layout. The campaign currently progresses in order; the Choose Level screen allows replaying cleared stages or starting the next unlocked stage. Saving an unfinished maze is not implemented.

### Scoring and progression

Each treasure awards 100 points. Completion awards 500 points plus 100 per remaining HP. Keys have no point value. A perfect 50-stage campaign scores 70,000 points. The next-level button appears only after clearing the current level; Map 5, Stage 10 leads to victory.

Starting the next level keeps the cumulative score and restores three HP. Restart generates a new maze, restores three HP and rolls the score back to its value when entering that level; this prevents farming points by repeatedly restarting. Replay begins from Level 1 with zero score. A score is submitted on game over, victory, or leaving an active attempt for the menu/quit. The same finished attempt is submitted only once; restarting begins a new attempt. Leaderboard records show the level reached, not necessarily completed. Partial runs and retries can both appear. Completed-stage unlocks are persisted separately in `data/progress.json`; unfinished maze state and attempt score are not restored after quitting.

## Structure

```text
maze_adventure/
├── main.py                 Event loop and keyboard/mouse handling
├── game.py                 Game state, level initialization, scoring, timers
├── maze.py                 Grid helpers, DFS carving, safe placement
├── player.py               Player records, movement, collection, damage
├── powerups.py             Optional buffs and lantern pulse
├── enemy.py                FSM, detection, interval-based enemy movement
├── pathfinding.py          BFS and A*, shared path reconstruction
├── render.py               Pygame artwork, screens, HUD and buttons
├── dungeon_art.py          Detailed stone, treasure, portal and guardian art
├── storage.py              Configuration validation and score persistence
├── audio.py                Optional mixer and one-shot audio event dispatch
├── make_sounds.py          Rebuild original WAV music/effects
├── data/
│   ├── levels.json
│   ├── high_scores.json
│   └── progress.json        Created automatically after the first stage clear
├── assets/images/          Optional menu_background.png and ember.png
├── assets/sounds/          Synthesized WAV music/effects; optional at runtime
├── tests/                  Standalone unittest function tests
├── docs/                   Verification notes and rendered previews
├── requirements.txt
└── README.md
```

`make_sounds.py` generates the bundled audio using only the standard library; rebuild with `.venv/bin/python make_sounds.py`. The runtime loads WAV files through `audio.py` and continues silently if audio hardware is unavailable. The existing `tools/slice_sprites.py` utility is preserved but not used by this game.

## Function decomposition and module inventory

```text
main
├── create_game → load_levels, load_high_scores
├── create_resources → make_tile
└── loop
    ├── handle_events → get_buttons, perform_action
    │   └── start_level → generate_maze, place_objects, create_player,
    │                     create_enemies
    ├── handle_input
    ├── update_game
    │   ├── move_player → is_walkable
    │   ├── collect_items, apply_damage
    │   ├── update_enemies
    │   │   ├── update_enemy_state → detect_player
    │   │   └── move_enemy → astar → reconstruct_path
    │   ├── check_win_condition
    │   └── record_score → save_high_scores → sort_high_scores
    └── draw_screen
        ├── draw_backdrop → draw_torch
        ├── draw_game_screen → draw_hud
        └── draw_buttons → panel, text
```

The eleven runtime modules contain **61 standalone functions**, no custom classes, no `global` statements and no module-level assigned game state/configuration. Imports and function definitions are module-level; game records and dependencies are created inside functions and passed explicitly. Pygame's library objects are used for display surfaces, rectangles and fonts.

| Module | Functions |
|---|---|
| `main.py` | `handle_input`, `handle_events`, `main` |
| `game.py` | `create_game`, `start_level`, `record_score`, `check_win_condition`, `update_game`, `perform_action` |
| `maze.py` | `is_walkable`, `get_neighbors`, `generate_maze`, `connect_corridors`, `place_objects` |
| `player.py` | `create_player`, `move_player`, `collect_items`, `apply_damage` |
| `enemy.py` | `create_enemies`, `detect_player`, `update_enemy_state`, `move_enemy`, `update_enemies` |
| `pathfinding.py` | `reconstruct_path`, `bfs`, `astar` |
| `render.py` | `create_resources`, `make_tile`, `text`, `panel`, `draw_torch`, `get_buttons`, `draw_buttons`, `draw_backdrop`, `draw_game_screen`, `draw_hud`, `draw_screen`, `draw_board_details`, `draw_feedback`, `draw_world_object`, `draw_power_feedback`, `draw_level_select` |
| `dungeon_art.py` | `stone_tile`, `treasure_tile`, `portal_tile`, `guardian_tile`, `ghost_tile`, `powerup_tile` |
| `powerups.py` | `place_powerups`, `update_powerups`, `lantern_pulse` |
| `audio.py` | `create_audio`, `audio_snapshot`, `sound_events`, `update_audio` |
| `storage.py` | `load_levels`, `sort_high_scores`, `load_high_scores`, `save_high_scores`, `load_progress`, `save_progress` |

## Algorithms and design decisions

**DFS maze carving.** Start at (1, 1), randomly choose an unvisited cell two tiles away, remove the wall between the cells and push the new cell onto a stack. When no unvisited neighbor remains, pop the stack. This is backtracking without recursion-depth risks. The DFS stage constructs a connected perfect maze. A second pass opens selected internal corridor dividers to create loops and alternate routes, retaining the boundary walls and stone pillars. Both stages take O(W × H) time and space. `loop_density` in `data/levels.json` increases from 20% at Map 1 Stage 1 to 39.2% at Map 5 Stage 10 (rounded up when selecting eligible dividers). These percentages refer to eligible walls, not all map cells. The reusable generator defaults to zero extra loops for callers that need a perfect maze. Enemy placement runs after the new connections are created, so safe-spawn distances reflect the final layout. Seeded local random generators support reproducible tests. Object placement samples floor cells without replacement. Enemy spawns are at least `max(6, radius + 3)` walkable steps away from the player. A structurally valid maze needs no random retry loop. Impossible placement raises a descriptive error rather than looping forever.

**BFS.** A FIFO `deque` visits each reachable cell once, recording a parent when a cell is discovered. Following parent links reconstructs the shortest unweighted path. Time is O(V + E), with O(V) extra space. It is reusable and used for validating safe spawn distance.

**A*.** A heap orders cells by `f_score = g_score + Manhattan distance`. The Manhattan heuristic is admissible and consistent for four-direction unit-cost movement. Parent links reconstruct an optimal path. Stale heap entries are ignored. In this grid, time is O(V log V) and space is O(V). Both searches include start and goal in their returned paths, return `[start]` when start equals goal, and return `[]` for invalid/unreachable endpoints. There is no performance comparison experiment in this project.

**Enemy FSM.** At each configured movement tick, radius-limited BFS checks detection. Detection from any state enters CHASE and updates the last known player position. Losing detection enters SEARCH. After three simulated seconds of searching, RETURN heads to the spawn point, then PATROL resumes. Patrol chooses valid neighboring cells and avoids immediate backtracking when possible. CHASE/SEARCH/RETURN follow cached A* paths. Paths are recalculated when the target changes or the cached path is unavailable, not on every rendering frame. Other enemies are not obstacles, so guardians can share a cell.

**Timers.** The main loop accumulates measured delta time and advances the simulation in 1/60-second steps. Paused screens skip simulation completely. Frame stalls are capped at 0.25 seconds to prevent unbounded catch-up work; gameplay intentionally slows during unusually long stalls. AI additionally accumulates time to honor its individual movement intervals.

**Sorting and files.** Stable insertion sort orders leaderboard records descending in O(n²) time and O(n) output space, suitable for a ten-record leaderboard. JSON writes use a temporary sibling file followed by atomic replacement. Missing leaderboards start empty; corrupt records and write failures produce visible warnings. Invalid level data is a critical error and raises a clear exception. Optional art failures use the procedural fallback.

**Abstraction.** The renderer reads records and does not own game rules. A common button list drives drawing and hit testing. Configurations drive difficulty instead of five duplicated implementations. Lists implement the maze, path and enemy collections; dictionaries implement players, enemies, levels and game state; sets make collectible membership/removal straightforward. Selection and repetition appear in event dispatch, carving, movement, FSM transitions and searches.

## Tests

**Current 50-stage revision:** implemented without running tests or launching the game, as requested. Existing tests and historical verification notes are retained; tests that assume the previous five-level configuration need updating before using them to validate this revision.

Run from this folder:

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python main.py --smoke-test
```

On Windows use `.\.venv\Scripts\python.exe` instead. The built-in `unittest` suite uses `FunctionTestCase` and `load_tests` to avoid defining custom classes even in tests. Logic tests need no GUI; the screen test selects SDL's dummy video/audio drivers.

Actual verification and the honest manual-testing checklist are in [docs/VERIFICATION.md](docs/VERIFICATION.md). Tests cover connectivity, seeded generation, safe distinct placement, movement, collection, immunity, optimal path lengths, unreachable/invalid endpoints, all FSM transitions, wall-safe AI, timing, config errors, progression, pause/expiry, JSON handling and every screen.

## Limitations

- All 50 stages need human playtesting with active enemies before claiming final difficulty balance. Map 5 uses stage-specific time limits; an automated route test is not proof of human achievability.
- Large mazes use 17px tiles at 1000 × 700; characters remain visible but small. Window resizing and zoom are not implemented.
- Menu and Ember artwork are optional generated assets; walls, enemies and objects use Pygame shapes. Missing art falls back to a procedural character/backdrop. The UI is inspired by the reference rather than a reproduction.
- No unfinished-maze save/resume, remappable controls, player names or multiplayer. The music is a 30-second synthesized loop; mute is session-local. Ember currently uses one pose rather than a directional walk sprite sheet.
- Guardians can overlap; damage immunity prevents simultaneous hits draining multiple HP.
- Score files are local and can be edited; this is a coursework game, not an online competitive leaderboard.
- Very long window stalls slow simulated time due to the catch-up cap.

## Phase completion

1. **Foundation:** desktop window, game loop, screens, input, wall collision and responsive repeated movement.
2. **Core gameplay:** randomized DFS, valid placement, treasures/keys, JSON-configured maps and stages and locked exits.
3. **AI:** independent BFS/A*, four-state guardians, corridor-based detection, cached routes, damage and invulnerability.
4. **Completion:** progression, final victory, safe leaderboard persistence, insertion sort, interface polish, automated tests and documentation.

Suggested commit message:

```text
feat: implement procedural maze adventure phases 1-4
```
