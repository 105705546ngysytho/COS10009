"""Display-independent game state, progression and fixed-step simulation."""

from datetime import datetime
from pathlib import Path
import random

from enemy import create_enemies, update_enemies
from maze import generate_maze, place_objects
from player import apply_damage, collect_items, create_player, move_player
from powerups import lantern_pulse, place_powerups, update_powerups
from storage import (load_high_scores, load_levels, load_progress,
                     save_high_scores, save_progress)


def create_game(data_dir=None):
    """Load dependencies and create a menu-state game record."""
    data_dir = Path(data_dir or Path(__file__).resolve().parent / 'data')
    scores, warning = load_high_scores(data_dir / 'high_scores.json')
    completed, progress_warning = load_progress(data_dir / 'progress.json')
    return {'completed': completed, 'state': 'MENU', 'running': True, 'levels': load_levels(
        data_dir / 'levels.json'), 'data_dir': data_dir, 'scores': scores,
        'warning': warning or progress_warning, 'level': 1, 'player': create_player(),
        'submitted': False, 'message': '', 'message_time': 0.0,
        'direction': None, 'move_wait': 0.0, 'entry_score': 0}


def start_level(game, number, seed=None, restart=False):
    """Initialize a configured level; restart rolls score back to its entry."""
    if type(number) is not int or not 1 <= number <= len(game['levels']):
        raise ValueError(f'Level number must be from 1 to {len(game["levels"])}.')
    score = (game['entry_score'] if restart else
             (0 if number == 1 else game['player']['score']))
    config = game['levels'][number - 1]
    maze = generate_maze(config['size'], seed=seed,
                         loop_density=config.get('loop_density', 0.0))
    rng = random.Random(seed)
    exit_cell, treasures, keys, spawns = place_objects(maze, config, rng)
    game.update({'state': 'PLAYING', 'level': number, 'config': config,
                 'maze': maze, 'rng': rng, 'exit': exit_cell,
                 'treasures': treasures, 'keys': keys,
                 'enemies': create_enemies(spawns, config),
                 'player': create_player(score), 'entry_score': score,
                 'elapsed': 0.0, 'remaining': config['time_limit'],
                 'direction': None, 'move_wait': 0.0,
                 'message': 'SPACE: lantern pulse stuns nearby ghosts!',
                 'message_time': 4.0, 'submitted': False,
                 'pulse_cooldown': 0.0, 'pulse_count': 0,
                 'pulse_flash': -10.0, 'powerups_collected': 0})
    game['powerups'] = place_powerups(game)


def record_score(game):
    """Submit a finished attempt once and surface persistence errors in UI."""
    if game['submitted']:
        return
    record = {'score': game['player']['score'], 'level': game['level'],
              'date': datetime.now().astimezone().isoformat(timespec='seconds')}
    try:
        save_high_scores(game['data_dir'] / 'high_scores.json',
                         game['scores'] + [record])
        game['scores'], game['warning'] = load_high_scores(
            game['data_dir'] / 'high_scores.json')
        game['submitted'] = True
    except OSError as error:
        game['warning'] = f'Could not save score: {error}'


def check_win_condition(game):
    """Require both objective types and the player's presence at the exit."""
    return (not game['treasures'] and not game['keys']
            and (game['player']['x'], game['player']['y']) == game['exit'])


def update_game(game, elapsed, direction=None):
    """Advance active play; pause freezes every gameplay timer."""
    if game['state'] != 'PLAYING' or elapsed <= 0:
        return
    player = game['player']
    game['elapsed'] += elapsed
    game['message_time'] = max(0, game['message_time'] - elapsed)
    player['invulnerable'] = max(0, player['invulnerable'] - elapsed)
    if game['remaining'] is not None:
        game['remaining'] = max(0, game['remaining'] - elapsed)
        if game['remaining'] <= 0:
            game['message'] = 'The dungeon clock ran out.'
            game['state'] = 'GAME_OVER'
            record_score(game)
            return
    game['move_wait'] = max(0, game['move_wait'] - elapsed)
    if direction != game['direction']:
        game['move_wait'] = 0.0
        game['direction'] = direction
    if direction is not None and game['move_wait'] <= 1e-9:
        move_player(player, game['maze'], direction)
        game['move_wait'] = 0.07 if player.get('speed_time', 0) > 0 else 0.11
    collect_items(player, game['treasures'], game['keys'])
    update_powerups(game, elapsed)
    # Check before and after AI movement, including walking into an enemy.
    for enemy in game['enemies']:
        if (enemy.get('stun_time', 0) <= 0
                and (enemy['x'], enemy['y']) == (player['x'], player['y'])):
            apply_damage(player)
    update_enemies(game['enemies'], player, game['maze'], elapsed, game['rng'])
    if player['health'] <= 0:
        game['message'] = 'The dungeon guardians caught you.'
        game['state'] = 'GAME_OVER'
        record_score(game)
    elif check_win_condition(game):
        if game['level'] == game['completed'] + 1:
            game['completed'] = game['level']
            try:
                save_progress(game['data_dir'] / 'progress.json', game['completed'])
            except OSError as error:
                game['warning'] = f'Could not save progress: {error}'
        game['bonus'] = 500 + player['health'] * 100
        player['score'] += game['bonus']
        game['state'] = ('VICTORY' if game['level'] == len(game['levels'])
                         else 'LEVEL_COMPLETE')
        if game['state'] == 'VICTORY':
            record_score(game)
    elif (player['x'], player['y']) == game['exit']:
        game['message'] = 'Collect every treasure and key to open the exit.'
        game['message_time'] = 2.0


def perform_action(game, action):
    """Dispatch menu actions through one shared, procedural state system."""
    if action == 'levels':
        if game['state'] in ('PLAYING', 'PAUSED', 'LEVEL_COMPLETE',
                             'GAME_OVER', 'VICTORY'):
            record_score(game)
        game['state'] = 'LEVEL_SELECT'
    elif action.startswith('stage:') and game['state'] == 'LEVEL_SELECT':
        number = int(action.split(':', 1)[1])
        if 1 <= number <= min(len(game['levels']), game['completed'] + 1):
            game['player'] = create_player()
            start_level(game, number)
    elif action == 'pulse':
        lantern_pulse(game)
    elif action == 'start':
        start_level(game, 1)
    elif action == 'restart':
        start_level(game, game['level'], restart=True)
    elif action == 'next' and game['state'] == 'LEVEL_COMPLETE':
        start_level(game, game['level'] + 1)
    elif action == 'resume':
        game['state'] = 'PLAYING'
    elif action == 'pause' and game['state'] == 'PLAYING':
        game['state'] = 'PAUSED'
    elif action in ('menu', 'quit'):
        if game['state'] in ('PLAYING', 'PAUSED', 'LEVEL_COMPLETE',
                             'GAME_OVER', 'VICTORY'):
            record_score(game)
        game['state'] = 'MENU'
        if action == 'quit':
            game['running'] = False
    elif action in ('instructions', 'scores'):
        game['state'] = action.upper()
