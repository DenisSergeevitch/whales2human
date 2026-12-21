"""Does the timing of another stream's last click improve a return forecast?"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recipient_clock import DEV, DISPUTED, END, Q, S, TEST, read_data


def cue(points, t, start, first):
    # event E gives an exposed bin if midpoint - E is in (2.5, 3.5] s.
    mid = t+Q//2
    lower = mid-END
    if first:
        lower = max(lower, start)
    return bisect_left(points, lower) < bisect_left(points, mid-10*Q)


def bins(calls, length, first, audit):
    for b in sorted({c.b for c in calls}):
        train = [c for c in calls if c.b == b]
        own = [c.start for c in train]
        other = [c.start for c in calls if c.b != b]
        fixed = [t+length for t in other]
        ends = sorted(c.end for c in calls if c.b != b)
        audit["unclosed"] += 1
        for i, (c, nxt) in enumerate(zip(train, train[1:])):
            s = c.start
            if nxt.start <= s:
                audit["nonpositive"] += 1
                continue
            gap = s-own[i-1] if i else 0
            prev = [np.log(np.clip(gap/S, .25, 30)) if gap else 0, int(not gap)]
            audit["intervals"] += 1
            audit["over10"] += int(nxt.start-s > 10*S)
            for k in range(40):
                t = s+k*Q
                y = int(nxt.start <= t+Q)
                recent = [np.log1p(bisect_right(p, t)-bisect_right(p, t-d*S))
                          for p in (own, other) for d in (5, 30)]
                near = bisect_left(other, s-S) < bisect_right(other, min(t, s+S))
                history = [*prev, *recent, near, cue(fixed, t, s, first), cue(ends, t, s, first)]
                yield c.row, nxt.row, b, k, y, history
                if y:
                    break


def matrix(groups, length, first, show=False):
    rows, features = [], []
    for (day, rec), calls in groups.items():
        audit = Counter()
        for a, b, role, k, y, x in bins(calls, length, first, audit):
            rows.append((day, rec, a, b, role, k, y))
            features.append(x)
        if show:
            print("risk", day, rec, len(calls), audit["intervals"], audit["unclosed"],
                  audit["nonpositive"], audit["over10"])
    day, rec, a, b, role, age, label = map(np.array, zip(*rows))
    design = np.column_stack([np.ones(len(rows)), np.eye(40)[age], features])
    return day, rec, a, b, role, age, label, design


def fit(x, y):
    def objective(beta):
        z = x @ beta
        cost = np.logaddexp(0, (1-2*y)*z).sum()+.5*(beta[1:] @ beta[1:])
        grad = x.T @ (expit(z)-y)
        grad[1:] += beta[1:]
        return cost, grad
    result = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-14, "gtol": 1e-8, "maxiter": 1000})
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def run(groups, variant, details):
    dev = tuple(DEV.values())
    primary = variant == "primary"
    sets, totals = {}, {}
    for held in (*dev, "transfer"):
        train = {d for d in dev if d != held}
        targets = TEST if held == "transfer" else [held]
        length = S
        if variant == "median":
            length = round(median(c.end-c.start for (d, _), calls in groups.items()
                                  if d in train for c in calls))
        if length not in sets:
            sets[length] = matrix(groups, length, variant == "first", show=primary)
        day, rec, a, b, role, age, y, x = sets[length]
        mask = np.isin(day, list(train))
        models = [fit(x[mask, :j], y[mask]) for j in (-2, -1, None)]
        print("fit", variant, held, length/S, "fixed, full fixed, full actual",
              *[f"{v:.7f}" for v in (models[1][-1], *models[2][-2:])])
        for d in targets:
            ii = np.flatnonzero(day == d)
            logits = np.column_stack([x[ii, :len(beta)] @ beta for beta in models])
            losses = np.logaddexp(0, (1-2*y[ii, None])*logits)
            prob = expit(logits)
            for name in np.unique(rec[ii]):
                m = rec[ii] == name
                totals[d, name] = np.r_[sum(age[ii[m]] == 0), losses[m].sum(axis=0)]
            exposed = x[ii, -1] > 0
            print("exposure", variant, d, len(ii), y[ii].sum(), exposed.sum(), y[ii][exposed].sum(),
                  "predicted hits", prob[exposed].sum(axis=0).round(3))
            if primary and details:
                for j, p in zip(ii, prob):
                    print("bin", day[j], rec[j], a[j], b[j], role[j], age[j], y[j],
                          int(x[j, -2]), int(x[j, -1]), *(f"{v:.10f}" for v in p))

    def scores(dates, dropped=()):
        rows = []
        for d in dates:
            blocks = [v for (day, rec), v in totals.items() if d == day and rec not in dropped]
            if blocks:
                total = np.sum(blocks, axis=0)
                rows.append(total[1:]/total[0])
        return np.mean(rows, axis=0)

    def show(title, dates, dropped=()):
        loss = scores(dates, dropped)
        n = sum(v[0] for (d, r), v in totals.items() if d in dates and r not in dropped)
        print("loss", variant, title, int(n), *[f"{x:.8f}" for x in (*loss, *(loss[:2]-loss[2]))])

    for d in (*dev, *TEST):
        show(d, [d])
    show("dev", dev)
    show("transfer", TEST)
    show("without_disputed", TEST, DISPUTED)
    gains = []
    for d, r in totals:
        if d in TEST:
            loss = scores(TEST, (r,))
            gains.append(loss[:2]-loss[2])
    print("omit recording, transfer gains", np.min(gains, axis=0), np.max(gains, axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    groups = read_data(args.root)
    for variant in ("primary", "median", "first"):
        run(groups, variant, args.details)
    # Drop the busiest development date from training and every dev score.
    # Hold all remaining dates in their original groups.
    reduced = {k: v for k, v in groups.items() if k[0] != "20150302"}
    DEV = {tag: date for tag, date in DEV.items() if date != "20150302"}
    run(reduced, "without_busy", False)
