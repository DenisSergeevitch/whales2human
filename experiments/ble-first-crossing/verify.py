"""Independent checks of the hidden-arrival decisions. Run with assertions enabled."""
from itertools import combinations
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

folder = Path(__file__).parent
run = run_path(str(folder / "run.py"))
# Q from contrasts, since sum over the three pair differences squared
# equals three times the sum of squared deviations from the mean.
basis = np.eye(4)
matrix = np.array([np.array([3, -1, -1, -1])/15] +
                  [(basis[i]-basis[j])/np.sqrt(48) for i, j in combinations((1, 2, 3), 2)])


def check_roots(t, h):
    visible = np.delete(t, h)
    z = np.insert(visible-visible[0], h, 0.)
    offset, direction = matrix @ z, matrix[:, h]
    vertex = -(offset @ direction)/(direction @ direction)
    height = np.linalg.norm(offset+vertex*direction)**2
    radius = np.sqrt(max(0., 1-height)) / np.linalg.norm(direction)
    out = run["windows"](visible, h)
    assert np.allclose([out[0][0], out[-1][1]], [vertex-radius-1.5, vertex+radius+1.5])
    assert len(out) == 1+(2*radius > 3)
    for target in (t[h]-visible[0], -5., 1., 5.):
        near = lambda x: int(abs(abs(x-vertex)-radius) <= 1.5)
        loss = 1-near(target) + (min(6., 3+2*radius)+int(radius > 1.5)) / 16
        assert np.allclose(run["score"](out, target), [near(target), 0, near(target+12), loss])


def direct_wave(x, d, h):
    v = np.delete(x, h, axis=0)
    p = np.argmax(abs(v[0, 128:-128])) + 128
    assert abs(p-8000) <= 48 and abs(v[0, p]) >= 10
    assert all(max(abs(a[p-48:p+49])) >= 5 for a in v)
    r = v[0, p-48:p+49]
    normal = lambda a: a/np.linalg.norm(a)
    lags = [0.]
    for y in v[1:]:
        corr = [normal(r) @ normal(y[p-48+k:p+49+k]) for k in range(-8, 9)]
        if max(corr) < .50:
            return 0
        lags.append(corr.index(max(corr))-8.)
    if max(lags)-min(lags) > 8:
        return 0
    z = matrix @ np.insert(lags, h, 0.)
    u = matrix[:, h]
    solutions = np.roots([u @ u, 2*z @ u, z @ z - 1])
    return int(any(abs(y.imag) < 1e-6 and abs(y.real - d[h]+d[int(h == 0)]) <= 1.5
                   for y in solutions))


def main(audio):
    rng = np.random.default_rng(112000)
    counts = [0, 0]
    for i, path in enumerate(run["files"](audio)):
        for x in run["blocks"](path):
            d, s = run["draw"](rng), run["draw"](rng)
            signal = x+18*run["pulse"](d)
            for h in range(4):
                check_roots(d, h)
                counts[i//4 % 2] += direct_wave(signal, d, h)
                # Replace one whole background by an overwhelming impulse.
                # Only that channel's omission should insulate all injection scores.
                if i == 0:
                    bad = x.copy()
                    bad[h, 400] = 1e6
                    a, b = [list(run["trials"](y, d, s)) for y in (x, bad)]
                    assert a[h:12:4] == b[h:12:4]
    assert counts == [357, 342], counts
    print("direct waveform hits", *counts)
    rows = (folder / "result.txt").read_text(encoding="utf8").splitlines()[3:67]
    grouped = {}
    for row in rows:
        name, day, rec, h, n, *rest = row.split()
        if name == "recorded":
            assert int(n) <= 2
            continue
        assert int(n) == 80
        losses = [float(field.split("/")[-1]) for field in rest[3:7]]
        grouped.setdefault((name, day, h), []).append(losses)
    for scene in ("direct", "same", "different"):
        margins = []
        for (name, day, h), pair in grouped.items():
            if scene != name:
                continue
            assert len(pair) == 2
            loss = np.mean(pair, axis=0)
            for j in range(1, 4 if scene == "different" else 3):
                margins.append((loss[j]-loss[0], day, h, j))
        gain, day, h, j = min(margins)
        print(scene, f"{gain:.6f}", "day", day, "hidden", h, "vs", ("first", "peak", "wave", "zero")[j])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    main(Path(sys.argv[1]))
