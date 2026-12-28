"""Independent geometry check of track joins from source tables, without importing check.py."""
import csv
import hashlib
import json
import sys
from bisect import bisect_left
from collections import defaultdict
from math import atan2, cos, degrees, radians, sin, sqrt, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent


def rows(name):
    with (BASE / name).open() as src:
        for r in csv.DictReader(src):
            f = r["recording"].removesuffix(".flac")
            if f.startswith("AMAR384."):
                yield f, int(r["whale"]), r


def dot(v, w):
    return sum(x * y for x, y in zip(v, w))


def unit(v):
    return [x / sqrt(dot(v, v)) for x in v]


def axes(v):
    u = unit(v)
    x, y, z = u
    return u, unit([0, z, -y]), unit([-y*y-z*z, x*y, x*z])


def ray(frame, angle):
    _, x, y = frame
    return [a*cos(angle) + b*sin(angle) for a, b in zip(x, y)]


def cost(old, new, b, target):
    # Use the new target ray as the x-axis. Does the old segment meet
    # its nonnegative half-line? Otherwise the nearest end gives the cost.
    h = ray(old, radians(b))
    x = ray(new, radians(target))
    y = ray(new, radians(target + 90))
    scale = tan(radians(60))
    v = [scale*q for q in old[0]]
    x0, y0 = dot(h, x), dot(h, y)
    dx, dy = dot(v, x), dot(v, y)
    if dy and abs(y0) <= abs(dy) and x0 - dx*y0/dy >= 0:
        return 0
    if dy == 0 and y0 == 0 and x0 + abs(dx) >= 0:
        return 0
    return min(abs(degrees(atan2(y0 + s*dy, x0 + s*dx))) for s in (-1, 1))


def read(bearings, depths):
    table = defaultdict(dict)
    times = defaultdict(set)
    for f, i, r in rows(bearings):
        assert i not in table[f]
        table[f][i] = float(r["bearing"])
    for f, i, r in rows(depths):
        times[f, i].add(int(r["minute"]))
    return table, times


def main():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        expected, name = line.split()
        assert hashlib.sha256((BASE / name).read_bytes()).hexdigest() == expected
    old, before = read("moves-together/range-fix/development-whales.csv",
                       "adeon/corrected/first-minutes.csv")
    new, after = read("lander-moved/tables/development-whales.csv",
                      "lander-moved/tables/first-minutes.csv")
    verticals = json.loads((BASE / "lander-moved/verticals.json").read_text())
    frames = [axes(verticals[k]) for k in ("season", "to 25 September 2019",
              "3 to 23 October 2019", "from 28 October 2019", "from 5 November 2019")]
    paces = {(f, i) for f, i, r in rows("adeon/pace-ranged-2018-2020.csv") if r["pace"]}
    results = {}
    for f in new:
        period = bisect_left(["20190930", "20191027", "20191104"], f.split(".")[1][:8])
        distances = {(i, j): cost(frames[0], frames[1+period], b, t)
                     for i, b in old[f].items() for j, t in new[f].items()}
        edges = [(i, j) for (i, j), d in distances.items() if d <= 10]
        for j in new[f]:
            if (f, j) not in paces or len(after[f, j]) < 2:
                continue
            same = distances[j, j]
            matches = [i for i, z in edges if z == j]
            retained = None
            if len(matches) == 1:
                i, = matches
                if (sum(k == i for k, _ in edges) == 1
                        and len(before[f, i] & after[f, j]) >= 2):
                    retained = i
            flag = same > 45 and retained not in (None, j) and (f, retained) in paces
            results[f, j] = (retained, f"{same:.4f}", int(flag))
    flagged = {k for k, x in results.items() if x[2]}
    print("eligible, linked, flagged, files, dates", len(results),
          sum(x[0] is not None for x in results.values()), len(flagged),
          len({f for f, j in flagged}), len({f.split(".")[1][:8] for f, j in flagged}))
    if sys.argv[1:] == ["--compare"]:
        for r in csv.DictReader(sys.stdin):
            t = results.pop((r["recording"], int(r["new_number"])))
            assert t == (int(r["old_candidate"]) if r["old_candidate"] else None,
                         r["same_cost_deg"], int(r["flag"]))
        assert not results
        print("All keys, candidates, same-number costs at four decimals and flags agree.")


if __name__ == "__main__":
    main()
