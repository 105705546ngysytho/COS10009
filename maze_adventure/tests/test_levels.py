"""Configuration, complete progression, storage and timing integration."""

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from game import (check_win_condition, create_game, perform_action,
                  start_level, update_game)
from pathfinding import bfs
from storage import (load_high_scores, load_levels, save_high_scores,
                     sort_high_scores)


def prepare_game(directory):
    """Isolate all persistence from the real player's leaderboard."""
    shutil.copy(Path(__file__).resolve().parents[1] / 'data/levels.json',
                Path(directory) / 'levels.json')
    return create_game(directory)


def test_configuration():
    """The five levels match the requested progression and timer."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        levels = game['levels']
        assert [c['size'] for c in levels] == [11, 15, 19, 25, 31]
        assert [c['enemies'] for c in levels] == [2, 4, 6, 9, 12]
        assert [c['treasures'] for c in levels] == [3, 4, 5, 6, 8]
        assert [c['keys'] for c in levels] == [0, 0, 1, 1, 2]
        assert [c['detection_radius'] for c in levels] == [3, 4, 5, 6, 7]
        assert [c['enemy_move_interval'] for c in levels] == [.65, .58, .52, .46, .4]
        assert [c['time_limit'] for c in levels] == [None] * 4 + [180]
        for number in (0, 6, -1, '1'):
            with unittest.TestCase().assertRaises(ValueError):
                start_level(game, number)
        for bad_json in ('', '{}', '[{}]', 'not json'):
            path = Path(directory) / 'invalid.json'
            path.write_text(bad_json)
            with unittest.TestCase().assertRaises(ValueError):
                load_levels(path)


def test_win_and_restart():
    """Exit stays locked until both objectives; restart restores entry score."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        start_level(game, 3, seed=8)
        game['player']['x'], game['player']['y'] = game['exit']
        assert not check_win_condition(game)
        update_game(game, 1 / 60)
        assert game['message_time'] > 0 and game['state'] == 'PLAYING'
        game['treasures'].clear()
        assert not check_win_condition(game)
        game['keys'].clear()
        update_game(game, 1 / 60)
        assert game['state'] == 'LEVEL_COMPLETE'
        score = game['player']['score']
        update_game(game, 1)
        assert game['player']['score'] == score
        perform_action(game, 'next')
        assert game['level'] == 4 and game['entry_score'] == score
        game['player']['score'] += 100
        game['player']['health'] = 1
        perform_action(game, 'restart')
        assert game['player']['score'] == score and game['player']['health'] == 3
        assert len(game['treasures']) == 6


def test_pause_expiry_and_damage():
    """Pause freezes clock, AI and immunity; expiry and zero HP end play."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        start_level(game, 5, seed=5)
        game['player']['invulnerable'] = 1
        perform_action(game, 'pause')
        update_game(game, 20, (1, 0))
        assert game['remaining'] == 180
        assert game['player']['invulnerable'] == 1
        assert all(enemy['elapsed'] == 0 for enemy in game['enemies'])
        perform_action(game, 'resume')
        game['remaining'] = .01
        update_game(game, .02)
        assert game['state'] == 'GAME_OVER' and game['remaining'] == 0
        perform_action(game, 'restart')
        game['player']['health'] = 1
        for enemy in game['enemies']:
            enemy['x'], enemy['y'] = (1, 1)
        update_game(game, 1 / 60)
        assert game['state'] == 'GAME_OVER' and game['player']['health'] == 0


def test_full_campaign_routes():
    """Walk BFS routes through all five levels (AI disabled for objective QA)."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        start_level(game, 1, seed=42)
        for number in range(1, 6):
            game['enemies'] = []
            targets = list(game['treasures']) + list(game['keys']) + [game['exit']]
            for target in targets:
                player = game['player']
                path = bfs(game['maze'], (player['x'], player['y']), target)
                for before, after in zip(path, path[1:]):
                    direction = (after[0] - before[0], after[1] - before[1])
                    # An exact movement interval per route step, real collection.
                    update_game(game, .11, direction)
            assert game['state'] == ('VICTORY' if number == 5 else 'LEVEL_COMPLETE')
            assert not game['treasures'] and not game['keys']
            if number < 5:
                perform_action(game, 'next')
        assert game['player']['score'] == 6600
        assert game['submitted']
        perform_action(game, 'start')
        assert game['level'] == 1 and game['player']['score'] == 0


def test_scores_and_storage():
    """Sort stably, round-trip JSON, cap records, and handle invalid files."""
    records = [{'score': value, 'level': 1, 'date': str(index)}
               for index, value in enumerate([5, 9, 9, 1])]
    ordered = sort_high_scores(records)
    assert [row['score'] for row in ordered] == [9, 9, 5, 1]
    assert [row['date'] for row in ordered[:2]] == ['1', '2']
    assert records[0]['score'] == 5
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'scores.json'
        assert load_high_scores(path) == ([], '')
        save_high_scores(path, records)
        assert load_high_scores(path) == (ordered, '')
        save_high_scores(path, records * 5)
        assert len(load_high_scores(path)[0]) == 10
        for invalid in ('', 'bad', '{}', '[{"score": -1}]'):
            path.write_text(invalid)
            data, warning = load_high_scores(path)
            assert data == [] and warning
        game = prepare_game(directory)
        start_level(game, 1, seed=0)
        game['data_dir'] = Path(directory) / 'missing'
        perform_action(game, 'menu')
        assert 'Could not save' in game['warning']


def load_tests(loader, tests, pattern):
    """Register procedural tests."""
    return unittest.TestSuite(unittest.FunctionTestCase(test) for test in (
        test_configuration, test_win_and_restart, test_pause_expiry_and_damage,
        test_full_campaign_routes, test_scores_and_storage))
