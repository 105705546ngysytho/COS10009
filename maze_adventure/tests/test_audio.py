"""Validate audio event dispatch and actual WAV decoding without speakers."""

import os
from pathlib import Path
import tempfile
import unittest

from audio import audio_snapshot, create_audio, sound_events, update_audio
from test_levels import prepare_game
from game import start_level


def test_audio_events():
    """Effects follow changes, not repeated frames or completion score bonuses."""
    with tempfile.TemporaryDirectory() as directory:
        game = prepare_game(directory)
        start_level(game, 1, seed=2)
        before = audio_snapshot(game)
        game['player']['treasures'] += 1
        game['player']['keys'] += 1
        game['player']['health'] -= 1
        after = audio_snapshot(game)
        assert sound_events(before, after) == ['coin', 'key', 'hurt']
        assert sound_events(after, after) == []
        game['state'] = 'LEVEL_COMPLETE'
        assert sound_events(after, audio_snapshot(game)) == ['win']
        game['state'] = 'GAME_OVER'
        assert sound_events(after, audio_snapshot(game)) == ['lose']


def test_audio_assets_and_mute():
    """Decode real assets, loop music, toggle mute and tolerate missing files."""
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    import pygame
    from main import handle_events

    pygame.mixer.init()
    try:
        root = Path(__file__).resolve().parents[1]
        audio = create_audio(root)
        assert audio['available'] and len(audio['sounds']) == 12
        assert audio['music'].get_busy()
        assert all(sound.get_length() > 0 for sound in audio['sounds'].values())
        with tempfile.TemporaryDirectory() as directory:
            game = prepare_game(directory)
            before = audio_snapshot(game)
            handle_events(game, [pygame.event.Event(pygame.KEYDOWN,
                                                    key=pygame.K_m)])
            update_audio(audio, game, before)
            assert game['muted'] and audio['muted']
            handle_events(game, [pygame.event.Event(pygame.KEYDOWN,
                                                    key=pygame.K_m)])
            update_audio(audio, game, before)
            assert not audio['muted']
            empty = create_audio(Path(directory))
            assert not empty['sounds']
            update_audio(empty, game, before)
    finally:
        pygame.mixer.quit()


def load_tests(loader, tests, pattern):
    """Register procedural audio tests."""
    return unittest.TestSuite(unittest.FunctionTestCase(test) for test in (
        test_audio_events, test_audio_assets_and_mute))
