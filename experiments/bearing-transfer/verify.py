"""Independent replay of study 189. No project imports, no read on import.

python -I -B verify.py reserve.csv table.csv.gz
For an artificial-only self-test: python -I -B verify.py --self-test
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import math
import statistics as st
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

import numpy as np

PROJECTION = "22794d44e29e5982da123198563199ff3aa774485624bf9ca370e9b63800f0f1"
GEOMETRY = "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"
MODES = ("fixed2.5", "fixed7.5", "adaptive")
TURN = "20191105"


@dataclass(frozen=True)
class Datum:
    key: tuple
    tick: int
    index: int
    a: tuple
    za: float
    b: tuple
    zb: float


def panel(keys, table):
    buf = Path(keys).read_text(encoding="utf-8-sig").strip()
    if hashlib.sha256(buf.encode()).hexdigest() != PROJECTION:
        raise ValueError("T-3198 recording-key projection changed")
    records = list(csv.reader(buf.splitlines()))
    assert records[0] == ["recorder", "recording"] and len(records) == 803
    exclude = {(r[-3:], t) for r, t in records[1:] if r.startswith("BLE")}
    days = {t[:8] for _, t in exclude}
    every_day = {t[:8] for _, t in records[1:]}
    raw = Path(table).read_bytes()
    if hashlib.sha256(raw).hexdigest() != GEOMETRY:
        raise ValueError("T-3512 input changed")
    parts = gzip.decompress(raw).decode().splitlines()
    parsed = csv.DictReader(parts)
    by_day, omitted, seen, owners = defaultdict(list), set(), set(), {}
    for i, row in enumerate(parsed):
        files = tuple(row["recording_" + serial] for serial in ("384", "705"))
        a, b = [s.split(".")[1] for s in files]
        if ("384", a) in exclude or ("705", b) in exclude:
            omitted.add(files)
            continue
        day = a[:8]
        if not "20191028" <= day <= "20191111":
            continue
        seen.add(files)
        for f in files:
            assert owners.setdefault(f, day) == day
        tick = round(Decimal(row["time"]) * 10)
        assert datetime.fromtimestamp(tick//10, timezone.utc).strftime("%Y%m%d") == day

        def cart(serial):
            angle, r, z = [float(row[c + "_" + serial]) for c in ("bearing", "distance", "depth")]
            assert all(map(math.isfinite, (angle, r, z))) and r > 0
            angle = math.radians(angle)
            return (r*math.cos(angle), r*math.sin(angle)), z

        x, za = cart("384")
        y, zb = cart("705")
        by_day[day].append(Datum((day, files, row["whale"]), tick, i, x, za, y, zb))
    print("pairs excluded, retained; rows retained", len(omitted), len(seen), sum(map(len, by_day.values())))
    return by_day, days, every_day


def queries(rows):
    """At most one A row per track. Independently exhaust the roster for that row."""
    files = defaultdict(list)
    for row in rows:
        files[row.key[1]].append(row)
    done = set()
    for group in files.values():
        for src in sorted(group, key=lambda r: (r.tick, r.index)):
            if src.key in done:
                continue
            near = sorted((r for r in group if abs(r.tick-src.tick) <= 300),
                          key=lambda r: (abs(r.tick-src.tick), r.index))
            offers = {}
            for row in near:
                offers.setdefault(row.key, row)
            if len(offers) > 1:
                assert offers[src.key] == src
                done.add(src.key)
                yield src, tuple(offers.values())


def matrix_fit(rows):
    """Weighted proper orthogonal Procrustes, using row vectors and a 2x2 SVD."""
    tracks = defaultdict(list)
    for row in rows:
        tracks[row.key].append(row)
    assert tracks
    # Each centroid is the arithmetic average of track-specific centroids.
    ma, mb = [np.mean([np.mean([getattr(r, channel) for r in track], axis=0)
                       for track in tracks.values()], axis=0) for channel in ("a", "b")]
    cov = np.zeros((2, 2))
    for track in tracks.values():
        x = np.array([r.a for r in track])-ma
        y = np.array([r.b for r in track])-mb
        cov += (x.T @ y) / len(track)
    left, sv, right = np.linalg.svd(cov)
    handedness = np.sign(np.linalg.det(left @ right))
    if sv[0] + handedness*sv[1] <= 1e-14:
        raise ValueError("degenerate rotation")
    rot = left @ np.diag([1.0, handedness]) @ right
    assert abs(np.linalg.det(rot)-1) < 1e-12
    return rot, mb-ma@rot


def predict(transform, row):
    rotation, offset = transform
    return np.asarray(row.a) @ rotation + offset


def angle(x, y):
    # Dot and signed area avoid subtracting arctangents across the branch cut.
    return math.degrees(math.atan2(abs(x[0]*y[1]-x[1]*y[0]), x[0]*y[0]+x[1]*y[1]))


def distances(transform, scale, query):
    a, options = query
    x = predict(transform, a)
    radial = math.log(math.hypot(*x))
    return sorted((math.hypot(angle(x, b.b)/scale,
                              (math.log(math.hypot(*b.b))-radial)/0.12,
                              (a.za-b.zb)/100), b.index, b.key)
                  for b in options)


def pick(ranked, limit):
    if not ranked or ranked[0][0] >= limit:
        return None
    if len(ranked) > 1 and ranked[1][0]-ranked[0][0] <= 1e-10:
        return None
    return ranked[0][2]


def scores(data):
    roster = {day: list(queries(rows)) for day, rows in data.items()}

    @lru_cache(None)
    def fit(days):
        return matrix_fit([r for t in sorted(days) for r in data[t]])

    @lru_cache(None)
    def scale(mode, days):
        if mode == MODES[1]:
            return 7.5
        if mode == MODES[0] or len(days) < 2:
            return 2.5
        levels = []
        for d in sorted(days):
            outside = fit(days - {d})
            errors = defaultdict(list)
            for row in data[d]:
                errors[row.key].append(angle(predict(outside, row), row.b))
            levels.append(st.median(st.median(v) for v in errors.values()))
        return max(2.5, min(12.5, st.median(levels)*1.4826))

    def calibration(mode, train):
        closest = []
        if len(train) >= 2:
            for held in sorted(train):
                remain = train - {held}
                model, width = fit(remain), scale(mode, remain)
                for query in roster[held]:
                    ds = distances(model, width, query)
                    closest.append(min(v for v, _, key in ds if key != query[0].key))
        if not closest:
            return 0, -math.inf
        return len(closest), sorted(closest)[len(closest)//20]

    counts, decisions = {}, {}
    print("day, mode, outer days, training rivals, scale, cutoff, n, correct, wrong, held, substitutes")
    for d in sorted(data):
        days = frozenset(k for k in data if k != d and (k < TURN) == (d < TURN))
        for mode in MODES:
            n, limit = calibration(mode, days)
            width = scale(mode, days)
            correct = wrong = withheld = subs = 0
            for query in roster[d]:
                truth = query[0].key
                ranked = distances(fit(days), width, query) if n else []
                intact = pick(ranked, limit)
                masked = pick([x for x in ranked if x[-1] != truth], limit)
                decisions[mode, truth] = (intact, masked)
                if intact is None:
                    withheld += 1
                elif intact == truth:
                    correct += 1
                else:
                    wrong += 1
                subs += int(masked is not None)
            vec = (len(roster[d]), correct, wrong, withheld, subs)
            assert sum(vec[1:4]) == vec[0]
            print(d, mode, len(days), n, f"{width:.9f}", f"{limit:.9f}", *vec)
            if vec[0]:
                counts[d, mode] = vec
    return counts, decisions


def diagnostics(counts):
    dates = sorted({d for d, _ in counts})
    if not dates:
        print("No queries")
        return
    print("Totals n correct wrong held substitutes. Rates equally weight contributing dates.")
    mats = {}
    for m in MODES:
        a = np.array([counts[d, m] for d in dates])
        mats[m] = a
        print(m, *a.sum(0), "rates", *(a[:, 1:]/a[:, :1]).mean(0))
    primary = None
    for baseline in MODES[:2]:
        delta = mats[MODES[2]] - mats[baseline]
        assert not delta[:, 0].any()
        pooled = delta.sum(0)[1:]
        dated = delta[:, 1:] / mats[baseline][:, :1]
        print("adaptive minus", baseline, "correct, wrong, held, substitutes")
        print("pooled", *pooled, "equal-date pp", *(dated.mean(0)*100))
        omission = pooled - delta[:, 1:]
        for i, d in enumerate(dates):
            print(d, "change", *delta[i, 1:], "omission", *omission[i])
        print("omission min", *omission.min(0), "max", *omission.max(0))
        if len(dates) > 1:
            rates = (dated.sum(0) - dated)*100 / (len(dates)-1)
            print("omission equal-date pp min", *rates.min(0), "max", *rates.max(0))
        if baseline == MODES[0]:
            primary = bool(pooled[0] >= 3 and pooled[1] <= 0 and pooled[3] <= 0
                           and omission[:, 0].min() > 0)
    nq = int(mats[MODES[0]][:, 0].sum())
    print("primary", len(dates), "dates", nq, "queries",
          "inconclusive" if nq < 50 or len(dates) < 5 else ("pass" if primary else "fail"))


def artificial():
    # Unequal lengths, a translation, and a 90-degree proper rotation.
    samples = []
    for i, (x, y) in enumerate(((1, 1), (3, 2), (4, 4), (-1, 2))):
        samples.append(Datum(("20000101", ("a", "b"), str(min(i, 1))), i*300, i,
                            (x, y), 100, (3-y, 4+x), 100))
    tr = matrix_fit(samples)
    for r in samples:
        assert np.linalg.norm(predict(tr, r)-r.b) < 1e-12
    assert len(list(queries(samples))) == 2
    assert pick([(1, 1, "a")], 1) is None
    assert pick([(1, 1, "a"), (1+1e-11, 2, "b")], 2) is None
    assert pick([(1, 1, "a"), (2, 2, "b")], 2) == "a"
    assert abs(angle((-1, .001), (-1, -.001)) - math.degrees(2*math.atan(.001))) < 1e-12
    print("artificial checks passed")


def main(keys, table):
    data, ble_days, all_days = panel(keys, table)
    for title, dates in (("all projection", all_days), ("BLE only", ble_days)):
        clean = [row for day in data for row in data[day]
                 if all(name.split(".")[1][:8] not in dates for name in row.key[1])]
        print("whole-date coverage", title, "days/pairs/tracks/rows/queries",
              len({r.key[0] for r in clean}), len({r.key[1] for r in clean}),
              len({r.key for r in clean}), len(clean), len(list(queries(clean))))
    counts, decisions = scores(data)
    diagnostics(counts)
    return decisions


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        artificial()
    elif len(sys.argv) == 3:
        main(*sys.argv[1:])
    else:
        raise SystemExit("verify.py RESERVE.csv TABLE.csv.gz or --self-test")
