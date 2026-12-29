"""One recorded passage. Use the already rewired gulf/ours axes."""

import hashlib
import sys
from itertools import product
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).parent.resolve()))
from audit import G, L, read

FILE = "20230601T232138Z"
STARTS = np.r_[5:65:5, 70:130:5]
T = STARTS + 2.5


def table(name, fields, stamp):
    rows = read(G / f"ships-{name}.csv.gz")
    return np.array(
        [
            [float(r[k]) for k in fields.split()]
            for r in rows
            if r["recording"] == stamp and r["recorder"] == "2023"
        ]
    ).T


def compare(stamp):
    t, x, y, z, agreement = table("heard", "second x y up agree", stamp)
    i = np.searchsorted(t, T)
    assert np.array_equal(t[i], T)
    lean, toward = np.radians([6.1, -25])
    u = np.array(
        [np.sin(lean) * np.cos(toward), np.sin(lean) * np.sin(toward), np.cos(lean)]
    )
    arm = [1, 0, 0] - u[0] * u
    d = np.stack([x, y, z])[:, i]
    heard = np.degrees(np.arctan2(np.cross(u, arm) @ d, arm @ d))
    a, e, n, length, speed = table("passed", "second east north length knots", stamp)

    def match(clock=18, lag=0.4, north=123, rotate=0):
        q = T - clock - lag * length[0] / (speed[0] * 0.514)
        j = np.searchsorted(a, q).clip(1, len(a) - 1)
        valid = (q >= a[0]) & (q <= a[-1]) & (a[j] - a[j - 1] < 420)
        ais = np.degrees(np.arctan2(np.interp(q, a, e), np.interp(q, a, n)))
        err = abs((heard - north - ais - rotate + 180) % 360 - 180)
        return valid & (agreement[i] > 0.65) & (err < 15), err

    def counts(mask):
        return mask.reshape(2, 12).sum(axis=1)

    ok, err = match()
    print(stamp, "before/after", counts(ok), "rotated", counts(match(rotate=90)[0]))
    if stamp != FILE:
        return
    for offset in (-1.8, 0, 1.8):
        error = abs((heard - 123 - offset - (326.8 - 130.7) + 180) % 360 - 180)
        print(
            "slow bearing, north offset",
            offset,
            counts((agreement[i] > 0.65) & (error < 15)),
        )
    print("start, agreement, absolute error, pass")
    for s, w, v, good in zip(STARTS, agreement[i], err, ok):
        print(f"{s:3d} {w:.3f} {v:6.2f} {int(good)}")
    print(
        "before/after",
        counts(ok),
        "rotated",
        counts(match(rotate=90)[0]),
        "no lag or clock",
        counts(match(0, 0)[0]),
    )
    grid = np.array(
        [
            counts(match(*args)[0])
            for args in product([-2, 18, 38], [0, 0.4, 1], [121.2, 123, 124.8])
        ]
    )
    print(
        "grid min/max", grid.min(0), grid.max(0), "sustained", (grid >= 8).all(1).sum()
    )


def levels(path):
    row = next(r for r in read(L / "sha256.csv") if r["recording"] == "AMAR700." + FILE)
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == row["sha256"]
    bins = []
    with sf.SoundFile(path) as f:
        assert f.samplerate == 16000 and f.channels == 4
        for start in STARTS:
            f.seek(int(start) * 16000)
            frames = f.read(80000).T.reshape(4, 50, 1600)
            frames -= frames.mean(axis=-1, keepdims=True)
            spec = np.fft.rfft(frames * np.hanning(1600))
            power = np.sum(abs(spec[:, :, 40:351]) ** 2, axis=-1)
            bins.append([np.median(power), *np.median(power, axis=1)])
    db = 10 * np.log10(bins)
    change = np.median(db[12:], 0) - np.median(db[:12], 0)
    controls = np.diff(np.median(db.reshape(4, 6, 5), 1), axis=0)[::2]
    print("pooled, channels 1-4, dB change", change.round(4))
    print("within halves", controls.round(4))
    for step in (0, 3):
        value = change[0] + step
        print(
            "injected",
            step,
            "change",
            round(value, 4),
            "pass",
            value >= 3 and value > max(abs(controls[:, 0])),
        )


if __name__ == "__main__":
    for stamp in sorted(
        {
            r["recording"]
            for r in read(G / "ships-passed.csv.gz")
            if r["recorder"] == "2023"
        }
    ):
        compare(stamp)
    levels(sys.argv[1])
