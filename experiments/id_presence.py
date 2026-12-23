"""#1423. Predict two catalogue labels from counts or sampled types."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations, product
from math import prod
from pathlib import Path
from random import Random
from statistics import mean

ADULTS = {"F": {"5722", "5560", "5561", "5130", "5563"},
          "J": {"5987", "5979", "5981"}, "U": {"5151", "5562"},
          "A": {"5586", "5720", "5712"}}


def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    rows = []
    with path.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if not 1 <= int(r["codaNUM2018"]) <= 4930:
                continue
            n = int(r["nClicks"])
            typ = r["CodaType"]
            gaps = tuple(float(r["ICI%d" % i]) for i in range(1, n))
            if (typ and "NOISE" not in typ and 3 <= n <= 10
                    and min(gaps) > 0 and float(r["Duration"]) > 0):
                day = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                rows.append((day, gaps, r["Unit"], r["IDN"], typ))
    copies = Counter((d, g) for d, g, *_ in rows)
    keep = defaultdict(list)
    for d, g, u, i, t in rows:
        if copies[d, g] == 1 and i in ADULTS.get(u, ()):
            keep[d, u, i].append(t)
    data = {k: keep[k] for k in sorted(keep) if len(keep[k]) >= 3}
    print("valid, duplicate, adult, eligible, bundles", len(rows),
          sum(n for n in copies.values() if n > 1), sum(map(len, keep.values())),
          sum(map(len, data.values())), len(data))
    return data


def transitions(data, omit=None):
    groups = defaultdict(list)
    for d, u, i in data:
        if omit not in (d, u):
            groups[d, u].append(i)
    dates = defaultdict(list)
    for (d, u), ids in groups.items():
        for i, j in combinations(ids, 2):
            dates[u, i, j].append(d)
    return sorted(((a, u, i), (a, u, j), (b, u, i), (b, u, j))
                  for (u, i, j), days in dates.items()
                  for a, b in zip(days, days[1:]))


def credit(margin):
    return .5 if abs(margin) < 1e-12 else float(margin > 0)


def distance(x, y):
    return .5 * sum(abs(x.get(t, 0) - y.get(t, 0)) for t in x.keys() | y.keys())


def match(hist, edge):
    a, b, c, d = (hist[k] for k in edge)
    return credit(distance(a, d) + distance(b, c) - distance(a, c) - distance(b, d))


def daily(edges, score):
    cells = defaultdict(list)
    for e in edges:
        cells[e[2][:2]].append(score[e])
    days = defaultdict(list)
    for (day, unit), values in cells.items():
        days[day].append(mean(values))
    return {d: mean(days[d]) for d in sorted(days)}


def average(edges, score):
    return mean(daily(edges, score).values())


def shuffle(data, rng):
    pools = defaultdict(list)
    for key, types in data.items():
        pools[key[:2]].extend(types)
    for values in pools.values():
        rng.shuffle(values)
    return {k: [pools[k[:2]].pop() for _ in v] for k, v in data.items()}


def sample(data, rng, alt=None):
    positions = {k: rng.sample(range(len(v)), 3) for k, v in data.items()}
    for source in [data] if alt is None else [data, alt]:
        # Three entries everywhere, so raw counts multiply all distances by three.
        yield {k: Counter(source[k][j] for j in js) for k, js in positions.items()}


def exact_scores(data, edges):
    """Post-score check using all triplets and shared type counts."""
    used = {k for e in edges for k in e}
    choices = {}
    for k in used:
        weights = Counter(tuple(sorted(t)) for t in combinations(data[k], 3))
        choices[k] = [(Counter(t), w) for t, w in weights.items()]

    def overlap(x, y):
        return sum((x & y).values())

    check = {}
    for edge in edges:
        total = correct = 0
        for items in product(*(choices[k] for k in edge)):
            (a, b, c, d), weights = zip(*items)
            margin = overlap(a, c) + overlap(b, d) - overlap(a, d) - overlap(b, c)
            total += prod(weights)
            correct += prod(weights) * credit(margin)
        check[edge] = correct / total
    return check


def review(data, variants, counts, full, exact):
    """Post-review sensitivity. Preserve the frozen successive-date links."""
    edges = variants[None]
    used = {k for e in edges for k in e}
    targets = {k for e in edges for k in e[2:]}
    print("used bundles, rows, adults", len(used), sum(len(data[k]) for k in used),
          len({k[2] for k in used}))
    print("target bundle sizes", Counter(len(data[k]) for k in targets))
    for e in edges:
        if counts[e] == .5:
            print("count tie", e, [len(data[k]) for k in e])
    print("cross-year gap days", sorted((e[2][0]-e[0][0]).days for e in edges
                                        if e[2][0].year != e[0][0].year))

    def separated(subset):
        return [e for e in subset if (e[2][0]-e[0][0]).days >= 2]

    def summarize(label, subset):
        c, t, f = (average(subset, s) for s in (counts, exact, full))
        print(label, len(subset), len(daily(subset, counts)), c, t, f, t-c)

    print("review: subset transitions dates count exact full exact-count")
    for omit, subset in variants.items():
        summarize(("omit", omit), subset)
        summarize(("two-day minimum, omit", omit), separated(subset))
    for year in sorted({e[2][0].year for e in edges}):
        rows = [e for e in edges if e[2][0].year == year]
        print("target year, transitions, dates, prior-year references", year,
              len(rows), len(daily(rows, counts)), sum(e[0][0].year < year for e in rows))
    for cross in (False, True):
        summarize(("cross-year", cross), [e for e in edges
                  if (e[0][0].year != e[2][0].year) == cross])


def main(data):
    main_edges = transitions(data)
    days = sorted({e[2][0] for e in main_edges})
    units = sorted({e[2][1] for e in main_edges})
    assert len(days) >= 8 and len(units) >= 2
    dates = sorted({k[0] for e in main_edges for k in e})
    variants = {x: transitions(data, x) for x in [None] + dates + units}
    edges = sorted(set().union(*variants.values()))
    counts, full, draws = {}, {}, Counter()
    freq = {k: {t: n/len(v) for t, n in Counter(v).items()} for k, v in data.items()}
    for e in edges:
        a, b, c, d = (len(data[k]) for k in e)
        counts[e] = credit((a-b)*(c-d))
        full[e] = match(freq, e)
    rng = Random(141)
    for _ in range(10000):
        hist = next(sample(data, rng))
        for e in edges:
            draws[e] += match(hist, e)
    small = {e: draws[e]/10000 for e in edges}
    scores = [counts, small, full]
    print("pair scores: count three full")
    for e in main_edges:
        print(e[0][0], *e[2], e[3][2], *(s[e] for s in scores))
    print("daily accuracy")
    for d in days:
        print(d, *(daily(main_edges, s)[d] for s in scores))
    print("omit, transitions, count three full")
    for omit, subset in variants.items():
        print(omit, len(subset), *(average(subset, s) for s in scores))
    exact = exact_scores(data, edges)
    print("post-score exact check", average(main_edges, exact))
    review(data, variants, counts, full, exact)
    rng = Random(142)
    stats = [[], []]
    for _ in range(1999):
        for out, h in zip(stats, sample(data, rng, shuffle(data, rng))):
            out.append(average(main_edges, {e: match(h, e) for e in main_edges}))
    for name, values in zip(("observed", "shuffled"), stats):
        print(name, mean(values), "p05 median p95", *(sorted(values)[j] for j in (99, 999, 1899)))


if __name__ == "__main__":
    main(read(Path(sys.argv[1])))
