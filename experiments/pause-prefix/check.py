"""Recount via the independent #949 reader and risk sets, then fit with BFGS."""

import math
import sys
from bisect import bisect_left
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catch_up_forecast_check as check

S = check.S


def visible(rows, t):
    # Reconstruct each row separately, taking its prefix strictly before t.
    for clicks in rows:
        if clicks[0] >= t:
            break
        if clicks[-1] >= t - 60 * S:
            yield clicks[bisect_left(clicks, t) - 1]


def clocks(rows, t, e):
    age = [t - 1 - x for x in visible(rows, t) if x >= t - 60 * S]
    ends = [a for a in age if a > S // 4]
    after = min((a for a in ends if a < e), default=100 * S)
    return (
        any(a <= S // 4 for a in age),
        math.log1p(sum(a > 2 * S for a in ends)),
        after <= 2 * S,
        2 * S < after <= 4 * S,
        4 * S < after <= 8 * S,
        any(e <= a <= 2 * S for a in ends),
    )


def rebuild(tags, waits):
    calls = {
        name: [list(accumulate((r.start, *r.gaps[: r.n - 1]))) for r in tag.other]
        for name, tag in tags.items()
    }
    for name, e, failures, risk in check.risk_sets(waits, False):
        tag = tags[name]
        rows = []
        for i, wait in risk:
            t = wait.row.reach + e
            run, activity, *bands = clocks(calls[name], t, e)
            control = clocks(calls[name], t - 10 * S, e)[2:]
            own = math.log1p(sum(t - 60 * S <= x < t for x in tag.worn))
            start = any(t - S <= r.start < t for r in tag.other)
            rows.append([i in failures, own, start, run, activity, *bands, *control])
        yield tag.date, np.array(rows, dtype=float)


def matrix(groups, columns):
    starts = np.cumsum([0] + [len(g) for g in groups[:-1]])
    x = np.concatenate(groups)
    return x[:, 0], x[:, columns], starts


def losses(beta, data):
    y, x, starts = data
    eta = x @ beta
    p = np.exp(eta)
    total = np.add.reduceat(p, starts)
    n = np.add.reduceat(y, starts)
    loss = n @ np.log(total) - y @ eta
    grad = (p * np.repeat(n / total, np.diff(np.r_[starts, len(y)])) - y) @ x
    return loss, grad


def fit(train, cols):
    data = matrix(train, cols)

    def objective(beta):
        value, grad = losses(beta, data)
        return value + 0.5 * (beta @ beta), grad + beta

    result = minimize(
        objective, np.zeros(len(cols)), method="BFGS", jac=True, options={"gtol": 1e-8}
    )
    assert np.max(abs(result.jac)) < 1e-5, result.message
    return result.x


def main():
    payload, books = check.inputs(Path(sys.argv[1]))
    a, ai, _ = check.cohort(*check.load_s19(payload))
    b, bi, _ = check.cohort(check.load_s04(payload, books), check.DATE, s04=True)
    train = list(rebuild(a, ai))
    test = list(rebuild(b, bi))
    baseline = [1, 2, 3, 4]
    for omit in (None, "2015-03-02"):
        for cols in (baseline, baseline + [5, 6, 7, 8], baseline + [9, 10, 11, 12]):
            beta = fit([g for d, g in train if d != omit], cols)
            for day in ("2018-05-20", "2018-05-23"):
                data = matrix([g for d, g in test if d == day], cols)
                n = int(data[0].sum())
                print(
                    omit,
                    len(cols),
                    cols[-1],
                    day,
                    n,
                    f"{-losses(beta, data)[0] / n:.9f}",
                )


if __name__ == "__main__":
    main()
