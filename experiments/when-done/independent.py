"""Alternative reader, risk sets and solver for the posterior forecast.

The #949 second reader is loaded from the pinned checkout. No imports from the
new endpoint or return prediction implementations; no candidate caches used to
train. Also checks a direct reconstruction of selected role-grid endpoints.
"""

from __future__ import annotations
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import accumulate, product
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize

U = 10**22
DATES = ["2018-05-20", "2018-05-23"]
MODES = ["count", "pooled", "hard"]


def probability(tags, drop):
    lengths = Counter()
    nexts = defaultdict(list)
    for tag in tags.values():
        if tag.date in drop:
            continue
        for r in tag.other:
            lengths[min(r.n, 9)] += 1
            for i, g in enumerate(r.gaps[: r.n - 1], 1):
                nexts[min(i, 9)].append(g)
    grouped = sorted(v for s in nexts.values() for v in s)
    for v in nexts.values():
        v.sort()
    n = sum(lengths.values())

    def get(age, k):
        # age measured at the boundary; a gap equal to it has not arrived yet.
        q = n / (n + len(grouped) - bisect_left(grouped, age))
        k = min(k, 9)
        h = nexts[k]
        p = (q + lengths[k]) / (1 + lengths[k] + len(h) - bisect_left(h, age))
        return p, q, float(age > U // 4 + 1)

    return get


def mark_features(seqs, t, elapsed, prob):
    # Four disjoint bands computed as differences of cumulative survivals.
    # Each column corresponds to one of the three model families.
    run = [1.0] * 3
    hist = [0.0] * 3
    early = [1.0] * 3
    surv = [[1.0] * 3 for _ in range(4)]
    onset = 0.0
    for s in seqs:
        if s[0] >= t:
            break
        if s[-1] < t - 60 * U:
            continue
        k = bisect_left(s, t)
        age = t - s[k - 1]
        if age > 60 * U:
            continue
        assert k >= 1
        ps = prob(age, k)
        if s[0] >= t - U:
            onset = 1.0
        for j, p in enumerate(ps):
            run[j] *= p
            if age > 2 * U:
                hist[j] += p
            if age >= elapsed:
                if age <= 2 * U:
                    early[j] *= 1 - p
            else:
                for h, edge in enumerate((U // 4, 2 * U, 4 * U, 8 * U)):
                    if age <= edge + 1:
                        surv[h][j] *= 1 - p
    result = []
    for j in range(3):
        tail = [1.0] + [z[j] for z in surv]
        result.append(
            [math.log1p(hist[j]), 1 - run[j], onset]
            + [a - b for a, b in zip(tail, tail[1:])]
            + [1 - early[j]]
        )
    return result


def rebuild(lib, tags, intervals, models, omit=None):
    calls = {
        name: sorted(
            [list(accumulate([r.start] + list(r.gaps[: r.n - 1]))) for r in ctx.other]
        )
        for name, ctx in tags.items()
    }
    results = []
    for name, e, failures, risk in lib.risk_sets(intervals, False):
        ctx = tags[name]
        if ctx.date == omit:
            continue
        bank = models[ctx.date] if ctx.date in models else models[None]
        rows = []
        for i, iv in risk:
            t = iv.row.reach + e
            b = math.log1p(bisect_left(ctx.worn, t) - bisect_left(ctx.worn, t - 60 * U))
            live = mark_features(calls[name], t, e, bank)
            late = mark_features(calls[name], t - 10 * U, e, bank)
            rows.append(
                [[int(i in failures), b, *a, *c[3:]] for a, c in zip(live, late)]
            )
        results.append((ctx.date, np.asarray(rows, dtype=float)))
    return results


def prepare(groups):
    lengths = np.asarray([len(a) for _, a in groups])
    idx = np.repeat(np.arange(len(groups)), lengths)
    y = np.concatenate([v for _, v in groups])
    return idx, y


def evaluate(data, mode, arm, beta=None):
    k = MODES.index(mode)
    cols = {
        "base": [1, 2, 3, 4],
        "full": list(range(1, 10)),
        "shift": [1, 2, 3, 4, 10, 11, 12, 13, 14],
    }[arm]
    idx, array = data
    x = array[:, k, :][:, cols]
    ev = array[:, k, 0]
    hits = np.bincount(idx, ev)

    def loss(b):
        u = x @ b
        a = np.exp(u)
        z = np.bincount(idx, a)
        score = np.log(z) @ hits - ev @ u + 0.5 * b @ b
        grad = (a * (hits / z)[idx] - ev) @ x + b
        return score, grad

    if beta is None:
        start = np.zeros(x.shape[1])
        fit = minimize(loss, start, jac=True, method="BFGS", options={"gtol": 1e-9})
        assert abs(fit.jac).max() < 1e-5
        return fit.x
    u = x @ beta
    return float((ev @ u - hits @ np.log(np.bincount(idx, np.exp(u)))) / sum(hits))


def check_grid(lib, payload, books, prior, private, grid, weights):
    with private.open(newline="") as f:
        candidates = [
            (int(r["record"].split("_")[-1]), list(map(int, r["samples"].split())))
            for r in csv.DictReader(f)
            if r["review"] != "meta" and r["record"].startswith("sw143a_")
        ]
    assert len(candidates) == 5
    fixed = [r for r in lib.load_s04(payload, books) if r.tag == "sw143a"]
    cases = {tuple(x) for x in product(".AB", repeat=5)}
    for cat in grid["groups"].values():
        for mode in cat.values():
            for name in ("worst", "smallest_failure"):
                if mode[name]:
                    cases.add(tuple(mode[name]))
    failures = 0
    central = []
    for codes in sorted(cases):
        add = []
        for i, (code, (clip, raw)) in enumerate(zip(codes, candidates)):
            if code == ".":
                continue
            delta = {"": 0, "-": -U // 50, "+": U // 50}[code[1:]]
            stamps = [
                round(Fraction(s * U, 60000)) + delta + clip * 10000 * U for s in raw
            ]
            gaps = tuple(y - x for x, y in zip(stamps, stamps[1:]))
            add.append(
                lib.Row(
                    "sw143a",
                    901 + i,
                    int(code[0] == "B"),
                    stamps[0],
                    stamps[-1],
                    len(stamps),
                    gaps,
                    True,
                    clip,
                )
            )
        b, bi, _ = lib.cohort(fixed + add, lib.DATE, s04=True)
        test = prepare(rebuild(lib, b, bi, {None: prior}))

        def score(m, key="full"):
            # Direct fit has [B history, A count, running, onset, bands].
            # Cached parameters put the bands first, then A count before B.
            order = [1, 0, 2, 3] if key == "base" else [6, 5, 7, 8, 0, 1, 2, 3, 4]
            return evaluate(test, m, key, [weights[m][key][j] for j in order])

        own = score("count")
        v = [
            own - score("count", "base"),
            own - score("count", "shift"),
            own - score("hard"),
            own - score("pooled"),
        ]
        if all(c == "." for c in codes):
            assert (
                max(
                    abs(g - grid["unchanged"][key])
                    for g, key in zip(v, ("own", "shift", "hard", "pooled"))
                )
                < 1e-11
            )
        if all(len(t) == 1 for t in codes):
            central.append(v)
            failures += min(v) <= 0
        for g in grid["groups"].values():
            for row in g.values():
                if codes in (tuple(row["worst"]), tuple(row["smallest_failure"] or [])):
                    if row["smallest_failure"] == list(codes):
                        assert min(v) < 0
    assert failures == 243 - grid["groups"]["all"]["exact"]["passes"]
    bounds = grid["groups"]["all"]["exact"]["bounds"]
    err = max(
        abs(x - y)
        for t, k in enumerate(("own", "shift", "hard", "pooled"))
        for x, y in zip(
            bounds[k], (min(r[t] for r in central), max(r[t] for r in central))
        )
    )
    assert err < 1e-10
    return dict(
        n=len(cases),
        nominal=len(central),
        nominal_failures=int(failures),
        bound_error=err,
    )


def run(bench, data, transfer, private, grid):
    sys.path.insert(0, str(bench / "experiments"))
    import catch_up_forecast_check as lib

    payload, books = lib.inputs(data)
    a, ai, _ = lib.cohort(*lib.load_s19(payload))
    b, bi, _ = lib.cohort(lib.load_s04(payload, books), lib.DATE, s04=True)
    assert sum(len(z.other) for z in a.values()) == 2341
    err = []
    for label, omit in (("all", None), ("omit", "2015-03-02")):
        bank = {
            d: probability(a, {omit, d}) for d in {t.date for t in a.values()} | {None}
        }
        train = prepare(rebuild(lib, a, ai, bank, omit))
        test = rebuild(lib, b, bi, bank)
        for day in DATES:
            te = prepare([(d, rows) for d, rows in test if d == day])
            for mode in MODES:
                stored = transfer[label]["results"][mode][day]
                for arm in ("base", "full", "shift"):
                    val = evaluate(te, mode, arm, evaluate(train, mode, arm))
                    ref = (
                        stored["base"] + stored["shift"]
                        if arm == "shift"
                        else stored[arm]
                    )
                    err.append(abs(val - ref))
    assert max(err) < 1e-7
    sys.stderr.write("independent baseline and forecasts agree\n")
    grids = check_grid(
        lib,
        payload,
        books,
        probability(a, set()),
        private,
        grid,
        transfer["all"]["weights"],
    )
    return dict(forecasts=len(err), max_diff=max(err), grid=grids)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for k in ("bench", "data", "transfer", "private", "grid"):
        cli.add_argument(k, type=Path)
    a = cli.parse_args()
    print(
        json.dumps(
            run(
                a.bench.resolve(),
                a.data,
                json.loads(a.transfer.read_text()),
                a.private,
                json.loads(a.grid.read_text()),
            ),
            indent=2,
        )
    )
