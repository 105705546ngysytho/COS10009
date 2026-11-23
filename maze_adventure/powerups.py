"""Optional pickups and a corridor-limited lantern pulse for escape tactics."""

from pathfinding import bfs


def place_powerups(game):
    """Scatter optional buffs without overlapping actors or required objectives."""
    occupied = (game['treasures'] | game['keys'] | {game['exit'], (1, 1)}
                | {(enemy['x'], enemy['y']) for enemy in game['enemies']})
    cells = [(x, y) for y, row in enumerate(game['maze'])
             for x, value in enumerate(row) if value == 0 and (x, y) not in occupied]
    game['rng'].shuffle(cells)
    kinds = ['shield', 'speed', 'heal'] * (1 + game['config']['map'] // 3)
    return dict(zip(cells, kinds))


def update_powerups(game, elapsed):
    """Tick active effects, then consume a pickup at the current player cell."""
    player = game['player']
    for key in ('shield_time', 'speed_time'):
        player[key] = max(0.0, player.get(key, 0.0) - elapsed)
    game['pulse_cooldown'] = max(0.0, game.get('pulse_cooldown', 0.0) - elapsed)
    kind = game.get('powerups', {}).pop((player['x'], player['y']), None)
    if kind is None:
        return
    if kind == 'shield':
        player['shield_time'] = 6.0
        message = 'SHIELD! 6 seconds of protection.'
    elif kind == 'speed':
        player['speed_time'] = 5.0
        message = 'SWIFT BOOTS! 5 seconds of speed.'
    else:
        player['health'] = min(3, player['health'] + 1)
        message = 'HEALING! +1 heart.'
    game['powerups_collected'] += 1
    game['message'], game['message_time'] = message, 2.0


def lantern_pulse(game):
    """Stun ghosts within five corridor steps; eight-second shared cooldown."""
    if game['state'] != 'PLAYING' or game.get('pulse_cooldown', 0) > 0:
        return False
    player = game['player']
    position = (player['x'], player['y'])
    count = 0
    for enemy in game['enemies']:
        path = bfs(game['maze'], position, (enemy['x'], enemy['y']))
        if path and len(path) - 1 <= 5:
            enemy['stun_time'] = 3.0
            enemy['elapsed'] = 0.0
            count += 1
    game['pulse_cooldown'] = 8.0
    game['pulse_count'] += 1
    game['pulse_flash'] = game['elapsed']
    game['message'] = f'LANTERN PULSE! {count} ghosts stunned for 3 seconds.'
    game['message_time'] = 2.0
    return True
