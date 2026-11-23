"""Headless rendering, real event dispatch and screen layout smoke checks."""

import os
from pathlib import Path
import tempfile
import unittest

from test_levels import prepare_game


def test_screens_and_controls():
    """Render every screen/level and exercise actual mouse and keyboard events."""
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    import pygame
    from game import start_level
    from main import handle_events, handle_input
    from render import create_resources, draw_screen, get_buttons

    pygame.init()
    try:
        screen = pygame.display.set_mode((1000, 700))
        resources = create_resources(Path(__file__).resolve().parents[1])
        with tempfile.TemporaryDirectory() as directory:
            game = prepare_game(directory)
            for level in range(1, 6):
                start_level(game, level, seed=21)
                draw_screen(screen, game, resources)
                size = resources['tile_size'] * game['config']['size']
                assert size <= 534
            game['bonus'] = 800
            for state in ('MENU', 'INSTRUCTIONS', 'SCORES', 'PLAYING', 'PAUSED',
                          'GAME_OVER', 'LEVEL_COMPLETE', 'VICTORY'):
                game['state'] = state
                draw_screen(screen, game, resources)
                for _, _, rectangle in get_buttons(state):
                    assert screen.get_rect().contains(pygame.Rect(rectangle))
            game['state'] = 'MENU'
            handle_events(game, [pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                                   button=1, pos=(500, 350))])
            assert game['state'] == 'PLAYING' and game['level'] == 1
            handle_events(game, [pygame.event.Event(pygame.KEYDOWN,
                                                   key=pygame.K_ESCAPE)])
            assert game['state'] == 'PAUSED'
            handle_events(game, [pygame.event.Event(pygame.KEYDOWN,
                                                   key=pygame.K_ESCAPE)])
            assert game['state'] == 'PLAYING'
            handle_events(game, [pygame.event.Event(pygame.WINDOWFOCUSLOST)])
            assert game['state'] == 'PAUSED'
            from collections import defaultdict
            for key, expected in ((pygame.K_w, (0, -1)), (pygame.K_UP, (0, -1)),
                                  (pygame.K_s, (0, 1)), (pygame.K_DOWN, (0, 1)),
                                  (pygame.K_a, (-1, 0)), (pygame.K_LEFT, (-1, 0)),
                                  (pygame.K_d, (1, 0)), (pygame.K_RIGHT, (1, 0))):
                keys = defaultdict(bool, {key: True})
                assert handle_input(keys) == expected
            handle_events(game, [pygame.event.Event(pygame.QUIT)])
            assert not game['running']
    finally:
        pygame.quit()


def load_tests(loader, tests, pattern):
    """Register a standalone GUI test without a custom class."""
    return unittest.TestSuite([unittest.FunctionTestCase(test_screens_and_controls)])
