import pygame
import struct
import math


_initialized = False


def _ensure_mixer():
    global _initialized
    if not _initialized:
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
        except pygame.error:
            pass
        _initialized = True


_sound_cache = {}


def play_sound(sound_type):
    _ensure_mixer()
    sounds = {
        "jump": (440, 100),
        "coin": (880, 80),
        "powerup": (660, 200),
        "hit": (220, 200),
        "stomp": (330, 100),
        "one_up": (550, 200),
        "star": (770, 100),
        "goal": (990, 300),
        "break": (300, 80),
        "bump": (200, 60),
        "death": (180, 400),
        "gameover": (150, 600),
    }
    if sound_type in sounds:
        freq, dur = sounds[sound_type]
        _beep(freq, dur)


def _beep(frequency, duration_ms):
    key = (frequency, duration_ms)
    if key in _sound_cache:
        _sound_cache[key].play()
        return

    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    if n_samples == 0:
        return

    samples = []
    for i in range(n_samples):
        t = i / sample_rate
        # Sine wave with envelope (fade out)
        envelope = max(0.0, 1.0 - (i / n_samples) * 0.5)
        value = int(32767 * 0.3 * envelope * math.sin(2 * math.pi * frequency * t))
        value = max(-32768, min(32767, value))
        samples.append(struct.pack("<h", value))

    raw_bytes = b"".join(samples)
    try:
        sound = pygame.mixer.Sound(buffer=raw_bytes)
        _sound_cache[key] = sound
        sound.play()
    except pygame.error:
        pass
