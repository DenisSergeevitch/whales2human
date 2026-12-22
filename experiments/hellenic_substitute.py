"""T-856. Substitute the older reference in a Hellenic two-date sample."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
COMPOSITE = {"KeriUNK", "PylosUNK", "Zakpylos", "PylosVeneti"}


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use S782M analyzed codas")
    groups = defaultdict(Counter)
    ids, files = set(), {}
    clicks = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            assert r["codanum"] and r["codanum"] not in ids
            ids.add(r["codanum"])
            if r["loc"] != "HEL" or not r["socunit"]:
                continue
            n = int(r["nclicks"])
            if r["codatype"] in ("", "NA") or any(
                    float(r[f"ICI{i}"]) <= 0 for i in range(1, n)):
                continue
            d = date(*(int(r[k]) for k in ("year", "month", "day")))
            assert files.setdefault((r["grpvar"], r["file"]), d) == d
            groups[r["socunit"], d][r["codatype"]] += 1
            clicks += n
    print("source rows, valid HEL rows, clicks, file keys, unit-days",
          len(ids), sum(g.total() for g in groups.values()), clicks, len(files), len(groups))
    return groups


def miss(c, label, draws):
    return F(comb(c.total()-c[label], draws), comb(c.total(), draws))


def coverage(target, recent, older=None, restrict=None):
    total = F(0)
    for label, count in target.items():
        if restrict is not None and label not in restrict:
            continue
        p = (miss(recent, label, 10) if older is None else
             miss(recent, label, 5) * miss(older, label, 5))
        total += count*(1-p)
    return total/target.total()


def daily(rows):
    days = defaultdict(list)
    for (unit, d), row in rows.items():
        days[d].append(row)
    return {d: list(map(mean, zip(*values))) for d, values in days.items()}


def percent(values):
    return [round(100*float(x), 6) for x in values]


def run(groups, ordered=False):
    history = defaultdict(list)
    matched, parent = {}, {}
    count = 0
    print("unit target older recent n alternatives own replacement latest10",
          "common_gain other_gain nearest min_sub max_sub")
    for (unit, d), target in sorted(groups.items()):
        prior = history[unit]
        if target.total() >= 10:
            history[unit] = prior + [d]
        if len(prior) < 2:
            continue
        a, b = prior[-2:]
        older, recent = groups[unit, a], groups[unit, b]
        own = coverage(target, recent, older)
        latest = coverage(target, recent)
        parent[unit, d] = own, latest
        candidates = defaultdict(list)
        corpus = Counter()
        for (u, day), rows in groups.items():
            if day >= d:
                continue
            corpus.update(rows)
            if (u != unit and day.year == a.year and day not in (a, b)
                    and rows.total() >= 10 and (not ordered or day < b)):
                candidates[u].append(day)
        if not candidates:
            print("no substitute", unit, d)
            continue
        common = sorted(corpus, key=lambda label: (-corpus[label], label))[:2]
        count += target.total()
        # Equal mass per alternative unit, then per eligible day in that unit.
        values, shared = [], []
        by_gap = defaultdict(list)
        for u, dates in sorted(candidates.items()):
            values.append(mean(coverage(target, recent, groups[u, day]) for day in dates))
            shared.append(mean(coverage(target, recent, groups[u, day], common)
                               for day in dates))
            for day in dates:
                by_gap[abs((day-a).days)].append(coverage(target, recent, groups[u, day]))
        alt = mean(values)
        top = coverage(target, recent, older, common)-mean(shared)
        all_scores = [v for group in by_gap.values() for v in group]
        row = (own, alt, latest, top, own-alt-top, mean(by_gap[min(by_gap)]),
               min(all_scores), max(all_scores))
        matched[unit, d] = row
        print(unit, d, a, b, target.total(), len(all_scores), *percent(row))
    print("parent", len(parent), *percent(map(mean, zip(*daily(parent).values()))))
    days = daily(matched)
    print("matched codas, unit-days, dates, units, means", count, len(matched), len(days),
          len({u for u, d in matched}), *percent(map(mean, zip(*days.values()))))
    print("win tie loss", *(sum((r[0]>r[1])-(r[0]<r[1]) == sign for r in days.values())
                            for sign in (1, 0, -1)))
    for group in [lambda k: k[0], lambda k: k[1].year]:
        for key in sorted(set(map(group, matched))):
            keep = daily({k: v for k, v in matched.items() if group(k) != key})
            if keep:
                print("omit target", key, len(keep),
                      float(100*mean(v[0]-v[1] for v in keep.values())))
    rest = daily({k: v for k, v in matched.items() if k[0] not in {"Bestend", "Chromo"}})
    print("omit both targets", len(rest), *percent(map(mean, zip(*rest.values()))))


if __name__ == "__main__":
    groups = read(Path(sys.argv[1]))
    run(groups)
    print("without composite codes throughout")
    run({k: g for k, g in groups.items() if k[0] not in COMPOSITE})
    print("post hoc substitute strictly before recent, all codes")
    run(groups, ordered=True)
