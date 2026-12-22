"""T-854. Compare reference schedules at fixed target, latest and budget."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean

SHA = {"S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"}


def catalogue(path, source):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[source]:
        raise ValueError("Wrong version for " + source)
    counts = defaultdict(Counter)
    files, keys = {}, set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if source == "S01":
                key = int(r["codaNUM2018"])
                if not 1 <= key <= 4930 or "NOISE" in r["CodaType"]:
                    continue
                d = datetime.strptime(r["Date"], "%d/%m/%Y").date()
                unit, label = r["Unit"], r["CodaType"]
            else:
                key = r["codanum"]
                if r["loc"] != "HEL" or not r["socunit"] or r["codatype"] in ("", "NA"):
                    continue
                if any(float(r[f"ICI{i}"]) <= 0 for i in range(1, int(r["nclicks"]))):
                    continue
                d = date(int(r["year"]), int(r["month"]), int(r["day"]))
                unit, label = r["socunit"], r["codatype"]
                assert files.setdefault((r["loc"], r["grpvar"], r["file"]), d) == d
            assert key and key not in keys
            keys.add(key)
            counts[unit, d][label] += 1
    print("classified rows and unit-days", len(keys), len(counts))
    return counts


def miss(c, label):
    return F(comb(c.total()-c[label], 5), comb(c.total(), 5))


def expected(x, y, target):
    return sum(F(n, target.total()) * (1 - miss(x, l)*miss(y, l))
               for l, n in target.items())


def overlap(x, y):
    return sum(min(F(x[l], x.total()), F(y[l], y.total())) for l in x)


def daily(data):
    days = defaultdict(list)
    for (_, d, *_), scores in data.items():
        days[d].append(scores)
    return {d: list(map(mean, zip(*v))) for d, v in days.items()}


def pct(values):
    return " ".join(f"{100*float(v):.6f}" for v in values)


def summarize(data, targets):
    days = daily(data)
    delta = [s[0]-s[1] for s in days.values()]
    print("unit-days, dates, units, targets", len(data), len(days),
          len({k[0] for k in data}), sum(targets[k] for k in data))
    print("means", pct(map(mean, zip(*days.values()))))
    print("gain, wins, ties, losses", pct([mean(delta)]),
          sum(x > 0 for x in delta), delta.count(0), sum(x < 0 for x in delta))


def run(counts, gap):
    history = defaultdict(list)
    full, changed, targets = {}, {}, {}
    decisions = Counter()
    print("minimum days", gap, "columns: spaced ordinary random overlap_spaced overlap_ordinary")
    for (u, d), t in sorted(counts.items()):
        prev = history[u]
        if len(prev) >= 2:
            a, b = prev[-2:]
            eligible = [x for x in prev[:-1] if (b-x).days >= gap]
            c = eligible[-1] if eligible else a
            key = u, d, a, b, c
            y = counts[u, b]
            scores = {x: expected(counts[u, x], y, t) for x in prev[:-1]}
            full[key] = (scores[c], scores[a], mean(scores.values()),
                         overlap(counts[u, c], y), overlap(counts[u, a], y))
            targets[key] = t.total()
            if c != a:
                changed[key] = full[key]
                print("changed", *key, t.total(), pct(full[key]))
            else:
                decisions["already spaced" if eligible else "fallback"] += 1
        else:
            decisions["abstain"] += 1
        if t.total() >= 10:
            prev.append(d)
    print(decisions, "full")
    summarize(full, targets)
    if not changed:
        return {}
    print("changed only")
    summarize(changed, targets)
    values = list(daily(changed).values())
    print("overlap fell, with coverage loss", sum(s[3] < s[4] for s in values),
          sum(s[3] < s[4] and s[0] < s[1] for s in values))
    for field in (lambda k: {k[0]}, lambda k: {d.year for d in k[1:]}):
        for x in sorted(set.union(*(field(k) for k in changed))):
            subset = daily({k: v for k, v in changed.items() if x not in field(k)})
            print("omit", x, len(subset),
                  pct([mean(v[0]-v[1] for v in subset.values())]) if subset else "empty")

    # Post hoc diagnostics. Triple selection by contribution uses outcomes.
    weights = Counter(k[1] for k in changed)
    blocks = defaultdict(list)
    for (u, d, *refs), scores in changed.items():
        blocks[(u, *refs)].append((d, scores[0]-scores[1]))
    influence = {key: sum(delta / weights[d] for d, delta in v)/len(values)
                 for key, v in blocks.items()}
    top = max(influence, key=lambda k: abs(influence[k]))
    print("equal triple gain", len(blocks),
          pct([mean(mean(y for d, y in b) for b in blocks.values())]))
    print("largest absolute contribution", *top, len(blocks[top]), pct([influence[top]]))
    for label, keep in [("omit top", lambda k: (k[0], *k[2:]) != top),
                        ("target >=10", lambda k: targets[k] >= 10)]:
        subset = daily({k: v for k, v in changed.items() if keep(k)})
        print(label, len(subset), pct([mean(v[0]-v[1] for v in subset.values())])
              if subset else "empty")
    return {(u, d): v for (u, d, *_), v in changed.items()}


if __name__ == "__main__":
    for source, arg in zip(SHA, sys.argv[1:], strict=True):
        print(source)
        groups = catalogue(Path(arg), source)
        week, fortnight = (run(groups, gap) for gap in (7, 14))
        same = daily({k: (week[k][0], fortnight[k][0], week[k][1])
                      for k in week.keys() & fortnight.keys()})
        print("both changed: dates, week fortnight ordinary", len(same),
              pct(map(mean, zip(*same.values()))))
