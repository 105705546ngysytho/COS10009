"""Dictionary-based finite state machines with interval-driven movement."""

from collections import deque

from maze import get_neighbors
from pathfinding import astar


def create_enemies(spawns, config):
    """Create independent enemy records with home positions and timers."""
    return [{'x': x, 'y': y, 'home': (x, y), 'state': 'PATROL',
             'detection_radius': config['detection_radius'],
             'move_interval': config['enemy_move_interval'] * (1.0, .8, 1.2)[index % 3],
             'kind': ('ghost', 'hunter', 'wraith')[index % 3],
             'stun_time': 0.0,
             'elapsed': 0.0, 'search_time': 0.0,
             'last_known_position': None, 'previous': None,
             'path': [], 'target': None} for index, (x, y) in enumerate(spawns)]


def detect_player(enemy, player, maze):
    """Use radius-limited BFS distance so walls block detection."""
    start = (enemy['x'], enemy['y'])
    target = (player['x'], player['y'])
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        cell, distance = queue.popleft()
        if cell == target:
            return True
        if distance < enemy['detection_radius']:
            for neighbor in get_neighbors(maze, cell):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, distance + 1))
    return False


def update_enemy_state(enemy, player, maze, elapsed):
    """Apply detection, lost-target, search-timeout and home transitions."""
    position = (enemy['x'], enemy['y'])
    if detect_player(enemy, player, maze):
        enemy['state'] = 'CHASE'
        enemy['last_known_position'] = (player['x'], player['y'])
        enemy['search_time'] = 0.0
    elif enemy['state'] == 'CHASE':
        enemy['state'] = 'SEARCH'
        enemy['search_time'] = 0.0
    elif enemy['state'] == 'SEARCH':
        enemy['search_time'] += elapsed
        if enemy['search_time'] >= 3.0:
            enemy['state'] = 'RETURN'
    elif enemy['state'] == 'RETURN' and position == enemy['home']:
        enemy['state'] = 'PATROL'


def move_enemy(enemy, maze, rng):
    """Patrol locally or follow a cached path to the current FSM target."""
    position = (enemy['x'], enemy['y'])
    if enemy['state'] == 'PATROL':
        options = get_neighbors(maze, position)
        forward = [cell for cell in options if cell != enemy['previous']]
        destination = rng.choice(forward or options) if options else position
        enemy['path'] = []
        enemy['target'] = None
    else:
        target = (enemy['home'] if enemy['state'] == 'RETURN'
                  else enemy['last_known_position'])
        if (target != enemy['target'] or not enemy['path']
                or enemy['path'][0] != position):
            enemy['path'] = astar(maze, position, target)
            enemy['target'] = target
        destination = position
        if len(enemy['path']) > 1:
            enemy['path'].pop(0)
            destination = enemy['path'][0]
    enemy['previous'] = position
    enemy['x'], enemy['y'] = destination


def update_enemies(enemies, player, maze, elapsed, rng):
    """Advance AI at configured movement ticks, independent of drawing FPS."""
    from player import apply_damage

    for enemy in enemies:
        frozen = min(elapsed, enemy.get('stun_time', 0.0))
        enemy['stun_time'] = max(0.0, enemy.get('stun_time', 0.0) - elapsed)
        enemy['elapsed'] += elapsed - frozen
        while enemy['elapsed'] + 1e-9 >= enemy['move_interval']:
            enemy['elapsed'] -= enemy['move_interval']
            update_enemy_state(enemy, player, maze, enemy['move_interval'])
            move_enemy(enemy, maze, rng)
            if (enemy.get('stun_time', 0) <= 0
                    and (enemy['x'], enemy['y']) == (player['x'], player['y'])):
                apply_damage(player)
