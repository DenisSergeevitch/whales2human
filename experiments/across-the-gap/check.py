"""Independent arithmetic for each published gap, sharing audio and the upstream detector."""
from fractions import Fraction
from itertools import combinations, groupby
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
from links import FS, calibration, detect, lander


def times(r):
    a, b, p, n, A, B, M = [int(r[k]) for k in ("a", "b", "p", "n", "wA", "wB", "wM")]
    q = Fraction((B-M)*a + (M-A)*b, B-A)
    half = Fraction(a+b, 2)
    return dict(q=q, half=half, linear=half+Fraction(a-p-n+b, 6),
                mirror=a+b-q, early=q-1920, late=q+1920, reverse=q)


def cosine(a, b):
    den = np.sqrt((a @ a)*(b @ b))
    return (a @ b)/den if den else -1


def inspect(raw, y, center, shifts):
    # Interpolate in a small local coordinate system. Evaluate 129 windows directly.
    start = center // FS * FS - 4
    ref = y[:3, start:start+FS].reshape(3, -1, 8)
    floor = np.median((ref**2).mean(axis=(0, 2)))
    grid = np.arange(-112, 113)
    z = np.array([np.interp(np.arange(-76, 84) + delay, grid, channel[center+grid])
                  for channel, delay in zip(y, shifts)])
    beam = z[:3].sum(0)
    power = (beam[np.arange(129)[:, None] + np.arange(8, 16)]**2).mean(1)/3
    i = int(np.argmax(power))
    ch = z[:, i:i+32]
    peak = center + i - 64
    agree = min(cosine(u, v) for u, v in combinations(ch[:3], 2))
    verify = cosine(ch[3], ch[:3].sum(0))
    clean = np.max(abs(raw[:, peak-32:peak+32])) < .999
    hit = floor > 0 and power[i] >= 4*floor and agree >= .35 and verify >= .5 and clean
    return int(hit), peak-center


def main(cache, results):
    panel = audio.panel()
    devices = {r["amar"][-3:]: r for r in audio.rows(audio.INDEX / "recorders.csv")
               if r["recorder"] in audio.UNITS}
    cases = audio.rows(results / "gaps.csv")
    checked = successes = 0
    for (number, target), group in groupby(cases, lambda r: (int(r["pair"]), r["target"])):
        x, y, delta, _ = panel[number-1]
        name, origin = (x, 0) if target == "384" else (y, (325-delta)*FS)
        raw = audio.read(name, cache).astype(float).T / 2147483648
        marks = detect(raw, calibration(devices[target]), origin)
        filt = sosfilt(lander.SOS, raw, axis=1).astype("f4").astype(float)
        for row in group:
            i, j = [np.flatnonzero(marks.t == int(row[k])).item() for k in ("a", "b")]
            same = marks.u[i+1:j] @ marks.u[i] >= np.cos(np.pi/30)
            interior = marks.t[i+1:j][same]
            assert not any(marks.t[i]+2400 <= t <= marks.t[j]-2400 for t in interior)
            slope = -(marks.v[i]+marks.v[j]) * FS / 3000
            lag = np.array([sum(slope*d) for d in lander.VERT])
            for key, when in times(row).items():
                center = round(when)
                assert center == int(row["at_" + ("q" if key == "reverse" else key)])
                ok, off = inspect(raw, filt, center-origin, -lag if key == "reverse" else lag)
                assert ok == int(row[key]), (number, target, center, key)
                if key == "q":
                    assert off == int(row["offset"])
                    successes += ok
            checked += 1
        del raw, filt
    print(checked, "gaps checked across seven probes,", successes, "projected hits")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else HERE)
