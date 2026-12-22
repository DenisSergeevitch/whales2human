"""T-642. Independently rebuild the two sets of forecasts and verify the CSVs."""

import argparse
import bisect
import csv
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

LATER = ["097a", "100b", "103a"]
DEV = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]
RELEASE = dict(zip(DEV[:6], [30655, 23390, 33470, 26830, 35600, 34260]))
BAND, CLOSE = D("0.6"), D("0.005")
KEYS = [
    "lag5",
    "lag4",
    "lag3",
    "lag2",
    "lag1",
    "depth",
    "pitch",
    "speed2",
    "speed10",
    "period",
    "B20",
    "other20",
    "sinceB",
    "cue",
]


class Onset(NamedTuple):
    ts: D
    line: int
    rec: str
    role: int
    focal: bool
    idn: int


def verify(root, tags):
    manifest = (Path(__file__).parent / "lead-runs/motion.tsv").read_text()
    files = {}
    for name, sha, size, *_ in csv.reader(manifest.splitlines(), delimiter="\t"):
        tag = name[5:9]
        if tag in tags:
            path = root / "S06" / name
            assert name.endswith("prh10.mat")
            assert path.stat().st_size == int(size)
            assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
            files[tag] = path
    assert set(files) == set(tags)
    retag = root / "retag.csv"
    assert (
        hashlib.sha256(retag.read_bytes()).hexdigest()
        == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    return retag, files


def annotations(retag, tags):
    marks, clicks = defaultdict(list), defaultdict(list)
    with retag.open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"].removeprefix("sw")
            if tag not in tags:
                continue
            t = D(row["TsTo"])
            rec = row["REC"]
            role = int(row["Whale"])
            focal = bool(D(row["Focal"]))
            marks[tag].append(Onset(t, i, rec, role, focal, int(row["IDN"])))
            clicks[tag].append((t, i))
            for j in range(1, min(int(row["nClicks"]), 41)):
                t += D(row[f"ICI{j}"])
                clicks[tag].append((t, i))
    return {tag: (sorted(marks[tag]), sorted(clicks[tag])) for tag in tags}


def angles(seg):
    # Half-angle quaternions in scalar-first order for (z,y,x) = (head, -pitch, roll).
    z, y, x = seg[:, 3] / 2, -seg[:, 1] / 2, seg[:, 2] / 2
    cz, cy, cx = np.cos([z, y, x])
    sz, sy, sx = np.sin([z, y, x])
    quat = np.column_stack(
        (
            cz * cy * cx + sz * sy * sx,
            cz * cy * sx - sz * sy * cx,
            cz * sy * cx + sz * cy * sx,
            sz * cy * cx - cz * sy * sx,
        )
    )
    # A relative turn is twice the smaller S^3 arc joining q and +/-q'.
    ch1 = np.linalg.norm(quat[:-1] - quat[1:], axis=1)
    ch2 = np.linalg.norm(quat[:-1] + quat[1:], axis=1)
    return np.rad2deg(4 * np.arctan2(np.minimum(ch1, ch2), np.maximum(ch1, ch2)))


def histories(marks, edge):
    past = [m for m in marks if edge - 20 <= m.ts < edge]
    own = [m.ts for m in past if m.focal]
    return [len(own), len(past) - len(own), float(edge - own[-1]) if own else 20.0]


def build(tag, path, marks, clicks):
    mat = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "roll", "head", "fs"])
    assert mat["fs"] == 10
    sensor = np.column_stack([mat[k] for k in ("p", "pitch", "roll", "head")])
    stop = min(len(sensor) - 600, (RELEASE.get(tag, 10**9) - 30) * 10)
    calls = defaultdict(list)
    for m in marks:
        if not m.focal and m.role > 1 and m.idn == 0:
            calls[m.rec, m.role].append(m)
    checks = Counter()
    proposals = []
    for series in calls.values():
        for j, (u, v) in enumerate(itertools.pairwise(series)):
            gap = v.ts - u.ts
            if gap < 2 or gap > 8:
                checks["gap"] += 1
                continue
            t = v.ts + gap
            edge, decision = t - BAND, t + BAND
            future = list(itertools.takewhile(lambda a, end=decision: a.ts <= end, series[j + 2 :]))
            if future and future[0].ts < edge:
                checks["early"] += 1
                continue
            if len(future) > 1:
                checks["multiple"] += 1
                continue

            def conflict(a, decision=decision):
                lo = bisect.bisect_left(clicks, (a.ts - CLOSE, -1))
                hi = bisect.bisect_right(clicks, (min(a.ts + CLOSE, decision), math.inf))
                return any(i != a.line for ts, i in clicks[lo:hi])

            if any(conflict(a) for a in [u, v] + future):
                checks["competing"] += 1
                continue
            ix = math.floor(10 * t)
            if ix < 200 or ix + 40 >= stop or not np.isfinite(sensor[ix - 200 : ix + 41]).all():
                checks["no_coverage"] += 1
                continue
            proposals.append((t, v.line, u, v, future[0].line if future else None, ix))
    prev = None
    rows = []
    for t, _, u, v, r, ix in sorted(proposals):
        if prev is not None and t - prev < 2:
            checks["overlap"] += 1
            continue
        prev = t
        checks["kept"] += 1
        d = ix + 6
        paths = angles(sensor[d - 100 : d + 1]).reshape(5, 20)
        lags = np.log1p(paths.sum(axis=1) / 2).tolist()
        speeds = [(sensor[d, 0] - sensor[d - h * 10, 0]) / h for h in (2, 10)]
        x = (
            lags
            + sensor[d, :2].tolist()
            + speeds
            + [float(v.ts - u.ts)]
            + histories(marks, t - BAND)
            + [int(r is not None)]
        )
        y = math.log1p(float(angles(sensor[ix + 20 : ix + 41]).sum()) / 2.0)
        rows.append(dict(key=(tag, u.line, v.line, r or 0), y=y, **dict(zip(KEYS, x, strict=True))))
    assert sum(checks.values()) == sum(len(v) - 1 for v in calls.values())
    return rows


def forecast(training, test):
    for name, columns in (("history", KEYS[:-1]), ("cue_prediction", KEYS)):

        def matrix(rows, columns=columns):
            return np.array([[r[k] for k in columns] for r in rows], dtype=float)

        train = matrix(training)
        center, sd = train.mean(axis=0), train.std(axis=0)
        sd[sd == 0] = 1
        # Penalize standardized slopes using extra observations, leaving the constant alone.
        x = np.column_stack((np.ones(len(training)), (train - center) / sd))
        penalty = np.eye(len(columns) + 1)[1:] * np.sqrt(len(training) * 0.05)
        design = np.vstack((x, penalty))
        target = np.concatenate(([r["y"] for r in training], np.zeros(len(columns))))
        beta = np.linalg.lstsq(design, target, rcond=None)[0]
        predicted = beta[0] + ((matrix(test) - center) / sd) @ beta[1:]
        for row, value in zip(test, predicted, strict=True):
            row[name] = value


def check(path, rows):
    expected = {r["key"]: r for r in rows}
    assert len(rows) == len(expected)
    with path.open(newline="") as f:
        for record in csv.DictReader(f):
            key = (record["tag"], *(int(record[k]) for k in ("u", "v", "return")))
            row = expected.pop(key)
            for column, field in (
                ("y", "y"),
                ("repeat", "lag1"),
                ("history", "history"),
                ("cue", "cue_prediction"),
            ):
                assert abs(float(record[column]) - row[field]) < 1e-9, (key, column)
    assert not expected
    daily = []
    for tag in sorted({r["key"][0] for r in rows}):
        day = [r for r in rows if r["key"][0] == tag]
        loss = [[(r[k] - r["y"]) ** 2 for k in ("history", "cue_prediction")] for r in day]
        daily.append(np.mean(loss, axis=0))
        selected = [z for r, z in zip(day, loss, strict=True) if r["cue"]]
        print(tag, len(day), len(selected), "marked losses", np.mean(selected, axis=0))
    print("verified", len(rows), "date means", np.mean(daily, axis=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("development", type=Path)
    parser.add_argument("later", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    retag, files = verify(args.root, DEV + LATER)
    calls = annotations(retag, DEV + LATER)
    dev = [r for tag in DEV for r in build(tag, files[tag], *calls[tag])]
    test = [r for tag in LATER for r in build(tag, files[tag], *calls[tag])]
    for group in ({"106a"}, {"114b"}, {"119a"}, {"061b"}, {"078a", "085a"}, {"090a"}):
        forecast(
            [r for r in dev if r["key"][0] not in group], [r for r in dev if r["key"][0] in group]
        )
    forecast(dev, test)
    check(args.development, dev)
    check(args.later, test)


if __name__ == "__main__":
    main()
