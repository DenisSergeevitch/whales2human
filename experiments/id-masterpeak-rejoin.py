"""One-to-one rejoining of simulated fragments. Only the scorer reads labels."""
import csv
from itertools import permutations
from math import fsum
from pathlib import Path
import runpy
import sys

import numpy as np


def arrange(fragments):
    keys = sorted(fragments, key=lambda k: tuple(fragments[k].ravel()))
    arrays = [fragments[k] for k in keys]
    assert len({tuple(a.ravel()) for a in arrays}) == len(keys)
    return arrays, keys


def distances(pre, post, features):
    t, y = zip(*(features(x) for x in post))
    first = np.array([v[0] for v in y])
    query = np.array([v[0] for v in t])
    last, linear = [], []
    for frag in pre:
        time, delays = features(frag)
        design = np.column_stack((np.ones(len(time)), time))
        intercept, slope = np.linalg.lstsq(design, delays, rcond=None)[0]
        last.append(np.linalg.norm(first - delays[-1], axis=1))
        linear.append(np.linalg.norm(first - (intercept + query[:, None]*slope), axis=1))
    return {"last": np.column_stack(last), "linear": np.column_stack(linear)}


def join(cost):
    assert cost.shape == (5, 5) and np.isfinite(cost).all()
    local = []
    for row in cost:
        winners = np.flatnonzero(row == row.min())
        local.append(int(winners[0]) if len(winners) == 1 else None)
    totals = {p: fsum(cost[i, j] for i, j in enumerate(p)) for p in permutations(range(5))}
    best = min(totals.values())
    winners = [p for p in totals if totals[p] == best]
    return local, list(winners[0]) if len(winners) == 1 else [None]*5, len(winners)


def evaluate(cost, before, after):
    local, joint, ties = join(cost)
    rev_local, rev_joint, rev_ties = join(cost[::-1, ::-1])
    for a, b in ((local, rev_local), (joint, rev_joint)):
        assert a == [4-j if j is not None else None for j in reversed(b)]
    assert ties == rev_ties
    out = dict(minimizing_permutations=ties)
    masks = []
    for label, assignment in (("nearest", local), ("joint", joint)):
        chosen = [j for j in assignment if j is not None]
        correct = [j is not None and before[j] == after[i] for i, j in enumerate(assignment)]
        masks.append(correct)
        out[label+"_wrong"] = len(chosen)-sum(correct)
        out[label+"_abstain"] = 5-len(chosen)
        out[label+"_reuse"] = len(chosen)-len(set(chosen))
        out[label+"_complete"] = int(all(correct))
    out["fixes"] = sum(not a and b for a, b in zip(*masks))
    out["harms"] = sum(a and not b for a, b in zip(*masks))
    return out


def audit(driver):
    api = runpy.run_path(str(driver))
    for run, index, arrivals in api["scenes"]():
        pre, post = api["fragments"](arrivals)
        for side, data in arrivals.items():
            for frag, mask in ((pre, data[:, 0] < 4), (post, data[:, 0] >= 6)):
                assert (side in frag) == (sum(mask) >= 4)
                if side in frag:
                    assert np.array_equal(frag[side], data[mask])
        full = len(pre) == len(post) == len(arrivals) == 5
        row = dict(run=run, index=index, pre=len(pre), post=len(post), full=int(full))
        if not full:
            yield row
            continue
        x, before = arrange(pre)
        y, after = arrange(post)
        for method, matrix in distances(x, y, api["features"]).items():
            yield dict(**row, method=method, **evaluate(matrix, before, after))


if __name__ == "__main__":
    here = Path(__file__)
    driver = Path(sys.argv[1]) if len(sys.argv) > 1 else here.with_name("id-centre-rejoin.py")
    assert join(np.zeros((5, 5))) == ([None]*5, [None]*5, 120)
    data = list(audit(driver))
    assert {(r["run"], r["index"]) for r in data} == {(k, i) for k in range(4) for i in range(31)}
    with here.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(dict.fromkeys(k for row in data for k in row)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
