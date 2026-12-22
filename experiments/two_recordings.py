"""T-848. Keep two recording identifiers in both reference samples."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean

import openpyxl

CSV = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
XLSX = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


def files(catalogue, archive):
    for path, wanted in [(catalogue, CSV), (archive, XLSX)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != wanted:
            raise ValueError("Use the pinned S01 and S82R revisions")
    with catalogue.open(encoding="utf-8-sig", newline="") as f:
        raw = {int(r["codaNUM2018"]): r for r in csv.DictReader(f)
               if 1 <= int(r["codaNUM2018"]) <= 4930}
    assert len(raw) == 4930
    book = openpyxl.load_workbook(archive, read_only=True, data_only=True)
    it = book["allcodas"].values
    fields = next(it)
    groups = defaultdict(lambda: defaultdict(Counter))
    for values in it:
        r = dict(zip(fields, values))
        k = r["codaNUM2018"]
        if not isinstance(k, int) or not 1 <= k <= 4930:
            continue
        c = raw.pop(k)
        d = datetime.strptime(c["Date"], "%d/%m/%Y").date()
        assert (d, c["Unit"], c["IDN"], int(c["nClicks"])) == (
            r["Date"].date(), r["Unit"], str(r["IDN"]), r["nClicks"])
        assert abs(float(c["ICI1"]) - r["ICI1"]) < 1e-7 and r["REC"]
        if "NOISE" not in c["CodaType"]:
            groups[c["Unit"], d][r["REC"]][c["CodaType"]] += 1
    book.close()
    assert not raw
    return groups


def miss(group, label, draws):
    return F(comb(group.total()-group[label], draws), comb(group.total(), draws))


def cover(x, y, weights):
    return sum(w*(1-miss(x, label, 5)*miss(y, label, 5))
               for label, w in weights.items())


def normalize(counts):
    return {l: F(n, counts.total()) for l, n in counts.items()}


def policy(old, last, weights, proportional=False):
    """Average conditional on the first REC. Keep the first REC law fixed."""
    def prob(name, pool):
        if proportional:
            return F(pool[name].total(), sum(x.total() for x in pool.values()))
        return F(1, len(pool))

    across = within = F(0)
    gaps = []
    for name, x in last.items():
        rest = {k: v for k, v in last.items() if k != name}
        a = {k: cover(x, y, weights) for k, y in old.items()}
        b = {k: cover(x, y, weights) for k, y in rest.items()}
        across += prob(name, last) * sum(prob(k, old)*v for k, v in a.items())
        within += prob(name, last) * sum(prob(k, rest)*v for k, v in b.items())
        gaps.extend(u-v for u in a.values() for v in b.values())
    return across, within, min(gaps), max(gaps)


def average(rows):
    by_date = defaultdict(list)
    for (_, d, _, _), values in rows.items():
        by_date[d].append(values)
    return {d: list(map(mean, zip(*v))) for d, v in by_date.items()}


def show(label, rows):
    days = average(rows)
    print(label, len(rows), "unit-days", len(days), "dates",
          *(round(100*float(mean(col)), 5) for col in zip(*days.values())))


def run(groups):
    prior = defaultdict(list)
    full, matched = {}, {}
    excluded = Counter()
    count = names = choices = 0
    rescued = set()
    print("unit date older recent targets target_files older_files recent_files",
          "across within by_size_a by_size_w by_target_a by_target_w",
          "day_split day_latest min_gap max_gap")
    for (unit, d), target in sorted(groups.items()):
        history = prior[unit]
        if sum(x.total() for x in target.values()) >= 10:
            prior[unit] = history + [d]
        if len(history) < 2:
            excluded["history"] += 1
            continue
        a, b = history[-2:]
        key = unit, d, a, b
        left, right = groups[unit, a], groups[unit, b]
        assert not (left.keys() & right.keys() or target.keys() & (left.keys() | right.keys()))
        x, y, t = (sum(pool.values(), Counter()) for pool in (left, right, target))
        w = normalize(t)
        full[key] = cover(x, y, w), sum(v*(1-miss(y, l, 10)) for l, v in w.items())
        # Post hoc: classify the seven availability changes in T-844.
        if 2*sum(t[l] for l in y) < t.total() <= 2*sum(t[l] for l in x+y):
            rescued.add(key)
        old, recent = [{k: c for k, c in pool.items() if c.total() >= 5}
                       for pool in (left, right)]
        if not old or len(recent) < 2:
            excluded["too few files"] += 1
            continue
        choices += len(recent)*(len(recent)-1)*len(old)
        count += t.total()
        names += len(target)
        balanced = {l: mean(F(c[l], c.total()) for c in target.values()) for l in t}
        across, within, low, high = policy(old, recent, w)
        matched[key] = (across, within, *policy(old, recent, w, True)[:2],
                        *policy(old, recent, balanced)[:2], *full[key], low, high)
        print(*key, t.total(), len(target), len(old), len(recent),
              *(f"{float(v):.9f}" for v in matched[key]))
    print(excluded, "targets and summed target REC counts", count, names)
    print("recording triples", choices)
    # Descriptive accounting with the original weights, including mixed dates.
    freq = Counter(k[1] for k in full)
    for keep in (True, False):
        contribution = sum((s-l)/freq[k[1]] for k, (s, l) in full.items()
                           if (k in matched) == keep)/len(freq)
        print("matched", keep, "contribution pp", float(100*contribution),
              "availability changes", sum((k in matched) == keep for k in rescued))
    show("original", full)
    show("matched", matched)
    show("excluded", {k: v for k, v in full.items() if k not in matched})
    days = average(matched)
    print("wins ties losses", *(sum((x[0]>x[1])-(x[0]<x[1]) == i for x in days.values())
                                for i in (1, 0, -1)))
    print("both signs", sum(v[-2] < 0 < v[-1] for v in matched.values()))
    for col in [lambda k: {k[0]}, lambda k: {d.year for d in k[1:]}]:
        for item in sorted(set.union(*(col(k) for k in matched))):
            subset = average({k: v for k, v in matched.items() if item not in col(k)})
            print("omit", item, len(subset),
                  float(100*mean(v[0]-v[1] for v in subset.values())) if subset else None)


if __name__ == "__main__":
    run(files(*map(Path, sys.argv[1:])))
