"""Can choosing different crops of each earlier call erase the full finder’s advantage over clicks alone?"""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
from statistics import mean

FILES = {
    "experiments/coda-catalogue/finder-test/pieces.csv":
        "a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74",
    "experiments/coda-catalogue/finder-test/trials.csv":
        "4d76374effacab53130f3bc12150f9845ed89cf53a328a6888487cf2c8e8dae4",
    "experiments/coda-catalogue/finder-test/finds.csv":
        "b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2, table3 = map(load, FILES)


pieces = {r["piece"]: r for r in table1}
assert len(pieces) == len(table1)
for r in table1:
    assert not ("_s9" in r["recorder"] and r["recording"][:8] >= "20200402")


def cutoffs(section):
    hunting = {k for k, item in section.items() if item["hunting"] == "1"}
    exposure = sum(Decimal(pieces[key]["seconds"]) for key in hunting)
    budget = int(exposure * 10 // 3600)
    print("hunting pieces, seconds, budget", len(hunting), exposure, budget)
    limits = {}
    for method in ("both", "first"):
        scores = sorted((Decimal(r["score"]) for r in table3
                         if r["piece"] in hunting and r["method"] == method), reverse=True)
        threshold = limits[method] = scores[budget]
        print(method, threshold, "above", sum(z > threshold for z in scores),
              "ties", scores.count(threshold))
    return limits


def hit(r, method, limits):
    return int(bool(r[method]) and Decimal(r[method]) > limits[method])


def report(calls):
    values = [[d for _, _, d in sorted(crops)] for crops in calls.values()]
    low, high = sum(map(min, values)), sum(map(max, values))
    assert low == sum(all(d == 1 for d in v) - (-1 in v) for v in values)
    assert high == sum((1 in v) - all(d == -1 for d in v) for v in values)
    initial = sum(v[0] for v in values)
    reductions = sorted((v[0] - min(v) for v in values), reverse=True)
    print("calls, trials, repeated, variable", len(values), sum(map(len, values)),
          sum(len(v) > 1 for v in values), sum(min(v) < max(v) for v in values))
    print("min / equal-call / max gain", low, "%.5f" % sum(map(mean, values)), high)
    print("first-crop gain, maximum erosion", initial, sum(reductions))
    if initial <= 0:
        print("already nonpositive")
    elif low > 0:
        print("cannot erase")
    else:
        print("changes to erase", next(i for i in range(1, len(reductions) + 1)
                                       if sum(reductions[:i]) >= initial))
    print("strongest single change", max(reductions))


print("input pieces, trials, finds", len(table1), len(table2), len(table3))
for round_id in sorted({p["round"] for p in table1}):
    print("round", round_id)
    section = {k: r for k, r in pieces.items() if r["round"] == round_id}
    thresholds = cutoffs(section)
    trials = defaultdict(list)
    labels = {}
    for i, r in enumerate(table2):
        if r["piece"] not in section or r["what"] != "real":
            continue
        piece = section[r["piece"]]
        key = r["call"]
        status = piece["recording"][:8], piece["sea"]
        assert key and labels.setdefault(key, status) == status
        gain = hit(r, "both", thresholds) - hit(r, "first", thresholds)
        trials[key].append((r["piece"], i, gain))
    report(trials)
    for sea in sorted({s for _, s in labels.values()}):
        print(sea)
        report({k: v for k, v in trials.items() if labels[k][1] == sea})
    lowest = []
    for day in sorted({d for d, _ in labels.values()}):
        lowest.append((sum(min(z for _, _, z in v) for k, v in trials.items()
                           if labels[k][0] != day), day))
    print(len(lowest), "date omissions, min-gain range", min(lowest), max(lowest))
