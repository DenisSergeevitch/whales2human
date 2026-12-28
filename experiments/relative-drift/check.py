"""Recount ordered triples, including a hindsight upper bound on paired follow-up."""

import csv
import gzip
import sys
from collections import defaultdict
from datetime import datetime
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).parent
P = HERE.parent / "whale-minutes"
extra = "--extra" in sys.argv
with (HERE / ("extra.csv" if extra else "frame.csv")).open() as f:
    files = list(csv.reader(f))[1:]
with (P / "days.csv").open() as f:
    bad = {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}

block = {}
prior = None
for day in sorted({s[:8] for _, s, _ in files}):
    dt = datetime.strptime(day, "%Y%m%d")
    if not prior or (dt - prior).days >= 3:
        first = day
    block[day] = first
    prior = dt


def angle(x, y):
    raw = round((float(x[5]) - float(y[5])) * 10)
    return raw - 3600 * ((raw + 1800) // 3600)


def load(rec, name):
    with gzip.open(P / name / (rec + ".csv.gz"), "rt") as f:
        return list(csv.reader(f))[1:]


def usable(row):
    return int(row[3]) >= 12 and bool(row[5])


support = defaultdict(set)
decisions = []
reasons = defaultdict(set)
separation = defaultdict(int)
for r in sorted({rec for rec, _, _ in files} - {"VAC2018-506", "VAC2019-510"}):
    meta = {(x[0], x[1]): x for x in load(r, "whales")}
    minutes = {(x[0], x[1], int(x[2])): x for x in load(r, "minutes")}
    for rec, f, length in files:
        if rec != r or (rec, f[:8]) in bad:
            continue
        ids = [w for file, w in meta if file == f]
        for t in range(180, int(length) - 179, 60):
            m = t // 60 - 1
            key = rec, f, m
            seen = [i for i in ids if (f, i, m - 1) in minutes and (f, i, m) in minutes]
            best = {}
            for a, b, c in permutations(seen, 3):
                abc = a, b, c
                endpoints = {i: [minutes.get((f, i, u)) for u in (m + 2, m + 3)] for i in (b, c)}
                timing = all(int(meta[f, i][2]) + 150 <= t for i in abc)
                quality = all(
                    int(meta[f, i][9]) >= 60
                    and 0.5 <= float(meta[f, i][10] or 0) < 10
                    and all(
                        usable(minutes[f, i, u]) and float(minutes[f, i, u][4] or 0) > 0
                        for u in (m - 1, m)
                    )
                    for i in abc
                )
                ab, cb, ac = [
                    [angle(minutes[f, i, u], minutes[f, j, u]) for u in (m - 1, m)]
                    for i, j in [(a, b), (c, b), (a, c)]
                ]
                geometry = (
                    min(map(abs, ab + cb + ac)) >= 150
                    and max(map(abs, ab + cb)) <= 1650
                    and ab[0] * ab[1] > 0
                    and cb[0] * cb[1] > 0
                )
                for target in ("history", "B", "BC"):
                    need = (
                        []
                        if target == "history"
                        else endpoints[b] + (endpoints[c] if target == "BC" else [])
                    )
                    if not all(need):
                        continue
                    support["listed", target].add(key)
                    if not timing:
                        continue
                    support["timed", target].add(key)
                    if not quality or not all(map(usable, need)):
                        continue
                    support["quality", target].add(key)
                    if target == "BC":
                        gap = min(map(abs, ab + cb + ac))
                        separation[key] = max(separation[key], gap)
                        if gap < 150:
                            reasons["close"].add(key)
                        if max(map(abs, ab + cb)) > 1650:
                            reasons["opposite"].add(key)
                        if min(ab[0] * ab[1], cb[0] * cb[1]) <= 0:
                            reasons["side"].add(key)
                        increments = [angle(minutes[f, i, m], minutes[f, i, m - 1]) for i in abc]
                        if min(increments) > 0 or max(increments) < 0:
                            reasons["common"].add(key)
                            separation[key + ("common",)] = max(separation[key + ("common",)], gap)
                        if min(map(abs, ab + cb + ac)) >= 150:
                            reasons["all separated"].add(key)
                    if geometry:
                        support["geometry", target].add(key)
                if timing and quality and geometry:
                    rank = abs(ab[1]), int(a), abs(cb[1]), int(c)
                    if b not in best or rank < best[b][0]:
                        best[b] = rank, a, c
            for b, (_, a, c) in sorted(best.items()):
                later = [int((f, i, u) in minutes) for i in (b, c) for u in (m + 2, m + 3)]
                sign = float(minutes[f, a, m - 1][4]) - float(minutes[f, a, m][4])
                decisions.append((rec, f, m, a, b, c, (sign > 0) - (sign < 0), later))
for level in ["listed", "timed", "quality", "geometry"]:
    for target in ["history", "B", "BC"]:
        keys = support[level, target]
        print(
            level,
            target,
            "anchors/files/dates/blocks",
            len(keys),
            len({(r, f) for r, f, _ in keys}),
            len({f[:8] for _, f, _ in keys}),
            len({block[f[:8]] for _, f, _ in keys}),
        )
for k in sorted(support["quality", "BC"]):
    print("best gap in tenths, any / common", *k, separation[k], separation.get(k + ("common",)))
for name, group in sorted(reasons.items()):
    print(name, len(group), sorted(group))
print("decisions", len(decisions))
for row in decisions:
    print(*row)
