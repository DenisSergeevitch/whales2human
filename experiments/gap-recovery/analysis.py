"""At nominal live alerts, does a steady run-up distinguish advance hits from warnings that are already too late?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal
from statistics import mean

FILES = {
    "experiments/own-clicks/live-1.csv":
        "a559654b55335acf80512ca3ace4cc79962a5852de3d80b960468659daea2e37",
    "experiments/own-clicks/live-2.csv":
        "91f85e1351313b2e1130f8111285c97d76c4de61955b257d3fbbf072ed3a972a",
    "experiments/own-clicks/live-3.csv":
        "53b7efb11ac4bb2301c0387385a1d88ebf6b602ca02ca585e1d4f30df86ca540",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2, table3 = map(load, FILES)


def result(tail):
    return "final" if tail == 0 else "advance" if tail <= 2 else "premature"


def compare(records):
    strata = defaultdict(lambda: ([], []))
    for encounter, position, interval, rising, outcome in records:
        strata[encounter, position, interval][rising].append(outcome)
    by_encounter = defaultdict(Counter)
    paired = Counter()
    support = Counter()
    check = 0
    for (encounter, _, _), (other, rising) in strata.items():
        if not other or not rising:
            continue
        support.update(controls=len(other), rising=len(rising), cells=1)
        states = Counter((x, y) for x in rising for y in other)
        check += (rising.count("advance") * len(other)
                  - other.count("advance") * len(rising))
        paired.update(states)
        by_encounter[encounter].update(states)
    if not paired:
        print("no common support")
        return
    print("support", dict(support), "pairs", sum(paired.values()))
    labels = ("final", "advance", "premature")
    for i in labels:
        print("rising", i, "vs controls F/A/P", *(paired[i, j] for j in labels))
    gain = lambda c, label: sum(n*((a == label) - (b == label)) for (a,b), n in c.items())
    totals = [gain(paired, label) for label in labels]
    assert check == totals[1] and sum(totals) == 0
    print("differences F/A/P", *totals, "advance fraction %.6f" % (check / sum(paired.values())))
    print("advance wins and losses",
          sum(v for (a, b), v in paired.items() if a == "advance" != b),
          sum(v for (a, b), v in paired.items() if a != "advance" == b))
    leave, local = [], []
    print("encounter pairs advance difference")
    for e, pairs in sorted(by_encounter.items()):
        n = sum(pairs.values())
        value = gain(pairs, "advance")
        print(e, n, value)
        local.append(value / n)
        if n < sum(paired.values()):
            leave.append(((check - value) / (sum(paired.values()) - n), e))
    print(len(local), "equal-weight gain %.6f, negative groups" % mean(local),
          sum(x < 0 for x in local))
    if leave:
        print("omission %.6f (%s) to %.6f (%s)" % (*min(leave), *max(leave)))


data = defaultdict(list)
excluded = defaultdict(Counter)
for r in table1 + table2 + table3:
    sea = r["sea"]
    assert not ("_s9" in r["deployment"] and r["file"][:8] >= "20200402")
    gaps = list(map(Decimal, r["cut_gaps_ms"].split()))
    if not r["cut_click"] or r["cut_after"] != "0" or r["cut_sure"] != "1":
        excluded[sea]["no qualifying alert"] += 1
    elif not r["cut_left"]:
        excluded[sea]["unknown tail"] += 1
    elif len(gaps) < 5:
        excluded[sea]["short history"] += 1
    else:
        a, b, c, d, trigger = gaps[-5:]
        rising = int(a < b < c < d)
        data[sea].append((int(r["encounter"]), int(r["cut_click"]), int(trigger // 20),
                          rising, result(int(r["cut_left"]))))
for sea in sorted(data):
    print(sea, len(data[sea]), "included, excluded", dict(excluded[sea]))
    for flag in (1, 0):
        print("rising" if flag else "other", dict(Counter(y for *_, x, y in data[sea] if flag == x)))
    compare(data[sea])
