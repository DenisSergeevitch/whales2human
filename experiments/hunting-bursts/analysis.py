"""At a fixed candidate budget do hunting detections cluster in fewer pieces than exposure alone predicts?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal
from math import comb
from itertools import combinations

FILES = {
    "experiments/coda-catalogue/finder-test/pieces.csv":
        "a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74",
    "experiments/coda-catalogue/finder-test/finds.csv":
        "b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


def select(pieces):
    end = {}
    chosen = {}
    for stop, key, start, source, seconds in sorted(pieces):
        if source not in end or start >= end[source]:
            chosen[key] = seconds
            end[source] = stop
    return chosen


def panel(pieces, method, detail=False):
    chosen = select(pieces)
    exposure = sum(chosen.values())
    k = int(exposure*10 // 3600)
    pool = sorted(item for key in chosen for item in finds[key, method])
    if k < 2 or len(pool) < k:
        return None
    keys = [item[1] for item in pool[:k]]
    counts = Counter(keys)
    observed = sum(comb(n, 2) for n in counts.values())
    assert observed == sum(a == b for a, b in combinations(keys, 2))
    weights = [float(seconds/exposure) for seconds in chosen.values()]
    expected = comb(k, 2)*sum(p*p for p in weights)
    if detail:
        print(method, "pieces, disjoint, seconds, listed, selected",
              len(pieces), len(chosen), exposure, len(pool), k)
        print("occupied %d vs %.4f, most" % (len(counts), sum(1-(1-p)**k for p in weights)),
              counts.most_common(1)[0])
        print("pairs %d vs %.4f" % (observed, expected))
        print("boundary tie", len(pool)>k and pool[k][0]==pool[k-1][0])
    return observed-expected


finds = defaultdict(list)
for i, row in enumerate(table2):
    if row["method"] in ("both", "first"):
        finds[row["piece"], row["method"]].append(
            (-Decimal(row["score"]), row["piece"], Decimal(row["at_s"]), i))
panels = defaultdict(list)
for row in table1:
    if row["hunting"] != "1":
        continue
    start, seconds = Decimal(row["from_s"]), Decimal(row["seconds"])
    source = row["recorder"], row["recording"]
    assert not ("_s9" in source[0] and source[1][:8] >= "20200402")
    panels[row["round"], row["sea"]].append((start+seconds, row["piece"], start, source, seconds))

print(len(table1), "pieces, hunting", sum(map(len, panels.values())), "listed finds", len(table2))
for key, pieces in sorted(panels.items()):
    print(*key)
    dates = sorted({p[3][1][:8] for p in pieces})
    for method in ("both", "first"):
        if panel(pieces, method, True) is None:
            print(method, "insufficient support")
            continue
        bounds = []
        for date in dates:
            excess = panel([p for p in pieces if p[3][1][:8] != date], method)
            if excess is not None:
                bounds.append((excess, date))
        print("support", len(bounds), "of", len(dates))
        if bounds:
            print("date omission excess %.4f (%s) to %.4f (%s)" % (*min(bounds), *max(bounds)))
