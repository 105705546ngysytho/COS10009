"""Both search algorithms share the same endpoint-inclusive interface."""

import unittest
from maze import generate_maze, is_walkable
from pathfinding import astar, bfs


def test_known_shortest_path():
    """An open cyclic grid has a known Manhattan-optimal path length."""
    maze = [[0] * 5 for _ in range(5)]
    for search in (bfs, astar):
        path = search(maze, (0, 0), (4, 4))
        assert len(path) == 9
        assert path[0] == (0, 0) and path[-1] == (4, 4)
        assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
                   for a, b in zip(path, path[1:]))
    maze[0][1] = maze[1][1] = maze[2][1] = 1
    assert len(bfs(maze, (0, 0), (2, 0))) == 9
    assert len(astar(maze, (0, 0), (2, 0))) == 9


def test_generated_paths():
    """Searches agree on shortest length across seeded mazes."""
    for seed in range(10):
        maze = generate_maze(19, seed=seed)
        paths = [search(maze, (1, 1), (17, 17)) for search in (bfs, astar)]
        assert len(paths[0]) == len(paths[1])
        for path in paths:
            assert all(is_walkable(maze, cell) for cell in path)
            assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
                       for a, b in zip(path, path[1:]))


def test_edge_cases():
    """Empty, disconnected, ragged and invalid grids fail safely."""
    for search in (bfs, astar):
        assert search([[0]], (0, 0), (0, 0)) == [(0, 0)]
        assert search([[0, 1, 0]], (0, 0), (2, 0)) == []
        assert search([], (0, 0), (0, 0)) == []
        assert search([[0], []], (0, 0), (1, 1)) == []
        for invalid in ((-1, 0), (1, 0), (0, 1), None, 'bad', (0.5, 0)):
            assert search([[0]], invalid, (0, 0)) == []
            assert search([[0]], (0, 0), invalid) == []


def load_tests(loader, tests, pattern):
    """Register procedural tests."""
    return unittest.TestSuite(unittest.FunctionTestCase(test) for test in (
        test_known_shortest_path, test_generated_paths, test_edge_cases))
