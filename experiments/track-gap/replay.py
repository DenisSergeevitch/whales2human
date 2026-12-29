"""Recount @abarsegov's follow-ups on T-3784. See replay-note.md and review.md."""
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
import csv
import gzip
import hashlib
import math
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forecast
from check import TEST, original

TABLE = "lander-moved/tables/whales.csv"
ENDS = "e906dc7dcba7d392fffd12fba199611106cc9562816492ccb61d5bfe1899146a"
SPEED = 2.5/(1-2.5/1500)


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong version of {path.name}")


def endpoints(path, tracks):
    verify(path, ENDS)
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        table = list(csv.DictReader(f))
    with (HERE.parent/TABLE).open(newline="") as f:
        keys = list(csv.DictReader(f))
    with (HERE.parent/"depth-ahead/whales.csv").open(newline="") as f:
        first = list(csv.DictReader(f))
    if any(first[i-1] != keys[j-1] for i, j in [(2344, 2693), (2346, 2695)]):
        raise ValueError("Illustrative pair changed")
    if len(keys) != len(table) or any(row.items() - e.items() for row, e in zip(keys, table)):
        raise ValueError("Mismatched track table")
    print("matched rows", len(keys))
    e = [{k: float(v) for k, v in row.items() if k not in ("deployment", "file")} for row in table]
    origins = [t.first-e[t.row-1]["first"] for t in tracks]
    public = set(original(tracks))
    fixed, variable = set(), set()

    def allowance(r):
        return (300, 450, 1100, 1650, 2000)[bisect_right([2000, 2500, 3000, 3500], r)]

    def distance(i, j):
        x, y = e[tracks[i].row-1], e[tracks[j].row-1]
        return math.hypot(x["x1"]-y["x0"], x["y1"]-y["y0"])

    for dep in TEST:
        ids = [i for i, t in enumerate(tracks) if t.dep == dep]
        for i in ids:
            a = tracks[i]
            for j in ids:
                b = tracks[j]
                if not 60 <= b.first-a.last < 2700:
                    continue
                span = origins[j]-origins[i]+e[b.row-1]["till0"]-e[a.row-1]["from1"]+1
                extra = distance(i, j)-SPEED*span
                if extra > 300:
                    fixed.add((i, j))
                if extra > allowance(max(a.r, b.r)):
                    variable.add((i, j))
                if (a.row, b.row) == (2693, 2695):
                    print("across gap, metres and two cutoffs",
                          *(round(x, 2) for x in (distance(i, j), SPEED*span+300,
                                                  SPEED*span+allowance(max(a.r, b.r)))))
                    for k in (i, j):
                        t = tracks[k]
                        limit = SPEED*(t.last-t.first+1) + allowance(t.r)
                        print("within track, metres and cutoff", t.row,
                              round(distance(k, k), 2), round(limit, 2))
    print("original, fixed, intersection, lost, newly eligible",
          len(public), len(fixed), len(public & fixed), len(public-fixed), len(fixed-public))
    print("by range, targets and dates", len(variable), len({j for i, j in variable}),
          len({tracks[j].day for i, j in variable}))


def matching(edges, gains):
    """Maximize total adverse change on disjoint links by splitting fractional LP solutions."""
    ids = {i: j for j, i in enumerate(sorted({k for edge in edges for k in edge}))}
    row = [ids[k] for edge in edges for k in edge]
    col = np.repeat(np.arange(len(edges)), 2)
    design = csc_matrix((np.ones(len(row)), (row, col)), shape=(len(ids), len(edges)))
    weights = np.array(gains)
    best, chosen = 0., set()
    todo = [{}]
    while todo:
        fixed = todo.pop()
        bounds = [(fixed[j], fixed[j]) if j in fixed else (0, 1) for j in range(len(edges))]
        result = linprog(-weights, design, np.ones(len(ids)), bounds=bounds, method="highs-ds")
        if result.status == 2:
            continue
        if not result.success:
            raise ValueError(result.message)
        if -result.fun <= best + 1e-8:
            continue
        x = result.x
        k = int(np.argmax(np.minimum(x, 1-x)))
        if 1e-7 < x[k] < 1-1e-7:
            todo.extend([{**fixed, k: bit} for bit in (0, 1)])
            continue
        take = x > .5
        if np.max(design @ take) > 1 or abs(weights @ take + result.fun) > 1e-7:
            raise ArithmeticError("Check LP rounding")
        best, chosen = weights @ take, {edges[k] for k in np.flatnonzero(take)}
    return best, chosen


def returns(tracks, groups):
    z, training, test = forecast.inputs(tracks, groups)
    beta = forecast.learn(forecast.means(z, training)[0], z)
    old, common = forecast.means(z, test)
    preds = defaultdict(list)
    for i, j, certified in test:
        preds[j].append(i)

    def loss(j, removed):
        keep = [z[i] for i in preds[j] if (i, j) not in removed]
        pred = beta*sum(keep)/len(keep) if keep else 0.
        return (pred-z[j])**2

    for roster in (common, old):
        scale = 100/sum(z[j]**2 for j in roster)
        initial = {j: loss(j, set()) for j in roster}
        links, gains = [], []
        for i, j, certified in test:
            if certified or j not in roster:
                continue
            change = (loss(j, {(i, j)})-initial[j])*scale
            if change > 0:
                links.append((i, j))
                gains.append(change)
        drop, selected = matching(links, gains)
        before = 100-scale*sum(initial.values())
        after = 100-scale*sum(loss(j, selected) for j in roster)
        if abs(before-drop-after) > 1e-7:
            raise ArithmeticError("Rebuilt predictions disagree")
        print("targets, original gain and minimum after disjoint removals (%)",
              len(roster), f"{before:.6f}", f"{after:.6f}")


if __name__ == "__main__":
    # The continuous relaxation of a triangle can take half of every edge.
    # With disjoint pairs the best admissible value is the single largest weight.
    if matching([(0, 1), (1, 2), (2, 0)], [3., 4., 5.])[0] != 5:
        raise ArithmeticError("Disjoint triangle")
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        verify(HERE.parent/name, digest)
    tracks, groups = forecast.load(TABLE)
    returns(tracks, groups)
    if len(sys.argv) == 2:
        endpoints(Path(sys.argv[1]), tracks)
    elif len(sys.argv) != 1:
        raise SystemExit("usage: replay.py [ends.csv.gz]")
