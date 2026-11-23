"""Integration checks for survival pickups, pulse and ghost variants."""

import random
import tempfile
import unittest

from enemy import create_enemies, update_enemies
from game import perform_action, start_level, update_game
from player import apply_damage
from powerups import lantern_pulse, update_powerups
from test_levels import prepare_game


def test_pickups_and_restart():
    """Placement is distinct; buffs expire, healing caps, restart resets."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        for level in range(1, 6):
            start_level(game, level, seed=7)
            forbidden = game['treasures'] | game['keys'] | {game['exit'], (1, 1)}
            forbidden |= {(e['x'], e['y']) for e in game['enemies']}
            assert not set(game['powerups']) & forbidden
            assert len(game['powerups']) == 3 * (1 + level // 3)
        player = game['player']
        for kind in ('shield', 'speed', 'heal'):
            game['powerups'] = {(1, 1): kind}
            update_powerups(game, .01)
            assert not game['powerups']
        assert player['shield_time'] > 0 and not apply_damage(player)
        assert player['speed_time'] > 0 and player['health'] == 3
        update_powerups(game, 7)
        assert player['shield_time'] == player['speed_time'] == 0
        assert apply_damage(player) and player['health'] == 2
        game['powerups'] = {(1, 1): 'heal'}
        update_powerups(game, .01)
        assert player['health'] == 3
        perform_action(game, 'restart')
        assert game['player']['shield_time'] == game['pulse_cooldown'] == 0
        assert game['powerups_collected'] == 0


def test_pulse_range_cooldown_and_pause():
    """Pulse cannot cross walls, be spammed, or activate/tick while paused."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        start_level(game, 1, seed=0)
        game['maze'] = [[1] * 10, [1] + [0] * 8 + [1], [1] * 10]
        game['enemies'] = create_enemies([(3, 1), (8, 1)], game['config'])
        assert lantern_pulse(game)
        assert game['enemies'][0]['stun_time'] == 3
        assert game['enemies'][1]['stun_time'] == 0
        assert not lantern_pulse(game)
        perform_action(game, 'pause')
        update_game(game, 10)
        assert game['pulse_cooldown'] == 8
        assert game['enemies'][0]['stun_time'] == 3
        game['pulse_cooldown'] = 0
        assert not lantern_pulse(game)
        perform_action(game, 'resume')
        game['maze'][1][2] = 1
        game['enemies'][0]['stun_time'] = 0
        assert lantern_pulse(game)
        assert game['enemies'][0]['stun_time'] == 0


def test_stun_timing_and_variants():
    """Types differ in speed; stun freezes movement without delayed catch-up."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        start_level(game, 3, seed=4)
        enemies = game['enemies']
        assert {e['kind'] for e in enemies} == {'ghost', 'hunter', 'wraith'}
        assert enemies[1]['move_interval'] < enemies[0]['move_interval']
        assert enemies[2]['move_interval'] > enemies[0]['move_interval']
        enemy = enemies[0]
        before = (enemy['x'], enemy['y'])
        enemy['stun_time'] = 3
        update_enemies([enemy], game['player'], game['maze'], 2, random.Random(1))
        assert (enemy['x'], enemy['y']) == before and enemy['elapsed'] == 0
        update_enemies([enemy], game['player'], game['maze'], 1, random.Random(1))
        assert enemy['stun_time'] == 0 and enemy['elapsed'] == 0
        update_enemies([enemy], game['player'], game['maze'],
                       enemy['move_interval'], random.Random(1))
        assert (enemy['x'], enemy['y']) != before


def test_speed_and_stunned_contact():
    """Boost accelerates movement; stunned overlapping ghosts do not damage."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        start_level(game, 1, seed=0)
        game['maze'] = [[1] * 9, [1] + [0] * 7 + [1], [1] * 9]
        game['enemies'] = create_enemies([(1, 1)], game['config'])
        game['powerups'] = {}
        lantern_pulse(game)
        update_game(game, .01)
        assert game['player']['health'] == 3
        game['enemies'] = []
        game['player']['speed_time'] = 5
        update_game(game, .01, (1, 0))
        update_game(game, .07, (1, 0))
        assert game['player']['x'] == 3
        game['player']['speed_time'] = 0
        game['move_wait'] = .11
        update_game(game, .07, (1, 0))
        assert game['player']['x'] == 3


def load_tests(loader, tests, pattern):
    """Register procedural tests."""
    return unittest.TestSuite(unittest.FunctionTestCase(test) for test in (
        test_pickups_and_restart, test_pulse_range_cooldown_and_pause,
        test_stun_timing_and_variants, test_speed_and_stunned_contact))
