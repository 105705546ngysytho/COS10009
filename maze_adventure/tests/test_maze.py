"""Maze connectivity, placement and deterministic generation checks."""

import random
from pathlib import Path
import unittest

from maze import generate_maze, get_neighbors, is_walkable, place_objects
from pathfinding import bfs
from storage import load_levels


def test_dimensions_and_connectivity():
    """Every floor is connected, boundaries remain walls, all sizes fit."""
    for size in (11, 15, 19, 25, 31):
        maze = generate_maze(size, seed=18)
        assert len(maze) == size and all(len(row) == size for row in maze)
        assert {value for row in maze for value in row} == {0, 1}
        assert is_walkable(maze, (1, 1))
        assert all(maze[0]) and all(maze[-1])
        assert all(row[0] and row[-1] for row in maze)
        for y, row in enumerate(maze):
            for x, value in enumerate(row):
                if value == 0:
                    assert bfs(maze, (1, 1), (x, y))


def test_seed_and_invalid_sizes():
    """Seeds repeat; malformed dimensions fail with actionable exceptions."""
    assert generate_maze(11, seed=2) == generate_maze(11, seed=2)
    assert generate_maze(11, seed=2) != generate_maze(11, seed=3)
    for size in (0, 4, 12, -1, 9.5):
        with unittest.TestCase().assertRaises(ValueError):
            generate_maze(size)


def test_placement():
    """All objects are reachable/distinct and enemy starts have safe distance."""
    levels = load_levels(Path(__file__).resolve().parents[1] / 'data/levels.json')
    for config in levels:
        for seed in range(8):
            maze = generate_maze(config['size'], seed=seed,
                                 loop_density=config['loop_density'])
            exit_cell, treasures, keys, enemies = place_objects(
                maze, config, random.Random(seed))
            cells = [exit_cell, *treasures, *keys, *enemies, (1, 1)]
            assert len(cells) == len(set(cells))
            assert len(treasures) == config['treasures']
            assert len(keys) == config['keys']
            assert len(enemies) == config['enemies']
            assert all(bfs(maze, (1, 1), cell) for cell in cells)
            assert all(len(bfs(maze, (1, 1), cell)) - 1 >=
                       max(6, config['detection_radius'] + 3) for cell in enemies)



def test_connected_loops():
    """Added corridors create actual cycles, preserve walls, and stay optimal."""
    from pathfinding import astar

    for size in (11, 15, 19, 25, 31):
        for seed in range(4):
            original = generate_maze(size, seed=seed)
            maze = generate_maze(size, seed=seed, loop_density=.3)
            assert maze == generate_maze(size, seed=seed, loop_density=.3)
            cells = [(x, y) for y, row in enumerate(maze)
                     for x, cell in enumerate(row) if cell == 0]
            edges = sum(len(get_neighbors(maze, cell)) for cell in cells) // 2
            # A connected tree has V-1 edges; extra edges prove loops exist.
            assert edges > len(cells) - 1
            assert all(maze[0]) and all(maze[-1])
            assert all(row[0] and row[-1] for row in maze)
            assert all(maze[y][x] == 0 for y, row in enumerate(original)
                       for x, value in enumerate(row) if value == 0)
            assert all(maze[y][x] == 1 for y in range(2, size - 1, 2)
                       for x in range(2, size - 1, 2))
            goal = (size - 2, size - 2)
            assert len(bfs(maze, (1, 1), goal)) == len(astar(maze, (1, 1), goal))
    for invalid in (-.1, 1.1, float('nan'), float('inf'), 'many', True):
        with unittest.TestCase().assertRaises(ValueError):
            generate_maze(11, loop_density=invalid)


def load_tests(loader, tests, pattern):
    """Register standalone test functions without custom test classes."""
    return unittest.TestSuite(unittest.FunctionTestCase(test) for test in (
        test_dimensions_and_connectivity, test_seed_and_invalid_sizes,
        test_placement, test_connected_loops))
