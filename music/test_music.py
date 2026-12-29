"""python3 music/test_music.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import make
import sfx

for mood in make.MOODS:
    x, p = make.render(mood, 12.34, 7)
    assert x.shape == (round(12.34 * make.SR), 2)
    assert make.true_peak(x) < 10 ** (-2 / 20)
    assert np.abs(x[-1]).max() < 1e-3
    assert np.array_equal(x, make.render(mood, 12.34, 7)[0]), "not deterministic"
    a, b = make.plan(mood, 80, 1), make.plan(mood, 80, 2)
    assert all(a[k] != b[k] for k in ("key", "bpm", "prog", "lead", "drums"))

for name in sfx.SFX:
    x = sfx.render(name)
    assert 0.1 <= len(x) / make.SR <= 1.5, name
    assert abs(20 * np.log10(np.abs(x).max()) + 6) < 0.1, name

with tempfile.TemporaryDirectory() as d:
    out = str(Path(d, "x.wav"))
    here = Path(__file__).parent
    for cmd in (["make.py", "angry", "10", "1", out], ["sfx.py", "boom", out]):
        r = subprocess.run([sys.executable, here / cmd[0], *cmd[1:]], capture_output=True, text=True)
        assert r.returncode != 0 and "unknown" in r.stderr and not Path(out).exists()
print("ok")
