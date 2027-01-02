"""Can pulse spacing name both returning directions? Python 3.11, offline."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction as F
import gzip
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean

INPUT = Path(__file__).resolve().parents[1] / "who-clicks"
PIN = {
    "voices": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
    "delays": "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5",
}
FEATURES = ("voice", "gap", "level")
LAGS = (60, 120, 180)


def table(stem):
    path = INPUT / (stem + ".csv.gz")
    assert sha256(path.read_bytes()).hexdigest() == PIN[stem]
    with gzip.open(path, "rt", newline="") as source:
        return dict(enumerate(csv.DictReader(source), 2))


def scaled(s):
    x = Decimal(s) * 1000
    assert x == int(x)
    return int(x)


def turn(a, b):
    return abs((a-b+180000) % 360000 - 180000)


def screen(raw, delays):
    heard, kept = defaultdict(list), defaultdict(list)
    values, bearing, arrivals = {}, {}, {}
    for i, row in raw.items():
        assert all(delays[i][k] == row[k] for k in ("time", "site", "way"))
        if scaled(row["share"]) >= 300:
            continue
        key = int(row["time"]), row["site"]
        heard[key].append(i)
        arrivals[i] = {k: scaled(delays[i][k])
                       for k in ("A1", "A2", "A3", "C", "B1", "B2", "B3")
                       if delays[i][k]}
        if scaled(row["quality"]) >= 2000 and scaled(row["voice"]) > 5750:
            kept[key].append(i)
            values[i] = tuple(scaled(row[f]) for f in FEATURES)
            bearing[i] = scaled(row["way"])
    flagged = set()
    for indices in heard.values():
        for i, j in combinations(indices, 2):
            a, b = arrivals[i], arrivals[j]
            diff = sorted(a[k]-b[k] for k in a.keys() & b.keys())
            if len(diff) >= 4 and any(y-x <= 1500 for x, y in zip(diff, diff[2:])):
                flagged.update((i, j))
    return kept, values, bearing, flagged


def choice(a, b, x):
    """1 chooses a, -1 chooses b, 0 ties."""
    return (abs(x-a) < abs(x-b)) - (abs(x-a) > abs(x-b))


def decide(a, b, x, y):
    i, j = choice(a, b, x), choice(a, b, y)
    if not i or not j:
        label = "tie"
    elif i == j:
        label = "collision"
    elif i > 0:
        label = "correct"
    else:
        label = "swap"
    joint = (a-x)**2 + (b-y)**2 - (a-y)**2 - (b-x)**2
    assert joint == -2*(a-b)*(x-y)
    return label, (i > 0) + (j < 0), (joint < 0) - (joint > 0)


def collect(kept, values, bearing):
    availability, probes, cases = Counter(), [], []
    def distance(i, j):
        return turn(bearing[i], bearing[j])

    for (time, site), indices in kept.items():
        for i, j in combinations(indices, 2):
            if distance(i, j) < 5000 or abs(values[i][0]-values[j][0]) < 100:
                continue
            for lag in LAGS:
                later = kept.get((time+lag, site), ())
                hits = []
                for a, b in [(i, j), (j, i)]:
                    near = [x for x in later if distance(a, x) <= 2000 and distance(b, x) >= 3000]
                    hits.append(near)
                    probes.extend((a, b, x) for x in near)
                key = sum(bool(k) for k in hits), max(map(len, hits)) > 1
                availability[key] += 1
                if key == (2, False):
                    x, y = hits[0][0], hits[1][0]
                    assert x != y
                    cases.append((time, time+lag, site, i, j, x, y))
    totals = [sum(choice(values[a][k], values[b][k], values[x][k]) == 1
                  for a, b, x in probes) for k in range(3)]
    print("direction counts (represented, multiple)", sorted(availability.items()))
    print("parent probes", len(probes), "correct", totals)
    assert (len(probes), totals[0]) == (2473, 2078)
    return cases, probes


def crosscheck(raw, probes, cases):
    """Independent ordered lookup using decimals, without rounded floats."""
    def n(i, key):
        return Decimal(raw[i][key])

    def close(i, j):
        d = abs(n(i, "way") - n(j, "way"))
        return min(d, 360-d)

    groups = defaultdict(list)
    for i, r in raw.items():
        if (n(i, "share") < Decimal(".3") and n(i, "quality") >= 2
                and n(i, "voice") > Decimal("5.75")):
            groups[r["site"], int(r["time"])].append(i)
    found = defaultdict(list)
    for (s, t), later in groups.items():
        for lag in LAGS:
            for a, b in permutations(groups.get((s, t-lag), ()), 2):
                if close(a, b) < 5 or abs(n(a, "voice") - n(b, "voice")) < Decimal(".1"):
                    continue
                for x in later:
                    if close(a, x) <= 2 and close(b, x) >= 3:
                        found[t-lag, t, s, a, b].append(x)
    assert sorted(probes) == sorted((a, b, x) for (_, _, _, a, b), xs in found.items() for x in xs)
    other = []
    for (start, end, s, a, b), xs in found.items():
        ys = found.get((start, end, s, b, a), ())
        if a < b and len(xs) == len(ys) == 1:
            other.append((start, end, s, a, b, xs[0], ys[0]))
    assert sorted(other) == sorted(cases)
    for row in other:
        for field in FEATURES:
            a, b, x, y = [n(i, field) for i in row[3:]]
            d, e = abs(x-a) - abs(x-b), abs(y-b) - abs(y-a)
            lab = ("tie" if d*e == 0 else "collision" if d*e < 0
                   else "correct" if d < 0 else "swap")
            rank = a.compare(b) * x.compare(y)
            result = decide(*(scaled(z) for z in [a, b, x, y]))
            assert result == (lab, (d < 0) + (e < 0), rank)


def evening(row):
    return datetime.fromtimestamp(row[0]-72000, timezone.utc).date().isoformat()


def disjoint(rows):
    previous_end = -1
    for item in sorted(rows, key=lambda r: (r[1], r[0], *r[2:])):
        if previous_end < item[0]:
            yield item
            previous_end = item[1]


def summary(keys, scores):
    """Evening count, pairs, independent pairs correct and joint pairs correct."""
    return [len({evening(r) for r in keys}), len(keys),
            *(sum(scores[r][i][0] == "correct" for r in keys) for i in range(3)),
            *(sum(scores[r][i][2] == 1 for r in keys) for i in range(3))]


def show(rows, values, kept, flagged):
    scores = {r: [decide(*v) for v in zip(*(values[i] for i in r[3:]))] for r in rows}
    nights = sorted({evening(r) for r in rows})
    groups = [[r for r in rows if evening(r) == day] for day in nights]
    print("evenings pairs | independent (spacing, gap, level) | joint (same)")
    print("all", *summary(rows, scores))
    for day, group in zip(nights, groups):
        print(day, *summary(group, scores))
    for lag in LAGS:
        print(lag, *summary([r for r in rows if r[1]-r[0] == lag], scores))
    print("two only", *summary([r for r in rows if
                               len(kept[r[0], r[2]]) == len(kept[r[1], r[2]]) == 2], scores))
    print("120 or 180", *summary([r for r in rows if r[1]-r[0] >= 120], scores))
    print("no splits", *summary([r for r in rows if not flagged.intersection(r[3:])], scores))
    print("no overlap", *summary(list(disjoint(rows)), scores))
    if not rows:
        return
    for k, feature in enumerate(FEATURES):
        results = [scores[r][k] for r in rows]
        benchmark = sum(F(sum(scores[r][k][1] for r in group)**2, 4*len(group)) for group in groups)
        print(feature, "probes", sum(s[1] for s in results), "/", 2*len(rows),
              "independence benchmark", float(benchmark), "pairs")
        print("independent vs joint (1 right, 0 tied, -1 wrong)", sorted(
            Counter((s[0], s[2]) for s in results).items()))
    print("unique trains", len(set(i for r in rows for i in r[3:])),
          "distinct later pairs", len({frozenset(r[5:]) for r in rows}))
    shown = set()
    for r in rows:
        label = scores[r][0]
        if label[0] != "correct" and label not in shown:
            print("example", evening(r), "lines", r[3:],
                  "spacing us", [values[i][0] for i in r[3:]], label)
            shown.add(label)
    if len(nights) < 3 or len(rows) < 40:
        print("undecided")
        return

    def rates(group):
        s = summary(group, scores)
        return tuple(F(i, len(group)) for i in s[2:])

    pooled = rates(rows)
    equal = tuple(map(mean, zip(*(rates(g) for g in groups))))
    leave = [rates([r for r in rows if evening(r) != day]) for day in nights]
    for title, result in [("pooled", pooled), ("equal", equal), ("leave min", map(min, zip(*leave))),
                          ("leave max", map(max, zip(*leave)))]:
        print(title, *(f"{float(p):.2%}" for p in result))
    for i in (0, 3):
        passed = all(x[i] >= F(3, 4) and x[i] > max(x[i+1:i+3]) for x in (pooled, equal, *leave))
        print("joint" if i else "independent", "passes", passed)


def main():
    assert turn(359000, 1000) == 2000
    assert decide(100, 200, 110, 140) == ("collision", 1, 1)
    assert decide(100, 200, 140, 110) == ("collision", 1, -1)
    assert decide(100, 200, 150, 150) == ("tie", 0, 0)
    raw, delays = table("voices"), table("delays")
    assert len(raw) == len(delays) == 14632
    kept, values, bearing, flagged = screen(raw, delays)
    cases, probes = collect(kept, values, bearing)
    crosscheck(raw, probes, cases)
    show(cases, values, kept, flagged)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for all replay checks")
    main()
