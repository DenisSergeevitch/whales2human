"""Rebuild plan.md's primary forecasts independently, optionally checking a CSV."""

import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from itertools import accumulate
from math import floor, inf
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = ["106a", "114b", "119b", "061b", "078a", "085a", "090b"]
LATER = ["097a", "100b", "103a", "115b", "134a"]
RELEASE = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
           "078a": 35600, "085a": 34260, "090b": 32485}
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def verified(path, digest):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    return path


@dataclass
class Call:
    row: int
    tag: str
    onset: float
    incoming: int | None
    wearer: int
    count: int
    gaps: tuple


def annotations(root, tags):
    # Day numbers are unique here. The Date column mixes month formats.
    days = {tag[:3]: [] for tag in tags}
    with verified(root / "retag.csv", RETAG).open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"].removeprefix("sw")
            if tag[:3] not in days:
                continue
            focal, whale = float(r["Focal"] or "nan"), int(r["Whale"] or 0)
            incoming = None
            if focal == 1 and whale == 1:
                incoming = 0
            elif focal == 0 and whale > 1:
                incoming = 1
            gaps = tuple(float(r[f"ICI{k}"] or 0) for k in range(1, 41))
            days[tag[:3]].append(Call(i, tag, float(r["TsTo"]), incoming,
                                      int(r["IDN"] or 9999), int(r["nClicks"]), gaps))
    return days


def eligible(day, tag):
    calls = sorted((c for c in day if c.tag == tag), key=lambda c: (c.onset, c.row))
    others = [c for c in day if c.tag != tag and c.incoming == 0]
    disputed = set()
    for c in calls:
        if c.incoming == 0 and any(
            c.count == d.count and all(abs(x - y) <= .002 + 1e-12
                                       for x, y in zip(c.gaps[:c.count - 1], d.gaps))
            for d in others
        ):
            disputed.add(c.row)

    # All starts and all stored positive intervals count, even after a zero.
    marks = sorted((t, c.row) for c in calls
                   for t in accumulate((g for g in c.gaps if g > 0), initial=c.onset))
    starts = [c.onset for c in calls]
    history = [[c.onset for c in calls if c.incoming == role and c.row not in disputed]
               for role in (0, 1)]
    for c in calls:
        t = c.onset
        a, b = c.gaps[:2]
        if c.incoming is None or c.row in disputed or min(a, b) <= 0 or a + b > 1:
            continue
        if bisect_right(starts, t + 1) - bisect_left(starts, t - 1) != 1:
            continue
        lo = bisect_left(marks, (t - .002 - 1e-10,))
        hi = bisect_left(marks, (t + 1, inf))
        if any(row != c.row and min(abs(m - x) for x in (t, t + a, t + a + b)) <= .002 + 1e-10
               for m, row in marks[lo:hi]):
            continue
        features = [a, b]
        for times in history:
            recent = times[bisect_left(times, t - 10):bisect_left(times, t)]
            features.extend((len(recent), t - recent[-1] if recent else 10))
        yield c, features


def quaternions(head, pitch, roll):
    # Multiply the three half-angle quaternions in Z, Y, X order, scalar first.
    angles = np.array([head, -pitch, roll]) / 2
    cz, cy, cx = np.cos(angles)
    sz, sy, sx = np.sin(angles)
    return np.column_stack((cz * cy * cx + sz * sy * sx,
                            cz * cy * sx - sz * sy * cx,
                            cz * sy * cx + sz * cy * sx,
                            sz * cy * cx - cz * sy * sx))


def rotation(q, i, j):
    # q and -q represent the same orientation.
    half_angle = np.arccos(min(1., abs(q[i] @ q[j])))
    return np.log1p(2 * np.degrees(half_angle) / (j - i))


def cases(root, day, tag):
    manifest = Path(__file__).resolve().parents[1] / "translator/sensors.sha256"
    (digest, name), = [line.split() for line in manifest.read_text().splitlines()
                       if f"_{tag}prh" in line]
    fields = ["p", "pitch", "roll", "head"]
    mat = loadmat(verified(root / name, digest), variable_names=fields + ["fs"], squeeze_me=True)
    fs = float(mat["fs"])
    data = np.column_stack([mat[k] for k in fields])
    if tag in RELEASE:
        data = data[:floor(fs * (RELEASE[tag] - 30))]
    last = -inf
    for c, features in eligible(day, tag):
        t = c.onset
        lo, hi = floor((t - 14) * fs), floor((t + 4) * fs)
        if t - last < 2 or lo < 0 or hi >= len(data) or not np.isfinite(data[lo:hi + 1]).all():
            continue
        last = t
        # Integer seconds -7 through +4 relative to onset. Issue is index 8.
        p, pitch, roll, head = data[[floor((t + k) * fs) for k in range(-7, 5)]].T
        q = quaternions(head, pitch, roll)

        features.extend((p[8], pitch[8], np.sin(roll[8]), np.cos(roll[8]),
                         p[8] - p[6], p[8] - p[0], pitch[8] - pitch[6]))
        for step in (1, 2):
            features.extend(rotation(q, i, i + step) for i in range(0, 8, step))
        yield c.row, [rotation(q, 9, 11), *features, c.incoming]


def predict(train, test):
    # Centering the target leaves the intercept unpenalized.
    x, y = train[:, 1:], train[:, 0]
    varying = np.ptp(x, axis=0) > 0
    x = x[:, varying]
    mean, sd = x.mean(axis=0), x.std(axis=0)
    penalty = np.sqrt(10) * np.eye(len(mean))
    design = np.vstack(((x - mean) / sd, penalty))
    response = np.r_[y - y.mean(), np.zeros(len(mean))]
    beta = np.linalg.lstsq(design, response, rcond=None)[0]
    return y.mean() + ((test[:, 1:][:, varying] - mean) / sd) @ beta


def compare(path, forecasts):
    errors = []
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            key = row["tag"], int(row["row"])
            if key not in forecasts:
                raise ValueError(f"Extra or duplicate CSV key {key}")
            incoming, values = forecasts.pop(key)
            if incoming != int(row["incoming"]):
                raise ValueError(f"Different source at {key}")
            other = [float(row[k]) for k in ("observed", "history", "source")]
            np.testing.assert_allclose(values, other, atol=1e-8, rtol=0, equal_nan=False,
                                       err_msg=str(key))
            errors.append(np.abs(values - other))
    if forecasts:
        raise ValueError(f"CSV missing {len(forecasts)} keys, including {next(iter(forecasts))}")
    print(f"{len(errors)} rows agree, max |difference| {np.max(errors):.3g}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    tags = DEV + LATER if args.later else DEV
    days = annotations(args.data, tags)
    wearers, keys, samples = {}, {}, {}
    for tag in tags:
        day = days[tag[:3]]
        wearers[tag] = {c.wearer for c in day if c.tag == tag and c.incoming == 0} - {9999}
        rows = dict(cases(args.data, day, tag))
        keys[tag], samples[tag] = list(rows), np.array(list(rows.values()))

    forecasts, losses, incoming_losses = {}, [], []
    for tag in (LATER if args.later else DEV):
        train = np.vstack([samples[d] for d in DEV if d != tag and not wearers[d] & wearers[tag]])
        test = samples[tag]
        history = predict(train[:, :-1], test[:, :-1])
        source = predict(train, test)
        values = np.column_stack((test[:, 0], history, source))
        incoming = test[:, -1].astype(bool)
        for row, label, vals in zip(keys[tag], incoming, values):
            forecasts[tag, row] = label, vals
        errors = (values[:, 1:] - values[:, :1]) ** 2
        losses.append(errors.mean(axis=0))
        if incoming.any():
            incoming_losses.append(errors[incoming].mean(axis=0))
        print(tag, len(test), "incoming", incoming.sum(), "history/source", losses[-1])
    for label, panel in [("all", losses), ("incoming", incoming_losses)]:
        h, s = np.mean(panel, axis=0)
        print(f"{label} date means {h:.10f} {s:.10f} saving {1 - s / h:.5%}")
    if args.rows:
        compare(args.rows, forecasts)


if __name__ == "__main__":
    main()
