"""Optional Pygame audio, kept outside the display-independent game rules."""

import pygame


def create_audio(root):
    """Load original WAV assets; missing audio hardware never blocks play."""
    audio = {'sounds': {}, 'music': None, 'muted': False, 'available': False}
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        pygame.mixer.set_num_channels(16)
        pygame.mixer.set_reserved(1)
        for name in ('music', 'step', 'coin', 'key', 'hurt', 'locked',
                     'confirm', 'win', 'lose', 'alert', 'power', 'pulse'):
            path = root / 'assets' / 'sounds' / f'{name}.wav'
            if path.exists():
                sound = pygame.mixer.Sound(str(path))
                sound.set_volume(0.12 if name == 'step' else 0.4)
                audio['sounds'][name] = sound
        if 'music' in audio['sounds']:
            audio['music'] = pygame.mixer.Channel(0)
            audio['sounds']['music'].set_volume(1)
            audio['music'].set_volume(0.12)
            audio['music'].play(audio['sounds']['music'], loops=-1)
        audio['available'] = True
    except (pygame.error, OSError) as error:
        print(f'Audio unavailable; continuing silently: {error}')
    return audio


def audio_snapshot(game):
    """Capture only the fields needed to derive audible game events."""
    player = game['player']
    return {'state': game['state'], 'position': (player['x'], player['y']),
            'treasures': player['treasures'], 'keys': player['keys'],
            'health': player['health'], 'message': game['message'],
            'powerups': game.get('powerups_collected', 0),
            'pulses': game.get('pulse_count', 0),
            'chase': any(enemy['state'] == 'CHASE'
                         for enemy in game.get('enemies', []))}


def sound_events(before, after):
    """Map state changes to one-shot effects without scoring/pause repeats."""
    if before['state'] != after['state']:
        return [{'LEVEL_COMPLETE': 'win', 'VICTORY': 'win',
                 'GAME_OVER': 'lose'}.get(after['state'], 'confirm')]
    if after['state'] != 'PLAYING':
        return []
    events = []
    if after['position'] != before['position']:
        events.append('step')
    for field, sound in (('treasures', 'coin'), ('keys', 'key')):
        if after[field] > before[field]:
            events.append(sound)
    for field, name in (('powerups', 'power'), ('pulses', 'pulse')):
        if after[field] > before[field]:
            events.append(name)
    if after['health'] < before['health']:
        events.append('hurt')
    if after['chase'] and not before['chase']:
        events.append('alert')
    if after['message'] != before['message'] and 'open the exit' in after['message']:
        events.append('locked')
    return events


def update_audio(audio, game, before):
    """Play event sounds once and apply mute/music levels after each frame."""
    if not audio['available']:
        return
    muted = game.get('muted', False)
    if muted != audio['muted']:
        audio['muted'] = muted
        if muted:
            pygame.mixer.pause()
        else:
            pygame.mixer.unpause()
    if audio['music'] is not None:
        audio['music'].set_volume(0.04 if game['state'] == 'PAUSED' else 0.12)
    if not muted:
        for name in sound_events(before, audio_snapshot(game)):
            if name in audio['sounds']:
                audio['sounds'][name].play()
