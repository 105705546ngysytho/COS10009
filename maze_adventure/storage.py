"""Validated configuration and atomic JSON leaderboard storage."""

import json
import math
from pathlib import Path


def load_levels(path):
    """Load fifty valid stage configurations; explain critical configuration errors."""
    try:
        levels = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(levels, list) or len(levels) != 50:
            raise ValueError('Expected 50 stages: five maps with ten stages each.')
        for number, level in enumerate(levels, 1):
            if (type(level.get('map')) is not int
                    or type(level.get('stage')) is not int
                    or level['map'] != (number - 1) // 10 + 1
                    or level['stage'] != (number - 1) % 10 + 1):
                raise ValueError('Stages must be ordered as five maps of ten.')
            if not isinstance(level.get('map_name'), str) or not level['map_name']:
                raise ValueError('Each map needs a name.')
            tint = level.get('wall_tint')
            if (not isinstance(tint, list) or len(tint) != 3
                    or any(type(c) is not int or not 0 <= c <= 255 for c in tint)):
                raise ValueError('Wall tint must contain three RGB integers.')
            for key in ('level', 'size', 'enemies', 'treasures', 'keys',
                        'detection_radius'):
                if type(level[key]) is not int or level[key] < 0:
                    raise ValueError(f'Invalid integer: {key}')
            if (level['level'] != number or not 5 <= level['size'] <= 31
                    or level['size'] % 2 == 0 or level['treasures'] < 1):
                raise ValueError('Invalid level order, maze size or objectives.')
            density = level.get('loop_density', 0.0)
            if (type(density) not in (int, float)
                    or not math.isfinite(density) or not 0 <= density <= 1):
                raise ValueError('Invalid loop density; expected 0 to 1.')
            interval = level['enemy_move_interval']
            if (type(interval) not in (float, int) or not math.isfinite(interval)
                    or interval < 0 or (level['enemies'] and interval <= 0)):
                raise ValueError('Invalid enemy interval.')
            limit = level['time_limit']
            if limit is not None and (type(limit) not in (int, float)
                                      or not math.isfinite(limit) or limit <= 0):
                raise ValueError('Invalid time limit.')
        return levels
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError(f'Cannot load levels from {path}: {error}') from error


def sort_high_scores(records):
    """Stable descending insertion sort; retain input records unchanged."""
    ordered = []
    for record in records:
        index = len(ordered)
        while index > 0 and ordered[index - 1]['score'] < record['score']:
            index -= 1
        ordered.insert(index, dict(record))
    return ordered


def load_high_scores(path):
    """Return valid records and a visible warning for unreadable/invalid data."""
    path = Path(path)
    if not path.exists():
        return [], ''
    try:
        records = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(records, list):
            raise ValueError('Expected a list.')
        for record in records:
            if (not isinstance(record, dict)
                    or type(record.get('score')) is not int
                    or record['score'] < 0
                    or type(record.get('level')) is not int
                    or not 1 <= record['level'] <= 50
                    or not isinstance(record.get('date'), str)):
                raise ValueError('Invalid score record.')
        return sort_high_scores(records)[:10], ''
    except (OSError, ValueError, TypeError) as error:
        return [], f'Could not read high scores: {error}'


def save_high_scores(path, records):
    """Atomically replace the top ten scores; propagate write errors to caller."""
    path = Path(path)
    temporary = path.with_suffix('.tmp')
    try:
        temporary.write_text(json.dumps(sort_high_scores(records)[:10], indent=2)
                             + '\n', encoding='utf-8')
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def load_progress(path):
    """Load the highest consecutively completed stage; default to stage one."""
    path = Path(path)
    if not path.exists():
        return 0, ''
    try:
        record = json.loads(path.read_text(encoding='utf-8'))
        completed = record['completed']
        if type(completed) is not int or not 0 <= completed <= 50:
            raise ValueError('Completed stage must be an integer from 0 to 50.')
        return completed, ''
    except (OSError, ValueError, KeyError, TypeError) as error:
        return 0, f'Could not load progress: {error}'


def save_progress(path, completed):
    """Persist stage unlocks atomically without saving an unfinished maze."""
    path = Path(path)
    temporary = path.with_suffix('.tmp')
    try:
        temporary.write_text(json.dumps({'completed': completed}, indent=2) + '\n',
                             encoding='utf-8')
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()
