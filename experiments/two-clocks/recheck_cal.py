"""Reconstruct held-date orientation independently using pair lists instead of time matrices."""

import json
import sys
import math
import csv
import datetime as dt
import statistics as st
import itertools
from pathlib import Path
import numpy as np
import duckdb
from collections import Counter, defaultdict

p = Path(sys.argv[1]) / "experiments"
src = Path(sys.argv[2])
reference = Path(sys.argv[3])


def read(f):
    with (p / f).open() as resource:
        return list(csv.DictReader(resource))


windows = read("two-track-minutes/audit/windows.csv")


def angle(v, w):
    return math.degrees(math.atan2(np.linalg.norm(np.cross(v, w)), np.dot(v, w)))


def norm(a):
    return a / math.hypot(*a)


def stamps(s):
    return dt.datetime.strptime(s, "%Y%m%dT%H%M%SZ")


def frame(d, f):
    rec = "BLE2018-384" if d == "A" else "BLE2019-705"
    entry = next(r for r in meta if r["recorder"] == rec)
    for x in moves:
        if x["recorder"] == rec and x["from"] <= f:
            entry = x
    a, b = map(lambda v: math.radians(float(entry[v])), ("lean", "toward"))
    u = [math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)]
    basis2 = norm(np.cross(u, [1, 0, 0]))
    return np.array([np.cross(basis2, u), basis2, u])


meta = read("whale-minutes/recorders.csv")
moves = read("whale-minutes/moved.csv")
by = defaultdict(list)
for d, name in [("A", "BLE2018-384.parquet"), ("B", "BLE2019-705.parquet")]:
    stamps_d = {r[d] for r in windows}
    with duckdb.connect(
        ":memory:",
        config={
            "threads": 1,
            "memory_limit": "150MB",
            "autoload_known_extensions": False,
            "autoinstall_known_extensions": False,
        },
    ) as db:
        for f, i, t, x, y, z in db.execute(
            "select recording, whale, second, x, y, up from read_parquet(?) where recording>=? and recording<? and whale>=0 and echo=false",
            [str(src / name), "20191028", "20191117"],
        ).fetchall():
            if f in stamps_d and abs(math.hypot(x, y, z) - 1) < 0.12:
                by[d, f].append((round(t * 16000), i, norm(np.array([x, y, z]))))


def groups(key, s, origin):
    end = origin + 60 * 16000
    rows = defaultdict(dict)
    for t, j, v in by[key, s]:
        if origin <= t < end:
            rows[j][t - origin] = v
    return {j: s for j, s in rows.items() if len(s) >= 12}


def link(x, y):
    # sorted differences, monotone endpoint queue, greedy chronology
    a, b = sorted(x), sorted(y)
    diff = sorted(v - u for u in a for v in b if abs(u - v) < 32000)
    if len(diff) < 12:
        return
    counts = {}
    left = h = 0
    while left < len(diff):
        v = diff[left]
        while h < len(diff) and diff[h] < v + 480:
            h += 1
        counts[v] = h - left
        while left < len(diff) and diff[left] == v:
            left += 1
    mode = max(counts, key=counts.get)
    if counts[mode] < 12 or any(
        2 * size > counts[mode] for d, size in counts.items() if abs(d - mode) > 1600
    ):
        return
    keep = []
    k = 0
    for t in a:
        while k < len(b) and b[k] - t < mode:
            k += 1
        if k < len(b) and b[k] - t < mode + 480:
            keep.append((t, b[k]))
            k += 1
    if len(keep) < 12:
        return
    return (
        st.median(i - j for i, j in keep),
        norm(sum(x[i] for i, j in keep)),
        norm(sum(y[j] for i, j in keep)),
    )


rows = []
for w in windows:
    s, u = w["A"], w["B"]
    start = int(w["minute"]) * 960000
    xx = groups("A", s, start)
    yy = groups("B", u, start + 16000 * (int((stamps(s) - stamps(u)).total_seconds()) - 51))
    if min(len(xx), len(yy)) < 2:
        continue
    matches = {
        k: v
        for k in itertools.product(sorted(xx), sorted(yy))
        if (v := link(xx[k[0]], yy[k[1]]))
    }
    X = Counter(i for i, j in matches)
    Y = Counter(j for i, j in matches)
    good = [v for (i, j), v in matches.items() if X[i] == Y[j] == 1]
    for (t, a, b), (h, c, d) in itertools.combinations(good, 2):
        if min(angle(a, c), angle(b, d)) < 20:
            continue
        rows.append(
            [
                w["day"],
                s + u,
                frame("A", s) @ (a - c),
                frame("B", u) @ (b - d),
                (t - h) * 3 / 32.0,
            ]
        )
primary = json.load(open(reference / "cal.json"))
assert len(primary) == len(rows)
for a, b in zip(primary, rows, strict=True):
    assert a["day"] == b[0] and a["pair"] == b[1] and abs(a["dist"] - b[4]) < 1e-8
    assert max(abs(np.r_[a["x"], a["y"]] - np.r_[b[2], b[3]])) < 1.0e-10
print("Independently matched all", len(rows), "contrasts")
angles = np.deg2rad(np.arange(3600) * 0.1)
for day in sorted({r[0] for r in rows}):
    out = []
    for k in (2, 3):
        prior = [
            r
            for r in rows
            if r[0] != day and (k == 3 or (day < "20191105") == (r[1][:8] < "20191105"))
        ]
        byday = defaultdict(lambda: defaultdict(list))
        for date, f, x, y, t in prior:
            v = x if k == 2 else y
            byday[date][f].append(
                abs(281 * (v[0] * np.cos(angles) + v[1] * np.sin(angles)) - t)
            )
        scores = np.mean(
            [
                np.mean([np.mean(x, axis=0) for x in files.values()], axis=0)
                for files in byday.values()
            ],
            axis=0,
        )
        out.append(np.argmin(scores) / 10)
    for z in json.load(open(reference / "fits/main.json")):
        if z["day"] == day:
            assert [s["angle"] for s in z["cal"]] == out
    print(day, "axis bearings", *out)
