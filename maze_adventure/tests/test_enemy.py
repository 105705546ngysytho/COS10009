"""Enemy transition, detection, timing and movement correctness."""

import random
import unittest
from enemy import (create_enemies, detect_player, update_enemies,
                   update_enemy_state)
from maze import generate_maze, is_walkable
from player import create_player


def fixture():
    """Create a small corridor and one enemy for isolated FSM checks."""
    maze = [[1] * 9, [1] + [0] * 7 + [1], [1] * 9]
    enemy = create_enemies([(1, 1)], {'detection_radius': 2,
                                    'enemy_move_interval': 0.5})[0]
    player = create_player()
    player['x'] = 3
    return maze, enemy, player


def test_transitions():
    """Cover patrol/chase/search/return, arrival home and reacquisition."""
    maze, enemy, player = fixture()
    update_enemy_state(enemy, player, maze, 0.5)
    assert enemy['state'] == 'CHASE'
    player['x'] = 7
    update_enemy_state(enemy, player, maze, 0.5)
    assert enemy['state'] == 'SEARCH'
    assert enemy['last_known_position'] == (3, 1)
    update_enemy_state(enemy, player, maze, 3)
    assert enemy['state'] == 'RETURN'
    update_enemy_state(enemy, player, maze, 0.5)
    assert enemy['state'] == 'PATROL'
    for state in ('SEARCH', 'RETURN'):
        enemy['state'] = state
        player['x'] = 2
        update_enemy_state(enemy, player, maze, 0.5)
        assert enemy['state'] == 'CHASE'


def test_detection():
    """Detection uses walkable distance rather than distance through walls."""
    maze, enemy, player = fixture()
    assert detect_player(enemy, player, maze)
    player['x'] = 4
    assert not detect_player(enemy, player, maze)
    player['x'] = 3
    maze[1][2] = 1
    assert not detect_player(enemy, player, maze)


def test_timing():
    """Move only at interval boundaries, with equivalent split updates."""
    maze, enemy, player = fixture()
    other = dict(enemy)
    update_enemies([enemy], player, maze, 0.49, random.Random(1))
    assert enemy['x'] == 1
    update_enemies([enemy], player, maze, 0.01, random.Random(1))
    assert enemy['x'] == 2
    update_enemies([other], player, maze, 0.5, random.Random(1))
    assert (other['x'], other['state']) == (enemy['x'], enemy['state'])


def test_walkable_steps():
    """Many AI ticks never cross walls or move more than one cell per tick."""
    maze = generate_maze(19, seed=99)
    enemies = create_enemies([(17, 17), (1, 1)], {
        'detection_radius': 3, 'enemy_move_interval': 0.5})
    player = create_player()
    rng = random.Random(15)
    for _ in range(200):
        old = [(enemy['x'], enemy['y']) for enemy in enemies]
        update_enemies(enemies, player, maze, 0.5, rng)
        for before, enemy in zip(old, enemies):
            after = (enemy['x'], enemy['y'])
            assert is_walkable(maze, after)
            assert abs(before[0] - after[0]) + abs(before[1] - after[1]) <= 1


def load_tests(loader, tests, pattern):
    """Register procedural tests."""
    return unittest.TestSuite(unittest.FunctionTestCase(test) for test in (
        test_transitions, test_detection, test_timing, test_walkable_steps))
