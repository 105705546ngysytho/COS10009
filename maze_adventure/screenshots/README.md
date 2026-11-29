# Five map screenshots

These PNG files are direct captures of the game's Pygame renderer, using the first stage of each map (global stages 1, 11, 21, 31 and 41). They are not AI-generated mockups. Each capture uses seed `20261129`, the real stage configuration and a 1000 × 700 rendering surface with SDL's headless video driver. No gameplay simulation was advanced before capture. Temporary save data was used, so existing progress and scores were not changed.

## Visual comparison

| Map | Stage | Maze size | Tile size | Capture |
| --- | --- | --- | --- | --- |
| 1 — Mosswood Ruins | 1 | 11 × 11 | 48 px | [View image](map-1-mosswood-ruins.png) |
| 2 — Sunken Crypt | 11 | 15 × 15 | 35 px | [View image](map-2-sunken-crypt.png) |
| 3 — Ember Catacombs | 21 | 19 × 19 | 28 px | [View image](map-3-ember-catacombs.png) |
| 4 — Violet Abyss | 31 | 25 × 25 | 21 px | [View image](map-4-violet-abyss.png) |
| 5 — Frost Citadel | 41 | 31 × 31 | 17 px | [View image](map-5-frost-citadel.png) |

All five images have the same 1000 × 700 dimensions. The maze tiles shrink as the grid grows, illustrating the small-tile limitation on larger maps. These captures demonstrate rendering, not full playtesting or difficulty balance.

## Limits of this evidence

Screenshots cannot establish the absence of multiplayer or unfinished-game saving, and these initial frames do not demonstrate ghost overlap. Those limitations are supported by the implementation:

- **Fixed window:** `main.py` calls `pygame.display.set_mode((1000, 700))` without the resizable flag.
- **Tile scaling:** `render.py` calculates tile size from the current maze dimensions.
- **No unfinished-game save/resume:** `storage.py` saves completed-stage progress and high-score records; `game.py` creates a fresh maze in `start_level()`.
- **Single-player game:** `game.py` maintains one player record and `main.py` handles local movement controls.
- **Ghost overlap:** enemy movement in `enemy.py` follows walkable maze cells without reserving cells occupied by other ghosts.
- **Local records:** `storage.py` reads and writes `data/progress.json` and `data/high_scores.json`; these are local files rather than an online leaderboard.
