"""Original procedural dungeon tiles; deterministic artwork without assets."""

import math
import random
import pygame


def stone_tile(wall, variant=0):
    """Paint beveled stone, cracks, grain and moss at 64px source resolution."""
    tile = pygame.Surface((64, 64), pygame.SRCALPHA)
    rng = random.Random(407 + variant + 20 * wall)
    tile.fill((22, 26, 37) if wall else (31, 34, 39))
    slabs = ([(1, 1, 62, 27), (1, 29, 29, 28), (32, 29, 31, 28)]
             if wall else [(1, 1, 30, 29), (33, 1, 30, 29), (1, 32, 62, 31)])
    for x, y, width, height in slabs:
        shade = rng.randrange(-7, 8)
        base = (89 + shade, 99 + shade, 123 + shade) if wall else (
            45 + shade, 47 + shade, 51 + shade)
        rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(tile, base, rect, border_radius=3)
        pygame.draw.line(tile, tuple(c + 27 for c in base),
                         (x + 3, y + 1), (x + width - 4, y + 1), 2)
        pygame.draw.line(tile, tuple(max(0, c - 20) for c in base),
                         (x + 2, y + height - 2),
                         (x + width - 3, y + height - 2), 2)
        for _ in range(width * height // 35):
            px, py = rng.randrange(x + 2, x + width - 2), rng.randrange(y + 3, y + height - 2)
            delta = rng.choice((-12, 10))
            pygame.draw.rect(tile, tuple(max(0, c + delta) for c in base),
                             (px, py, rng.choice((1, 2, 3)), 1))
    if wall:
        pygame.draw.rect(tile, (36, 42, 64), (0, 58, 64, 6))
        pygame.draw.line(tile, (61, 71, 95), (0, 58), (63, 58), 2)
    if variant != 1:
        color = (50, 60, 77) if wall else (30, 33, 38)
        pygame.draw.lines(tile, color, False,
                          [(37, 2), (34, 10), (39, 15), (35, 24)], 1)
    if variant == 2:
        for _ in range(25):
            x, y = rng.randrange(3, 28), rng.randrange(46, 57)
            pygame.draw.rect(tile, rng.choice(((49, 77, 58), (65, 94, 65),
                                              (76, 100, 70))), (x, y, 3, 2))
    return tile


def treasure_tile():
    """Draw a brass-bound ruby chest with a readable golden clasp."""
    tile = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.ellipse(tile, (13, 18, 26, 150), (7, 48, 51, 12))
    pygame.draw.rect(tile, (62, 29, 30), (9, 25, 47, 28), border_radius=4)
    pygame.draw.rect(tile, (146, 49, 40), (11, 26, 43, 24), border_radius=3)
    pygame.draw.rect(tile, (224, 159, 49), (8, 22, 48, 11), border_radius=4)
    pygame.draw.rect(tile, (181, 63, 43), (11, 14, 42, 16), border_radius=7)
    pygame.draw.line(tile, (255, 173, 77), (16, 16), (47, 16), 2)
    for x in (14, 44):
        pygame.draw.rect(tile, (242, 184, 61), (x, 17, 6, 34))
        pygame.draw.line(tile, (255, 232, 130), (x, 18), (x, 49), 1)
    pygame.draw.rect(tile, (255, 207, 88), (27, 28, 12, 14), border_radius=2)
    pygame.draw.circle(tile, (74, 45, 31), (33, 33), 2)
    pygame.draw.line(tile, (74, 45, 31), (33, 33), (33, 38), 2)
    pygame.draw.line(tile, (255, 202, 87), (11, 51), (53, 51), 2)
    return tile


def portal_tile():
    """Build a carved stone arch with emerald light and inset masonry."""
    tile = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.ellipse(tile, (10, 22, 23, 150), (3, 52, 58, 11))
    pygame.draw.rect(tile, (19, 68, 57), (12, 28, 40, 31))
    pygame.draw.circle(tile, (19, 68, 57), (32, 28), 20)
    for radius in range(17, 3, -2):
        pygame.draw.circle(tile, (23, 89 + (17 - radius) * 5, 71),
                           (32, 33), radius)
    for angle in range(0, 181, 30):
        radians = math.radians(angle)
        x = round(32 + 22 * math.cos(radians))
        y = round(29 - 22 * math.sin(radians))
        pygame.draw.rect(tile, (105, 132, 124), (x - 6, y - 6, 12, 13), border_radius=2)
        pygame.draw.line(tile, (172, 189, 155), (x - 4, y - 5), (x + 4, y - 5), 2)
    for x in (4, 48):
        for y in (31, 44):
            pygame.draw.rect(tile, (88, 113, 113), (x, y, 12, 12), border_radius=2)
            pygame.draw.line(tile, (155, 175, 155), (x + 2, y + 1), (x + 10, y + 1), 2)
    pygame.draw.polygon(tile, (194, 255, 175),
                        [(32, 27), (41, 38), (36, 38), (36, 49),
                         (28, 49), (28, 38), (23, 38)])
    pygame.draw.rect(tile, (111, 145, 124), (3, 57, 58, 5))
    return tile


def guardian_tile():
    """Paint a hooded guardian with cloth folds, glowing eyes and a dagger."""
    tile = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.ellipse(tile, (13, 16, 27, 160), (10, 51, 44, 11))
    pygame.draw.polygon(tile, (38, 26, 57),
                        [(9, 52), (15, 23), (30, 5), (46, 16), (55, 54)])
    pygame.draw.polygon(tile, (100, 67, 137),
                        [(13, 49), (18, 23), (31, 9), (44, 19), (50, 51), (32, 46)])
    pygame.draw.lines(tile, (154, 115, 174), False,
                      [(17, 29), (21, 20), (31, 11), (41, 19)], 2)
    pygame.draw.ellipse(tile, (21, 20, 35), (18, 23, 29, 21))
    for x in (24, 36):
        pygame.draw.rect(tile, (255, 209, 58), (x, 29, 7, 5))
        pygame.draw.rect(tile, (255, 252, 165), (x + 2, 29, 3, 3))
    for x in (21, 30, 40):
        pygame.draw.line(tile, (62, 40, 91), (x, 44), (x - 2, 53), 3)
    pygame.draw.rect(tile, (154, 104, 55), (20, 45, 25, 3))
    pygame.draw.rect(tile, (230, 177, 78), (30, 44, 5, 5))
    pygame.draw.polygon(tile, (179, 197, 210), [(49, 39), (60, 28), (55, 43)])
    pygame.draw.line(tile, (185, 132, 60), (48, 41), (55, 45), 3)
    return tile


def ghost_tile(kind):
    """Create distinct floating ghosts: cyan, fast coral and slow violet."""
    tile = pygame.Surface((64, 64), pygame.SRCALPHA)
    color = {'ghost': (126, 223, 226), 'hunter': (242, 122, 148),
             'wraith': (174, 142, 237)}[kind]
    pygame.draw.ellipse(tile, (*color, 35), (3, 4, 58, 58))
    pygame.draw.circle(tile, color, (32, 26), 19)
    pygame.draw.polygon(tile, color, [(13, 26), (51, 26), (54, 53), (43, 47),
                                     (34, 56), (25, 48), (12, 54)])
    pygame.draw.arc(tile, tuple(min(255, c + 28) for c in color),
                    (17, 11, 29, 30), .4, 2.7, 3)
    for x in (23, 38):
        pygame.draw.ellipse(tile, (23, 29, 52), (x - 3, 23, 8, 12))
        pygame.draw.circle(tile, (251, 247, 192), (x, 26), 2)
    pygame.draw.ellipse(tile, (38, 41, 68), (29, 38, 7, 8))
    if kind == 'hunter':
        pygame.draw.line(tile, (87, 38, 65), (19, 20), (28, 23), 3)
        pygame.draw.line(tile, (87, 38, 65), (36, 23), (45, 20), 3)
    return tile


def powerup_tile(kind):
    """Draw clearly colored shield, lightning boots and healing pickups."""
    tile = pygame.Surface((64, 64), pygame.SRCALPHA)
    color = {'shield': (106, 197, 255), 'speed': (255, 221, 94),
             'heal': (252, 116, 151)}[kind]
    pygame.draw.circle(tile, (*color, 32), (32, 32), 28)
    pygame.draw.circle(tile, (25, 34, 53), (32, 32), 20)
    pygame.draw.circle(tile, color, (32, 32), 20, 2)
    if kind == 'shield':
        pygame.draw.polygon(tile, color,
                            [(20, 23), (32, 18), (44, 23), (41, 37), (32, 46), (23, 37)])
        pygame.draw.line(tile, (235, 252, 255), (32, 23), (32, 39), 3)
    elif kind == 'speed':
        pygame.draw.polygon(tile, color,
                            [(34, 17), (22, 34), (31, 34), (27, 48), (43, 28), (34, 28)])
    else:
        pygame.draw.rect(tile, color, (27, 19, 10, 26))
        pygame.draw.rect(tile, color, (19, 27, 26, 10))
    return tile
