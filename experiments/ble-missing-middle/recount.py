"""Independent enumeration of T-3326. No imports from score.py."""

import calendar
import csv
import gzip
import hashlib
import itertools
import math
import re
import sys
import time
from bisect import bisect_left as lower
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median
from typing import NamedTuple

import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
T = HERE.parent / "whale-minutes"
H = 16000


class Projected(NamedTuple):
    i: int
    witness: int
    centre: int
    bearing: float
    gap: bool
    absent: bool
    level: int
    sides: int
    flanks: tuple


def inventory(folder, dev):
    name = "BLE2018-384" if dev == 384 else "BLE2019-705"
    with (T / "days.csv").open() as f:
        bad = {a["day"] for a in csv.DictReader(f) if a["recorder"] == name and a["kind"] == "other"}
    with gzip.open(T / "recordings" / (name + ".csv.gz"), "rt") as f:
        start = {}
        for a in csv.DictReader(f):
            k = a["recording"]
            if "20191028" <= k < "20191117" and k[:8] not in bad and float(a["fit"] or 0) >= 70:
                utc = calendar.timegm(time.strptime(k, "%Y%m%dT%H%M%SZ"))
                start[k] = (utc - 51 * (dev == 384), float(a["seconds"]))
    with gzip.open(T / "whales" / (name + ".csv.gz"), "rt") as f:
        tracks = {
            (a["recording"], int(a["whale"]))
            for a in csv.DictReader(f)
            if 0.5 <= float(a["uneven"] or 0) < 10 and float(a["steady"] or 0) >= 60
        }
    rows = defaultdict(list)
    table = pq.read_table(
        folder / (name + ".parquet"),
        columns=["recording", "whale", "second", "echo", "loud", "bearing"],
        filters=[("recording", ">=", "20191028"), ("recording", "<", "20191117")],
    )
    for batch in table.to_batches(50000):
        for k, i, t, e, s, b in zip(*(col.to_pylist() for col in batch.columns), strict=True):
            if k in start and math.isfinite(b):
                keep = not e and i >= 0 and (k, i) in tracks and math.isfinite(s)
                rows[k].append((round(t * H), round(b * 10), round(s * 10) if keep else 0, i if keep else -1))
    return start, rows


def block(rows, zero):
    tracks = defaultdict(dict)
    marks = []
    for t, b, s, i in sorted(rows):
        if 0 <= t - zero < 60 * H:
            marks.append((t - zero, b))
            if i >= 0:
                if t - zero in tracks[i]:
                    raise ValueError("duplicate")
                tracks[i][t - zero] = (b, s)
    return tracks, marks


def align(a, b):
    # Enumerate admissible differences and their multiplicities without a distance matrix.
    delta = sorted(y - x for x in a for y in b[lower(b, x - 31999) : lower(b, x + 32000)])
    if len(delta) < 12:
        return None
    counts = {d: lower(delta, d + 480) - lower(delta, d) for d in delta}
    peak = max(counts, key=counts.get)
    if counts[peak] < max([12] + [n * 2 for d, n in counts.items() if abs(peak - d) > 1600]):
        return None
    unused, anchors = 0, []
    for x in a:
        j = lower(b, x + peak, unused)
        if j < len(b) and b[j] < x + peak + 480:
            anchors.append(b[j] - x)
            unused = j + 1
    return median(anchors) if len(anchors) >= 12 else None


def arc(a, b):
    return min((a - b) % 3600, (b - a) % 3600)


def project(x, y, lag, all_r, begin):
    times, labels = list(x), list(y)
    for i, t in enumerate(times):
        if not (begin <= t < begin + 160000 and 0 < i < len(times) - 1):
            continue
        a, b = times[i - 1], times[i + 1]
        if not 5600 <= t - a <= 32000 or not 5600 <= b - t <= 32000 or 5 * abs(a + b - 2 * t) >= t - a:
            continue
        prior, later = ([z for z in labels if abs(z - u - lag) <= 480] for u in (a, b))
        if len(prior) != 1 or len(later) != 1:
            continue
        p, q = prior[0], later[0]
        if abs(q - p - (b - a)) > 64 or arc(y[p][0], y[q][0]) == 1800:
            continue
        cen = p + Fraction(t - a, b - a) * (q - p)
        pred = round(cen)
        direction = (y[p][0] + y[q][0]) / 2 + (1800 if abs(y[p][0] - y[q][0]) > 1800 else 0)
        gap = labels.index(q) == labels.index(p) + 1
        absent = not any(
            arc(d, direction) <= 60 for z, d in all_r[lower(all_r, (pred - 192,)) : lower(all_r, (pred + 193,))]
        )
        item = Projected(i, t, pred, direction, gap, absent, x[t][1], y[p][1] + y[q][1], (p, q))
        yield item, x[t][0], p, q


def pairs(w, r, all_r):
    def anchors(track, start):
        return [z for z in track if z < start - 40000 or z >= start + 200000]

    groups = defaultdict(list)
    for start in range(0, H * 60, H * 10):
        links = {}
        for i, j in itertools.product(w, r):
            lag = align(anchors(w[i], start), anchors(r[j], start))
            if lag is not None:
                links[i, j] = lag
        valid = [(i, j) for i, j in links if sum(i == x or j == y for x, y in links) == 1]
        for (i, j), (k, m) in itertools.combinations(sorted(valid), 2):
            x = project(w[i], r[j], links[i, j], all_r, start)
            y = project(w[k], r[m], links[k, m], all_r, start)
            for (a, ba, pa, qa), (b, bb, pb, qb) in itertools.product(x, y):
                if abs(a.witness - b.witness) < 384 or arc(ba, bb) < 200 or arc(a.bearing, b.bearing) < 200:
                    continue
                if all(min(abs(t - pa), abs(t - qa), abs(t - pb), abs(t - qb)) >= 2400 for t in (a.centre, b.centre)):
                    groups[f"{i}/{j}/{k}/{m}"].append((a.witness + b.witness, a, b))
    return groups


def replay(folder, unpaired):
    pins = re.findall(r"^([0-9a-f]{64})  (\S+)$", (HERE / "plan.md").read_text(), re.MULTILINE)
    if len(pins) != 7:
        raise ValueError("pins")
    for sha, f in pins:
        p = (folder if f.endswith(".parquet") else T.parent.parent) / f
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            raise ValueError(f)
    (a, x), (b, y) = (inventory(folder, dev) for dev in [384, 705])
    for f, (t, duration) in a.items():
        for m in range(int(duration) // 60):
            t0 = t + 60 * m
            other = [k for k, (t1, total) in b.items() if 0 <= t0 - t1 <= total - 60]
            if len(other) != 1:
                continue
            k = other[0]
            day = time.strftime("%Y-%m-%d", time.gmtime(t0))
            offsets = {384: (t0 - t) * H, 705: (t0 - b[k][0]) * H}
            u, uma = block(x[f], offsets[384])
            v, vma = block(y[k], offsets[705])
            for dev, nw, nr, labels in [(384, v, u, uma), (705, u, v, vma)]:
                if min(len(nw), len(nr)) < 2:
                    continue
                for ids, events in pairs(nw, nr, labels).items():
                    for shift in (-120, 0, 120):
                        close, far = [], []
                        for s, d, e in sorted(events):
                            sep = abs(e.centre - d.centre + shift * 16)
                            if sep <= 127:
                                close.append((s, d, e))
                            elif 384 <= sep <= 1279:
                                far.append((s, d, e))
                        for s, d, e in close:
                            if not far:
                                if shift == 0:
                                    unpaired.append(d.gap or e.gap)
                                continue
                            _, c, q = far.pop(min(range(len(far)), key=lambda n: abs(far[n][0] - s)))
                            gap = d.gap + 2 * e.gap
                            sign = 1 if gap == 1 else -1
                            key = (
                                day,
                                f,
                                m,
                                k,
                                dev,
                                ids,
                                shift,
                                f"{d.i}/{e.i}",
                                f"{c.i}/{q.i}",
                                abs(d.centre - e.centre),
                                abs(c.centre - q.centre),
                                gap,
                                c.gap + 2 * q.gap,
                                d.absent + 2 * e.absent,
                                c.absent + 2 * q.absent,
                                (d.sides - e.sides) * sign if gap in [1, 2] else "",
                                (d.level - e.level) * sign if gap in [1, 2] else "",
                            )
                            yield tuple(map(str, key)), (offsets[dev], (d, e), (c, q))


def checked(folder, unpaired=None):
    with (HERE / "cases.csv").open() as f:
        expected = [tuple(row) for row in list(csv.reader(f))[1:]]
    rebuilt = list(replay(folder, [] if unpaired is None else unpaired))
    if Counter(k for k, _ in rebuilt) != Counter(expected):
        raise ValueError("comparison table differs")
    if len(dict(rebuilt)) != len(rebuilt):
        raise ValueError("repeated key")
    lookup = dict(rebuilt)
    return [(k, lookup[k]) for k in expected if k[6] == "0"]


if __name__ == "__main__":
    unpaired = []
    matches = checked(Path(sys.argv[1]), unpaired)
    print("All primary and shifted comparison rows agree.")
    for i, j in [(11, 12), (13, 14)]:
        print(
            len(matches),
            "comparisons,",
            sum(k[i] != "0" for k, _ in matches),
            "vs",
            sum(k[j] != "0" for k, _ in matches),
        )
    print("Gaps without a control:", sum(unpaired), "of", len(unpaired))
