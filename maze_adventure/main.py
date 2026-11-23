"""Desktop entry point. Run this file with Python 3 and Pygame installed."""

import argparse
import os
from pathlib import Path

import pygame

from audio import audio_snapshot, create_audio, update_audio
from game import create_game, perform_action, update_game
from render import create_resources, draw_screen, get_buttons


def handle_input(keys):
    """Read held WASD/arrow keys as one cardinal direction."""
    for controls, direction in [((pygame.K_w, pygame.K_UP), (0, -1)),
                                ((pygame.K_s, pygame.K_DOWN), (0, 1)),
                                ((pygame.K_a, pygame.K_LEFT), (-1, 0)),
                                ((pygame.K_d, pygame.K_RIGHT), (1, 0))]:
        if any(keys[key] for key in controls):
            return direction
    return None


def handle_events(game, events):
    """Handle mouse buttons, shortcuts, focus loss and graceful quit."""
    for event in events:
        if event.type == pygame.QUIT:
            perform_action(game, 'quit')
        elif event.type == pygame.WINDOWFOCUSLOST:
            perform_action(game, 'pause')
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                perform_action(game, 'pulse')
            elif event.key == pygame.K_m:
                game['muted'] = not game.get('muted', False)
            elif event.key == pygame.K_ESCAPE:
                if game['state'] == 'PLAYING':
                    perform_action(game, 'pause')
                elif game['state'] == 'PAUSED':
                    perform_action(game, 'resume')
                elif game['state'] in ('INSTRUCTIONS', 'SCORES', 'LEVEL_SELECT'):
                    perform_action(game, 'menu')
            elif event.key == pygame.K_RETURN and game['state'] == 'MENU':
                perform_action(game, 'levels')
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, action, rectangle in get_buttons(game['state']):
                if pygame.Rect(rectangle).collidepoint(event.pos):
                    perform_action(game, action)
                    break


def main():
    """Run a 60 Hz simulation and renderer; optional bounded smoke mode."""
    parser = argparse.ArgumentParser(description='Maze Adventure: Treasure Hunt')
    parser.add_argument('--smoke-test', action='store_true',
                        help='Render briefly using SDL dummy video, then exit.')
    args = parser.parse_args()
    if args.smoke_test:
        os.environ['SDL_VIDEODRIVER'] = 'dummy'
        os.environ['SDL_AUDIODRIVER'] = 'dummy'
    pygame.mixer.pre_init(22050, -16, 2, 512)
    pygame.init()
    try:
        screen = pygame.display.set_mode((1000, 700))
        pygame.display.set_caption('Maze Adventure - Treasure Hunt')
        game = create_game()
        resources = create_resources(Path(__file__).resolve().parent)
        audio = create_audio(Path(__file__).resolve().parent)
        clock = pygame.time.Clock()
        accumulator = 0.0
        frames = 0
        while game['running']:
            elapsed = min(clock.tick(60) / 1000.0, 0.25)
            before = audio_snapshot(game)
            handle_events(game, pygame.event.get())
            direction = handle_input(pygame.key.get_pressed())
            accumulator += elapsed
            while accumulator >= 1 / 60:
                update_game(game, 1 / 60, direction)
                accumulator -= 1 / 60
            update_audio(audio, game, before)
            draw_screen(screen, game, resources)
            pygame.display.flip()
            frames += 1
            if args.smoke_test and frames >= 12:
                game['running'] = False
    finally:
        pygame.quit()


if __name__ == '__main__':
    main()
