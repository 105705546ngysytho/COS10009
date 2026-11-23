"""Procedural player movement, collectibles and damage rules."""

from maze import is_walkable


def create_player(score=0):
    """Create a fresh player record at the protected starting cell."""
    return {'x': 1, 'y': 1, 'health': 3, 'score': score,
            'keys': 0, 'treasures': 0, 'invulnerable': 0.0,
            'shield_time': 0.0, 'speed_time': 0.0}


def move_player(player, maze, direction):
    """Move exactly one orthogonal tile if it is walkable."""
    if direction not in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        return False
    target = (player['x'] + direction[0], player['y'] + direction[1])
    if not is_walkable(maze, target):
        return False
    player['x'], player['y'] = target
    return True


def collect_items(player, treasures, keys):
    """Remove collected objects and update counts and score once."""
    position = (player['x'], player['y'])
    if position in treasures:
        treasures.remove(position)
        player['treasures'] += 1
        player['score'] += 100
    if position in keys:
        keys.remove(position)
        player['keys'] += 1


def apply_damage(player):
    """Apply one hit with 1.5 seconds of immunity; report whether it landed."""
    if (player['invulnerable'] > 0 or player['health'] <= 0
            or player.get('shield_time', 0) > 0):
        return False
    player['health'] -= 1
    player['invulnerable'] = 1.5
    return True
