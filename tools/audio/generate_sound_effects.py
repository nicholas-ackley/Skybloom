"""Generates the placeholder sound effects: bow, arrow, slime, doors, leaves, fire, fishing and menus.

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


def save(name, sound, volume, loops=False):
    sound = sound / np.max(np.abs(sound)) * volume
    if not loops:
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


def door_open():
    """The latch clicking, then hinges creaking as the pitch wanders up."""
    t = times(0.75)
    click = band(noise(t), 1200, 5000) * np.exp(-t * 120) * 1.2
    wood = tone(130 + 60 * np.exp(-t * 50)) * np.exp(-t * 30) * 0.7
    pitch = 190 + 170 * t + 22 * np.sin(2 * np.pi * 5 * t)
    # A stick-slip buzz (many harmonics) is what makes a hinge creak
    creak = sum(tone(pitch * n) / n for n in range(1, 9))
    creak = band(creak * (0.6 + 0.4 * band(noise(t), 5, 40) * 6), 350, 2600)
    creak *= np.clip((t - 0.1) / 0.12, 0, 1) * np.clip((0.72 - t) / 0.25, 0, 1)
    return click + wood + creak * 0.55


def door_close():
    """A low thud with the latch clicking just after it."""
    t = times(0.35)
    thud = tone(85 + 90 * np.exp(-t * 45)) * np.exp(-t * 20)
    knock = band(noise(t), 150, 1200) * np.exp(-t * 50) * 2.0
    late = np.maximum(t - 0.07, 0)
    latch = band(noise(t), 1500, 5000) * np.exp(-late * 150) * (t > 0.07) * 0.7
    return thud + knock + latch


def leaves_rustle():
    """A handful of short, bright scratches."""
    t = times(0.45)
    sound = np.zeros(len(t))
    for at in np.sort(rng.uniform(0, 0.3, 14)):
        s = times(rng.uniform(0.04, 0.12))
        scratch = band(noise(s), 2000, 7500) * np.sin(np.pi * s / s[-1]) ** 2
        start = int(at * RATE)
        sound[start:start + len(s)] += scratch * rng.uniform(0.4, 1.0) * (1 - at)
    return sound


def fire_crackle():
    """Four seconds of fire that loops: a low rumble with random pops."""
    seconds = 4.0
    t = times(seconds)
    sound = band(noise(t), 90, 500)  # made in one FFT, so its ends already meet
    sound *= 0.12 / sound.std()
    for at in rng.uniform(0, seconds - 0.05, 46):
        s = times(0.03)
        pop = band(noise(s), 900, 6000) * np.exp(-s * rng.uniform(140, 320))
        start = int(at * RATE)
        sound[start:start + len(s)] += pop * rng.uniform(0.3, 1.6)
    return sound


def pole_cast():
    """The pole whipping through the air: a short whoosh that rises and falls."""
    t = times(0.28)
    swell = np.sin(np.pi * t / t[-1]) ** 2
    return band(noise(t), 700, 2600) * swell + band(noise(t), 2500, 6000) * swell ** 4 * 0.6


def water_plop():
    """Something small dropping into water: a bubble sliding up in pitch, and a little spray."""
    t = times(0.4)
    bubble = tone(260 + 520 * np.clip(t / 0.12, 0, 1)) * np.exp(-t * 22) * np.clip(t / 0.004, 0, 1)
    spray = band(noise(t), 1200, 5000)
    return bubble + 0.22 * spray / spray.std() * np.exp(-t * 14)


def menu_click():
    """An 8-bit blip: a square wave that jumps up a note."""
    t = times(0.07)
    square = np.sign(tone(np.where(t < 0.025, 660, 990)))
    return np.round(square * np.exp(-t * 45) * 8) / 8  # few volume steps, like an old console


def menu_hover():
    """A light, low pop."""
    t = times(0.06)
    return tone(200 + 180 * np.exp(-t * 60)) * np.exp(-t * 70) * np.clip(t / 0.003, 0, 1)


if __name__ == "__main__":
    save("bow_draw.wav", bow_draw(), 0.35)
    save("bow_release.wav", bow_release(), 0.7)
    save("arrow_hit.wav", arrow_hit(), 0.6)
    save("slime_hit.wav", slime_hit(), 0.8)
    save("door_open.wav", door_open(), 0.45)
    save("door_close.wav", door_close(), 0.45)
    noise(times(15.0))  # as much randomness as the old wind gust used, so the sounds below stay the same
    save("leaves_rustle.wav", leaves_rustle(), 0.35)
    save("fire_crackle.wav", fire_crackle(), 0.4, loops=True)
    save("pole_cast.wav", pole_cast(), 0.35)
    save("water_plop.wav", water_plop(), 0.5)
    save("menu_click.wav", menu_click(), 0.4)
    save("menu_hover.wav", menu_hover(), 0.5)
