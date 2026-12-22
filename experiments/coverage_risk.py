"""T-844. Exact risk of low type coverage with ten reference codas."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def triples(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use S01 DominicaCodas.csv")
    groups = defaultdict(Counter)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if 1 <= int(r["codaNUM2018"]) <= 4930 and "NOISE" not in r["CodaType"]:
                day = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                groups[r["Unit"], day][r["CodaType"]] += 1
    prior = defaultdict(list)
    for (unit, d), target in sorted(groups.items()):
        if len(prior[unit]) >= 2:
            a, b = prior[unit][-2:]
            yield (unit, d, a, b), (groups[unit, a], groups[unit, b], target)
        if target.total() >= 10:
            prior[unit].append(d)


def law(a, b, t, m, n):
    """Count subsets by draws from each donor and target rows covered."""
    states = Counter({(0, 0, 0): 1})
    for label in sorted(a | b):
        nxt = Counter()
        for (i, j, covered), count in states.items():
            for u in range(min(m-i, a[label]) + 1):
                for v in range(min(n-j, b[label]) + 1):
                    k = covered + (t[label] if u or v else 0)
                    nxt[i+u, j+v, k] += count * comb(a[label], u) * comb(b[label], v)
        states = nxt
    ways = {k: w for (i, j, k), w in states.items() if (i, j) == (m, n)}
    total = comb(a.total(), m) * comb(b.total(), n)
    assert sum(ways.values()) == total
    return {F(k, t.total()): F(w, total) for k, w in ways.items()}


def fixture():
    a, b, t = "aaab", "abbc", "aaabcd"
    counts = Counter(F(sum(x in left+right for x in t), len(t))
                     for left in combinations(a, 2) for right in combinations(b, 2))
    assert law(Counter(a), Counter(b), Counter(t), 2, 2) == {
        k: F(v, counts.total()) for k, v in counts.items()}


def risk(p, q=F(1, 2)):
    return sum((w for x, w in p.items() if x < q), F(0))


def daily(rows):
    groups = defaultdict(list)
    for (_, d, _, _), ps in rows.items():
        groups[d].append(ps)
    return {d: [mean(risk(p) for p in col) for col in zip(*ps)]
            for d, ps in groups.items()}


def mixture(rows):
    dates = Counter(k[1] for k in rows)
    out = [Counter() for _ in range(4)]
    for (_, d, _, _), ps in rows.items():
        for dest, p in zip(out, ps):
            for x, w in p.items():
                dest[x] += w / (len(dates) * dates[d])
    return out


def report(rows, sizes):
    days = daily(rows)
    print("unit-days, dates, targets", len(rows), len(days), sum(sizes[k] for k in rows))
    print("policy mean zero <25 <50 <75 absent-bound sampling-residual")
    for i, (name, mix) in enumerate(zip(("split", "latest", "pool", "old"), mixture(rows))):
        outside = defaultdict(list)
        for k, ps in rows.items():
            outside[k[1]].append(max(ps[i]) < F(1, 2))
        floor = mean(F(sum(v), len(v)) for v in outside.values())
        print(name, *[round(100*float(z), 5) for z in
              (sum(x*w for x, w in mix.items()), mix[0], risk(mix, F(1, 4)),
               risk(mix), risk(mix, F(3, 4)), floor, risk(mix)-floor)])
    # Post hoc explanation only. These groups depend on target labels.
    counts, contributions = Counter(), Counter()
    weights = Counter(k[1] for k in rows)
    for k, (split, last, _, _) in rows.items():
        case = (max(last) < F(1, 2), max(split) < F(1, 2))
        counts[case] += 1
        contributions[case] += (risk(last)-risk(split)) / (weights[k[1]]*len(days))
    for case, n in sorted(counts.items()):
        print("half impossible latest/split", case, n, float(100*contributions[case]))
    for i in (1, 2):
        diff = {d: v[i]-v[0] for d, v in days.items()}
        print("vs", i, "better/tie/worse", sum(x > 0 for x in diff.values()),
              sum(x == 0 for x in diff.values()), sum(x < 0 for x in diff.values()))
        for d in [min(diff, key=diff.get), max(diff, key=diff.get)]:
            print(d, "risk reduction pp", float(100*diff[d]))
        for keys, visitor in [({k[0] for k in rows}, lambda k: [k[0]]),
                              ({d.year for k in rows for d in k[1:]},
                               lambda k: [d.year for d in k[1:]])]:
            omitted = {}
            for x in sorted(keys):
                subset = daily({k: v for k, v in rows.items() if x not in visitor(k)})
                omitted[x] = round(float(100*mean(v[i]-v[0] for v in subset.values())), 5)
            print("omit", omitted)
        bands(mixture(rows)[0], mixture(rows)[i])


def bands(split, alt):
    # For threshold q in (x,y], the CDF uses all values through x.
    points = sorted(set(split) | set(alt) | {F(0), F(1)})
    pieces = []
    delta = F(0)
    for x, y in zip(points, points[1:]):
        delta += alt[x]-split[x]
        sign = (delta > 0)-(delta < 0)
        if pieces and pieces[-1][2] == sign:
            pieces[-1][1] = y
        else:
            pieces.append([x, y, sign])
    print("threshold (low,high], +1 favors split",
          [(str(a), str(b), s) for a, b, s in pieces])


if __name__ == "__main__":
    fixture()
    rows, sizes = {}, {}
    for key, (a, b, t) in triples(Path(sys.argv[1])):
        sizes[key] = t.total()
        ps = [law(a, b, t, 5, 5), law(a, b, t, 0, 10),
              law(a+b, Counter(), t, 10, 0), law(a, b, t, 10, 0)]
        rows[key] = ps
        for p, source in zip(ps, (a+b, b, a+b, a)):
            available = sum(t[x] for x in source)
            assert (max(p) < F(1, 2)) == (2*available < t.total())
        if "--details" in sys.argv:
            print(*key, sizes[key], *(f"{float(risk(p)):.9f}" for p in ps))
    report(rows, sizes)
    report({k: v for k, v in rows.items() if sizes[k] >= 10}, sizes)
