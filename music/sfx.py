#!/usr/bin/env python3
"""One short synthesised effect: python3 music/sfx.py NAME out.wav"""
import sys

import numpy as np

from make import SR, env, filt, write


def t(sec):
    return np.arange(int(sec * SR)) / SR


def noise(n, seed=1):
    return np.random.default_rng(seed).standard_normal(n)


def sweep(f):
    """Sine following a per-sample frequency array."""
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def moving_band(x, centres):
    """Band-passed noise whose centre moves: crossfade between fixed bands."""
    bands = np.geomspace(centres.min(), centres.max(), 8)
    pos = np.interp(np.log(centres), np.log(bands), np.arange(8))
    return sum(filt(x, [f / 1.3, f * 1.3], "bandpass") * np.clip(1 - np.abs(pos - i), 0, 1)
               for i, f in enumerate(bands))


def hit(x, start, sig, gain=1.0):
    i = int(start * SR)
    x[i:i + len(sig)] += gain * sig[:len(x) - i]


def whoosh():
    u = np.linspace(0, 1, len(t(0.6)))
    return moving_band(noise(len(u)), 300 + 2700 * np.sin(np.pi * u) ** 2) * np.sin(np.pi * u) ** 2


def thud():
    s = t(0.45)
    return sweep(45 + 90 * np.exp(-25 * s)) * np.exp(-10 * s) + 0.6 * filt(noise(len(s)), 300, "lowpass") * np.exp(-30 * s)


def pop():
    s = t(0.12)
    return sweep(300 + 900 * (s / 0.12) ** 0.5) * np.exp(-35 * s)


def sting():
    s = t(1.3)
    chord = sum(np.sin(2 * np.pi * f * h * s) / h ** 1.4 for f in (146.8, 155.6, 220, 311) for h in range(1, 9))
    return chord * np.exp(-2.8 * s) * (1 + 0.3 * np.sin(2 * np.pi * 9 * s))


def knock():
    s = t(0.12)
    one = (np.sin(2 * np.pi * 190 * s) + 0.5 * np.sin(2 * np.pi * 430 * s)
           + 0.6 * filt(noise(len(s)), [500, 2500], "bandpass")) * np.exp(-45 * s)
    x = np.zeros(len(t(0.65)))
    for start in (0, 0.19, 0.38):
        hit(x, start, one)
    return x


def footsteps():
    s = t(0.16)
    x = np.zeros(len(t(1.4)))
    for i in range(4):
        step = (filt(noise(len(s), i + 2), [120, 1400 + 200 * (i % 2)], "bandpass") * np.exp(-35 * s)
                + 0.8 * np.sin(2 * np.pi * 85 * s) * np.exp(-40 * s)) * env(len(s), 0.004, 0.03)
        hit(x, i * 0.34, step, 1 - 0.15 * (i % 2))
    return x


def sparkle():
    x = np.zeros(len(t(1.1)))
    for i, f in enumerate((1568, 2093, 2637, 3136, 2349, 3520, 4186)):
        s = t(0.45)
        hit(x, i * 0.085, np.sin(2 * np.pi * f * s) * np.exp(-11 * s) * env(len(s), 0.003, 0.05), 1 - i * 0.07)
    return x


def crack():
    x = np.zeros(len(t(0.4)))
    for i, (start, gain) in enumerate(((0, 1), (0.018, 0.5), (0.045, 0.8), (0.11, 0.3), (0.17, 0.15))):
        s = t(0.07)
        hit(x, start, filt(noise(len(s), i + 9), [900, 7000], "bandpass") * np.exp(-90 * s), gain)
    s = t(0.4)
    return x + 0.4 * filt(noise(len(s)), 500, "lowpass") * np.exp(-20 * s)


def riser():
    u = np.linspace(0, 1, len(t(1.5)))
    f = 150 * 2 ** (2.5 * u)
    return (0.5 * sweep(f) + 0.35 * sweep(f * 1.008) + 0.6 * moving_band(noise(len(u)), 300 + 3000 * u ** 2)) * u ** 2


def bell():
    s = t(1.4)
    return sum(a * np.sin(2 * np.pi * 660 * r * s) * np.exp(-d * s)
               for r, a, d in ((1, 1, 2.5), (2.0, 0.5, 3.5), (2.76, 0.35, 5), (5.4, 0.15, 8)))


SFX = {f.__name__: f for f in (whoosh, thud, pop, sting, knock, footsteps, sparkle, crack, riser, bell)}


def render(name):
    if name not in SFX:
        raise ValueError(f"unknown effect '{name}' (use {', '.join(SFX)})")
    x = filt(SFX[name](), 30, "highpass")
    x = x * env(len(x), 0.002, 0.03 if name == "riser" else 0.08)
    x *= 10 ** (-6 / 20) / np.abs(x).max()
    return np.stack([x, x], 1)


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: sfx.py NAME out.wav")
    try:
        write(argv[1], render(argv[0]))
    except (ValueError, OSError) as e:
        sys.exit(f"sfx: {e}")


if __name__ == "__main__":
    main(sys.argv[1:])
