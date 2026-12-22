"""Post hoc source audit of T-688. Supply the two checked, unmodified CSVs."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from math import expm1
from pathlib import Path
from statistics import mean

# Recipient tag: (alternate tag, alternate minus recipient seconds) from T-244.
PAIRS = {"119b": ("119a", "1870.161"), "078a": ("078c", "-2466.838"),
         "090b": ("090a", "1449.715")}
LIMIT = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}
TOL = Decimal(".002")


def report(path):
    groups = defaultdict(list)
    gains = {}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            i = int(r["row"])
            y, h, s = (float(r[k]) for k in ("observed", "history", "source"))
            gains[i] = (y-h)**2 - (y-s)**2
            groups[r["tag"]].append((i, int(r["incoming"]), y, h, s))
    parts = []
    incoming = {}
    for tag, rows in groups.items():
        incoming.update({i: (y, h, s) for i, role, y, h, s in rows if role})
        parts.append([sum(gains[i] for i, role, *_ in rows if role == flag)/len(rows)
                      for flag in (1, 0)])
        print(tag, "incoming, own contributions", *parts[-1])
    print("date means", *map(mean, zip(*parts)))
    print("incoming wins", sum(gains[k] > 0 for k in incoming), "of", len(incoming))
    for pick in min, max:
        i = pick(incoming, key=gains.get)
        print("incoming line, observed, history, source in deg/s", i, *map(expm1, incoming[i]))
    return incoming


def links(candidates, shift):
    pairs = [(i, j) for i, j, dt in candidates if abs(dt-shift) <= Decimal(".1")]
    used = Counter(k for pair in pairs for k in pair)
    return [(i, j) for i, j in pairs if used[i] == used[j] == 1]


def paired(table, forecasts, later):
    if hashlib.sha256(table.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ):
        raise ValueError("Check retag.csv")
    calls, marks = defaultdict(list), defaultdict(list)
    days = {tag[:3] for tag in PAIRS}
    starts, durations = defaultdict(list), {}
    with table.open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            t = Decimal(r["TsTo"])
            gaps = [Decimal(r[f"ICI{k}"] or 0) for k in range(1, 41)]
            starts[tag].append(t)
            durations[i] = tag, t, sum(gaps)
            if tag[:3] not in days:
                continue
            marks[tag].extend((z, i) for z in accumulate(filter(bool, gaps), initial=t))
            n = int(r["nClicks"])
            calls[tag].append((i, t, gaps[:n-1], r["Focal"] == "1.0", n))

    for panel in (forecasts, later):
        events = [durations[i] for i in panel]
        print("incoming lasting beyond issue", sum(span > 1 for _, _, span in events),
              "beyond +2", sum(span > 2 for _, _, span in events),
              "another onset in (+1,+4]", sum(any(1 < u-t <= 4 for u in starts[tag])
                                              for tag, t, _ in events))

    def similar(x, y):
        return x[4] == y[4] and all(abs(a-b) <= TOL for a, b in zip(x[2], y[2]))

    def clear(tag, x):
        i, t, gaps, wearer, n = x
        if n > 41 or min(gaps) <= 0 or t+sum(gaps) >= LIMIT.get(tag, 10**6)-30:
            return False
        if wearer and any(y[3] and similar(x, y) for other in calls
                          if other != tag and other[:3] == tag[:3] for y in calls[other]):
            return False
        return not any(abs(m-z) <= TOL for z in accumulate(gaps, initial=t)
                       for m, j in marks[tag] if j != i)

    for b, (a, offset) in PAIRS.items():
        scored = [x for x in calls[b] if x[0] in forecasts and not x[3]]
        left = [x for x in scored if clear(b, x)]
        right = [x for x in calls[a] if x[3] and clear(a, x)]
        candidates = [(x[0], y[0], y[1]-x[1]-Decimal(offset))
                      for x in left for y in right if similar(x, y)]

        actual = links(candidates, 0)
        print(b, "incoming, clear, linked", len(scored), len(left), len(actual))
        print("recipient and alternate lines", actual)
        print("decoys", [len(links(candidates, k)) for k in range(-10, 11) if k])
        if actual:
            values = [forecasts[i] for i, _ in actual]
            print("linked history, source", *(mean((v[0]-v[k])**2 for v in values)
                                               for k in (1, 2)))


if __name__ == "__main__":
    dev = report(Path(sys.argv[2]))
    test = report(Path(sys.argv[3]))
    paired(Path(sys.argv[1]) / "retag.csv", dev, test)
