"""Synthesize original chiptune music and sound effects for Maze Adventure.

Every file is generated with the standard library. Nothing here is a copied
recording. Run this script to rebuild assets/sounds.
"""

import math
import random
import struct
import wave
from pathlib import Path

def note_frequencies():
    """Return the local note table used by the original melody."""
    return {
        'D2': 73.42, 'E2': 82.41, 'F2': 87.31, 'G2': 98.00, 'A2': 110.00,
        'E4': 329.63, 'G4': 392.00, 'A4': 440.00, 'B4': 493.88,
        'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'G5': 783.99,
        'C6': 1046.50, 'E6': 1318.51, 'G6': 1567.98, 'A5': 880.00,
    }


def envelope(index, total, attack=0.012, release=0.04):
    """Smooth the start and end of a note so speakers do not pop."""
    if total <= 1:
        return 0.0
    attack_n = max(1, int(22050 * attack))
    release_n = max(1, int(22050 * release))
    start = min(1.0, index / attack_n)
    end = min(1.0, (total - 1 - index) / release_n)
    return start * end


def tone(frequency, duration, volume, kind='square', duty=0.25):
    """Render one voice. Phase runs continuously inside the note."""
    count = max(1, int(22050 * duration))
    phase = 0.0
    step = frequency / 22050
    samples = []
    for index in range(count):
        if kind == 'square':
            sample = 1.0 if phase < duty else -1.0
        elif kind == 'triangle':
            sample = 4.0 * abs(phase - 0.5) - 1.0
        else:
            sample = math.sin(2 * math.pi * phase)
        samples.append(sample * volume * envelope(index, count))
        phase = (phase + step) % 1.0
    return samples


def sweep(start, end, duration, volume):
    """Rise or fall in pitch, used for the portal."""
    count = max(1, int(22050 * duration))
    phase = 0.0
    samples = []
    for index in range(count):
        blend = index / (count - 1)
        frequency = start + (end - start) * blend
        sample = math.sin(2 * math.pi * phase)
        shape = math.sin(math.pi * blend)
        samples.append(sample * volume * shape)
        phase = (phase + frequency / 22050) % 1.0
    return samples


def noise(duration, volume, seed):
    """Short burst of noise for footsteps and impacts."""
    count = max(1, int(22050 * duration))
    rng = random.Random(seed)
    samples = []
    for index in range(count):
        fade = 1.0 - index / count
        samples.append(rng.uniform(-1.0, 1.0) * volume * fade * fade)
    return samples


def mix(tracks):
    """Add voices together and keep the peak inside a safe range."""
    length = max(len(track) for track in tracks)
    mixed = [0.0] * length
    for track in tracks:
        for index, sample in enumerate(track):
            mixed[index] += sample
    peak = max(max(abs(sample) for sample in mixed), 1e-6)
    scale = 0.9 / peak
    return [max(-1.0, min(1.0, sample * scale)) for sample in mixed]


def save(name, samples):
    """Write a 16-bit mono WAV at the mixer rate."""
    output = Path(__file__).resolve().parent / 'assets' / 'sounds'
    output.mkdir(parents=True, exist_ok=True)
    path = output / f'{name}.wav'
    with wave.open(str(path), 'w') as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(22050)
        frames = b''.join(struct.pack('<h', int(sample * 32767))
                          for sample in samples)
        handle.writeframes(frames)
    return path


def place(buffer, start, samples):
    """Mix a voice into a timeline at an explicit starting offset."""
    begin = int(start * 22050)
    for index, sample in enumerate(samples):
        if begin + index < len(buffer):
            buffer[begin + index] += sample


def drum_hit(kind):
    """Synthesize a punchy kick or a noise-and-tone snare, without samples."""
    if kind == 'snare':
        return mix([noise(.14, .5, 81), tone(185, .11, .18, 'triangle')])
    samples = []
    phase = 0.0
    for index in range(int(22050 * .22)):
        time = index / 22050
        frequency = 46 + 115 * math.exp(-time * 35)
        phase += frequency / 22050
        samples.append(math.sin(2 * math.pi * phase) * math.exp(-time * 19))
    return samples


def music():
    """Thirty-second, 128 BPM dungeon groove with four evolving sections."""
    beat = 60 / 128
    length = int(22050 * beat * 64)
    lead, bass, drums, harmony = ([0.0] * length for _ in range(4))
    chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    kick, snare = drum_hit('kick'), drum_hit('snare')
    motif = (0, 2, 1, 2, 0, 1, 2, 1)
    for bar in range(16):
        start = bar * 4 * beat
        chord = chords[bar % 4]
        section = bar // 4
        # Syncopated triangle bass with octave accents.
        for index, offset in enumerate((0, .75, 1.5, 2, 2.75, 3.5)):
            midi = chord[0] - 12 + (12 if index == 4 else 0)
            frequency = 440 * 2 ** ((midi - 69) / 12)
            place(bass, start + offset * beat,
                  tone(frequency, beat * .42, .32, 'triangle'))
        for step in range(8):
            onset = start + step * beat / 2
            midi = chord[motif[(step + (2 if section == 3 else 0)) % 8]]
            frequency = 440 * 2 ** ((midi + 12 - 69) / 12)
            voice = tone(frequency, beat * .35,
                         .13 if section != 2 else .07, 'triangle')
            place(lead, onset, voice)
            place(lead, onset + beat * .75, [sample * .24 for sample in voice])
            place(drums, onset, noise(.035, .07 if step % 2 else .10,
                                       seed=bar * 8 + step))
            if section in (1, 3):
                arp = 440 * 2 ** ((chord[step % 3] + 12 - 69) / 12)
                place(harmony, onset + beat / 4,
                      tone(arp, beat * .18, .045, 'square', .18))
        for pulse in range(4):
            if section != 2 or pulse % 2 == 0:
                place(drums, start + pulse * beat, [sample * .48 for sample in kick])
            if pulse % 2:
                place(drums, start + pulse * beat,
                      [sample * .22 for sample in snare])
        if bar % 4 == 3:
            for offset in (3.25, 3.5, 3.75):
                place(drums, start + offset * beat,
                      [sample * .11 for sample in snare])
    result = mix([lead, bass, drums, harmony])
    # Brief edge taper prevents a click when the PCM loop wraps.
    for index in range(220):
        result[index] *= index / 220
        result[-index - 1] *= index / 220
    return result


def build():
    """Write the music loop and every gameplay effect."""
    files = {
        'music': music(),
        'power': _sequence([('C5', .08), ('E5', .08), ('A5', .18)], .25, 'sine'),
        'pulse': mix([sweep(180, 1100, .4, .4), noise(.12, .15, 44)]),
        'step': noise(0.05, 0.35, seed=1),
        'bump': noise(0.04, 0.22, seed=2),
        'coin': _sequence([('C6', 0.07), ('E6', 0.07), ('G6', 0.12)], 0.28),
        'chest': _sequence(
            [('C5', 0.08), ('E5', 0.08), ('G5', 0.08), ('C6', 0.16)],
            0.22, 'triangle'),
        'key': _sequence([('A5', 0.09), ('C6', 0.09), ('E6', 0.14)], 0.2, 'sine'),
        'hurt': mix([
            noise(0.18, 0.35, seed=9),
            tone(180, 0.16, 0.3, 'square', 0.5),
        ]),
        'portal': sweep(280, 880, 0.55, 0.35),
        'locked': tone(98, 0.16, 0.4, 'square', 0.5),
        'menu': tone(660, 0.05, 0.25, 'sine'),
        'confirm': _sequence([('C5', 0.07), ('G5', 0.1)], 0.22, 'sine'),
        'win': _sequence(
            [('C5', 0.12), ('E5', 0.12), ('G5', 0.12), ('C6', 0.28)],
            0.2, 'square'),
        'lose': mix([
            tone(392, 0.18, 0.25, 'square'),
            _delayed(tone(311, 0.2, 0.25, 'square'), 0.16),
            _delayed(tone(233, 0.34, 0.28, 'triangle'), 0.32),
        ]),
        'alert': mix([
            tone(740, 0.07, 0.25, 'square'),
            _delayed(tone(740, 0.07, 0.25, 'square'), 0.1),
            _delayed(tone(988, 0.12, 0.22, 'square'), 0.2),
        ]),
    }
    for name, samples in files.items():
        path = save(name, samples)
        print(path.name, len(samples))


def _sequence(notes, volume, kind='square'):
    """Concatenate pitched notes into a short melodic effect."""
    tracks = []
    start = 0.0
    for name, duration in notes:
        tracks.append(_delayed(tone(note_frequencies()[name], duration, volume, kind), start))
        start += duration
    return mix(tracks)


def _delayed(samples, delay):
    """Prefix a voice with silence before mixing."""
    gap = [0.0] * int(22050 * delay)
    return gap + samples


if __name__ == '__main__':
    build()
