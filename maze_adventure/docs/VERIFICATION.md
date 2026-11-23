# Verification — 17 November 2026

## Executed checks

Environment: macOS, Python 3.13.5, Pygame 2.6.1, SDL 2.28.4. A separate `.venv` was created inside this project. The system Python 3.15 was not used for installing Pygame.

| Check | Observed result |
|---|---|
| `python -m pip install -r requirements.txt` using project venv | Pygame 2.6.1 installed successfully |
| `.venv/bin/python -m unittest discover -s tests -v` | **19 tests passed**, 12.088 seconds |
| `.venv/bin/python main.py --smoke-test` | Rendered bounded headless main loop and exited with code 0 |
| Native execution of `main.py` via `runpy` | Created actual desktop display; SDL reported **cocoa**; injected QUIT event after three seconds; exited cleanly |
| Core AST inspection | **40 functions**, zero custom classes, zero `global` statements, zero module-level assignments in the eight core modules |
| Visual inspection | Rendered menu, instructions and Level 5 screenshots inspected; text, sidebar, board and controls fit at 1000 × 700 |
| Optional menu artwork | Built-in ImageGen output copied to project; asset loaded successfully |
| GUI check after artwork integration | `unittest discover -s tests -p test_gui.py -v`: **1 test passed**, 0.614 seconds |
| Smoke check after artwork integration | Bounded main-loop launch rerun |

The test suite uses no custom test classes. Tests create temporary storage directories rather than modifying the real leaderboard. Procedural artwork fallback was exercised by the original 19-test run before the generated menu image was added. The targeted GUI test was repeated after the artwork and backdrop change.

## What the automated checks actually establish

- All five configured maze sizes have intact boundaries and connected floors.
- Maze generation repeats under the same seed and changes under different seeds.
- Placement checks cover eight seeds per level: distinct/reachable exit, keys and treasures, plus enemies outside the protected starting distance.
- Player movement blocks walls, out-of-bounds positions, diagonal steps and jumps.
- Collectibles are removed and scored once; overlapping hits respect immunity.
- Both searches produce valid shortest paths on known open/obstructed grids, agree on generated mazes, and handle unreachable/invalid endpoints.
- FSM transitions, reacquisition, corridor-based detection and configured move intervals behave as specified; 200 AI ticks remain on walkable neighboring cells.
- Pause freezes the countdown, immunity and AI timers. Expiry and zero health trigger game over.
- Restart restores the level-entry score and HP; completion bonuses are applied once.
- A scripted route walks all required collectibles and exits across five levels, reaching victory and a 6,600-point perfect score. **Enemies were disabled only in this objective/progression test.** It does not establish human playability or AI difficulty balance.
- JSON sorting is stable and descending; missing/corrupt input, top-ten persistence and write failures are tested.
- Every screen and level renders headlessly. Actual mouse/keyboard/focus/quit event handlers are exercised with synthetic events. Both WASD and arrow mappings are checked.

## Human manual checklist — still pending

These are not marked complete merely because related unit tests passed. The brief native-window launch was a startup/shutdown check, not a full manual playthrough.

- [ ] Navigate Start, Instructions, High Scores and Quit with the mouse; inspect hover feedback.
- [ ] Play Level 1 using both WASD and arrow keys; hold/release/change direction; test corners.
- [ ] Press ESC and click Resume; switch application focus and verify automatic pause.
- [ ] Restart after collecting treasures; confirm score rollback, fresh maze and full HP.
- [ ] Visit the locked exit; finish objectives and confirm the completion screen/bonus.
- [ ] Play Levels 2–5 with enemies active; observe chase, lost-target search and return.
- [ ] Take repeated damage; verify visible blinking, immunity and eventual game over.
- [ ] Complete a run or leave for the menu, quit, relaunch and inspect the leaderboard.
- [ ] Finish Level 5 within 180 seconds with enemies active; verify final victory and replay.
- [ ] Assess several seeds for difficulty and tune JSON parameters only if human testing warrants it.

## Scope notes

No research experiments, algorithm timing comparisons, benchmark datasets or research conclusions were produced. Test execution times above are test-run metadata, not algorithm benchmarks. Generated art provenance and the exact prompt are in `ARTWORK.md`.

## Visual and audio upgrade verification

After adding Ember, renderer effects and audio integration:

- Full suite: **21 tests passed in 5.213 seconds**.
- New tests verify one-shot sound selection, no repeated effects on unchanged frames, victory/defeat dispatch, real WAV decoding, looping music, M-key mute/unmute and missing-asset tolerance using SDL dummy audio.
- `main.py --smoke-test` exited successfully with the new asset/audio path.
- Visually inspected the updated menu and Level 1 screenshots; screenshots were also refreshed for Levels 3 and 5 and instructions.
- Confirmed the generated character PNG has transparent corners and loads into the renderer.
- Audited nine runtime modules: **46 standalone functions**, no custom classes, global statements or module-level assignments. The audio synthesis utility also passes the procedural audit.
- Rebuilt all WAVs with the refactored generator and verified byte-identical hashes.
- Physical speaker sound quality and musical balance still require human listening; automated decoding and playback checks do not establish subjective audio quality.

## Connected corridor upgrade

The generator now optionally opens eligible internal corridor dividers after DFS, creating cycles while retaining boundary walls and structural pillars. Gameplay levels use loop densities of 0.20, 0.24, 0.28, 0.32 and 0.36. The reusable generator keeps its zero-loop default.

Full suite: **22 tests passed in 9.867 seconds**. New checks prove cycles exist using edge/vertex counts, verify deterministic seeds and retained original floors/pillars/boundaries, reject invalid densities, and compare BFS/A* shortest lengths on the connected layouts. Existing placement tests now use each level's actual loop density and still verify reachable, distinct collectibles and safe enemy spawns. All-five-level objective progression and GUI tests also pass. Difficulty with human players and active enemies remains a manual playtesting item.

## Detailed dungeon graphics pass

Added `dungeon_art.py` for original deterministic 64px procedural artwork: three wall/floor variants, a gold-bound chest, carved emerald portal and shaded hooded guardian. Tiles are cached and scaled once per level size. Renderer-only shadows, idle bobbing, treasure sparkles and portal particles use simulation time; no maze, collision, scoring or AI rules changed.

Validation: the existing all-screen/all-level GUI test passed (1 test, 0.885 seconds), and the bounded main-loop smoke test exited successfully. Updated Level 1 and Level 5 renders were visually inspected for readable corridors, collectibles and HUD. Preview images for Levels 1, 3 and 5 were refreshed. Full logic tests were not rerun for this renderer-only change.

## Survival gameplay and soundtrack upgrade

Enemy counts are now 2/4/6/9/12, with three movement-interval variants. Added optional shield, speed and healing pickups, and a Space-key lantern pulse that stuns nearby ghosts by walkable path distance. Updated configuration tests reflect the user's requested progression rather than the original baseline.

- Existing full suite: **22 tests passed** (latest run: 6.607 seconds).
- Additional targeted survival suite: **4 tests passed** (0.923 seconds), checking nonoverlapping pickup placement, immunity, healing cap, expiry/reset, pulse range/wall blocking/cooldown/pause, variant speed ordering, stun timing without catch-up, faster actual movement and harmless stunned contact.
- Thus 26 test cases passed across the two runs; no claim of a full human campaign playthrough.
- Rendered updated Levels 1, 3 and 5 and instructions; visually inspected the Level 3 HUD and new ghost/pickup icons.
- Headless main-loop smoke test completed successfully. WAV inspection confirms the replacement soundtrack is exactly 30 seconds at 22,050 Hz.
- Procedural runtime audit covers 11 modules and 58 standalone functions.

The denser enemy population needs human playtesting for subjective difficulty, and the soundtrack needs human listening for musical preference. The original all-five-level objective route test still disables enemies; it does not prove survival balance.
