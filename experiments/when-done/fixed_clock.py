"""A prospective target on the published #2015 timeline, using labelled pasts."""

from __future__ import annotations
import argparse
from bisect import bisect_left
from collections import defaultdict
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import endpoint

DAYS = ("2018-05-20", "2018-05-23")


def a_rows(c, data):
    older = defaultdict(list)
    helper = c.load("off-beat/score")
    rows, _, _ = helper.load(data)
    assert c.U % helper.wj.U == 0
    scale = c.U // helper.wj.U
    for r in rows:
        if r["focal"] == 0:
            older[r["tag"]].append(tuple(v * scale for v in r["clicks"]))
    may = {}
    for sheet in c.sheets(data):
        if sheet["stem"] in c.LAST_TICK:
            may[sheet["stem"]] = [
                c.prefix(sorted(r["times"]))
                for r in sheet["rows"]
                if r["focal"] == 0 and r["times"]
            ]
    return older, may


def features(active, at, unit, model, mode):
    assert unit % endpoint.U == 0
    scale = unit // endpoint.U
    probs = []
    for k, last in active:
        age = at - last - 1
        assert 0 <= age < 60 * unit
        q = (
            float(age > unit // 4)
            if mode == "hard"
            else model.p(k, age // scale, mode == "count")
        )
        probs.append((age, q))
    current = 1 - math.prod(p for _, p in probs)
    old = math.log1p(math.fsum(p for d, p in probs if d >= 2 * unit))
    remain = 1.0
    windows = []
    for lo, hi in zip(
        (-1, unit // 4, 2 * unit, 4 * unit), (unit // 4, 2 * unit, 4 * unit, 8 * unit)
    ):
        empty = math.prod(1 - p for age, p in probs if lo < age <= hi)
        windows.append(remain * (1 - empty))
        remain *= empty
    return [current, old, *windows]


def designs(c, table, other, bank):
    rows = defaultdict(list)
    delay = c.U // 50
    # Keep tags with no marked A in the candidate set, as in clock.table.
    history = {k: sorted(other.get(k, ())) for k in set(table["name"])}
    onset = {k: [r[0] for r in seq] for k, seq in history.items()}
    ready = c.CONDITIONS.index("20")
    for idx, day, name, flags in zip(
        table["idx"], table["day"], table["name"], table["c"]
    ):
        issued = int(idx) * c.STEP
        assert list(flags[ready]) == c.marks((onset[name], history[name]), issued, 20)
        issue = issued - delay
        trained = bank[day] if day not in DAYS else bank[None]

        def view(t):
            seen = []
            for r in history[name][: bisect_left(onset[name], t)]:
                k = bisect_left(r, t)
                if t - r[k - 1] <= 60 * c.U:
                    seen.append((k, r[k - 1]))
            return seen

        raw = view(issue)
        for mode in ("count", "pooled", "hard"):
            rows[mode].append(features(raw, issue, c.U, trained, mode))
        late = issue - 8 * c.U
        delayed = features(view(late), late, c.U, trained, "count")
        rows["shift"].append(rows["count"][-1][:2] + delayed[2:])
    base = np.c_[table["h"], table["c"][:, ready, :]]
    out = {m: np.column_stack((base, v)) for m, v in rows.items()}
    out["own"] = out["count"][:, :-4]
    out["old"] = base
    return out


def assess(may, losses):
    by_date = {}
    for day in DAYS:
        day_mask = may["day"] == day
        files = sorted(set(may["name"][day_mask]))

        def one(mask):
            stat = {}
            for name in ("old", "own", "hard", "pooled", "shift"):
                bb, ll = (losses[name][mask] - losses["count"][mask]).mean(axis=0)
                stat[name] = dict(brier=float(bb), log=float(ll))
            return dict(
                n=int(mask.sum()),
                y=int(may["y"][mask].sum()),
                gains=stat,
                pass_all=all(v["brier"] > 0 for v in stat.values()),
            )

        by_date[day] = one(day_mask)
        by_date[day]["remove"] = {
            str(s): one(day_mask & (may["name"] != s)) for s in files
        }
    return by_date


def evaluate(c, old, may, train, test):
    losses = {}
    error = 0.0
    for m, x in train.items():
        y = old["y"]
        b = c.fit(x, y)

        def fun(z):
            v = x @ z
            g = x.T @ (expit(v) - y)
            g[1:] += z[1:]
            return np.logaddexp(0, v).sum() - v @ y + 0.5 * (z[1:] @ z[1:]), g

        alt = minimize(
            fun, np.zeros(x.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-8}
        )
        assert np.max(np.abs(alt.jac)) < 1e-3
        lp = test[m] @ b
        p = expit(lp)
        error = max(error, float(np.max(abs(expit(test[m] @ alt.x) - p))))
        losses[m] = np.column_stack(
            ((p - may["y"]) ** 2, np.logaddexp(0, lp) - may["y"] * lp)
        )
    assert error < 1e-6
    return dict(max_refit_delta=error, days=assess(may, losses))


def run(bench, data, cache):
    sys.path.insert(0, str(bench / "experiments" / "early-arrival"))
    import clock as c

    oldrows, mayrows = a_rows(c, data)
    train = endpoint.inputs(cache)["S19A"]
    dates = sorted(set(d for d, g, z in train))
    groups = dict(zip(dates, map(str, c.groups(dates))))
    old, may = [c.table(data, k, labels_only=True) for k in ("s19", "may")]
    assert len(old["y"]) == 26211 and len(may["y"]) == 4756
    assert set(old["day"]) <= set(dates)
    bank = {
        d: endpoint.Estimate(g for day, g, z in train if groups[day] != groups.get(d))
        for d in [None] + dates
    }
    X = designs(c, old, oldrows, bank)
    Z = designs(c, may, mayrows, bank)
    out = {"standard": evaluate(c, old, may, X, Z)}
    alt = [c.table(data, k, labels_only=True, forward=True) for k in ("s19", "may")]
    updated = []
    for prev, curr, design in zip((old, may), alt, (X, Z)):
        assert all(
            np.array_equal(prev[k], curr[k]) for k in ("day", "name", "idx", "c", "y")
        )
        updated.append(
            {m: np.c_[curr["h"], a[:, curr["h"].shape[1] :]] for m, a in design.items()}
        )
    out["forward"] = evaluate(c, *alt, *updated)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("bench", "data", "gaps"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    print(
        json.dumps(
            run(args.bench.resolve(), args.data, args.gaps), indent=2, allow_nan=False
        )
    )
