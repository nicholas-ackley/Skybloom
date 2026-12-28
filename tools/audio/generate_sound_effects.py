"""Generates the placeholder sound effects: bow, arrow and slime.

Run from the repo root:  python3 tools/audio/generate_sound_effects.py
Writes WAVs into skybloom-game/assets/Sounds/. Needs numpy.
Swap any of them for real recordings, keeping the same file names.
"""

import os
import wave

import numpy as np

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skybloom-game", "assets", "Sounds")
RATE = 44100
rng = np.random.default_rng(7)  # fixed, so every run makes the same sounds


def times(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def noise(t):
    return rng.uniform(-1, 1, len(t))


def band(sound, low, high):
    """Keeps only the pitches between low and high (Hz), with soft edges."""
    spectrum = np.fft.rfft(sound)
    hz = np.fft.rfftfreq(len(sound), 1 / RATE)
    keep = 1 / (1 + (low / np.maximum(hz, 1)) ** 4) / (1 + (hz / high) ** 4)
    return np.fft.irfft(spectrum * keep, len(sound))


def tone(hz):
    """A sine wave. hz is one pitch per sample, so it can slide."""
    return np.sin(2 * np.pi * np.cumsum(hz) / RATE)


def save(name, sound, volume):
    sound = sound / np.max(np.abs(sound)) * volume
    fade = min(len(sound) // 4, int(RATE * 0.01))  # no click at the end
    sound[-fade:] *= np.linspace(1, 0, fade)
    os.makedirs(OUT_DIR, exist_ok=True)
    with wave.open(os.path.join(OUT_DIR, name), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((sound * 32767).astype("<i2").tobytes())


def bow_draw():
    """Wood and string creaking: little ticks that get faster and higher as it tightens."""
    t = times(0.9)
    sound = band(noise(t), 300, 1200) * 0.05 * (t / 0.9)
    at = 0.03
    while at < 0.85:
        tick = times(0.03)
        pitch = 260 + 420 * at / 0.9 + rng.uniform(-30, 30)
        creak = np.exp(-tick * 160) * (np.sin(2 * np.pi * pitch * tick) + 0.5 * np.sin(2 * np.pi * pitch * 2.7 * tick))
        start = int(at * RATE)
        end = min(start + len(tick), len(sound))
        sound[start:end] += creak[:end - start] * rng.uniform(0.5, 1.0)
        at += rng.uniform(0.8, 1.2) * (0.045 - 0.022 * at / 0.9)
    return sound


def bow_release():
    """The string snapping forward (twang), then the arrow rushing off (whoosh)."""
    t = times(0.42)
    pitch = 150 + 70 * np.exp(-t * 30)
    twang = sum(tone(pitch * n) * np.exp(-t * (11 + 5 * n)) / n for n in range(1, 6))
    snap = band(noise(t), 900, 5000) * np.exp(-t * 90) * 2.5
    whoosh = band(noise(t), 1200, 4500) * np.minimum(t / 0.05, 1) * np.exp(-t * 11) * 2.0
    return twang * 0.6 + snap + whoosh


def arrow_hit():
    """A dull wooden thunk with the shaft rattling after it."""
    t = times(0.22)
    thunk = tone(110 + 130 * np.exp(-t * 60)) * np.exp(-t * 32)
    knock = band(noise(t), 300, 2200) * np.exp(-t * 80) * 2.0
    rattle = tone(np.full(len(t), 410.0)) * np.exp(-t * 28) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * t)) * 0.25
    return thunk + knock + rattle


def slime_hit():
    """Gushy: a wet slap, a squelch that slides down and up, then bubbles."""
    t = times(0.45)
    slap = band(noise(t), 200, 1600) * np.exp(-t * 45) * 2.5
    # Wobbling the volume of low noise quickly is what makes it sound wet
    wobble = 0.5 + 0.5 * tone(34 - 40 * t)
    squelch = band(noise(t), 250, 950) * wobble * np.minimum(t / 0.02, 1) * np.exp(-t * 9) * 2.2
    body = tone(95 + 210 * np.exp(-t * 22) + 260 * t) * np.exp(-t * 13) * 0.8
    sound = slap + squelch + body
    for at, pitch in ((0.10, 330), (0.16, 250), (0.215, 420), (0.29, 300)):
        b = times(0.055)
        bubble = tone(pitch * (1 + 9 * b)) * np.sin(np.pi * b / 0.055) ** 2
        start = int(at * RATE)
        sound[start:start + len(b)] += bubble * 0.45 * (1 - at)
    return sound


if __name__ == "__main__":
    save("bow_draw.wav", bow_draw(), 0.35)
    save("bow_release.wav", bow_release(), 0.7)
    save("arrow_hit.wav", arrow_hit(), 0.6)
    save("slime_hit.wav", slime_hit(), 0.8)
