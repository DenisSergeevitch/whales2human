"""Diagnostic synthetic trains on two *training* backgrounds. Repeated placements
are stress tests, not extra encounters. Frozen scorer, no re-estimation.
"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

from acoustic import FS, decode, detect
from calibration import select
from fetch import fetch, inputs
from forecast import analyze
from inventory import put


def test(bg, ratio, snr, seed, copy=False, missing=False):
    rng = np.random.default_rng(seed)
    start = rng.integers(0, len(bg) - 51 * FS)
    x = bg[start : start + 51 * FS].copy()
    noise = (
        np.median(
            abs(sosfilt(butter(3, [1900, 7400], fs=FS, btype="bandpass", output="sos"), x[:, 0]))
        )
        / 0.67449
    )
    a = 6 + np.cumsum(rng.uniform(0.626, 0.654, 32))
    a = np.r_[a, a[-1] + np.arange(1, 4) * 0.32, a[-1] + 0.96 + np.arange(1, 32) * 0.64]
    b = 5.5 + np.cumsum(rng.uniform(0.89, 0.93, 33))
    b = np.r_[
        b,
        b[-1] + np.arange(1, 4) * 0.91 * ratio,
        b[-1] + 3 * 0.91 * ratio + np.arange(1, 12) * 0.91,
    ]
    target = a[34]
    for axis, train in [(1, a), (3, a + 0.223 if copy else b)]:
        for j, t in enumerate(train):
            z = np.arange(-56, 56)
            w = np.cos(2 * np.pi * rng.uniform(2600, 3700) * z / FS) * np.exp(-0.5 * (z / 10) ** 2)
            w += rng.normal(0, 0.22, len(z)) * np.hanning(len(z))
            if missing and axis == 1 and j == 29:
                continue
            for ch in range(4):
                x[round(t * FS) + z - 5 * int(ch == axis), ch] += noise * snr * w
    rows, tr, _ = analyze(select(detect(x)), len(x) / FS)
    for r in rows:
        if not r["cue"] or abs(target - r["t"]) > 0.32:
            continue
        if tr[r["A"]][r["ia"], 1] > 0.95 and tr[r["B"]][r["ib"], 2] > 0.95:
            return str(r["y"])
    return "none"


def run(root):
    out = []
    for source in [
        inputs("train")[1],
        next(r for r in inputs("train") if "20200706T055956" in r["path"]),
    ]:
        fetch((root, source))
        f = root / Path(source["path"]).name
        x = decode(f)
        for ratio, snr, tag in [
            (1.0, 14, "ordinary"),
            (0.75, 14, "mild"),
            (0.65, 14, "moderate"),
            (0.45, 14, "strong"),
            (0.45, 6, "faint"),
            (0.45, 14, "copy"),
            (0.45, 14, "miss"),
        ]:
            c = Counter(
                test(x, ratio, snr, i + 142, tag == "copy", tag == "miss") for i in range(20)
            )
            out.append(
                {
                    "file": f.name,
                    "scenario": tag,
                    "ratio": ratio,
                    "amplitude": snr,
                    "tests": 20,
                    "hit": c["1"],
                    "negative": c["0"],
                    "unknown": c["?"],
                    "abstain": c["none"],
                }
            )
            print(out[-1], flush=True)
    put(root / "injection.csv", out)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
