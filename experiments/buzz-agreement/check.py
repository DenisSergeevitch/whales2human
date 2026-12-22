"""Rejoin from A, check issue-time probabilities and bound the gain on a grid."""

import argparse
import csv
from dataclasses import replace
from itertools import product
from math import exp, fsum, isclose, log
from pathlib import Path
import runpy

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
old = runpy.run_path(str(ROOT / "buzz-history/check.py"))
model = runpy.run_path(str(ROOT / "buzz-within/score.py"))
SHIFTS = (-15, 0, 15)
GRID = np.linspace(0, log(3), 4097)


def rejoin(train, tags, names, shift):
    # Move one instrument in both directions. Keep full runs for the posterior.
    second = tags[names[1]]
    moved = {**tags, names[1]: replace(second, t=second.t + 10*shift)}
    data, runs = old["join"](moved, names)
    _, pred = old["marginalize"](train, data, runs, model["fit"])
    logits = model["fit"](train, data, 17, 1)
    keys = list(data)
    starts = [keys[run[0]][1] for run in runs for _ in run]
    return {k: (int(ar), int(x), int(y), p[2], 1/(1+exp(-z)), p[0], first)
            for (k, (_, x, y, ar)), p, z, first in zip(data.items(), pred, logits, starts)}


def load_rows(path):
    rows = {}
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = r["pair"], int(r["shift"]), r["B"], int(r["br"]), r["A"]
            assert key not in rows
            rows[key] = r
    return rows


def compare(row, **values):
    for k, v in values.items():
        s = row[k]
        x = (s == "True") if s in ("True", "False") else float(s)
        assert isclose(x, v, abs_tol=1e-10, rel_tol=0), (row["br"], k, x, v)


def curve(triples):
    # log likelihood ratio per minute. Disagreeing rows have r = 0.
    p, y, r = np.array(triples).T
    values = []
    for grid in np.array_split(GRID, 32):
        z = grid[:, None] * r
        values.extend((z*y - np.log1p(p*np.expm1(z))).mean(axis=1))
    return np.array(values)


def recount(pair, names, train, tags, rows):
    views = {s: rejoin(train, tags, names, s) for s in SHIFTS}
    common = sorted(set.intersection(*(set(v) for v in views.values())))
    idx = {b: {v: i for i, v in enumerate(tags[b].row)} for b in names}
    agreed, curves, gains = [0, 0], {}, {}
    for s, view in views.items():
        triples, losses = [], []
        for key in common:
            b, br, a = key
            ar, x, y, p, q, h, first = view[key]
            i = idx[b][br]
            # Enumerate every 0.1 s offset directly on the two minute grids.
            B, A = tags[b], tags[a]
            dt = B.t[i] - A.t[0]
            js = (dt - 900 - np.arange(-150, 151)) // 600
            assert js.min() >= 4 and js.max() < len(A.t)
            assert B.t[i] >= A.t[js.max()] + 600 + 150
            offset = 10*s if a == names[1] else -10*s
            assert A.row[js[150 + offset]] == ar
            agree = bool(np.all(A.mark[js] == x))
            if s == 0 and agree:
                agreed[x] += 1
            odds = (p / (1-p)) * 1.5**(x-q)
            u = odds / (1+odds)
            g = u if agree else p
            losses.append([-log(v if y else 1-v) for v in (p, g, u, h)])
            triples.append((p, y, x-q if agree else 0))
            if rows is not None:
                r = rows.pop((pair, s, b, br, a))
                delta = A.t[idx[a][ar]] + offset - B.t[0]
                before = delta // 600 - 1
                assert 0 <= before < i
                early = (A.t[js.min()] - 150 - B.t[0]) // 600 - 1
                assert 0 <= early <= before
                compare(r, earlier=B.mark[early], ar=ar, X=x, Y=y, agree=agree, p=p, q=q, updated=g, first=first,
                        pre=B.mark[before], lag=(600*i-delta-600)/10, same_row=js[0] == js[-1],
                        z=log(p/(1-p)), u=(x-q)*agree, gain=losses[-1][0]-losses[-1][1],
                        miss_H=(h >= .5) != y, miss_ungated=(u >= .5) != y,
                        ungated=u, H=h, miss_C=(p >= .5) != y, miss_updated=(g >= .5) != y,
                        last=B.mark[i-1], quiet=not any(B.mark[i-2:i]))
        scores = [fsum(v)/len(common) for v in zip(*losses)]
        gains[s] = scores[0] - scores[1]
        curves[s] = curve(triples)
        if s == 0:
            print(pair, "common / agree 0,1 / C gated all H", len(common), *agreed, *scores)
            nominal = scores
    return gains, curves, nominal


def ceiling(groups, curves, label):
    # |gain''| = r² p_beta (1-p_beta) <= 1/4. The gain between nodes
    # exceeds their linear interpolant by at most step²/32.
    maxima = {}
    for settings in product(SHIFTS, repeat=len(groups)):
        gain = np.mean([curves[g][s] for g, s in zip(groups, settings)], axis=0)
        maxima[settings] = gain.max()
    print(label, "grid max nominal / smallest clock max / interpolation allowance",
          maxima[(0,)*len(groups)], min(maxima.values()), GRID[1]**2/32)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--compare", type=Path, help="CSV written by score.py --rows")
    args = parser.parse_args()
    rows = load_rows(args.compare) if args.compare else None
    tags = model["source"]["read"](args.folder, False)
    train = {k: v for names in model["EARLY"].values()
             for k, v in old["join"](tags, names)[0].items()}
    gains, curves, losses = {}, {}, {}
    for g, names in model["LATE"].items():
        gains[g], curves[g], losses[g] = recount(g, names, train, tags, rows)
    if rows is not None:
        assert not rows
        print("All common rows and forecasts checked.")
    means = np.mean(list(losses.values()), axis=0)
    print("equal pairs C gated all H / saving", *means, means[0]-means[1])
    grid = [fsum(x)/len(x) for x in product(*(v.values() for v in gains.values()))]
    print("clocks / positive / min / max", len(grid), sum(x > 0 for x in grid), min(grid), max(grid))
    ceiling(list(gains), curves, "all")
    for omit in gains:
        ceiling([g for g in gains if g != omit], curves, "omit " + omit)


if __name__ == "__main__":
    main()
