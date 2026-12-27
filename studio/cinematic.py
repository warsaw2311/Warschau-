"""Cinematic / motivational soundtrack: deep narrator + synthesised orchestral score.

  python cinematic.py MODEL.onnx VOICES.bin OUT.wav [VOICE_ONLY.wav]   (same needs as soundtrack.py)
"""
import sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from soundtrack import LINES, N, NARR, SR, START, background, fade, noise, rng, t

DEEP = "am_onyx"
DEEPER = .96   # narrator playback rate: lower = deeper and slower
A3 = 220.0


def hz(semi):
    return A3 * 2 ** (semi / 12)


# one chord per shot, semitones from A3: Am F C G | Am F G (silence) C ... C
CHORDS = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5), (0, 3, 7), (-4, 0, 3), (-2, 2, 5), None, (3, 7, 10), (3, 7, 10)]
LEVEL = [.35, .5, .65, .8, .45, .35, .8, 0, 1.0, .7]


def add(buf, x, sec):
    k = int(sec * SR)
    x = x[:max(0, len(buf) - k)]
    buf[k:k + len(x)] += x


def piano(f, sec, vel=1.0):
    c = t(sec)
    x = sum(np.sin(2 * np.pi * f * n * (1 + .0004 * n * n) * c) * np.exp(-c * (1.1 + .7 * n)) / n ** 1.5 for n in range(1, 8))
    return fade(x, .006) * vel


def strings(f, sec, bright):
    c, x = t(sec), 0
    for det in (-.004, 0, .0045):
        vib = .0025 * np.sin(2 * np.pi * 5.2 * c + det * 900) / 5.2
        for n in range(1, 13):
            if f * n < 9000:
                x = x + np.sin(2 * np.pi * f * n * (1 + det) * (c + vib) + rng.uniform(0, 6.28)) * np.exp(-n / (2 + 5 * bright)) / n ** .5
    return fade(x / 3, .7)


def drum(sec=1.6):
    c = t(sec)
    body = np.sin(2 * np.pi * (48 * c + 5.5 * (1 - np.exp(-c * 16)))) * np.exp(-c * 4)
    return body + noise(sec, 80, 900) * np.exp(-c * 28) * .5


def boom(sec=3.5):
    c = t(sec)
    return np.sin(2 * np.pi * (33 * c + 6 * (1 - np.exp(-c * 6)))) * np.exp(-c * 1.5) + noise(sec, 40, 300) * np.exp(-c * 3) * .5


def reverb(x, sec, wet):
    """Stereo hall: convolve with two different decaying noise tails."""
    n, out = len(x) + int(sec * SR), []
    X = np.fft.rfft(x, n)
    for _ in range(2):
        ir = noise(sec, 180, 4500) * np.exp(-t(sec) * 6.5 / sec)
        ir[:int(.018 * SR)] = 0
        ir /= np.sqrt(np.sum(ir ** 2))
        out.append(x + wet * np.fft.irfft(X * np.fft.rfft(ir, n), n)[:len(x)])
    return np.column_stack(out)


def score():
    keys, strs, hits = np.zeros(N), np.zeros(N), np.zeros(N)
    for i, ch in enumerate(CHORDS):
        if ch is None:
            continue
        s, d, lv = START[i], START[i + 1] - START[i], LEVEL[i]
        tail = .5 if CHORDS[min(i + 1, 9)] else 0
        for n in ch:
            add(strs, strings(hz(n), d + tail, lv) * lv * .12, s)
            if lv > .75:
                add(strs, strings(hz(n + 12), d + tail, lv) * lv * .06, s)
        add(strs, strings(hz(ch[0] - 24), d + tail, .2) * lv * .22, s)
        # rolling eighth-note piano
        pat = [ch[0], ch[1], ch[2], ch[0] + 12, ch[2], ch[1]]
        step = .5 if lv < .6 else .25
        for k in range(int(d / step)):
            add(keys, piano(hz(pat[k % 6]), min(2.5, d - k * step) if not tail else 2.5, .16 + .1 * lv), s + k * step)
        add(keys, piano(hz(ch[0] - 12), 3 if tail else d, .3), s)
        if i in (2, 3, 6, 8):
            beats = [0, 1, 1.5, 2, 3, 3.5, 4, 4.5]
            for b in beats:
                if b < d - .3:
                    add(hits, drum() * lv * (.42 if b == int(b) else .26), s + b)
    # melody over the hug
    for at, n in ((0, 15), (.75, 19), (1.5, 22), (2.5, 20), (3.25, 19), (4, 17), (5, 15)):
        add(strs, strings(hz(n), 1.3, .8) * .13, START[8] + at)
    # riser into the silence of shot 8, then the hits
    c = t(1.7)
    add(hits, noise(1.7, 500, 6000) * (c / 1.7) ** 3 * .35, START[7] - 1.7)
    for at, v in ((.02, .5), (START[7], .75), (START[7] + 3.3, .8), (START[8], .9), (START[9] + 2.25, .9)):
        add(hits, boom() * v, at)
    # final chord lands after "Thursday"
    for n in (-21, -9, 3, 7, 10, 15):
        add(keys, piano(hz(n), 2.7, .3), START[9] + 2.25)
    dry = np.stack([keys * .8, strs * .9, hits * .8]).sum(0)
    # hard cut for shot 8: only the ring-out of the hit remains
    return reverb(dry, 2.6, .55)


def voices(model, path):
    tts, out, late = Kokoro(model, path), np.zeros(N), False
    for shot, at, end, who, line in LINES:
        narr = who == NARR
        speed = .9
        while True:
            x, sr = tts.create(line, voice=DEEP if narr else who, speed=speed, lang="en-gb" if who[0] == "b" else "en-us")
            idx = np.flatnonzero(np.abs(x) > .01)
            x = x[max(0, idx[0] - 400):idx[-1] + 1500]
            rate = DEEPER if narr else 1
            d = len(x) / sr / rate
            if d <= end - at or speed >= 1.3:
                break
            speed += .05
        late |= d > end - at
        print(f"shot {shot:2} {at:.2f}-{at + d:.2f}s (limit {end}) speed {speed:.2f} {'TOO LONG ' if d > end - at else ''}{line}")
        x = np.interp(np.arange(int(d * SR)) / SR, np.arange(len(x)) / sr / rate, x)
        if narr:  # chest: lift the lows
            f = np.fft.rfft(x)
            f *= 1 + .35 / (1 + (np.fft.rfftfreq(len(x), 1 / SR) / 190) ** 4)
            x = np.fft.irfft(f, len(x))
        x = np.tanh(x / np.sqrt(np.mean(x ** 2)) * .16) * .9
        add(out, fade(x, .01), START[shot - 1] + at)
    return out, late


def main(model, path, dest):
    v, late = voices(model, path)
    music = score()
    k = int(.25 * SR)  # duck the music under speech
    env = np.convolve(np.pad((np.abs(v) > .01).astype(float), k, mode="edge")[::48], np.ones(2 * k // 48) / (2 * k // 48), "same")
    env = np.interp(np.arange(N), np.arange(len(env)) * 48 - k, np.minimum(1, env * 1.6))
    music = music / np.abs(music).max() * .95 * (1 - .74 * env)[:, None]
    voice = reverb(v, 1.2, .07)
    mix = voice + music + background()[:, None] * .45
    mix[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))[:, None]
    r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    for shot, at, end, *_ in LINES:
        a = int((START[shot - 1] + at) * SR)
        b = a + int(1.0 * SR)
        print(f"shot {shot:2} voice over music: {r(voice[a:b]) - r(music[a:b]):+.1f} dB")
    if len(sys.argv) > 4:  # optional: voice on its own, for checking
        sf.write(sys.argv[4], voice * .89, SR, subtype="PCM_16")
    sf.write(dest, np.tanh(mix) * .89, SR, subtype="PCM_16")
    if late:
        sys.exit("some lines run past their slot")


if __name__ == "__main__":
    main(*sys.argv[1:4])
