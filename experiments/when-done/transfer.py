"""Measure whether estimated endpoints help the fixed #3388 return-ranking task."""

from __future__ import annotations
import argparse

import json
import math
import sys
from bisect import bisect_right
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline import load_forecast
from baseline import DOMINANT
from endpoint import Estimate, U, inputs

MODES = ("hard", "pooled", "count")
DAYS = ("2018-05-20", "2018-05-23")


def visible(rows, t0):
    view = []
    for seq in rows:
        m = bisect_right(seq, t0 - 1)
        if m and t0 - seq[m - 1] <= 60 * U:
            view.append((seq[0], m, seq[m - 1]))
    return tuple(sorted(view))


def features(view, earlier, o, elapsed, model, mode):
    t = o + elapsed - 1
    prob = []
    own = bisect_right(earlier, t) - bisect_right(earlier, t - 60 * U)
    recent = False
    for start, rank, last in view:
        recent |= start > t - U
        age = t - last
        p = (
            float(age > U // 4)
            if mode == "hard"
            else model.p(rank, age, mode == "count")
        )
        prob.append((last, p))
    running = 1 - math.prod(p for _, p in prob)
    activity = math.fsum(p for last, p in prob if t - last >= 2 * U)
    before = 1 - math.prod(1 - p for last, p in prob if t - 2 * U < last <= o)
    remaining = 1.0
    bands = []
    for j in range(4):
        end = (U // 4, 2 * U, 4 * U, 8 * U)[j]
        lower = (-1, U // 4, 2 * U, 4 * U)[j]
        none = math.prod(
            1 - p for last, p in prob if last > o and lower < t - last <= end
        )
        bands.append(remaining * (1 - none))
        remaining *= none
    return tuple(bands) + (
        before,
        math.log1p(activity),
        math.log1p(own),
        running,
        int(recent),
    )


def make(groups, own, oc, bank, omit, check_all=False):
    all_x = {mode: [] for mode in MODES}
    meta = []
    _, _, waits, _, context = groups
    by_tag = {
        name: sorted(
            tuple(r["clicks"]) for r in c["group"] if r["focal"] == 0 and r["complete"]
        )
        for name, c in context.items()
    }
    cutoffs = 0
    for i, risk, e in oc.risk_sets(waits):
        current = waits[i]
        name, day = current["tag"], current["date"]
        if day == omit:
            continue
        meta.append((day, len(risk), risk.index(i)))
        model = bank[None if day in DAYS else day]
        for j in risk:
            o = waits[j]["E"]
            assert waits[j]["date"] == day and waits[j]["tag"] == name
            now = o + e
            rows = by_tag[name]
            prior = own[name]
            seen = visible(rows, now)
            shifted = visible(rows, now - 10 * U)
            if check_all:
                # Alter the tail of every visible row and append a new onset
                # right at the evaluation time, keeping the interval set fixed.
                for cut, v in ((now, seen), (now - 10 * U, shifted)):
                    altered = [
                        seq[: bisect_right(seq, cut - 1)] + (cut, cut + 1)
                        for seq in rows
                    ]
                    assert visible(altered + [(cut, cut + 2)], cut) == v
                    cutoffs += 1
            for mode in MODES:
                live = features(seen, prior, o, e, model, mode)
                placebo = features(shifted, prior, o - 10 * U, e, model, mode)[:5]
                all_x[mode].append(live + placebo)
    return {m: np.asarray(rows) for m, rows in all_x.items()}, meta, cutoffs


def pack(meta):
    starts = np.cumsum([0] + [r[1] for r in meta[:-1]])
    chosen = starts + np.array([r[2] for r in meta])
    return starts, chosen


def fit(x, tr, verify=True):
    starts, chosen = tr
    observed = x[chosen].sum(axis=0)
    n = np.diff(np.r_[starts, len(x)])

    def evaluate(b, second):
        eta = x @ b
        prob = np.exp(eta)
        denom = np.add.reduceat(prob, starts)
        w = prob / np.repeat(denom, n)
        value = np.log(denom).sum() - eta[chosen].sum() + 0.5 * b @ b
        grad = x.T @ w - observed + b
        if not second:
            return value, grad
        first = w[:, None] * x
        mean = np.add.reduceat(first, starts, axis=0)
        info = x.T @ first - mean.T @ mean + np.eye(x.shape[1])
        return grad, info

    b = np.zeros(x.shape[1])
    for _ in range(100):
        g, h = evaluate(b, True)
        step = np.linalg.solve(h, g)
        b -= step
        if max(abs(step)) < 1e-10:
            break
    assert max(abs(evaluate(b, False)[1])) < 1e-7
    if not verify:
        return b, None
    alt = minimize(
        lambda z: evaluate(z, False),
        np.zeros(len(b)),
        method="BFGS",
        jac=True,
        options={"gtol": 1e-9},
    )
    assert max(abs(alt.jac)) < 1e-5, alt.message
    return b, alt.x


def scores(x, te, b):
    offsets, chosen = te
    z = x @ b
    return z[chosen] - np.log(np.add.reduceat(np.exp(z), offsets))


def run(bench, data, cache):
    cu, may, oc = load_forecast(bench, data)
    groups, own, _ = cu.cohorts(may, oc, data)
    train = inputs(cache)["S19A"]
    dates = sorted(set(d for d, g, z in train))
    assert len(dates) == 14 and all(d < min(DAYS) for d in dates)
    result = {}
    for label, omit in (("all", None), ("omit", DOMINANT)):
        bank = {
            d: Estimate(g for day, g, _ in train if day != d and day != omit)
            for d in [None] + dates
        }
        x, history, _ = make(groups["S19A"], own, oc, bank, omit)
        y, test, cutoffs = make(groups["S04"], own, oc, bank, omit, True)
        assert len(history) == (959 if not omit else 581)
        assert len(test) == 234
        tr = pack(history)
        te = pack(test)
        worst = 0.0
        params = {}
        out = {}
        for mode in MODES:
            stats = {}
            params[mode] = {}
            for model, cols in [
                ("base", list(range(5, 9))),
                ("full", list(range(9))),
                ("shift", list(range(9, 14)) + list(range(5, 9))),
            ]:
                b, b2 = fit(x[mode][:, cols], tr)
                params[mode][model] = b.tolist()
                s = scores(y[mode][:, cols], te, b)
                alt = scores(y[mode][:, cols], te, b2)
                worst = max(worst, float(np.max(abs(s - alt))))
                stats[model] = s
            out[mode] = {}
            for day in DAYS:
                ii = [i for i, v in enumerate(test) if v[0] == day]
                b, h, c = [stats[m][ii] for m in ("base", "full", "shift")]
                out[mode][day] = dict(
                    n=len(ii),
                    base=float(b.mean()),
                    full=float(h.mean()),
                    gain=float((h - b).mean()),
                    shift=float((c - b).mean()),
                    over_shift=float((h - c).mean()),
                    losses=int((h < b - 1e-12).sum()),
                )
        assert worst < 1e-6
        decision = {}
        for day in DAYS:
            row = out["count"][day]
            checks = {"own": row["gain"], "shift": row["over_shift"]}
            checks.update({m: row["full"] - out[m][day]["full"] for m in MODES[:2]})
            decision[day] = {**checks, "pass": min(checks.values()) > 0}
        result[label] = dict(
            dates=len(dates) - int(omit is not None),
            train_n=len(history),
            suffix_comparisons=cutoffs,
            max_score_delta=worst,
            results=out,
            criteria=decision,
            weights=params,
        )
    for day, target in zip(DAYS, (0.016209620, -0.006180580)):
        assert abs(result["all"]["results"]["hard"][day]["gain"] - target) < 1e-9
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ("bench", "data", "gaps"):
        cli.add_argument(k, type=Path)
    a = cli.parse_args()
    print(json.dumps(run(a.bench.resolve(), a.data, a.gaps), indent=2, allow_nan=False))
