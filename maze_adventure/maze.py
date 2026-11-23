"""Grid helpers and iterative randomized DFS maze generation."""

import math
import random


def is_walkable(maze, position):
    """Return whether an integer (x, y) coordinate is a floor cell."""
    if not isinstance(position, (tuple, list)) or len(position) != 2:
        return False
    x, y = position
    return (isinstance(x, int) and isinstance(y, int)
            and 0 <= y < len(maze) and 0 <= x < len(maze[y])
            and maze[y][x] == 0)


def get_neighbors(maze, position):
    """List walkable orthogonal neighbors in a consistent order."""
    x, y = position
    return [(x + dx, y + dy) for dx, dy in
            ((0, -1), (1, 0), (0, 1), (-1, 0))
            if is_walkable(maze, (x + dx, y + dy))]


def generate_maze(width, height=None, seed=None, loop_density=0.0):
    """Carve DFS corridors, then optionally connect them with seeded loops."""
    height = width if height is None else height
    if any(type(n) is not int or n < 5 or n % 2 == 0
           for n in (width, height)):
        raise ValueError('Maze dimensions must be odd integers of at least 5.')
    if (type(loop_density) not in (int, float)
            or not math.isfinite(loop_density) or not 0 <= loop_density <= 1):
        raise ValueError('Loop density must be a finite number from 0 to 1.')
    rng = random.Random(seed)
    maze = [[1] * width for _ in range(height)]
    maze[1][1] = 0
    stack = [(1, 1)]
    while stack:
        x, y = stack[-1]
        candidates = [(x + dx, y + dy) for dx, dy in
                      ((0, -2), (2, 0), (0, 2), (-2, 0))
                      if 0 < x + dx < width - 1
                      and 0 < y + dy < height - 1
                      and maze[y + dy][x + dx] == 1]
        if candidates:
            nx, ny = rng.choice(candidates)
            maze[(y + ny) // 2][(x + nx) // 2] = 0
            maze[ny][nx] = 0
            stack.append((nx, ny))
        else:
            stack.pop()
    connect_corridors(maze, loop_density, rng)
    return maze



def connect_corridors(maze, density, rng):
    """Open a fraction of remaining corridor dividers without removing pillars.

    Odd/even coordinates identify walls between the original DFS cells.
    Each opened divider adds a cycle; outside walls and even/even pillars stay.
    """
    candidates = []
    for y in range(1, len(maze) - 1):
        for x in range(1, len(maze[0]) - 1):
            if maze[y][x] != 1 or x % 2 == y % 2:
                continue
            horizontal = (maze[y][x - 1] == maze[y][x + 1] == 0)
            vertical = (maze[y - 1][x] == maze[y + 1][x] == 0)
            if horizontal or vertical:
                candidates.append((x, y))
    count = min(len(candidates), math.ceil(len(candidates) * density))
    for x, y in rng.sample(candidates, count):
        maze[y][x] = 0


def place_objects(maze, config, rng):
    """Place distinct objects; reserve a safe area around the start."""
    from pathfinding import bfs

    cells = [(x, y) for y, row in enumerate(maze)
             for x, cell in enumerate(row) if cell == 0 and (x, y) != (1, 1)]
    exit_cell = (len(maze[0]) - 2, len(maze) - 2)
    cells.remove(exit_cell)
    rng.shuffle(cells)
    safe_distance = max(6, config['detection_radius'] + 3)
    enemy_cells = [cell for cell in cells
                   if len(bfs(maze, (1, 1), cell)) - 1 >= safe_distance]
    if len(enemy_cells) < config['enemies']:
        raise ValueError('Not enough safe enemy spawn cells.')
    spawns = enemy_cells[:config['enemies']]
    cells = [cell for cell in cells if cell not in spawns]
    count = config['treasures'] + config['keys']
    if len(cells) < count:
        raise ValueError('Not enough cells for mandatory collectibles.')
    return (exit_cell, set(cells[:config['treasures']]),
            set(cells[config['treasures']:count]), spawns)
