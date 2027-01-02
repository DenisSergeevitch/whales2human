"""Measure the angular contrast in the published 2024 track table. See plan.md."""

import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, permutations, product
from math import cos, radians, sqrt
from pathlib import Path
from random import Random

DIGEST = "09eef43ac5d054d01d31e36fa29d9f8f5a0fbf82944b26be047d391d7eb984bb"


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the pinned T-4259 table")
    blocks = defaultdict(lambda: defaultdict(dict))
    with gzip.open(path, "rt") as source:
        rows = csv.reader(source)
        next(rows)
        for rec, day, whale, second, bearing in rows:
            site, stamp = rec.split(".")
            assert stamp.startswith("2024") and day == site + stamp[:8]
            track = blocks[rec][int(whale)]
            assert int(second) not in track
            track[int(second)] = int(Decimal(bearing) * 100)
    return blocks


def fit(track, times):
    # Integer hundredths, so comparisons at exactly 12 or 45 are exact.
    y = [track[t] for t in times]
    mean = Fraction(sum(y), len(y))
    centre = sum(times) / len(times)
    x = [(t - centre) / 60 for t in times]
    s = sum(t * t for t in x)
    slope = sum(t * b for t, b in zip(x, y)) / s
    rss = sum((b - float(mean) - t * slope) ** 2 for t, b in zip(x, y))
    se = sqrt(2 * max(rss / (len(y) - 2), 25) / s)
    return y[0], mean - y[0], min(3, max(-3, slope / se))


def select(tracks, span):
    lo = max(map(min, tracks))
    hi = min(map(max, tracks))
    if hi - lo < 120:
        return
    if span:
        windows = [sorted(t for t in w if lo <= t <= hi) for w in tracks]
        if min(map(len, windows)) < 4:
            return
    else:
        common = sorted(set.intersection(*(set(w) for w in tracks)))
        if len(common) < 4 or common[-1] - common[0] < 120:
            return
        windows = [common] * len(tracks)
    return [fit(w, t) for w, t in zip(tracks, windows)]


def replay(paths, control):
    # On a common grid, reflection negates both mean offset and standardized
    # slope. Moving a whole displacement history changes only the intercept.
    n = len(paths)
    if control == "swap":
        for order in permutations(paths):
            yield [(p[0] + q[1], q[2]) for p, q in zip(paths, order)]
    else:
        signs = (1, -1) if control == "reflect" else (1,)
        for flips in product(signs, repeat=n):
            yield [(a + d * f, z * f) for (a, d, z), f in zip(paths, flips)]


def edges(points, plain):
    links = defaultdict(list)
    for i, j in combinations(range(len(points)), 2):
        a, u = points[i]
        b, v = points[j]
        gap = abs((a - b + 18000) % 36000 - 18000)
        if gap < 1200:
            return
        weight = 1 if plain else cos(radians(gap / 100))
        edge = (int(gap > 4500), weight * u * v)
        links[i].append(edge)
        links[j].append(edge)
    if len(points) == 2:
        yield from links[0]
    else:
        for x, y in links.values():
            if x[0] != y[0]:
                yield x
                yield y


def collect(blocks, mode):
    n = 3 if mode in ("triple", "plain") else 2
    controls = ["observed"]
    if mode != "span":
        controls.append("reflect")
    if n == 3:
        controls.append("swap")
    days = defaultdict(lambda: [0.0] * (4 * len(controls)))
    counts, sites, used, dates = Counter(), Counter(), set(), set()
    for rec, rows in sorted(blocks.items()):
        site, stamp = rec.split(".")
        day = date.fromisoformat(stamp[:8])
        for ids in combinations(sorted(rows), n):
            counts["possible"] += 1
            paths = select([rows[i] for i in ids], mode == "span")
            if not paths:
                continue
            counts["time"] += 1
            total = days[day]
            for k, control in enumerate(controls):
                for points in replay(paths, control):
                    scores = list(edges(points, mode == "plain"))
                    if k == 0 and scores:
                        counts["accepted"] += 1
                        sites[site] += 1
                        dates.add(day)
                        used.update((rec, i) for i in ids)
                    for side, score in scores:
                        counts[control, side] += 1
                        start = 4 * k + 2 * side
                        total[start] += score
                        total[start + 1] += abs(score)
    print(
        mode,
        "possible/time/accepted",
        *(counts[t] for t in ("possible", "time", "accepted")),
        "local tracks",
        len(used),
        "dates",
        len(dates),
        "of",
        len(days),
        dict(sites),
    )
    return controls, counts, days


def pool(rows):
    return [sum(col) for col in zip(*rows)]


def contrasts(row):
    if not row or not all(row[1::2]):
        return None
    d = [a / b - c / e for a, b, c, e in zip(*[iter(row)] * 4)]
    return [d[0]] + [d[0] - x for x in d[1:]]


def report(controls, counts, days):
    runs = []
    for day in sorted(days):
        if not runs or (day - runs[-1][-1]).days > 1:
            runs.append([])
        runs[-1].append(day)
    rows = [pool(days[d] for d in run) for run in runs]
    total = pool(rows)
    for k, label in enumerate(controls):
        a, b, c, e = total[4 * k : 4 * k + 4]
        print(
            label,
            counts[label, 0],
            counts[label, 1],
            f"near {a / b:+.6f} far {c / e:+.6f} D {a / b - c / e:+.6f} pooled {(a + c) / (b + e):+.6f}"
            if b and e
            else "unsupported",
        )
    print(
        "runs with observed weight in both bins",
        sum(bool(r[1] and r[3]) for r in rows),
        "/",
        len(rows),
    )
    omitted = [contrasts(pool(rows[:i] + rows[i + 1 :])) for i in range(len(rows))]
    if "reflect" in controls:
        print("first/last UTC date, observed near sum/weight, far sum/weight, omit D and excesses")
        for run, row, leave in zip(runs, rows, omitted):
            print(
                run[0],
                run[-1],
                *(f"{v:+.5f}" for v in row[:4]),
                "|",
                " ".join(f"{v:+.5f}" for v in leave) if leave else "unsupported",
            )
    rng = Random(4259)
    draws = [contrasts(pool(rows[rng.randrange(len(rows))] for _ in rows)) for _ in range(10000)]
    valid = [x for x in draws if x]
    keep = [x for x in omitted if x]
    print("unsupported draws", len(draws) - len(valid), "omissions", len(omitted) - len(keep))
    if not valid or not keep or contrasts(total) is None:
        return
    for i, label in enumerate(controls):
        vals = sorted(x[i] for x in valid)
        lo, hi = [vals[int((len(vals) - 1) * p)] for p in (0.025, 0.975)]
        leave = [x[i] for x in keep]
        print(
            "D" if not i else "D minus " + label,
            f"{contrasts(total)[i]:+.6f}",
            f"95% [{lo:+.6f}, {hi:+.6f}] omit [{min(leave):+.6f}, {max(leave):+.6f}]",
        )


def tests():
    # Three fixed directions under a common frame turn. Two near, one opposite.
    tracks = [{30 * i: a + i * 50 for i in range(5)} for a in (17000, -16000, 0)]
    paths = select(tracks, False)
    for label in ("observed", "swap"):
        for p in replay(paths, label):
            assert all((s < 0) == bool(side) for side, s in edges(p, False))
            assert len(list(edges(p, False))) == 4
            assert all(s > 0 for _, s in edges(p, True))
    assert abs(sum(s for p in replay(paths, "reflect") for _, s in edges(p, True))) < 1e-10
    p = [(0, 1), (1200, 2), (4500, 3)]
    assert not list(edges(p, False))
    p[2] = (4501, 3)
    assert len(list(edges(p, False))) == 4
    assert list(edges(p, False)) == list(edges([(a + 27123, z) for a, z in p], False))
    del tracks[0][0]
    assert select(tracks, False) is None
    print("synthetic checks passed")


if __name__ == "__main__":
    tests()
    if sys.argv[1:] != ["--test"]:
        data = load(sys.argv[1])
        for name, panel in [
            ("Outside Barkley", {r: v for r, v in data.items() if not r.startswith("BACNH.")}),
            ("All sites", data),
        ]:
            print(name, len(panel), "blocks", sum(map(len, panel.values())), "local tracks")
            for mode in ("span", "common", "triple", "plain"):
                report(*collect(panel, mode))
