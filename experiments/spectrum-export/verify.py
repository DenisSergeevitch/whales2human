"""Recount the indexed transfer with string keys and inspect a fair-coin reference."""
from collections import Counter, defaultdict
from statistics import mean
from math import log
from bisect import bisect_right
from pathlib import Path
import runpy
import sys
import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
train, test = audit["data"](Path(sys.argv[1]))


def targets(calls):
    for day, key, labels, gaps in calls:
        for index in range(2, min(5, len(labels))):
            if min(gaps[:index]) < 0.015 or not all(np.isfinite(gaps[:index])):
                continue
            at = sum(gaps[:index-1])/(index-1)
            group = index+1, bisect_right([.12, .18, .25, .35], at)
            yield day, key, group, labels[:index], labels[index]


def score(train, test):
    by_cell = defaultdict(Counter)
    labels = Counter()
    for day, key, cell, prefix, target in targets(train):
        for sub in [None, prefix]:
            by_cell[cell, sub][target] += 1
        labels[target] += 1
    loss = defaultdict(lambda: defaultdict(list))
    test_count, candidate = Counter(), Counter()
    for day, key, cell, prefix, target in targets(test):
        base = by_cell[cell, None]
        obs = by_cell[cell, prefix]
        p = (base[target]+1)/(base.total()+2)
        q = (obs[target]+10*p)/(obs.total()+10)
        repeat = .75 if prefix[-1] == target else .25
        loss[day][key].append((-log(p), -log(q), log(2), -log(repeat)))
        test_count[target] += 1
        candidate[len(obs)] += 1
    rows = []
    for codas in loss.values():
        per_row = [np.mean(x, axis=0) for x in codas.values()]
        rows.append(np.mean(per_row, axis=0))
    counts = [v for s in loss.values() for v in s.values()]
    print("training targets a i", labels["a"], labels["i"])
    print("evaluation targets a i", test_count["a"], test_count["i"])
    print("evaluation prefix absent / one label / both in training", *(candidate[k] for k in range(3)))
    print("days codas positions", len(rows), len(counts), sum(map(len, counts)))
    print("pace prefix uniform repeat75", *(f"{v:.6f}" for v in np.mean(rows, axis=0)))
    print("prefix beats uniform on", sum(v[1] < v[2] for v in rows), "dates")
    print("prefix beats repeat75 on", sum(v[1] < v[3] for v in rows), "dates")
    return mean(p-q for p, q, _, _ in rows)


gain = score(train, test)
assert round(gain, 6) == .480727
print(f"gain {gain:.6f}")
