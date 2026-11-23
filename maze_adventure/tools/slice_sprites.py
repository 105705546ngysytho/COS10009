"""Split generated sprite sheets into transparent, aligned PNG frames.

The generator returns JPEG sheets on a hot-pink field. This script keys that
field, cuts equal grid cells, and packs every frame of a character with one
shared scale so the body stays the same size through a walk cycle.
"""

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(
    '/Users/ngysytho/.cursor/projects/'
    'Users-ngysytho-workspace-Class-Projects-COS10009-maze-adventure/assets')
RAW = ROOT / 'raw_art'
OUT = ROOT / 'assets'
PREVIEW = ROOT / 'build'

WORLD = 32
ICON = 16
FACINGS = ('south', 'west', 'east', 'north')
DECOR = ('torch', 'bones', 'rock', 'skull', 'barrel',
         'rubble', 'mushroom', 'chain', 'cracks')


def key_image(image):
    """Remove the hot-pink sheet background and the pink fringe around it."""
    rgb = np.array(image.convert('RGB'))
    red = rgb[:, :, 0].astype(np.int16)
    green = rgb[:, :, 1].astype(np.int16)
    blue = rgb[:, :, 2].astype(np.int16)
    pink = (red > 215) & (green < 45) & (blue > 110) & (red > green + 140)
    corners = np.stack([
        rgb[0, 0], rgb[0, -1], rgb[-1, 0], rgb[-1, -1],
        rgb[2, rgb.shape[1] // 2], rgb[rgb.shape[0] // 2, 2],
    ]).astype(np.int16)
    bg = np.median(corners, axis=0)
    distance = np.abs(rgb.astype(np.int16) - bg).sum(axis=2)
    alpha = np.where(pink | (distance < 78), 0, 255).astype(np.uint8)
    arr = np.dstack([rgb, alpha])
    for _ in range(3):
        transparent = arr[:, :, 3] == 0
        neighbor = transparent.copy()
        neighbor[1:] |= transparent[:-1]
        neighbor[:-1] |= transparent[1:]
        neighbor[:, 1:] |= transparent[:, :-1]
        neighbor[:, :-1] |= transparent[:, 1:]
        fringe = (neighbor & (red > 175) & (green < 90)
                  & (blue > 90) & (red > green + 70) & (arr[:, :, 3] > 0))
        arr[:, :, 3] = np.where(fringe, 0, arr[:, :, 3])
    speck = arr[:, :, 3] > 0
    keep = speck.copy()
    # Drop isolated opaque pixels left by JPEG noise.
    neighbor_count = np.zeros_like(speck, dtype=np.uint8)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            shifted = np.zeros_like(speck)
            ys = slice(max(0, dy), speck.shape[0] + min(0, dy))
            xs = slice(max(0, dx), speck.shape[1] + min(0, dx))
            shifted[ys, xs] = speck[slice(max(0, -dy), speck.shape[0] - max(0, dy)),
                                    slice(max(0, -dx), speck.shape[1] - max(0, dx))]
            neighbor_count += shifted
    arr[:, :, 3] = np.where(speck & (neighbor_count < 2), 0, arr[:, :, 3])
    return Image.fromarray(arr, 'RGBA')


def split_grid(image, cols, rows):
    """Cut a sheet into equal cells, including a remainder pixel on the edge."""
    width, height = image.size
    cells = []
    for row in range(rows):
        for col in range(cols):
            box = (round(col * width / cols), round(row * height / rows),
                   round((col + 1) * width / cols), round((row + 1) * height / rows))
            cells.append(image.crop(box))
    return cells


def posterize(image, colors):
    """Flatten each sprite onto a short palette and a hard alpha edge."""
    arr = np.array(image)
    alpha = arr[:, :, 3]
    rgb = arr[:, :, :3].copy()
    rgb[alpha == 0] = 0
    reduced = (Image.fromarray(rgb, 'RGB')
               .quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
               .convert('RGBA'))
    out = np.array(reduced)
    out[:, :, 3] = np.where(alpha > 0, 255, 0)
    return Image.fromarray(out, 'RGBA')


def pack_frames(frames, size, anchor, shared, pad=2):
    """Scale frames onto one canvas. Shared scale keeps a cycle consistent."""
    crops = []
    for frame in frames:
        box = frame.getbbox()
        crops.append(None if box is None else frame.crop(box))
    present = [crop for crop in crops if crop is not None]
    if not present:
        return [Image.new('RGBA', (size, size), (0, 0, 0, 0)) for _ in frames]
    if shared:
        scale = min((size - pad) / max(crop.width for crop in present),
                    (size - pad) / max(crop.height for crop in present))
    canvases = []
    for crop in crops:
        canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        if crop is None:
            canvases.append(canvas)
            continue
        used = scale if shared else min((size - pad) / crop.width,
                                        (size - pad) / crop.height)
        resample = (Image.Resampling.BOX if used < 0.75
                    else Image.Resampling.NEAREST)
        fitted = crop.resize((max(1, round(crop.width * used)),
                              max(1, round(crop.height * used))), resample)
        fitted = posterize(fitted, 28)
        if anchor == 'bottom':
            origin = ((size - fitted.width) // 2, size - fitted.height - 1)
        else:
            origin = ((size - fitted.width) // 2, (size - fitted.height) // 2)
        canvas.paste(fitted, origin, fitted)
        canvases.append(canvas)
    return canvases


def save_frame(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, 'PNG')


def save_character(sheet_name, folder):
    sheet = key_image(Image.open(RAW / sheet_name))
    frames = pack_frames(split_grid(sheet, 4, 4), WORLD, 'bottom', True, pad=1)
    index = 0
    for facing in FACINGS:
        for step in range(4):
            save_frame(frames[index], OUT / folder / f'{facing}_{step}.png')
            index += 1
    return frames


def save_named(sheet_name, cols, rows, names, folder, size, anchor, shared, pad=2):
    sheet = key_image(Image.open(RAW / sheet_name))
    frames = pack_frames(split_grid(sheet, cols, rows), size, anchor, shared, pad)
    saved = []
    for name, frame in zip(names, frames):
        path = OUT / folder / name
        save_frame(frame, path)
        saved.append(frame)
    return saved


def trim_dark_edges(image):
    """Crop near-black borders the tile generator sometimes paints."""
    arr = np.array(image.convert('RGB'))
    top, bottom = 0, arr.shape[0]
    left, right = 0, arr.shape[1]
    while top < bottom and arr[top].mean() < 28:
        top += 1
    while bottom > top and arr[bottom - 1].mean() < 28:
        bottom -= 1
    while left < right and arr[:, left].mean() < 28:
        left += 1
    while right > left and arr[:, right - 1].mean() < 28:
        right -= 1
    return image.crop((left, top, right, bottom))


def make_seamless(image):
    """Match opposite edges so a repeated maze tile has no cut line."""
    arr = np.array(image.convert('RGB')).astype(np.float32)
    height, width = arr.shape[:2]
    band = 2
    source = arr.copy()
    for offset in range(band):
        weight = (offset + 1) / (band + 1)
        arr[:, offset] = (source[:, offset] * weight
                          + source[:, width - 1 - offset] * (1 - weight))
        arr[:, width - 1 - offset] = (
            source[:, width - 1 - offset] * weight
            + source[:, offset] * (1 - weight))
    source = arr.copy()
    for offset in range(band):
        weight = (offset + 1) / (band + 1)
        arr[offset, :] = (source[offset, :] * weight
                          + source[height - 1 - offset, :] * (1 - weight))
        arr[height - 1 - offset, :] = (
            source[height - 1 - offset, :] * weight
            + source[offset, :] * (1 - weight))
    arr[:, -1] = arr[:, 0]
    arr[-1, :] = arr[0, :]
    return Image.fromarray(arr.astype(np.uint8), 'RGB')


def save_tile(filename, dest, crop=None):
    image = trim_dark_edges(Image.open(RAW / filename).convert('RGB'))
    if crop is not None:
        image = image.crop(crop)
    side = min(image.size)
    left = (image.width - side) // 2
    top = (image.height - side) // 2
    image = image.crop((left, top, left + side, top + side))
    image = image.resize((WORLD, WORLD), Image.Resampling.BOX)
    image = (image.quantize(colors=20, method=Image.Quantize.MEDIANCUT)
             .convert('RGB'))
    image = make_seamless(image)
    path = OUT / 'tiles' / dest
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, 'PNG')
    return image


def edge_error(image):
    arr = np.array(image.convert('RGB')).astype(np.int16)
    horizontal = np.abs(arr[:, 0] - arr[:, -1]).mean()
    vertical = np.abs(arr[0, :] - arr[-1, :]).mean()
    return float(horizontal), float(vertical)


def montage(frames, columns, scale=4):
    """Nearest-neighbor contact sheet so the pixel grid can be checked."""
    width, height = frames[0].size
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new('RGBA', (columns * width * scale, rows * height * scale),
                      (32, 28, 40, 255))
    for index, frame in enumerate(frames):
        big = frame.resize((width * scale, height * scale), Image.Resampling.NEAREST)
        sheet.paste(big, ((index % columns) * width * scale,
                          (index // columns) * height * scale), big)
    return sheet


def repeat_tile(tile, count=3, scale=4):
    side = tile.width
    image = Image.new('RGB', (side * count, side * count))
    for y in range(count):
        for x in range(count):
            image.paste(tile, (x * side, y * side))
    return image.resize((image.width * scale, image.height * scale),
                        Image.Resampling.NEAREST)


def copy_sources():
    RAW.mkdir(parents=True, exist_ok=True)
    for path in SOURCE.glob('*.jpg'):
        target = RAW / path.name
        target.write_bytes(path.read_bytes())


def main():
    copy_sources()
    PREVIEW.mkdir(parents=True, exist_ok=True)
    player = save_character('player_sheet.jpg', 'player')
    goblin = save_character('goblin_sheet.jpg', 'enemies/goblin')
    skeleton = save_character('skeleton_sheet.jpg', 'enemies/skeleton')
    coins = save_named('coin_sheet.jpg', 2, 2,
                       [f'coin_{i}.png' for i in range(4)],
                       'items', WORLD, 'center', True, pad=8)
    keys = save_named('key_chest_sheet.jpg', 2, 2,
                      ['key.png', 'key_glow.png', 'chest_closed.png', 'chest_open.png'],
                      'items', WORLD, 'center', False, pad=2)
    # Keep the two key poses, and the two chest poses, on one scale each.
    sheet = key_image(Image.open(RAW / 'key_chest_sheet.jpg'))
    cells = split_grid(sheet, 2, 2)
    key_frames = pack_frames(cells[:2], WORLD, 'center', True, pad=3)
    chest_frames = pack_frames(cells[2:], WORLD, 'center', True, pad=2)
    for name, frame in zip(('key.png', 'key_glow.png'), key_frames):
        save_frame(frame, OUT / 'items' / name)
    for name, frame in zip(('chest_closed.png', 'chest_open.png'), chest_frames):
        save_frame(frame, OUT / 'items' / name)
    portals = save_named('portal_sheet.jpg', 2, 2,
                         [f'portal_{i}.png' for i in range(4)],
                         'items', WORLD, 'center', True, pad=1)
    decor = save_named('decor_sheet.jpg', 3, 3,
                       [f'{name}.png' for name in DECOR],
                       'decor', WORLD, 'center', False, pad=3)
    icons = save_named('ui_icons.jpg', 2, 2,
                       ['heart_full.png', 'heart_empty.png',
                        'coin_icon.png', 'key_icon.png'],
                       'ui', ICON, 'center', True, pad=1)
    for name, source, size in (
            ('panel.png', 'ui_panel.jpg', (240, 156)),
            ('button.png', 'ui_button.jpg', (168, 36)),
            ('banner.png', 'ui_banner.jpg', (300, 72))):
        plate = key_image(Image.open(RAW / source))
        box = plate.getbbox()
        plate = plate.crop(box)
        fitted = Image.new('RGBA', size, (0, 0, 0, 0))
        scale = min(size[0] / plate.width, size[1] / plate.height)
        resized = plate.resize((max(1, round(plate.width * scale)),
                                max(1, round(plate.height * scale))),
                               Image.Resampling.BOX)
        resized = posterize(resized, 32)
        origin = ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2)
        fitted.paste(resized, origin, resized)
        save_frame(fitted, OUT / 'ui' / name)

    # The stone floor sheet is two textures split by a black band near y=500.
    floor = save_tile('floor_stone.jpg', 'floor.png', crop=(4, 4, 1020, 494))
    moss = save_tile('floor_moss.jpg', 'floor_moss.png')
    wall = save_tile('wall_stone.jpg', 'wall.png')
    cracked = save_tile('wall_cracked.jpg', 'wall_cracked.png')
    for label, tile in (('floor', floor), ('moss', moss),
                        ('wall', wall), ('cracked', cracked)):
        print(label, 'edge error', tuple(round(v, 2) for v in edge_error(tile)))

    montage(player, 4).save(PREVIEW / 'player.png')
    montage(goblin, 4).save(PREVIEW / 'goblin.png')
    montage(skeleton, 4).save(PREVIEW / 'skeleton.png')
    montage(coins + key_frames + chest_frames + portals, 4).save(PREVIEW / 'items.png')
    montage(decor, 3).save(PREVIEW / 'decor.png')
    montage(icons, 4, scale=6).save(PREVIEW / 'icons.png')
    repeat_tile(floor).save(PREVIEW / 'floor_repeat.png')
    repeat_tile(wall).save(PREVIEW / 'wall_repeat.png')
    repeat_tile(moss).save(PREVIEW / 'moss_repeat.png')
    repeat_tile(cracked).save(PREVIEW / 'cracked_repeat.png')
    print('frames written under', OUT)


if __name__ == '__main__':
    main()
