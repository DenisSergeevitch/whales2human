"""T-3175 synthetic counterexample conditional on the same accepted click IDs.

Start after tracking and echo selection. A single synthetic hunter is eligible
in both worlds, with a fixed newcomer at t=0, bearing 90 degrees, apart=True.
No raw detections, newcomer fit, inferred identities or biological motion test.
"""
import ast
from hashlib import sha256
from pathlib import Path

import numpy as np


def source(path, digest):
    data = (Path(__file__).resolve().parents[1] / path).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected input {path}")
    return ast.parse(data, filename=path)


def functions(tree, names):
    # Only these reviewed pure functions, without module imports or setup.
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in names]
    scope = {"np": np, "C": 1500.0}  # lander.C, m/s
    exec(compile(tree, "<pinned functions>", "exec"), scope)
    return [scope[name] for name in names]


runmed, locate = functions(source("adeon/lander.py",
    "0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643"), ["runmed", "locate"])
line, move = functions(source("newcomer-course/newcomer_course.py",
    "63b07ea66b3dd5f345d0e5f515b2731eab9ed2bf9a6a63f77845553f6bba0101"), ["line", "move"])
source("adeon/echo_check.py", "4cedb43bc29449868c94769555ff83c907d4fc65d932fd34d6d37d0169390312")


# Synthetic recorder depth, horizontal range and hunter depth, metres.
H, R, D = 850., 1200., 500.
el = np.degrees(np.arctan2(H - D, R))
delay = (np.hypot(H + D, R) - np.hypot(H - D, R)) / 1500.
t = np.arange(-120., 40.) + .5
past = t < 0
assert t[past][-1] + delay < 0 and t[-1] >= 30
# Later measured bearings in variant 2 drift by 1 degree over 8 seconds.
a = 30 + .05 * t + .25 * np.sin(t / 6)
b = a - .5 * (1 - np.cos(np.pi * np.clip(t / 8, 0, 1)))
np.testing.assert_array_equal(a[past], b[past])


def fit(times, raw, paired):
    # echo_check.one after the misfit screen, with identical accepted IDs k.
    # Elevation and delay are constant. All direct marks enter move.
    k = np.flatnonzero(paired)
    assert len(k) >= 15
    az = np.interp(times, times[k], runmed(np.degrees(np.unwrap(np.radians(raw[k]))), 15))
    E = np.interp(times, times[k], runmed(np.full(len(k), el), 15))
    L = np.interp(times, times[k], runmed(np.full(len(k), delay), 5))
    r, dep = locate(E, L, H)
    np.testing.assert_allclose(r, R, atol=1e-6, rtol=0)
    np.testing.assert_allclose(dep, D, atol=1e-6, rtol=0)
    row = move(dict(t=times, az=az, r=r, dep=dep), -120., 0.)
    assert row and abs((row[4] - 90 + 180) % 360 - 180) >= 12
    return az[times < 0], row


print("Synthetic fixed hunter, near window [-120,0) s, same earlier bearings and IDs")
print(f"{len(t)} direct marks, {past.sum()} earlier, echo delay {delay:.3f} s")
print("Variants 1 and 2 differ only in later bearings (max 1 degree). Speeds in m/s.")
for gap in (0, 10):
    paired = abs(t) > gap
    before, after = t[past & paired][-1], t[~past & paired][0]
    print(f"\n{paired.sum()} accepted pairs, bracketing times {before:+.1f} and {after:+.1f} s")
    print(f"Last earlier paired echo at {before + delay:+.3f} s")
    x, u = fit(t, a, paired)
    y, v = fit(t, b, paired)
    changed = np.abs(x - y) > 1e-10
    print(f"Changed earlier estimates {changed.sum()}, first at {t[past][changed][0]:+.1f} s, "
          f"max difference {np.max(abs(x-y)):.6f} degrees")
    assert u[1] != v[1]
    # Truncate at zero BEFORE filtering, keeping the earlier pair decisions.
    # np.interp holds the last available estimate beyond the final pair.
    p, w = fit(t[past], a[past], paired[past])
    q, z = fit(t[past], b[past], paired[past])
    np.testing.assert_array_equal(p, q)
    np.testing.assert_array_equal(w, z)
    print("Filter input   along 1/2       across 1/2")
    for label, one, two in (("Full", u, v), ("Earlier only", w, z)):
        print(f"{label:14} {one[0] + 0.0:.3f}/{two[0] + 0.0:.3f}     {one[1]:.3f}/{two[1]:.3f}")
