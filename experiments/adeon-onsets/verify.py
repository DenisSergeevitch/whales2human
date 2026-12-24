"""Truncate real waveforms, and pass two simulated rays through the full detector."""

import sys
from pathlib import Path

import numpy as np

from acoustic import FS, decode, detect
from calibration import select
from fetch import inputs
from forecast import analyze
from inventory import put


def history(rows, t):
    keys = [
        "t",
        "A",
        "B",
        "ia",
        "ib",
        "cue",
        "m",
        "trend",
        "cv",
        "age",
        "since",
        "rate",
        "activity",
        "angle",
    ]
    return [tuple(r[k] for k in keys) for r in rows if r["t"] <= t]


def prefix(root, split):
    summary = []
    for r in inputs(split):
        name = Path(r["path"]).name
        f = root / name
        cache = np.load(root / (name + ".npz"))
        rows = analyze(select(cache["0"]), int(cache["frames"]) / FS)[0]
        if not rows:
            continue
        x = decode(f)
        stops = sorted({rows[0]["t"], rows[-1]["t"], *(r["t"] for r in rows if r["cue"])})
        for t in sorted({stops[0], stops[len(stops) // 2], stops[-1]}):
            data = x[: round(t * FS)]
            b = analyze(select(detect(data)), t)[0]
            a = history(rows, t)
            assert history(b, t) == a, (name, t)
            summary.append({"file": name, "t": t, "rows": len(a), "exposed": sum(h[5] for h in a)})
    return summary


def simulated(short=0.55, echo=False, missing=False):
    rng = np.random.default_rng(65)
    x = rng.normal(0, 0.0006, (51 * FS, 4)).astype("f")

    def pulse(t, axis):
        z = np.arange(112) - 56
        w = 0.13 * np.cos(2 * np.pi * 3100 * z / FS) * np.exp(-0.5 * (z / 10) ** 2)
        w += rng.normal(0, 0.035, len(z)) * np.hanning(len(z))
        for ch in range(4):
            x[round(t * FS) + z - (5 if ch == axis else 0), ch] += w

    a = 6 + np.arange(32) * 0.64
    a = np.r_[a, a[-1] + np.arange(1, 4) * 0.32, a[-1] + 0.96 + np.arange(1, 32) * 0.64]
    b = 6.06 + np.arange(34) * 0.91
    b = np.r_[
        b,
        b[-1] + np.arange(1, 4) * 0.91 * short,
        b[-1] + 3 * 0.91 * short + np.arange(1, 12) * 0.91,
    ]
    for j, t in enumerate(a):
        if missing and j == 29:
            continue
        pulse(t, 1)
    for t in a + 0.223 if echo else b:
        pulse(t, 3)
    rows, _, c = analyze(select(detect(x)), len(x) / FS)
    return [r["y"] for r in rows if r["cue"] and 26 < r["t"] < 28], c


if __name__ == "__main__":
    if sys.argv[1] == "synthetic":
        for v in [1, 0.9, 0.75, 0.65, 0.55, 0.40]:
            print(v, simulated(v))
        print("echo", simulated(echo=True))
        print("miss", simulated(missing=True))
    else:
        rows = prefix(Path(sys.argv[2]), sys.argv[1])
        if rows:
            put(Path(sys.argv[3]) / (sys.argv[1] + "-prefix.csv"), rows)
