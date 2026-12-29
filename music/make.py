#!/usr/bin/env python3
"""Original bedroom-pop bed: python3 music/make.py MOOD SECONDS SEED out.wav"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

SR = 48000
KEYS = "C C# D Eb E F F# G Ab A Bb B".split()
CHORDS = {
    "maj7": (0, 4, 7, 11), "maj9": (0, 4, 11, 14), "add9": (0, 4, 7, 14), "6": (0, 4, 7, 9),
    "m7": (0, 3, 7, 10), "m9": (0, 3, 10, 14), "madd9": (0, 3, 7, 14), "m6": (0, 3, 7, 9),
    "7s": (0, 5, 7, 10), "sus2": (0, 2, 7, 12), "7": (0, 4, 7, 10),
}


def prog(text):  # "0maj9 9m7": semitones above the key + chord type
    out = []
    for c in text.split():
        root, kind = (c[:2], c[2:]) if c[:2] in ("10", "11") else (c[0], c[1:])
        out.append((int(root), CHORDS[kind]))
    return out


# bpm range, melody scale, resolving chord, progressions
MOODS = {
    "dreamy": dict(bpm=(72, 86), scale=(0, 2, 4, 7, 9), home="0maj9", progs=[
        "0maj9 9m7 5maj7 2m9", "0add9 4m7 2m9 5maj9", "5maj9 4m7 0maj7 9m9", "0maj7 10maj7 5maj9 0add9",
        "9m9 0maj7 2m7 77s", "0maj9 5m6 4m7 9m7"]),
    "tense": dict(bpm=(84, 96), scale=(0, 2, 3, 7, 8), home="0madd9", progs=[
        "0madd9 1maj7 0m7 10sus2", "0m9 8maj7 5m6 77s", "0madd9 6maj7 5m7 1maj7",
        "0m7 3maj7 2m7 1maj9", "0m9 0m6 8maj7 10add9"]),
    "playful": dict(bpm=(96, 112), scale=(0, 2, 4, 7, 9), home="06", progs=[
        "06 2m7 4m7 2m7", "0add9 57 06 77s", "06 10add9 5add9 0add9", "0maj7 37 2m7 1maj7",
        "56 0maj7 2m9 4m7"]),
    "sad": dict(bpm=(62, 74), scale=(0, 2, 3, 7, 10), home="0m9", progs=[
        "0m9 3maj7 10add9 5m7", "8maj7 3add9 5m9 0m7", "0madd9 5m9 8maj9 77s",
        "0m7 10sus2 8maj7 5m6", "5m7 0m9 1maj7 8maj9"]),
}
LEADS = ("bell", "square", "pluck", "vibes")
# kick, snare positions in beats; hats per beat
DRUMS = (((0, 2.5), (1, 3), 2), ((0, 1.75, 2), (1, 3), 2), ((0, 2), (2,), 2),
         ((0, 0.75, 2.5), (1, 3), 1), ((0, 2.25), (1, 3), 4))


def plan(mood, seconds, seed):
    """Everything the seed decides. Multipliers make neighbouring seeds always differ."""
    if mood not in MOODS:
        raise ValueError(f"unknown mood '{mood}' (use {', '.join(MOODS)})")
    if not 4 <= seconds <= 600:
        raise ValueError("SECONDS must be between 4 and 600")
    m, i = MOODS[mood], list(MOODS).index(mood)
    lo, hi = m["bpm"]
    target = lo + (seed * 5 + i) % (hi - lo + 1)
    bars = max(2, round(seconds * target / 240))
    return dict(mood=mood, key=(seed * 5 + i * 3) % 12, bpm=bars * 240 / seconds, bars=bars,
                prog=(seed + i) % len(m["progs"]), lead=LEADS[(seed + seed // 4) % 4],
                drums=(seed * 3 + seed // 5) % len(DRUMS))


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def env(n, attack, release):
    e = np.ones(n)
    a, r = min(n, int(attack * SR)), min(n, int(release * SR))
    e[:a] = np.linspace(0, 1, a)
    e[n - r:] *= np.linspace(1, 0, r)
    return e


def tone(freq, t, harmonics):
    return sum(a * np.sin(2 * np.pi * freq * h * t) for h, a in harmonics if freq * h < 9000)


def add(buf, start, sig, gain=1.0, pan=0.0):
    i = int(round(start * SR))
    sig = sig[:max(0, len(buf) - i)]
    if sig.ndim == 1:
        sig = np.stack([sig * (1 - pan), sig * (1 + pan)], 1)
    buf[i:i + len(sig)] += gain * sig


def pad(midi, dur, rng):
    t = np.arange(int((dur + 0.6) * SR)) / SR
    saw = [(h, h ** -1.7) for h in range(1, 7)]
    sides = [sum(tone(hz(midi) * 2 ** (c / 1200), t + rng.random(), saw) for c in (side, side * 0.3))
             for side in (-8, 8)]
    return np.stack(sides, 1) * env(len(t), 0.25, 0.7)[:, None] / 2


def bass(midi, dur):
    t = np.arange(int(dur * SR)) / SR
    return np.tanh(1.3 * tone(hz(midi), t, [(1, 1), (2, 0.25), (3, 0.08)])) * env(len(t), 0.012, 0.09) * np.exp(-0.5 * t)


def lead(kind, midi, dur):
    f = hz(midi)
    t = np.arange(int((dur + 0.7) * SR)) / SR
    if kind == "bell":
        s = tone(f, t, [(1, 1)]) * np.exp(-2.2 * t) + tone(f, t, [(2.76, 0.18)]) * np.exp(-7 * t)
    elif kind == "square":
        v = t + 0.0006 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / 0.3)
        s = tone(f, v, [(1, 0.8), (3, 0.2), (5, 0.07)]) * env(len(t), 0.03, 0.7)
    elif kind == "pluck":
        s = sum(tone(f, t, [(h, h ** -2)]) * np.exp(-(1.5 + h) * t) for h in range(1, 7))
    else:  # vibes
        s = (tone(f, t, [(1, 1)]) + tone(f, t, [(4, 0.1)]) * np.exp(-9 * t)) * np.exp(-1.6 * t) \
            * (1 + 0.25 * np.sin(2 * np.pi * 5.5 * t))
    return s * env(len(t), 0.006, 0.25)


def filt(x, freq, kind, order=2):
    return sosfilt(butter(order, freq, kind, fs=SR, output="sos"), x, axis=0)


def drum_kit(rng):
    t = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 * t + 70 / 30 * (1 - np.exp(-30 * t)))) * np.exp(-11 * t) * env(len(t), 0.002, 0.05)
    snare = (filt(rng.standard_normal(len(t)), [250, 4500], "bandpass") * 0.7 * np.exp(-18 * t)
             + 0.5 * np.sin(2 * np.pi * 185 * t) * np.exp(-25 * t)) * env(len(t), 0.002, 0.05)
    h = t[:int(0.08 * SR)]
    hat = filt(rng.standard_normal(len(h)), [6000, 10000], "bandpass") * np.exp(-60 * h) * env(len(h), 0.002, 0.01)
    return kick, snare, hat


def wobble(x):
    t = np.arange(len(x)) / SR
    pos = np.arange(len(x)) - SR * (0.0022 + 0.0016 * np.sin(2 * np.pi * 0.55 * t) + 0.00012 * np.sin(2 * np.pi * 6.3 * t))
    return np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)


def reverb(x, rng):
    t = np.arange(int(1.6 * SR)) / SR
    ir = filt(rng.standard_normal((len(t), 2)) * np.exp(-4 * t)[:, None], 4000, "lowpass")
    ir[:int(0.02 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


def melody_motif(rng):
    """Two bars as (beat, length, contour step); None contour = rest."""
    notes, beat = [], 0.0
    while beat < 8:
        length = min(float(rng.choice([0.5, 1, 1.5, 2], p=[0.3, 0.35, 0.2, 0.15])), 8 - beat)
        step = None if rng.random() < 0.2 and beat else int(rng.choice([-2, -1, 0, 1, 2, 3], p=[.12, .28, .1, .28, .14, .08]))
        notes.append((beat, length, step))
        beat += length
    return notes


def compose(p, seconds):
    rng = np.random.default_rng([list(MOODS).index(p["mood"]), p["seed"] % 2 ** 32])
    m, bars, key = MOODS[p["mood"]], p["bars"], p["key"]
    beat = seconds / bars / 4
    chords = prog(m["progs"][p["prog"]])
    home = prog(m["home"])[0]
    n = int(round(seconds * SR))
    music, drums = np.zeros((n, 2)), np.zeros((n, 2))
    kick, snare, hat = drum_kit(rng)
    kicks, snares, per_beat = DRUMS[p["drums"]]
    intro = min(4, max(1, bars // 8))
    mid = (round(bars * 0.52), round(bars * 0.72))
    motifs = [melody_motif(rng), melody_motif(rng)]
    base = 60 + (key if key <= 6 else key - 12)  # keeps every key in the same register
    scale = [base + 12 * o + s for o in (0, 1, 2) for s in m["scale"] if 65 <= base + 12 * o + s <= 81]
    pos = len(scale) // 2
    swing = float(rng.uniform(0.02, 0.09))

    for bar in range(bars):
        t0, last = bar * 4 * beat, bar == bars - 1
        root, shape = home if last else chords[bar % len(chords)]
        section = "intro" if bar < intro else "mid" if mid[0] <= bar < mid[1] else "main"
        notes = [base - 12 + (root + i) for i in shape]
        notes = [x + 12 if x < 52 else x - 12 if x > 69 else x for x in notes]  # smooth voicing
        for note in notes:
            add(music, t0, pad(note, 4 * beat, rng), 0.085)
        low = 36 + (key + root) % 12
        if section != "intro":
            hits = [(0, 3.8)] if last or section == "mid" else [(0, 1.4), (1.5, 0.5), (2.5, 1.3)]
            for b, length in hits:
                add(music, t0 + b * beat, bass(low, length * beat), 0.3 if section == "main" else 0.2)
        if last:
            add(music, t0, lead(p["lead"], min(scale, key=lambda s: (s % 12 != key, abs(s - base - 12))), 3 * beat), 0.17)
            add(drums, t0, kick, 0.35)
            break
        if section == "main":
            for b in kicks:
                add(drums, t0 + b * beat, kick, 0.42)
            for b in snares:
                add(drums, t0 + b * beat, snare, 0.17, 0.05)
            for k in range(4 * per_beat):
                b = k / per_beat + (swing if k % 2 else 0)
                add(drums, t0 + b * beat, hat, 0.035 * (1 if k % per_beat == 0 else 0.6) * rng.uniform(0.8, 1.2), 0.25)
        elif section == "mid":
            add(drums, t0, kick, 0.22)
            add(drums, t0 + 2 * beat, hat, 0.03, -0.25)
        if section == "intro" and bar < intro - 1:
            continue
        # the tune: motif A A B A by two-bar phrase, only the half belonging to this bar
        motif = motifs[(bar // 2) % 4 == 2]
        half = bar % 2
        tones = {(key + root + i) % 12 for i in shape}
        for b, length, step in motif:
            if not half * 4 <= b < half * 4 + 4 or step is None or (section != "main" and b % 2):
                continue
            pos = int(np.clip(pos + step, 0, len(scale) - 1))
            if pos in (0, len(scale) - 1):
                pos = len(scale) // 2
            note = scale[pos]
            if b % 2 == 0 or length >= 1.5:  # long and strong notes land on the chord
                note = min((x for x in range(note - 5, note + 6) if x % 12 in tones), key=lambda x: abs(x - note))
            add(music, t0 + (b % 4) * beat, lead(p["lead"], note, length * beat),
                0.12 if section == "main" else 0.09, float(rng.uniform(-0.2, 0.2)))

    mix = wobble(music) + drums
    return mix + 0.16 * reverb(wobble(music) + 0.25 * drums, rng)


def lufs(x):
    """ITU-R BS.1770 integrated loudness, 48 kHz coefficients."""
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    y = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y, axis=0)
    size, hop = int(0.4 * SR), int(0.1 * SR)
    power = np.array([(y[i:i + size] ** 2).mean(0).sum() for i in range(0, max(1, len(y) - size + 1), hop)])
    power = power[power > 10 ** ((-70 + 0.691) / 10)]
    power = power[power > power.mean() / 10]
    return -0.691 + 10 * np.log10(power.mean())


def true_peak(x):
    return float(np.abs(resample_poly(x, 4, 1, axis=0)).max())


def master(x, seconds):
    x = filt(filt(x, 30, "highpass"), 9000, "lowpass")
    x = x - 0.35 * filt(x, [1200, 3800], "bandpass", 1)  # room for the narrator
    fade = env(len(x), 0.02, min(2.0, seconds / 3))
    x = x * (fade ** 1.5)[:, None]
    x *= 10 ** ((-20 - lufs(x)) / 20)
    knee, top = 0.45, 0.7  # soft limiter, only touches rare peaks
    over = np.abs(x) > knee
    x[over] = np.sign(x[over]) * (knee + (top - knee) * np.tanh((np.abs(x[over]) - knee) / (top - knee)))
    return x * min(1.0, 10 ** (-2.3 / 20) / true_peak(x))


def write(path, x):
    wavfile.write(path, SR, np.round(np.clip(x, -1, 1) * 32767).astype(np.int16))


def render(mood, seconds, seed):
    p = dict(plan(mood, seconds, seed), seed=seed)
    return master(compose(p, seconds), seconds), p


def main(argv):
    if len(argv) != 4:
        sys.exit("usage: make.py MOOD SECONDS SEED out.wav")
    try:
        x, p = render(argv[0], float(argv[1]), int(argv[2]))
        write(argv[3], x)
    except (ValueError, OSError) as e:
        sys.exit(f"music: {e}")
    print(f"{p['mood']} key={KEYS[p['key']]} bpm={p['bpm']:.1f} prog={p['prog']} lead={p['lead']} drums={p['drums']}")


if __name__ == "__main__":
    main(sys.argv[1:])
