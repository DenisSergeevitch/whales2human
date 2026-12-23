"""T-1561, six supplied times, no partition supplied."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


def extend(left, right):
    if not left or not right:
        return None
    start = (0, 1, 0, 1) if left == 1 else (0, 1, 1, 0)
    return start + (start[2:] if right == 1 else start[2:][::-1])


def windows(rows, predictions, groups):
    index = {(r["name"], r["k"]): i for i, r in enumerate(rows)}
    assert len(index) == len(rows)
    free = defaultdict(int)
    for (name, k), i in sorted(index.items()):
        j = index.get((name, k + 2))
        if j is None:
            continue
        disjoint = k >= free[name]
        if disjoint:
            free[name] = k + 6
        calls = [extend(a, b) for a, b in zip(predictions[i], predictions[j])]
        first, second = rows[i], rows[j]
        assert first["rows"][2:] == second["rows"][:2]
        ids = first["rows"] + second["rows"][2:]
        positive = sorted(Counter(ids).values()) == [3, 3]
        truth = tuple(int(a != ids[0]) for a in ids) if positive else None
        oracle = extend(first["y"], second["y"])
        assert oracle is None or oracle == truth
        yield dict(pair=(name, *sorted(set(ids))), group=min(groups[name]), k=k,
                   disjoint=disjoint, positive=positive, possible=oracle is not None,
                   emit=np.array([p is not None for p in calls]),
                   hit=np.array([positive and p == truth for p in calls]))


def report(label, trials):
    positive = sum(t["positive"] for t in trials)
    possible = sum(t["possible"] for t in trials)
    n = np.sum([t["emit"] for t in trials], axis=0)
    hits = np.sum([t["hit"] for t in trials], axis=0)
    splits = sum((t["emit"] for t in trials if len(t["pair"]) == 2), np.zeros(4, int))
    pairs = [len({t["pair"] for t in trials if t["hit"][i]}) for i in range(4)]
    f1 = 2 * hits / (positive + n)
    print(label, "total positive possible", len(trials), positive, possible,
          "issued", n, "hits", hits, "wrong", n-hits, "withheld", len(trials)-n,
          "split", splits, "distinct", pairs, "F1", f1, "gain", f1[2]-f1[1])


if __name__ == "__main__":
    root = Path(sys.argv[1])
    script = Path(sys.argv[2])
    assert sha256(script.read_bytes()).hexdigest() == (
        "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    base = runpy.run_path(str(script))
    train, _, audio, cuts, _ = base["load"](root, False)
    test, blocks, other, held, lost = base["load"](root, True)
    assert not audio & other and not cuts & held and not lost
    pred = base["predict"](train, test)
    assert list(base["FEATURES"]) == ["T", "TL", "TLS", "TLE"]
    assert len(test) == 2564 and np.count_nonzero(pred[:, 2]) == 336
    all_groups = sorted({min(x) for x in blocks.values()})
    assert len(all_groups) == 14
    trials = list(windows(test, pred, blocks))
    print("columns T TL TLS TLE")
    report("all", trials)
    report("disjoint", [t for t in trials if t["disjoint"]])
    report("reachable", [t for t in trials if not t["positive"] or t["possible"]])
    for g in all_groups:
        same = [t for t in trials if t["group"] == g]
        print(g, "windows positive issued hits", len(same), sum(t["positive"] for t in same),
              sum(t["emit"][2] for t in same), sum(t["hit"][2] for t in same))
        report("omit " + g, [t for t in trials if t["group"] != g])
    for t in trials:
        if t["emit"][2] and not t["hit"][2]:
            print("error", t["pair"], "one-based start", t["k"]+1)

    # Post-score check at the full model's number of proposals.
    sibling = script.with_name("id_bootstrap_levels.py")
    assert sha256(sibling.read_bytes()).hexdigest() == (
        "fd1b56ffcf8e39877afbacce29acaadda04efcd407fd90617282078334411983")
    levels = runpy.run_path(str(sibling))
    x, z = [np.array([r["x"] for r in data]) for data in (train, test)]
    y = np.array([r["y"] for r in train])
    loc = {(r["name"], r["k"]): i for i, r in enumerate(test)}
    for model, cols in levels["MODELS"].items():
        prob = levels["fit"](x[:, cols], y, z[:, cols])[:, 1:]
        chosen = 1 + prob.argmax(axis=1)
        scores = prob.max(axis=1)
        options = list(windows(test, chosen[:, None], blocks))
        for t in options:
            t["score"] = min(scores[loc[t["pair"][0], t["k"]+a]] for a in (0, 2))
        options.sort(key=lambda t: (-t["score"], t["pair"][0], t["k"]))
        for grouped in (False, True):
            key = lambda t: t["group"] if grouped else "pooled"
            budget = Counter(key(t) for t in trials if t["emit"][2])
            selected = []
            for t in options:
                if budget[key(t)] > 0:
                    selected.append(t)
                    budget[key(t)] -= 1
            hits = [t for t in selected if t["hit"][0]]
            print(model, "grouped", grouped, "issued hits distinct single", len(selected),
                  len(hits), len({t["pair"] for t in hits}),
                  sum(len(t["pair"]) == 2 for t in selected))

    # Descriptive S120 exact-name date sensitivity after review of #1480.
    dates = runpy.run_path(str(Path(__file__).with_name("id_clutter_strict.py")))["DATES"]
    dated = set()
    for day, stems in dates.items():
        names = {name for name in blocks if name[7:] in stems}
        assert len(names) == len(stems)
        dated.update(names)
        sub = [t for t in trials if t["pair"][0] in names]
        print(day, len(sub), sum(t["positive"] for t in sub),
              sum(t["emit"][2] for t in sub), sum(t["hit"][2] for t in sub))
        report("drop " + day, [t for t in trials if t["pair"][0] not in names])
    report("dated", [t for t in trials if t["pair"][0] in dated])
    report("unresolved", [t for t in trials if t["pair"][0] not in dated])
