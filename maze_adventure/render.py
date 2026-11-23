"""Asset-free dungeon artwork and screen rendering with optional menu art."""

import math
import pygame

from dungeon_art import (ghost_tile, guardian_tile, portal_tile, powerup_tile,
                         stone_tile, treasure_tile)


def create_resources(root):
    """Create fonts and cached pixel tiles; load optional background once."""
    resources = {'fonts': {size: pygame.font.SysFont('georgia' if size >= 26 else 'verdana',
                                                       size, bold=True)
                           for size in (16, 18, 22, 26, 34, 46)},
                 'tiles': {}, 'background': None, 'effects': [],
                 'last_visual': None}
    for kind in ('wall', 'floor', 'player', 'enemy', 'coin', 'key', 'exit'):
        resources['tiles'][kind] = make_tile(kind)
    resources['tiles'].update({'enemy': guardian_tile(), 'exit': portal_tile(),
                               'coin': treasure_tile()})
    for variant in range(3):
        resources['tiles'][f'wall{variant}'] = stone_tile(True, variant)
        resources['tiles'][f'floor{variant}'] = stone_tile(False, variant)
    for kind in ('ghost', 'hunter', 'wraith'):
        resources['tiles'][kind] = ghost_tile(kind)
    for kind in ('shield', 'speed', 'heal'):
        resources['tiles'][kind] = powerup_tile(kind)
    hero_path = root / 'assets' / 'images' / 'ember.png'
    if hero_path.exists():
        try:
            hero = pygame.image.load(str(hero_path)).convert_alpha()
            hero = hero.subsurface(hero.get_bounding_rect()).copy()
            portrait = pygame.Surface((160, 160), pygame.SRCALPHA)
            fitted = pygame.transform.smoothscale(
                hero, (int(144 * hero.get_width() / hero.get_height()), 144))
            portrait.blit(fitted, fitted.get_rect(midbottom=(80, 156)))
            resources['portrait'] = portrait
            resources['tiles']['player'] = pygame.transform.smoothscale(
                portrait, (32, 32))
        except (pygame.error, OSError, ValueError) as error:
            print(f'Optional character art unavailable: {error}')
    path = root / 'assets' / 'images' / 'menu_background.png'
    if path.exists():
        try:
            resources['background'] = pygame.transform.smoothscale(
                pygame.image.load(str(path)).convert(), (1000, 700))
        except (pygame.error, OSError) as error:
            print(f'Optional menu art unavailable: {error}')
    return resources


def make_tile(kind):
    """Draw an original 32px dungeon tile or character using pixel shapes."""
    tile = pygame.Surface((32, 32), pygame.SRCALPHA)
    if kind in ('wall', 'floor'):
        tile.fill((28, 32, 44) if kind == 'floor' else (27, 30, 49))
        for row in range(2):
            for column in range(2):
                x, y = column * 16, row * 15
                color = (88 + row * 8, 91 + column * 6, 119)
                if kind == 'floor':
                    color = (32 + row * 3, 36 + column * 3, 47)
                pygame.draw.rect(tile, color, (x + 1, y + 1, 14, 13))
                if kind == 'wall':
                    pygame.draw.line(tile, (136, 139, 160), (x + 2, y + 1),
                                     (x + 13, y + 1), 2)
                    pygame.draw.rect(tile, (65, 71, 79), (x + 3, y + 8, 3, 2))
        if kind == 'wall':
            pygame.draw.rect(tile, (25, 25, 42), (0, 27, 32, 5))
    elif kind == 'coin':
        pygame.draw.circle(tile, (122, 64, 16), (16, 18), 11)
        pygame.draw.circle(tile, (255, 187, 40), (16, 15), 10)
        pygame.draw.circle(tile, (255, 232, 111), (16, 15), 8, 2)
        pygame.draw.line(tile, (255, 241, 146), (15, 10), (15, 20), 3)
    elif kind == 'key':
        pygame.draw.line(tile, (147, 80, 21), (9, 27), (23, 12), 6)
        pygame.draw.line(tile, (255, 202, 64), (8, 25), (22, 11), 4)
        pygame.draw.circle(tile, (255, 211, 75), (23, 9), 7, 3)
        pygame.draw.line(tile, (255, 211, 75), (10, 22), (15, 27), 3)
    elif kind == 'exit':
        pygame.draw.rect(tile, (137, 150, 140), (3, 13, 26, 18))
        pygame.draw.circle(tile, (137, 150, 140), (16, 14), 13)
        pygame.draw.rect(tile, (22, 78, 47), (7, 13, 18, 18))
        pygame.draw.circle(tile, (22, 78, 47), (16, 14), 9)
        pygame.draw.polygon(tile, (128, 255, 143),
                            [(16, 11), (23, 19), (19, 19), (19, 27),
                             (13, 27), (13, 19), (9, 19)])
    else:
        pygame.draw.ellipse(tile, (17, 18, 28), (3, 26, 26, 6))
        if kind == 'enemy':
            pygame.draw.polygon(tile, (37, 16, 56),
                                [(3, 28), (5, 12), (16, 2), (27, 12), (30, 28)])
            pygame.draw.polygon(tile, (111, 62, 150),
                                [(5, 23), (8, 12), (16, 4), (25, 12), (27, 23)])
            pygame.draw.ellipse(tile, (19, 18, 33), (7, 12, 19, 12))
            pygame.draw.rect(tile, (255, 236, 73), (10, 16, 4, 3))
            pygame.draw.rect(tile, (255, 236, 73), (20, 16, 4, 3))
        else:
            pygame.draw.polygon(tile, (172, 36, 56),
                                [(7, 17), (23, 17), (28, 28), (4, 27)])
            pygame.draw.rect(tile, (44, 111, 152), (10, 19, 13, 9))
            pygame.draw.rect(tile, (243, 185, 126), (9, 7, 16, 13))
            pygame.draw.polygon(tile, (104, 56, 31),
                                [(5, 10), (8, 4), (12, 6), (15, 1), (20, 5),
                                 (27, 3), (26, 13), (20, 9), (16, 12), (13, 8)])
            pygame.draw.rect(tile, (27, 28, 38), (20, 12, 3, 4))
            pygame.draw.rect(tile, (25, 29, 44), (9, 27, 6, 4))
            pygame.draw.rect(tile, (25, 29, 44), (20, 27, 6, 4))
            pygame.draw.line(tile, (223, 230, 233), (25, 23), (30, 14), 3)
    return tile


def text(screen, resources, content, position, size=18,
         color=(239, 232, 217), center=False):
    """Draw readable text at a top-left position or centered position."""
    image = resources['fonts'][size].render(str(content), True, color)
    rectangle = image.get_rect(center=position) if center else image.get_rect(
        topleft=position)
    screen.blit(image, rectangle)


def panel(screen, rectangle, fill=(24, 25, 43), border=(179, 126, 65)):
    """Draw an inset panel with layered bronze edging and corner rivets."""
    rect = pygame.Rect(rectangle)
    pygame.draw.rect(screen, (9, 12, 23), rect.move(0, 4), border_radius=7)
    pygame.draw.rect(screen, border, rect, border_radius=6)
    pygame.draw.rect(screen, (81, 55, 42), rect.inflate(-4, -4), 2, border_radius=4)
    pygame.draw.rect(screen, fill, rect.inflate(-10, -10), border_radius=3)
    if rect.height > 50:
        pygame.draw.line(screen, tuple(min(255, c + 15) for c in fill),
                         (rect.left + 10, rect.top + 9),
                         (rect.right - 11, rect.top + 9), 2)
    for x in (rect.left + 11, rect.right - 12):
        pygame.draw.line(screen, (208, 158, 88),
                         (x, rect.top + 10), (x, rect.top + 20), 1)
    for x in (rect.left + 5, rect.right - 6):
        for y in (rect.top + 5, rect.bottom - 6):
            pygame.draw.circle(screen, (239, 194, 115), (x, y), 2)


def draw_torch(screen, x, y, phase):
    """Draw a flickering torch without affecting simulation state."""
    glow = pygame.Surface((100, 110), pygame.SRCALPHA)
    for radius in range(45, 5, -5):
        pygame.draw.circle(glow, (255, 139, 25, 3 + (45 - radius) // 3),
                           (50, 48), radius)
    screen.blit(glow, (x - 50, y - 50))
    pygame.draw.rect(screen, (105, 65, 39), (x - 4, y + 8, 8, 27))
    shift = int(math.sin(phase + x) * 4)
    pygame.draw.polygon(screen, (255, 124, 29),
                        [(x - 9, y + 9), (x - 10, y - 4),
                         (x + shift, y - 25), (x + 9, y), (x + 7, y + 10)])
    pygame.draw.polygon(screen, (255, 232, 116),
                        [(x - 5, y + 8), (x, y - 12), (x + 5, y + 8)])


def get_buttons(state):
    """Return label/action/rectangle records shared by drawing and input."""
    choices = {
        'MENU': [('Choose Level', 'levels'), ('Instructions', 'instructions'),
                 ('High Scores', 'scores'), ('Quit Game', 'quit')],
        'PAUSED': [('Resume', 'resume'), ('Restart Level', 'restart'),
                   ('Main Menu', 'menu')],
        'GAME_OVER': [('Restart Level', 'restart'), ('Choose Level', 'levels'),
                      ('Main Menu', 'menu')],
        'LEVEL_COMPLETE': [('Next Level', 'next'), ('Choose Level', 'levels'),
                           ('Main Menu', 'menu')],
        'VICTORY': [('Play Again', 'start'), ('Choose Level', 'levels'),
                    ('Main Menu', 'menu')],
        'INSTRUCTIONS': [('Back', 'menu')], 'SCORES': [('Back', 'menu')]}
    if state == 'LEVEL_SELECT':
        stages = [(str(stage + 1), f'stage:{world * 10 + stage + 1}',
                   (318 + stage * 60, 170 + world * 84, 53, 48))
                  for world in range(5) for stage in range(10)]
        return stages + [('Back', 'menu', (395, 635, 210, 44))]
    if state == 'PLAYING':
        return [('II', 'pause', (927, 20, 47, 43))]
    first_y = 328 if state == 'MENU' else 430
    if state in ('INSTRUCTIONS', 'SCORES'):
        first_y = 594
    return [(label, action, (355, first_y + index * 57, 290, 47))
            for index, (label, action) in enumerate(choices.get(state, []))]


def draw_buttons(screen, game, resources):
    """Draw clickable buttons with mouse hover feedback."""
    if game['state'] == 'LEVEL_SELECT':
        return
    mouse = pygame.mouse.get_pos()
    for index, (label, action, rectangle) in enumerate(get_buttons(game['state'])):
        if action == 'next' and game.get('config', {}).get('stage') == 10:
            label = 'Next Map'
        hover = pygame.Rect(rectangle).collidepoint(mouse)
        fill = (48, 99, 56) if index == 0 else (40, 39, 61)
        if hover:
            fill = tuple(min(255, value + 24) for value in fill)
        panel(screen, rectangle, fill)
        text(screen, resources, label, pygame.Rect(rectangle).center,
             22, center=True)


def draw_backdrop(screen, resources):
    """Paint dungeon masonry and torches, or optional generated menu art."""
    screen.fill((15, 19, 34))
    if resources['background'] is not None:
        screen.blit(resources['background'], (0, 0))
    else:
        tile = pygame.transform.scale(resources['tiles']['wall'], (64, 64))
        for y in range(0, 700, 64):
            for x in range(0, 1000, 64):
                screen.blit(tile, (x, y))
        shade = pygame.Surface((1000, 700), pygame.SRCALPHA)
        shade.fill((8, 12, 27, 190))
        screen.blit(shade, (0, 0))
    if resources['background'] is None:
        phase = pygame.time.get_ticks() / 140
        draw_torch(screen, 175, 365, phase)
        draw_torch(screen, 825, 365, phase)


def draw_game_screen(screen, game, resources):
    """Fit every maze size below the header and beside the objective HUD."""
    screen.fill((15, 18, 31))
    if resources['background'] is not None:
        screen.blit(resources['background'], (0, 0))
        veil = pygame.Surface((1000, 700), pygame.SRCALPHA)
        veil.fill((10, 14, 26, 210))
        screen.blit(veil, (0, 0))
    text(screen, resources, 'MAZE ADVENTURE', (26, 16), 26, (255, 206, 91))
    text(screen, resources, game['config']['map_name'].upper(), (28, 51), 16,
         (194, 150, 113))
    panel(screen, (410, 19, 240, 46))
    text(screen, resources, f"Map {game['config']['map']} | {game['config']['stage']} / 10",
         (530, 42), 18,
         center=True)
    remaining = game['remaining']
    clock = '--:--' if remaining is None else (
        f'{math.ceil(remaining) // 60:02}:{math.ceil(remaining) % 60:02}')
    text(screen, resources, clock, (791, 30), 26,
         (255, 112, 109) if remaining is not None and remaining < 30
         else (239, 232, 217))
    panel(screen, (21, 88, 668, 554))
    size = game['config']['size']
    tile_size = min(648 // size, 534 // size)
    left = 355 - size * tile_size // 2
    top = 365 - size * tile_size // 2
    # Scaling is cached for each level size rather than repeated per tile.
    theme_key = (tile_size, tuple(game['config']['wall_tint']))
    if resources.get('theme_key') != theme_key:
        resources['scaled'] = {kind: pygame.transform.scale(tile,
                               (tile_size, tile_size))
                               for kind, tile in resources['tiles'].items()}
        resources['tile_size'] = tile_size
        resources['theme_key'] = theme_key
        for kind, tile in resources['scaled'].items():
            if kind.startswith(('wall', 'floor')):
                tile.fill((*game['config']['wall_tint'], 255),
                          special_flags=pygame.BLEND_RGBA_MULT)
    tiles = resources['scaled']
    for y, row in enumerate(game['maze']):
        for x, cell in enumerate(row):
            variant = (x * 7 + y * 11) % 3
            screen.blit(tiles[f"{'wall' if cell else 'floor'}{variant}"],
                        (left + x * tile_size, top + y * tile_size))
            if not cell and y > 0 and game['maze'][y - 1][x]:
                pygame.draw.rect(screen, (23, 27, 37),
                                 (left + x * tile_size, top + y * tile_size,
                                  tile_size, max(2, tile_size // 8)))
    draw_board_details(screen, game, resources, left, top, tile_size)
    objects = [('coin', cell) for cell in game['treasures']]
    objects += [('key', cell) for cell in game['keys']]
    objects += [('exit', game['exit'])]
    objects += [(kind, cell) for cell, kind in game.get('powerups', {}).items()]
    objects += [(enemy.get('kind', 'ghost'), (enemy['x'], enemy['y']))
                for enemy in game['enemies']]
    player = game['player']
    if player['invulnerable'] <= 0 or int(player['invulnerable'] * 10) % 2 == 0:
        objects.append(('player', (player['x'], player['y'])))
    for kind, (x, y) in objects:
        draw_world_object(screen, game, tiles[kind], kind,
                          left + x * tile_size, top + y * tile_size, tile_size)
    if game['treasures'] or game['keys']:
        x, y = game['exit']
        pygame.draw.rect(screen, (235, 165, 57),
                         (left + x * tile_size + tile_size // 3,
                          top + y * tile_size + tile_size // 2,
                          max(4, tile_size // 3), max(4, tile_size // 3)))
    draw_power_feedback(screen, game, left, top, tile_size)
    draw_feedback(screen, game, resources, left, top, tile_size)
    draw_hud(screen, game, resources)
    panel(screen, (21, 652, 958, 35))
    message = (game['message'] if game['message_time'] > 0
               else 'WASD Move   SPACE Pulse   ESC Pause   M ' +
               ('Sound OFF' if game.get('muted', False) else 'Sound ON'))
    text(screen, resources, message, (500, 669), 16, center=True)


def draw_hud(screen, game, resources):
    """Draw health, cumulative score, objective counts and enemy status."""
    panel(screen, (706, 88, 273, 554))
    player = game['player']
    panel(screen, (722, 103, 78, 78), (33, 43, 58))
    screen.blit(pygame.transform.smoothscale(
        resources.get('portrait', resources['tiles']['player']), (74, 74)),
        (724, 105))
    text(screen, resources, 'EMBER', (810, 113), 18)
    text(screen, resources, f"HP  {player['health']} / 3", (810, 144), 18,
         (255, 113, 119))
    for index in range(3):
        x = 738 + index * 76
        color = (224, 60, 81) if index < player['health'] else (66, 49, 66)
        pygame.draw.circle(screen, color, (x + 9, 193), 10)
        pygame.draw.circle(screen, color, (x + 27, 193), 10)
        pygame.draw.polygon(screen, color,
                            [(x, 196), (x + 36, 196), (x + 18, 216)])
        if index < player['health']:
            pygame.draw.line(screen, (255, 149, 146),
                             (x + 4, 190), (x + 10, 187), 3)
    text(screen, resources, f"Score: {player['score']:,}", (730, 233), 26,
         (255, 211, 100))
    pygame.draw.line(screen, (133, 97, 64), (726, 282), (958, 282), 2)
    panel(screen, (728, 301, 229, 40), (100, 65, 39))
    text(screen, resources, 'OBJECTIVES', (843, 320), 18, center=True)
    for kind, label, y in [('coin', f"Treasure  {player['treasures']} / "
                            f"{game['config']['treasures']}", 362),
                           ('key', f"Keys       {player['keys']} / "
                            f"{game['config']['keys']}", 412),
                           ('exit', 'Exit open' if not game['treasures']
                            and not game['keys'] else 'Exit locked', 462)]:
        screen.blit(pygame.transform.smoothscale(
            resources['tiles'][kind], (32, 32)), (730, y))
        text(screen, resources, label, (771, y + 5), 18)
    total = game['config']['treasures'] + game['config']['keys']
    collected = player['treasures'] + player['keys']
    pygame.draw.rect(screen, (45, 47, 62), (731, 505, 222, 4))
    pygame.draw.rect(screen, (220, 178, 83),
                     (731, 505, int(222 * collected / total), 4))
    pygame.draw.line(screen, (133, 97, 64), (726, 515), (958, 515), 2)
    text(screen, resources, f"GHOSTS  {len(game['enemies'])}",
         (730, 535), 18, (205, 157, 121))
    chasing = any(enemy['state'] == 'CHASE' for enemy in game['enemies'])
    text(screen, resources, 'They found you!' if chasing else 'Stay alert' if
         game['enemies'] else 'Safe to explore', (730, 565), 18,
         (255, 112, 119) if chasing else (157, 204, 159))
    cooldown = game.get('pulse_cooldown', 0)
    text(screen, resources, 'SPACE  Pulse ready' if cooldown <= 0 else
         f'Pulse charging: {cooldown:.1f}s', (730, 590), 16, (142, 218, 245))
    buffs = []
    for key, label in (('shield_time', 'Shield'), ('speed_time', 'Speed')):
        if player.get(key, 0) > 0:
            buffs.append(f'{label} {player[key]:.0f}s')
    text(screen, resources, ' / '.join(buffs) or 'Find buffs to survive',
         (730, 612), 16, (234, 207, 139))


def draw_screen(screen, game, resources):
    """Render menu, instructions, leaderboard, gameplay and result screens."""
    state = game['state']
    if state in ('PLAYING', 'PAUSED'):
        draw_game_screen(screen, game, resources)
        if state == 'PAUSED':
            shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            shade.fill((8, 10, 22, 190))
            screen.blit(shade, (0, 0))
            panel(screen, (300, 220, 400, 410))
            text(screen, resources, 'PAUSED', (500, 281), 34,
                 (255, 211, 100), True)
            text(screen, resources, 'Take a breath, adventurer.', (500, 345),
                 18, center=True)
    else:
        draw_backdrop(screen, resources)
        if state == 'MENU':
            panel(screen, (275, 96, 450, 514))
            portrait = resources.get('portrait', resources['tiles']['player'])
            screen.blit(pygame.transform.smoothscale(portrait, (190, 190)),
                        (80, 410))
            text(screen, resources, 'EMBER', (175, 610), 18,
                 (255, 211, 100), True)
            text(screen, resources, 'The lantern scout', (175, 635), 16,
                 (199, 200, 211), True)
            text(screen, resources, 'MAZE', (500, 155), 46, (255, 211, 100), True)
            text(screen, resources, 'ADVENTURE', (500, 208), 46,
                 (255, 211, 100), True)
            panel(screen, (326, 250, 348, 43), (101, 38, 47))
            text(screen, resources, 'TREASURE HUNT', (500, 271), 22, center=True)
            text(screen, resources, '5 worlds. 50 stages. One adventure.',
                 (500, 661), 16, center=True)
        elif state == 'LEVEL_SELECT':
            draw_level_select(screen, game, resources)
        elif state in ('INSTRUCTIONS', 'SCORES'):
            panel(screen, (195, 75, 610, 585))
            text(screen, resources, 'HOW TO PLAY' if state == 'INSTRUCTIONS'
                 else 'HALL OF HEROES', (500, 120), 34, (255, 211, 100), True)
            if state == 'INSTRUCTIONS':
                lines = ['WASD / Arrow keys: move one tile at a time.',
                         'Collect every gold treasure: +100 points each.',
                         'Maps 2-5 need keys to unlock the exit.',
                         'Reach the green gate after all objectives.',
                         'SPACE: stun nearby ghosts; 8s cooldown.',
                         'Blue shield: immunity. Gold bolt: speed.',
                         'Pink cross: heal. You have 3 HP.',
                         'ESC: pause. M: mute music and sound effects.',
                         '5 maps, 10 stages each. Map 5 is timed.',
                         'Restart: restore level-entry score and 3 HP.']
                for index, line in enumerate(lines):
                    text(screen, resources, line, (224, 186 + index * 35), 18)
            elif not game['scores']:
                text(screen, resources, 'Your adventure starts the legend.',
                     (500, 300), 22, center=True)
            else:
                for index, record in enumerate(game['scores']):
                    line = (f"{index + 1:2}.   {record['score']:6,} points"
                            f"     Map {(record['level'] - 1) // 10 + 1}-{(record['level'] - 1) % 10 + 1}")
                    text(screen, resources, line, (285, 177 + index * 37), 22)
        else:
            panel(screen, (260, 122, 480, 470))
            title = {'GAME_OVER': 'GAME OVER', 'VICTORY': 'VICTORY!',
                     'LEVEL_COMPLETE': 'LEVEL COMPLETE!'}[state]
            if state == 'LEVEL_COMPLETE' and game['config']['stage'] == 10:
                title = 'MAP COMPLETE!'
            text(screen, resources, title, (500, 182), 34,
                 (255, 124, 126) if state == 'GAME_OVER'
                 else (255, 211, 100), True)
            lines = ([game['message'], f"Final score: {game['player']['score']:,}"]
                     if state == 'GAME_OVER' else
                     [('All 50 stages cleared!' if state == 'VICTORY' else
                       f"Map {game['config']['map']} - Stage {game['config']['stage']} cleared!"),
                      'All treasures and keys collected.',
                      f"Completion + health bonus: {game['bonus']}",
                      f"Total score: {game['player']['score']:,}"])
            for index, line in enumerate(lines):
                text(screen, resources, line, (500, 259 + index * 36), 18,
                     center=True)
    draw_buttons(screen, game, resources)
    if game['warning']:
        # Full error is also available in the game record; fit the UI safely.
        text(screen, resources, game['warning'][:105], (15, 1), 16,
             (255, 157, 136))



def draw_board_details(screen, game, resources, left, top, tile_size):
    """Add dungeon border torches and soft object light without hiding walls."""
    phase = game['elapsed'] * 5
    for x in (48, 662):
        for y in (180, 550):
            draw_torch(screen, x, y, phase)
    if resources.get('glow_size') != tile_size:
        resources['glows'] = {}
        for name, color in (('gold', (255, 183, 51)), ('green', (74, 241, 148))):
            glow = pygame.Surface((tile_size, tile_size), pygame.SRCALPHA)
            for radius in range(tile_size // 2, 1, -2):
                pygame.draw.circle(glow, (*color, 12),
                                   (tile_size // 2, tile_size // 2), radius)
            resources['glows'][name] = glow
        resources['glow_size'] = tile_size
    for x, y in game['treasures'] | game['keys']:
        screen.blit(resources['glows']['gold'],
                    (left + x * tile_size, top + y * tile_size))
    if not game['treasures'] and not game['keys']:
        x, y = game['exit']
        screen.blit(resources['glows']['green'],
                    (left + x * tile_size, top + y * tile_size))
    # Sparse, deterministic moss flecks on the stone, not on walkable paths.
    for y, row in enumerate(game['maze']):
        for x, wall in enumerate(row):
            if wall and (x * 13 + y * 7) % 19 == 0:
                pygame.draw.rect(screen, (58, 92, 70),
                                 (left + x * tile_size + 2,
                                  top + y * tile_size + 2,
                                  max(2, tile_size // 5), 2))


def draw_feedback(screen, game, resources, left, top, tile_size):
    """Animate pickup labels and damage flashes using paused simulation time."""
    player = game['player']
    current = (id(player), player['treasures'], player['keys'], player['health'])
    previous = resources['last_visual']
    now = game['elapsed']
    if previous is not None and previous[0] == current[0]:
        for index, label, color in ((1, '+100', (255, 218, 105)),
                                     (2, 'KEY!', (134, 237, 211))):
            if current[index] > previous[index]:
                resources['effects'].append((now, player['x'], player['y'],
                                             label, color))
        if current[3] < previous[3]:
            resources['effects'].append((now, player['x'], player['y'],
                                         '-1 HP', (255, 112, 123)))
    elif previous is not None:
        resources['effects'].clear()
    resources['last_visual'] = current
    resources['effects'] = [effect for effect in resources['effects']
                            if 0 <= now - effect[0] < 0.8]
    for born, x, y, label, color in resources['effects']:
        center = (left + x * tile_size + tile_size // 2,
                  top + y * tile_size - int((now - born) * 28))
        text(screen, resources, label, center, 16, color, True)
    if player['invulnerable'] > 1.25:
        pygame.draw.rect(screen, (193, 67, 83), (24, 91, 662, 548), 3,
                         border_radius=5)



def draw_world_object(screen, game, tile, kind, x, y, size):
    """Add restrained idle animation, ground shadows and collectible sparkles."""
    phase = game['elapsed'] * 3 + x * .03 + y * .02
    bob = int(math.sin(phase) * max(1, size // 24))
    if kind in ('coin', 'key', 'player', 'ghost', 'hunter', 'wraith',
                'shield', 'speed', 'heal'):
        shadow = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (6, 12, 22, 115),
                            (size // 5, size * 4 // 5, size * 3 // 5,
                             max(2, size // 8)))
        screen.blit(shadow, (x, y))
    if kind == 'player' and game.get('direction') == (-1, 0):
        tile = pygame.transform.flip(tile, True, False)
    screen.blit(tile, (x, y + (bob if kind != 'exit' else 0)))
    if kind in ('coin', 'key'):
        spark_x = x + int(size * (.5 + .3 * math.cos(phase)))
        spark_y = y + int(size * (.35 + .25 * math.sin(phase)))
        radius = max(1, size // 16)
        pygame.draw.line(screen, (255, 238, 158),
                         (spark_x - radius, spark_y), (spark_x + radius, spark_y))
        pygame.draw.line(screen, (255, 238, 158),
                         (spark_x, spark_y - radius), (spark_x, spark_y + radius))
    if kind == 'exit' and not game['treasures'] and not game['keys']:
        for index in range(3):
            offset = (phase * 8 + index * size / 3) % (size * .65)
            pygame.draw.circle(screen, (166, 255, 191),
                               (x + size // 2 + int(math.sin(phase + index) * size / 8),
                                y + int(size * .8 - offset)), max(1, size // 24))



def draw_power_feedback(screen, game, left, top, size):
    """Draw shield halos, stunned ghost stars and the brief pulse ring."""
    old_clip = screen.get_clip()
    screen.set_clip((left, top, size * len(game['maze'][0]), size * len(game['maze'])))
    player = game['player']
    center = (left + player['x'] * size + size // 2,
              top + player['y'] * size + size // 2)
    if player.get('shield_time', 0) > 0:
        pygame.draw.circle(screen, (126, 218, 255), center, size // 2, 2)
    age = game['elapsed'] - game.get('pulse_flash', -10)
    if 0 <= age < .5:
        pygame.draw.circle(screen, (171, 234, 255), center,
                           max(2, int(age * size * 10)), 2)
    for enemy in game['enemies']:
        if enemy.get('stun_time', 0) > 0:
            x = left + enemy['x'] * size + size // 2
            y = top + enemy['y'] * size + size // 5
            pygame.draw.line(screen, (255, 242, 154), (x - 3, y), (x + 3, y), 2)
            pygame.draw.line(screen, (255, 242, 154), (x, y - 3), (x, y + 3), 2)
    screen.set_clip(old_clip)



def draw_level_select(screen, game, resources):
    """Show all five worlds and fifty stages with persistent completion locks."""
    panel(screen, (38, 28, 924, 597))
    text(screen, resources, 'CHOOSE YOUR ADVENTURE', (500, 68), 34,
         (255, 211, 100), True)
    text(screen, resources, f"{game['completed']} / 50 cleared   |   Green: cleared   Gold: next   Grey: locked",
         (500, 112), 16, center=True)
    for world in range(5):
        config = game['levels'][world * 10]
        y = 170 + world * 84
        color = tuple(config['wall_tint'])
        panel(screen, (55, y - 12, 890, 72), (22, 27, 43), color)
        text(screen, resources, f'MAP {world + 1}', (72, y - 2), 16, color)
        text(screen, resources, config['map_name'], (72, y + 25), 16)
    hovered = None
    mouse = pygame.mouse.get_pos()
    for label, action, rectangle in get_buttons('LEVEL_SELECT'):
        rect = pygame.Rect(rectangle)
        if action == 'menu':
            panel(screen, rect, (47, 45, 62))
            text(screen, resources, label, rect.center, 22, center=True)
            continue
        number = int(action.split(':')[1])
        completed = number <= game['completed']
        unlocked = number <= min(50, game['completed'] + 1)
        fill = ((37, 79, 60) if completed else (98, 73, 36)
                if unlocked else (32, 35, 48))
        border = ((138, 190, 148) if completed else (242, 195, 91)
                  if unlocked else (71, 75, 91))
        if rect.collidepoint(mouse):
            hovered = number
            if unlocked:
                fill = tuple(min(255, value + 23) for value in fill)
        panel(screen, rect, fill, border)
        text(screen, resources, label, (rect.centerx, rect.centery - 5), 18,
             (249, 237, 202) if unlocked else (115, 120, 140), True)
        if not unlocked:
            pygame.draw.rect(screen, (115, 120, 140),
                             (rect.centerx - 4, rect.bottom - 14, 8, 6))
            pygame.draw.arc(screen, (115, 120, 140),
                            (rect.centerx - 3, rect.bottom - 18, 6, 7), 0, math.pi, 1)
        elif completed:
            pygame.draw.lines(screen, (179, 235, 180), False,
                              [(rect.centerx - 5, rect.bottom - 12),
                               (rect.centerx - 1, rect.bottom - 9),
                               (rect.centerx + 6, rect.bottom - 16)], 2)
    if hovered is not None:
        config = game['levels'][hovered - 1]
        detail = (f"Map {config['map']} - Stage {config['stage']}   |   "
                  f"{config['enemies']} ghosts   {config['treasures']} treasures   "
                  f"{config['keys']} keys")
        if hovered > game['completed'] + 1:
            detail += '   |   Clear the previous stage'
    else:
        detail = 'Select an unlocked stage. Replaying starts a fresh score.'
    text(screen, resources, detail, (500, 594), 16, center=True)
