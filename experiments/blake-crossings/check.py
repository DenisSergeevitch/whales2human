"""Recount from rows indexed by minute, using circular arcs and a cone projection."""

import csv
import gzip
from collections import defaultdict
from decimal import Decimal
from itertools import combinations, pairwise
from math import atan2, cos, degrees, log, radians, sin, sqrt
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "whale-minutes"


def load(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        return list(csv.DictReader(f))


def wrap(x):
    return (x + 1800) % 3600 - 1800


def chord(a, b):
    # Haversine in azimuth, elevation. Radius 1 km.
    u, v = radians(a[1]), radians(b[1])
    half = (
        sin((u - v) / 2) ** 2 + cos(u) * cos(v) * sin(radians((a[0] - b[0]) / 20)) ** 2
    )
    return 2000 * sqrt(half)


def limit(a, b):
    if not b[3]:
        return 0
    radius = float(b[3])
    z = 868 - float(b[4])
    # Projection on the normal of the nearest cone boundary in the vertical plane.
    h = degrees(atan2(z, radius))
    nearest = radians(max(a[1] - 0.5, min(a[1] + 0.5, h)))
    assert abs(h - a[1]) < 89
    return max(0, abs(z * cos(nearest) - radius * sin(nearest)) - 1)


def improvements(before, now, start, end):
    votes = []
    for i in [0, 1]:

        def movement(j):
            return max(-20, min(20, wrap(now[j][0] - before[j][0]))) / 20

        def pace(j):
            return max(-1, min(1, (log(before[j][2]) - log(now[j][2])) / log(1.1)))

        side = wrap(now[1 - i][0] - now[i][0])
        base = 0.5 + 0.2 * movement(i) + 0.1 * movement(1 - i) * cos(radians(side / 10))
        y = int(wrap(end[i][0] - start[i][0]) > 0)
        diffs = [(0.1 if side > 0 else -0.1) * pace(j) for j in [1 - i, i]]
        votes.append([d * (2 * y - 2 * base - d) for d in diffs])
    return [mean(v) for v in zip(*votes)]


def recount(device, identifier):
    prefix = "AMAR" + identifier + "."
    starts = {
        Path(r["path"]).name.split(".")[1]
        for r in load(ROOT / "adeon-trains/files.csv")
        if Path(r["path"]).name.startswith(prefix)
    }
    bad = {
        r["day"]
        for r in load(TABLES / "days.csv")
        if r["recorder"] == device and r["kind"] == "other"
    }

    def take(name):
        return [
            r
            for r in load(TABLES / name / (device + ".csv.gz"))
            if r["recording"] in starts
        ]

    lengths = {
        r["recording"]: float(r["seconds"])
        for r in take("recordings")
        if float(r["fit"] or -1) >= 70 and r["recording"][:8] not in bad
    }
    ids = {
        (r["recording"], int(r["whale"]))
        for r in take("whales")
        if int(r["steady"] or 0) >= 60 and 0.5 <= float(r["uneven"] or -1) < 10
    }
    bins = defaultdict(dict)
    for r in take("minutes"):
        s, j = r["recording"], int(r["whale"])
        if (
            s in lengths
            and (s, j) in ids
            and int(r["clicks"]) >= 12
            and r["bearing"]
            and r["height"]
        ):
            bins[s, int(r["minute"])][j] = (
                int(10 * Decimal(r["bearing"])),
                float(r["height"]),
                float(r["interval"] or 0),
                r["range"],
                r["depth"],
            )
    for s, secs in sorted(lengths.items()):
        for m in range(1, 1 + int((secs - 240) / 60)):
            a, b, c, d, e = [bins[s, k] for k in range(m - 1, m + 4)]
            for pair in combinations(sorted(a.keys() & b.keys()), 2):
                if not all(
                    min(a[i][2], b[i][2]) > 0 and (b[i][0] - a[i][0]) % 1800
                    for i in pair
                ):
                    continue
                i, j = pair
                sep = wrap(b[j][0] - b[i][0])
                if sep % 1800 == 0:
                    continue
                yield "issue"
                if not all(
                    k in d and k in e and (e[k][0] - d[k][0]) % 1800 for k in pair
                ):
                    continue
                new = wrap(d[j][0] - d[i][0])
                if (sep > 0) == (new > 0) or not new or abs(new - sep) >= 1800:
                    continue
                assert all(k in c for k in pair)

                def view(t, order):
                    return [t[k] for k in order]

                A, B = view(a, pair), view(b, pair)
                line = []
                for order in [pair, pair[::-1]]:
                    D, E = view(d, order), view(e, order)
                    assert all(
                        0 <= 868 - 1000 * sin(radians(w[1])) <= 1500
                        for w in A + B + D + E + view(c, pair)
                    )
                    maxv = max(
                        max(chord(p, q), chord(q, r) / 2, chord(r, t)) / 60
                        for p, q, r, t in zip(A, B, D, E)
                    )
                    via = min(
                        max(
                            chord(p, q) / 60
                            for path in zip(A, B, view(c, mid), D, E)
                            for p, q in pairwise(path)
                        )
                        for mid in [pair, pair[::-1]]
                    )
                    lower = max(limit(p, q) for p, q in zip(B, D))
                    line.append([*improvements(A, B, D, E), maxv, via, lower])
                print(s, m, pair, [[round(n, 6) for n in v] for v in line])
                yield line


results = [
    r for device in ["BLE2018-384", "BLE2019-705"] for r in recount(device, device[-3:])
]
cases = [r for r in results if r != "issue"]
assert results.count("issue") == 1682 and len(cases) == 5
for col, cap, n in [
    (2, 2.5, 4),
    (3, 2.5, 1),
    (4, 300 / (1 - 2.5 / 1500), 0),
    (4, 450 / (1 - 2.5 / 1500), 3),
    (4, 300 / (1 - 2.5 / 1500) + 300, 4),
]:
    assert all(r[0][col] <= cap for r in cases)
    assert sum(r[1][col] <= cap for r in cases) == n
flips = [r for r in cases if r[0][0] * r[1][0] < 0]
assert len(flips) == 2
for dt, allowance, expected in [(120, 0, (5, 2)), (180, 0, (2, 1)), (120, 300, (1, 0))]:
    # Convert the lower distance after slack to required travel time.
    rejects = tuple(
        sum(max(0, r[1][4] - allowance) * (1 / 2.5 - 1 / 1500) > dt for r in sample)
        for sample in (cases, flips)
    )
    assert rejects == expected
    print(dt, "s", allowance, "m: rejected swaps (all, gain flips)", rejects)
for i in [0, 1]:
    print(
        "two flips: pace and control gain",
        *[round(mean(r[i][j] for r in flips), 7) for j in [0, 1]],
    )
