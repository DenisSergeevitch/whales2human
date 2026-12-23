"""Match descending to later ascending series. See matched-phase-plan.md."""
import csv
from collections import Counter
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caller_state_score import panel, masked, vm, PRIMARY, sensors


def prepare(root, rows):
    with masked.checked(root, "Assayag/roles.csv").open() as stream:
        calls = [vm.Coda(i, r) for i, r in enumerate(csv.DictReader(stream), 2)]
    for tag, date in PRIMARY.items():
        p, _, _ = sensors(root, tag, date)
        runs = np.cumsum(p <= 5)
        for r in rows:
            if r["tag"] != tag:
                continue
            c, = [c for c in calls if c.tag == tag and c.num == r["code"] and c.valid]
            i = int(c.start * 10)
            assert p[i] == r["depth"]
            r.update(t=c.start, run=runs[i], prior=float(p[i-100]), dur=sum(c.gaps))


def match(down, up, strict, counts):
    cost = np.full((len(down), len(up)), np.inf)
    for i, d in enumerate(down):
        for j, u in enumerate(up):
            if d["t"] >= u["t"]:
                continue
            counts["ordered"] += 1
            if strict and d["run"] != u["run"]:
                continue
            counts["context"] += 1
            gap = abs(float(d["depth"]) - float(u["depth"]))
            if gap > 2:
                continue
            counts["depth"] += 1
            if d["kind"] != u["kind"] or d["clicks"] != u["clicks"]:
                continue
            counts["rhythm"] += 1
            if max(d["dur"], u["dur"]) > 1.1 * min(d["dur"], u["dur"]):
                continue
            counts["duration"] += 1
            cost[i, j] = gap
    if not cost.size:
        return []
    valid = np.isfinite(cost)
    # One missing edge costs more than all possible depth differences.
    a, b = linear_sum_assignment(np.where(valid, cost, 2 * min(cost.shape) + 1))
    pairs = [(down[i], up[j]) for i, j in zip(a, b) if valid[i, j]]
    check = maximum_bipartite_matching(csr_matrix(valid))
    assert len(pairs) == np.sum(check >= 0)
    return pairs


def report(rows, strict):
    print("within dive" if strict else "within tag")
    counts = Counter()
    effects, lags = {}, []
    outcomes = Counter()
    for tag, day in PRIMARY.items():
        deep = [r for r in rows if r["tag"] == tag and r["depth"] > 5 and r["kind"]]
        down = [r for r in deep if r["down"]]
        up = [r for r in deep if r["up"]]
        pairs = match(down, up, strict, counts)
        print(day, tag, "down/up/pairs", len(down), len(up), len(pairs))
        if not pairs:
            continue
        effects[tag] = mean(d["y"] - u["y"] for d, u in pairs)
        lags.append(mean(u["prior"] - d["prior"] for d, u in pairs))
        for d, u in pairs:
            key = "".join("ai"[r["y"]] for r in (d, u))
            outcomes[key] += 1
            print(d["code"], u["code"], key, d["kind"], round(u["t"]-d["t"], 2),
                  *(round(float(r["depth"]), 2) for r in (d, u)), d["run"] == u["run"])
    print(counts, outcomes, effects)
    if effects:
        print("equal date difference", mean(effects.values()), "prior gap", mean(lags))
    if len(effects) > 1:
        for tag in effects:
            print("omit", tag, mean(x for k, x in effects.items() if k != tag))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for automated in (False, True):
        data = panel(root, automated)
        prepare(root, data)
        report(data, True)
        report(data, False)
