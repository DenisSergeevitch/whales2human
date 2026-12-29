"""Retrospective squared error of the depth comparison. See forecast-note.md."""
import csv
import hashlib
import sys
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from check import Track, TEST, HEAVY, margin, separation

DEVELOPMENT = {"ble384", "ble705"}


def load(name):
    groups = defaultdict(list)
    rows = []
    with (HERE.parent / name).open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 1):
            dep = r["deployment"]
            if dep not in DEVELOPMENT and dep not in TEST:
                continue
            t = datetime.fromisoformat(r["file"]).replace(tzinfo=timezone.utc).timestamp()
            values = [float(r[k]) for k in ("depth", "range", "bearing", "first", "last")]
            z, radius, a, first, last = values
            if not np.isfinite(values).all() or radius < 0 or first > last:
                raise ValueError(f"Incomplete row {i}")
            groups[dep].append(len(rows))
            rows.append(Track(i, dep, r["file"], z, radius, a, t+first, t+last))
    if set(groups) != DEVELOPMENT | set(TEST):
        raise ValueError("Missing deployment")
    return rows, groups


def inputs(rows, groups):
    """Fit depth residuals on each entire deployment before selecting pairs."""
    z = np.empty(len(rows))
    pairs = {True: [], False: []}
    for dep, ids in groups.items():
        a = np.radians([rows[i].angle for i in ids])
        x = np.array([rows[i].r/1000 for i in ids])
        matrix = np.column_stack([np.ones_like(x), x, x**2, np.cos(a), np.sin(a)])
        y = np.array([rows[i].z for i in ids])
        res = y-matrix@np.linalg.lstsq(matrix, y, rcond=None)[0]
        z[ids] = res/res.std()
        # Search by end time. The upper gap limit is open, the lower closed.
        ends = sorted((rows[i].last, i) for i in ids)
        for j in ids:
            start = rows[j].first
            lo = bisect_left(ends, (start-2700, len(rows)))
            hi = bisect_left(ends, (start-60, len(rows)))
            for stop, i in ends[lo:hi]:
                if separation(rows[i], rows[j]) > 2.5*(start-stop)+300:
                    pairs[dep in DEVELOPMENT].append((i, j, margin(rows[i], rows[j]) > 0))
    return z, pairs[True], pairs[False]


def means(z, pairs):
    old, new = defaultdict(list), defaultdict(list)
    for i, j, keep in pairs:
        old[j].append(z[i])
        if keep:
            new[j].append(z[i])
    return [{j: float(np.mean(v)) for j, v in group.items()} for group in (old, new)]


def learn(features, z):
    k = sorted(features)
    x = np.array([features[j] for j in k])
    return (x@z[k]) / (x@x)


def line(name, rows, targets, z, predictions, reference=None):
    """One contribution per later track. Both fits share the same bootstrap draws."""
    ix = sorted(targets)
    if not ix:
        print(f"  {name}: no targets")
        return
    days, group = np.unique([rows[j].day for j in ix], return_inverse=True)
    n = len(days)
    y = z[ix]
    e = (y-np.array([predictions.get(j, 0.) for j in ix]))**2
    base = y**2 if reference is None else (y-np.array([reference[j] for j in ix]))**2
    a = np.bincount(group, weights=base-e)
    b = np.bincount(group, weights=y**2)
    draws = np.random.default_rng(1).integers(0, n, size=(4000, n))
    denom = b[draws].sum(1)
    ok = denom > 0
    boot = a[draws].sum(1)[ok]/denom[ok]
    lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
    print(f"  {name}: {len(ix)} tracks, {n} dates, {a.sum()/b.sum():+.8f} "
          f"({lo:+.8f}, {hi:+.8f}), {len(denom)-len(boot)} undefined")


def report(name):
    rows, groups = load(name)
    z, development, test = inputs(rows, groups)
    train_old, train_new = means(z, development)
    b, refit = learn(train_old, z), learn(train_new, z)
    print(name)
    print(f"  development: {len(development)} pairs, {len(train_old)} targets, b {b:.10f}")
    print(f"  duration refit: {sum(k for i,j,k in development)} pairs, {len(train_new)} targets, b {refit:.10f}")
    filters = [
        ("All", lambda a, b: True),
        ("Different files", lambda a, b: a.file != b.file),
        ("Gap under 720 s", lambda a, b: b.first-a.last < 720),
        ("Gap at least 720 s", lambda a, b: b.first-a.last >= 720),
        ("Without two heavy dates", lambda a, b: b.day not in HEAVY),
    ]
    for title, allow in filters:
        pairs = [(i, j, k) for i, j, k in test if allow(rows[i], rows[j])]
        old, new = means(z, pairs)
        before = {j: b*x for j, x in old.items()}
        after = {j: b*x for j, x in new.items()}
        print(f"{title}: {len(pairs)} initial pairs, {sum(k for i,j,k in pairs)} retained")
        line("a, original", rows, old, z, before)
        line("b, original on retained targets", rows, new, z, before)
        line("c, duration rule on retained targets", rows, new, z, after)
        line("paired change c minus b", rows, new, z, after, before)
        line("original on lost targets", rows, old.keys()-new.keys(), z, before)
        line("duration with zero on lost targets", rows, old, z, after)
        if title == "All":
            line("duration refit on retained targets", rows, new, z, {j: refit*x for j, x in new.items()})


if __name__ == "__main__":
    for line_text in (HERE / "inputs.sha256").read_text().splitlines():
        expected, filename = line_text.split()
        if hashlib.sha256((HERE.parent / filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected release of {filename}")
        report(filename)
