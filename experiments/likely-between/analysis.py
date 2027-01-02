"""Finite bounds for admitting likely rows. Python 3.10+, standard library."""
import csv
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

DIGEST = {
    "gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944"}


def lag(counts):
    """Twice the centered midrank equals number smaller minus number larger."""
    n = len(counts)
    before, ranks = 0, {}
    for count, size in sorted(Counter(counts).items()):
        ranks[count] = 2*before + size - n
        before += size
    z = [ranks[c] for c in counts]
    assert sum(z) == 0
    return Fraction(sum(a*b for a, b in zip(z, z[1:])), sum(a*a for a in z)) + Fraction(1, n)


def load(sea):
    path = Path(f"experiments/coda-catalogue/codas-{sea}.csv")
    assert sha256(path.read_bytes()).hexdigest() == DIGEST[sea]
    cells = defaultdict(list)
    stats = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            n = int(row["nClicks"])
            stats["raw"] += 1
            if not 3 <= n <= 10 or min(Decimal(row[f"ICI{i}"]) for i in range(1, n)) <= 0:
                stats["invalid"] += 1
                continue
            rec, file = row["recorder"], row["recording"]
            day = row["utc"][:10] or file[:8]
            grade = row["grade"]
            stats[grade] += 1
            cells[rec, day, file].append((Decimal(row["start_s"]), line, n, grade))
    used = []
    for (rec, day, file), rows in sorted(cells.items()):
        rows.sort()
        clear = [r for r in rows if r[3] == "clear"]
        if len(clear) < 8 or len(set(r[2] for r in clear)) < 2:
            stats["short or constant cells"] += 1
            stats["clear outside"] += len(clear)
            continue
        stats["eligible cells"] += 1
        stats["clear used"] += len(clear)
        if "-" not in day:
            stats["clear missing UTC"] += len(clear)
        starts = [r[0] for r in clear]
        stats["clear start ties"] += len(clear)-len(set(starts))
        offers = [r for r in rows if r[3] == "likely" and
                  starts[0] < r[0] < starts[-1] and r[0] not in starts]
        stats["cells with offers"] += bool(offers)
        stats["offered"] += len(offers)
        stats["distinct offered starts"] += len(set(r[0] for r in offers))
        stats["interrupted links"] += len({bisect_left(starts, r[0]) for r in offers})
        stats["links"] += len(clear)-1
        used.append(((rec, day), file, clear, offers))
    print("source", path.name)
    for k in ["raw", "invalid", "clear", "likely", "short or constant cells",
              "clear outside", "eligible cells", "clear used", "clear missing UTC",
              "clear start ties", "cells with offers", "offered", "distinct offered starts",
              "links", "interrupted links"]:
        print(k, stats[k])
    return used


def scores(clear, offers):
    by_count = []
    for k in range(min(2, len(offers))+1):
        values = []
        for subset in combinations(offers, k):
            seq = [r[2] for r in sorted(clear + list(subset))]
            value = lag(seq)
            values.append((value, k, tuple(sorted(r[1] for r in subset))))
        by_count.append(values)
    out = []
    for cap in (0, 1, 2):
        options = sum(by_count[:cap+1], [])
        lo, _, witness = min(options)
        hi = max(options)[0]
        avg = mean(v for v, _, _ in by_count[min(cap, len(offers))])
        assert lo <= avg <= hi
        out.append((lo, hi, avg, witness))
    return out


def connected(used):
    parent = {}

    def root(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            x = parent[x]
        return x

    for (rec, day), file, _, _ in used:
        keys = [day.replace("-", ""), file[:8]]
        if "-" not in day:
            keys.append("unknown:" + rec)
        roots = list(map(root, keys))
        for k in roots:
            parent[k] = min(roots)
    return {key: root(key[1].replace("-", "")) for key, *_ in used}


def fmt(x):
    return f"{float(x):+.6f}"


def run(sea):
    print(sea.upper())
    used = load(sea)
    labels = connected(used)
    sizes = Counter()
    daily = defaultdict(list)
    for day, file, clear, offers in used:
        sizes[labels[day]] += len(clear)
        daily[day].append((file, clear, scores(clear, offers)))
    largest = min(sizes, key=lambda d: (-sizes[d], d))
    print("recorder-days", len(daily), "joined blocks", len(sizes),
          "largest", largest, sizes[largest])
    for cap in (0, 1, 2):
        d = {day: [mean(s[cap][i] for _, _, s in entries) for i in range(3)]
             for day, entries in daily.items()}
        lo, hi, avg = map(mean, zip(*d.values()))
        budget = sum(len(s[cap][3]) for entries in daily.values() for _, _, s in entries)
        print("cap", cap, "min", fmt(lo), "max", fmt(hi), "uniform", fmt(avg),
              "inserted at min", budget)
        if cap == 0:
            assert round(float(lo), 2) == {"gulf": 0.15, "pacific": 0.11}[sea]
        if len(sizes) < 2:
            print("insufficient support")
            continue
        omit = {g: mean(v[0] for key, v in d.items() if labels[key] != g) for g in sizes}
        print("lower bound after deletion, low / high / without largest",
              fmt(min(omit.values())), fmt(max(omit.values())), fmt(omit[largest]))
        if cap == 2:
            print("counterexample" if lo <= 0 else
                  "sensitive to omission" if min(omit.values()) <= 0 else "positive throughout")
            print("day file first-clear-line n-clear baseline min chosen-likely-lines")
            for day, entries in sorted(daily.items()):
                for file, clear, s in entries:
                    if s[cap][3]:
                        print(day[1], file, clear[0][1], len(clear),
                              fmt(s[0][0]), fmt(s[cap][0]), *s[cap][3])
    if sea == "gulf":
        print()


if __name__ == "__main__":
    assert lag([4]*7 + [5]) == Fraction(3, 28)
    assert lag([4, 6] + [4]*6 + [5]) == Fraction(-11, 144)
    for name in ("gulf", "pacific"):
        run(name)
