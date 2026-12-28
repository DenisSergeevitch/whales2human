"""Recount Hawaiian targets and repeat the transfer from two small tables."""

import csv
import hashlib
import json
import sys
from itertools import accumulate, combinations, pairwise
from math import log
from pathlib import Path
from statistics import median

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import portable


def targets():
    path = here / "targets.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "353148c95d2caffb9982ea6e77bbc2bf33c5986e64fc7605a63b57412b785ebb"
    )
    with path.open() as f:
        reader = csv.reader(f)
        header = next(reader)
        print("scene", header[5:18])
        for date, time, *fields in reader:
            values = np.array(fields, float)
            assert values.shape == (31,) and np.isfinite(values).all()
            first, x = values[:3], values[3:16]
            a, c, y = values[16:19]
            delay, mad = values[19:].reshape(3, 2, 2).transpose(2, 0, 1)
            assert len(set(first)) == 3 and max(first) < int(time) - 20
            assert int(time) % 20 == 0 and int(time) >= 60
            assert abs(x[12] - (a + c) / 2) < 2e-12
            assert np.all((mad >= 0) & (mad <= .10))
            assert np.all(abs(delay[:, 1] - delay[:, 0]) <= .5)
            for i, j in combinations(range(3), 2):
                assert min(abs(delay[i] - delay[j])) >= .5 - 1e-12
            b0, a0, c0 = delay[:, 1]
            assert abs(c0 - b0) - abs(a0 - b0) >= .25 - 1e-12
            yield dict(event=date, file=date, b=first[0], t=int(time), first=first, x=x, xa=a, xc=c, target=y)


def timing(track, start):
    # Integer ticks of 10 microseconds, left-closed windows.
    clicks = [k for k in track if start * 100000 <= k < (start + 20) * 100000]
    gaps = [b - a for a, b in pairwise(clicks) if 30000 <= b - a <= 200000]
    mid = median(gaps)
    selected = [g for g in gaps if 3 * mid <= 4 * g <= 5 * mid]
    logs = [log(g / 100000) for g in selected]
    assert len(logs) >= max(10, .6 * (len(clicks) - 1))
    center = median(logs)
    # Median before taking logs, including in even-sized bins.
    gap = median(selected)
    return np.array([log(gap / 100000), median(abs(v - center) for v in logs),
                     len(logs) / (len(clicks) - 1), len(clicks)])


def merged(rows):
    path = here.parent / "beat-pace-trains.txt"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
    )
    tracks = {}
    for line in path.read_text().splitlines():
        date, _, *ticks = line.split("|")[0].split()
        key = date, int(ticks[0])
        assert key not in tracks
        tracks[key] = list(accumulate(map(int, ticks)))
    errors = []
    for r in rows:
        day, t = r["event"], r["t"]
        if day == "2017-07-31":
            continue
        tracks3 = [tracks[day, round(v * 100000)] for v in r["first"]]
        b, a, c = [timing(k, t - 20) for k in tracks3]
        db, da, dc = [z - timing(k, t - 40) for z, k in zip((b, a, c), tracks3)]
        y = timing(tracks3[0], t + 2)[0] - b[0]
        expected = np.r_[b, db, a[[0, 2]], c[[0, 2]], (da[0] + dc[0]) / 2, da[0], dc[0], y]
        errors.append(abs(expected - np.r_[r["x"], r["xa"], r["xc"], r["target"]]))
    print("merged timing rows", len(errors), "largest difference", np.max(errors))
    assert len(errors) == 130 and np.max(errors) < 1e-8


# Fixed regression checks from pacific/test.py on the original Atlantic rows.
# Columns are persistence, scene and updated scene, in chronological order.
DIRECT = {
    "catalogue": [
        [.13607287, .11550330, .11557404],
        [.03157539, .04458030, .04618802],
        [.05269523, .05431025, .05491597],
        [.06363083, .07168401, .07217868],
    ],
    "past": [
        [.13607287, .13332827, .13196500],
        [.03157539, .02991287, .02893224],
        [.05269523, .05860584, .05764191],
        [.06363083, .06801263, .06796013],
    ],
}


def leverage(name, data, rows):
    days = np.array([r["event"] for r in rows])
    tracks = np.array([f'{r["event"]}/{r["first"][0]:.5f}' for r in rows])
    model = portable.fit(data, np.ones((1, len(data[0]))), data[0].sum())
    x = np.stack([r["x"] for r in rows])
    y = np.array([r["target"] for r in rows])
    diff = np.array([r["xa"] - r["xc"] for r in rows])
    _, (coef, intercept), slope = model
    scene = x @ coef[0] + intercept[0]
    updated = scene + slope[0] * diff
    losses = abs(np.column_stack([y, y - scene, y - updated]))
    daily = []
    for day in sorted(set(days)):
        part = losses[days == day]
        daily.append(part.mean(0))
        print(day, len(part), "carry scene update", daily[-1].round(9))
    np.testing.assert_allclose(daily, DIRECT[name], rtol=0, atol=1e-8)
    overall = np.mean(daily, axis=0)
    print("date MAE", overall.round(9))
    for label, keys in [("day", days), ("B track", tracks)]:
        gains = []
        for key in sorted(set(keys)):
            keep = keys != key
            m = np.mean([losses[keep & (days == d)].mean(0) for d in sorted(set(days[keep]))], axis=0)
            gains.append(m[:2] - m[2])
        gains = np.array(gains)
        print("omit one", label, len(gains), "gains over carry, scene",
              gains.min(0).round(9), gains.max(0).round(9),
              "sign reversals", (gains * (overall[:2] - overall[2]) < 0).sum(0))


if __name__ == "__main__":
    rows = list(targets())
    assert len(rows) == len({(r["event"], r["t"], r["first"][0]) for r in rows}) == 137
    if "--merged" in sys.argv:
        merged(rows)
    path = here / "moments.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "2b80cddbaac75d07ce62118a57cc7a85feeace7fd0ec342e128b363ada426323"
    )
    draws = {"catalogue": (4682939, 16777216), "past": (198960911783, 285311670611)}
    for name, groups in json.loads(path.read_text()).items():
        print(name)
        data = portable.recover(groups)
        leverage(name, data, rows)
        counts = portable.replay(data, rows, None)
        assert counts == draws[name]
