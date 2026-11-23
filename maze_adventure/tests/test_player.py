"""Movement, collection and damage tests independent of Pygame."""

import unittest
from player import apply_damage, collect_items, create_player, move_player


def test_movement():
    """Walkable neighbors work; walls, bounds and diagonal jumps do not."""
    player = create_player()
    maze = [[1, 1, 1, 1], [1, 0, 0, 1], [1, 1, 1, 1]]
    assert move_player(player, maze, (1, 0))
    assert (player['x'], player['y']) == (2, 1)
    for direction in ((1, 0), (0, 1), (0, -1), (2, 0), (1, 1)):
        assert not move_player(player, maze, direction)
    player['x'], player['y'] = 0, 0
    assert not move_player(player, [[0]], (-1, 0))
    assert not move_player(player, [[0]], (0, -1))


def test_collection():
    """Each treasure scores exactly once and keys update separately."""
    player = create_player()
    treasures, keys = {(1, 1)}, {(2, 1)}
    collect_items(player, treasures, keys)
    collect_items(player, treasures, keys)
    assert player['score'] == 100 and player['treasures'] == 1
    assert not treasures and player['keys'] == 0
    player['x'] = 2
    collect_items(player, treasures, keys)
    assert not keys and player['keys'] == 1


def test_damage():
    """Overlapping hits cannot drain all health in one instant."""
    player = create_player()
    assert apply_damage(player) and player['health'] == 2
    assert not apply_damage(player) and player['health'] == 2
    for expected in (1, 0):
        player['invulnerable'] = 0
        assert apply_damage(player) and player['health'] == expected
    player['invulnerable'] = 0
    assert not apply_damage(player)


def load_tests(loader, tests, pattern):
    """Register procedural tests."""
    return unittest.TestSuite(unittest.FunctionTestCase(test) for test in (
        test_movement, test_collection, test_damage))
