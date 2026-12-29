"""T-4599. Score movement toward a fixed depth from the order of gaps."""

import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pressure_bend import (
    BIN,
    DAYS,
    GROUP,
    PAIRS,
    STEP,
    S,
    history,
    read,
    ridge,
    sensors,
    shared,
)
from pressure_bend import depths as pressure_depths


def records(folder):
    return mask_faults(sensors(folder))


def mask_faults(tags):
    faults = ROOT / "pressure-faults/faults.csv"
    digest = hashlib.sha256(faults.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    assert digest == "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2"
    with faults.open() as f:
        for r in csv.DictReader(f):
            if r["tag"] in tags:
                lo, hi = [round(10 * float(r[k])) for k in ("start_s", "end_s")]
                tags[r["tag"]][2][lo : hi + 1] = np.nan
    return tags


def depths(tag, sensor, start, end):
    # All five trailing samples must lie on one side of the 091a skip.
    if tag == "sw15_091a" and start > 644323 * S // 100:
        first = (start - 1123 * S // 100 + STEP - 1) // STEP - 5
        if first < 6432 * 10:
            return None
    return pressure_depths(tag, sensor, start, end)


def features(times, z, t):
    rows = []
    for k in range(3):
        start = t + k * BIN
        gaps = np.diff(times[(times >= start) & (times < start + BIN)])
        m = len(gaps) // 2
        # Half-nanosecond medians of gaps <=1.5 s are exact in binary64.
        early, late = np.median(gaps[:m]), np.median(gaps[-m:])
        contrast = np.log(early / S) - np.log(late / S)
        assert np.sign(contrast) == np.sign(early - late)
        rows.append(
            [
                z[2 * k + 2],
                z[2 * k + 2] - z[2 * k],
                len(gaps) + 1,
                gaps.sum() / S,
                np.log(np.median(gaps) / S),
                np.log(gaps / S).std(),
                contrast,
            ]
        )
    return np.array(rows)


def cases(
    data,
    tags,
    shift=0,
    strict=False,
    check=False,
    phase=0,
    verbose=True,
    *,
    pairs=None,
    stride=40,
    issued=None,
):
    if pairs is None:
        pairs = [
            (name, letters, PAIRS[name][letters]) for name, letters in DAYS.items()
        ]
    for day, (name, letters, cs) in enumerate(pairs):
        pair = [name + c for c in letters]
        offsets = [0, cs * (S // 100) + shift * S]
        streams = [(data[k][0] + off, *data[k][1:]) for k, off in zip(pair, offsets)]
        count = Counter()
        for t in range(phase * S, int(min(s[0][-1] for s in streams)) + 1, stride * S):
            stop = t + 3 * BIN
            past = [history(s, t) for s in streams]
            if None in past:
                count["history"] += 2
                continue
            peak, n = shared(past[0][1], past[1][1])
            minimum, factor = (3, 10) if strict else (4, 5)
            if peak >= minimum and factor * peak >= n:
                count["shared"] += 2
                continue
            z = [depths(k, tags[k], t - off, stop - off) for k, off in zip(pair, offsets)]
            if any(d is None for d in z):
                count["pressure"] += 2
                continue
            x = [features(h[1], d, t) for h, d in zip(past, z)]
            if check:
                for i, (k, off, stream) in enumerate(zip(pair, offsets, streams)):
                    end = stream[0].searchsorted(stop)
                    cut = tuple(np.append(v[:end], a) for v, a in zip(stream, (stop, 0.0, -1)))
                    h = history(cut, t)
                    assert np.array_equal(h[1], past[i][1])
                    native = stop - off
                    if k == "sw15_091a" and native > 644323 * S // 100:
                        native -= 1123 * S // 100
                    on, until, p = tags[k]
                    trim = (on, until, p[: (native + STEP - 1) // STEP])
                    zz = depths(k, trim, t - off, stop - off)
                    assert np.array_equal(zz, z[i])
                    assert np.array_equal(features(h[1], zz, t), x[i])
            for j, (k, off) in enumerate(zip(pair, offsets)):
                a, b = z[1 - j][-1], z[j][::2]
                dist = abs(a - b)
                h = dist[-1] - abs(a - (2 * b[-1] - b[-2]))
                caller = x[1 - j].copy()
                sign = int(np.sign(caller[1, -1]))
                caller[1, -1] = abs(caller[1, -1])
                context = np.r_[dist[-1], h, -np.diff(dist), x[j].ravel(), caller.ravel()]
                if issued is not None:
                    issued[j, t // S] = sign
                future = depths(k, tags[k], stop - off, stop + BIN - off)
                if future is None:
                    count[f"lost{sign:+}"] += 1
                    continue
                count[f"scored{sign:+}"] += 1
                y = dist[-1] - abs(a - future[-1])
                yield day, j, t // S, context, h, sign, y
        if verbose:
            print(name, count.total(), dict(count))


def report(label, v):
    h, base, cue, _reverse, _roll, cross, active = v
    best = max(cross, 0) / active if active else 0
    print(
        label,
        *(f"{a:.7f}" for a in v[:5]),
        "gain% vs h,f",
        *(f"{100 * (1 - cue / a):.4f}" for a in (h, base)),
        "cross,active,w*,max_gain",
        *(f"{a:.7f}" for a in (cross, active, best, best * cross)),
    )


def evaluate(label, rows, details):
    day, side, t, x, h, s, y = map(np.array, zip(*rows))
    groups = GROUP[day]
    f, rotated = h.copy(), s.copy()
    for g in np.unique(GROUP):
        fit = groups != g
        f[~fit] += ridge(x, y - h, fit)
    dates = []
    for i, name in enumerate(DAYS):
        masks = [(day == i) & (side == j) for j in (0, 1)]
        sizes = [int(q.sum()) for q in masks]
        if not min(sizes) or (label == "primary" and sum(sizes) < 40):
            print("inconclusive support", name, sizes)
            return
        for q in masks:
            rotated[q] = np.roll(s[q], 1)
        dates.append(masks)
    pred = np.column_stack((h, f, f + 0.5 * s, f - 0.5 * s, f + 0.5 * rotated))
    losses = (pred - y[:, None]) ** 2
    stats = np.column_stack((losses, s * (y - f), s * s))
    by_day = []
    for name, masks in zip(DAYS, dates):
        by_day.append(np.mean([stats[q].mean(0) for q in masks], axis=0))
        report(f"{name} {masks[0].sum()}/{masks[1].sum()}", by_day[-1])
    by_group = np.array([np.mean(np.array(by_day)[GROUP == g], axis=0) for g in np.unique(GROUP)])
    report(f"{label} {len(s)}", by_group.mean(0))
    diff = losses[:, 2] - losses[:, 1]
    print("help hurt same", (diff < 0).sum(), (diff > 0).sum(), (diff == 0).sum())
    if label == "primary":
        for i in range(len(by_group)):
            report(f"omit {i + 1}", np.delete(by_group, i, axis=0).mean(0))
        print("local locator: day, B index, block start, sign, observed, context, adjusted")
        for r in np.flatnonzero(diff > 0) if details else [diff.argmax()]:
            print(
                list(DAYS)[day[r]],
                side[r],
                t[r],
                s[r],
                *(f"{a:.6f}" for a in (y[r], f[r], pred[r, 2])),
            )

    return dict(zip(zip(day, side, t), zip(s, y - f)))


def clocks(runs):
    """Match the same blocks before separating sign changes from changes in fit."""
    if any(run is None for run in runs):
        return
    keys = sorted(set.intersection(*(set(run) for run in runs)))
    day, side, _ = map(np.array, zip(*keys))
    masks = [(day == d) & (side == j) for d in range(len(DAYS)) for j in (0, 1)]
    if not all(q.any() for q in masks):
        print("unsupported clock intersection")
        return
    print("common blocks by direction", len(keys), [int(q.sum()) for q in masks])
    for label, run in zip(("nominal", "early", "late"), runs):
        sign, residual = np.array([run[k] for k in keys]).T
        if label == "nominal":
            original, reference = sign, residual
        products = np.column_stack((sign * residual, sign * reference))
        daily = np.array([products[q].mean(0) for q in masks]).reshape(-1, 2, 2).mean(1)
        means = np.mean([daily[GROUP == g].mean(0) for g in np.unique(GROUP)], axis=0)
        print(label, "changed", (sign != original).sum(), "own,sign only", *means)
        for j in (0, 1):
            q = side == j
            print("A index", 1 - j, "changed", (sign[q] != original[q]).sum(), "of", q.sum())


if __name__ == "__main__":
    table, folder, *options = sys.argv[1:]
    data, tags = read(Path(table)), records(folder)
    print("MSE (m^2): continuation, context, ordered, reversed, rotated")
    runs = []
    for label, shift, strict in [
        ("primary", 0, False),
        ("early", -2, False),
        ("late", 2, False),
        ("strict", 0, True),
    ]:
        runs.append(
            evaluate(
                label, cases(data, tags, shift, strict, label == "primary"), "--misses" in options
            )
        )
    clocks(runs[:3])
