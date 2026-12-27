"""Voice lines + synthesised background sound for "The Weather" -> WAV.

Runs in normal Python, not Blender:  python soundtrack.py MODEL.onnx VOICES.bin OUT.wav
Needs: pip install kokoro-onnx soundfile numpy
"""
import sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

SR = 48000
LENGTHS = [5, 4, 4, 4, 4, 5, 5, 5, 5, 5]  # shot seconds, as in shots.py
NARR, BRO, PRIEST, BRIDE = "am_michael", "am_fenrir", "bm_george", "af_heart"
# shot, start within shot, latest end within shot, voice, text
LINES = [
    (1, .2, 4.9, NARR, "In this town, we don't discuss feelings. We discuss the weather."),
    (2, .3, 3.8, NARR, "Bit cloudy, means bankruptcy."),
    (3, .3, 3.8, NARR, "Some wind, means she took the kids."),
    (4, .1, 1.5, PRIEST, "Do you take this man?"),
    (4, 1.65, 3.8, BRIDE, "Sunny through Thursday."),
    (5, .15, 3.9, NARR, "The only therapist is the weatherman. He gets me."),
    (6, .1, 1.8, NARR, "Six years of silence."),
    (6, 2.0, 4.0, BRO, "Raining there?"),
    (7, .1, 1.95, NARR, "July. Not one cloud."),
    (7, 2.2, 4.0, NARR, "Pouring."),
    (8, 1.4, 4.0, NARR, "He lives across the street."),
    (9, .5, 4.5, NARR, "And he hugged me. First time in my life."),
    (10, .75, 3.5, BRO, "Should clear up by Thursday."),
]
rng = np.random.default_rng(4)
START = np.cumsum([0] + LENGTHS)
N = int(START[-1] * SR)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def noise(sec, lo, hi):
    n = int(sec * SR)
    f = np.fft.rfft(rng.normal(size=n))
    hz = np.fft.rfftfreq(n, 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(hz, 1)) ** 4) / (1 + (hz / hi) ** 4)
    x = np.fft.irfft(f, n)
    return x / np.abs(x).max()


def fade(x, s=.12):
    k = min(int(s * SR), len(x) // 2)
    x = x.copy()
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def birds(sec, count):
    out = np.zeros(int(sec * SR))
    for _ in range(count):
        at, base = rng.uniform(.1, sec - .6), rng.uniform(2600, 4200)
        for i in range(rng.integers(2, 5)):
            c = t(.075)
            chirp = np.sin(2 * np.pi * (base * c + 5000 * c ** 2)) * np.hanning(len(c))
            k = int((at + i * .11) * SR)
            out[k:k + len(c)] += chirp[:max(0, len(out) - k)]
    return out


def ring(sec):
    c = t(sec)
    return fade((np.sin(2 * np.pi * 440 * c) + np.sin(2 * np.pi * 480 * c)) * (np.sin(2 * np.pi * 20 * c) > 0) * .5, .02)


def background():
    bed = np.zeros(N)
    for i, sec in enumerate(LENGTHS, 1):
        if i == 3:
            c = t(sec)
            x = noise(sec, 150, 700) * (.13 + .07 * np.sin(2 * np.pi * .45 * c))
        elif i == 5:
            x = noise(sec, 200, 1200) * .015 + np.sin(2 * np.pi * 100 * t(sec)) * .012
        elif i in (2, 6):
            x = noise(sec, 100, 500) * .018
        else:
            x = noise(sec, 150, 600) * .02 + birds(sec, 3) * .035
        k = int(START[i - 1] * SR)
        bed[k:k + len(x)] += fade(x)
    k = int((START[4] + 4 - .55) * SR)  # phone rings into shot 6
    r = ring(.5) * .1
    bed[k:k + len(r)] += r
    return bed


def main(model, voices, out):
    tts, voice = Kokoro(model, voices), np.zeros(N)
    late = False
    for shot, at, end, who, line in LINES:
        speed = 1.0
        while True:
            x, sr = tts.create(line, voice=who, speed=speed, lang="en-gb" if who[0] == "b" else "en-us")
            idx = np.flatnonzero(np.abs(x) > .01)
            x = x[max(0, idx[0] - 400):idx[-1] + 1200]
            d = len(x) / sr
            if d <= end - at or speed >= 1.3:
                break
            speed += .1
        late |= d > end - at
        print(f"shot {shot:2} {at:.2f}-{at + d:.2f}s (limit {end}) speed {speed:.1f} {'TOO LONG ' if d > end - at else ''}{line}")
        x = np.interp(np.arange(int(d * SR)) / SR, np.arange(len(x)) / sr, x)
        x = fade(x / np.sqrt(np.mean(x ** 2)) * .11, .01)
        k = int((START[shot - 1] + at) * SR)
        voice[k:k + len(x)] += x
    mix = np.tanh((voice + background()) * 1.1)
    sf.write(out, np.column_stack([mix, mix]) * .89, SR, subtype="PCM_16")
    if late:
        sys.exit("some lines run past their slot")


if __name__ == "__main__":
    main(*sys.argv[1:4])
