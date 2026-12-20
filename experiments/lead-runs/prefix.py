"""Date-held-out forecasts at entry. All outcomes were previously examined."""

import sys
from itertools import accumulate
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from before import disjoint
from runs import S, prepare, read, selected, starts, windows


def features(seq, w, mode):
    a, b = w.calls[:2]
    v = seq[w.key]
    past = v[: w.i]
    lag = b.t - a.t
    x = [1, int(a.who < b.who)]
    for c in (a, b):
        t = a.t if mode == "pending" else c.t
        seen = [q.t for q in past if q.who == c.who]
        age = min(16, (t - seen[-1]) / S) if seen else 16
        x.extend((age / 8, min(8, sum(u >= a.t - 16 * S for u in seen)) / 4))
    prev = list(starts(past))
    recent = bool(prev and a.t - past[prev[-1]].t <= 16 * S)
    x.extend([int(recent), int(recent and past[prev[-1]].who == a.who)])
    if mode != "pending":
        x.extend([lag / S, int(w.early)])
    limit = min(lag - 1, S // 2) if mode == "preB" else S // 2
    gaps = [g for g, end in zip(a.gaps, accumulate(a.gaps)) if end <= limit]
    first = gaps[0] if gaps else S // 2
    trend = gaps[1] - first if len(gaps) >= 2 else 0
    x.extend([min(10, len(gaps) + 1) / 5, first * 4 / S, trend * 4 / S])
    return x


def fit(x, y):
    if min(y) == max(y):
        raise ValueError("No variation in training")
    w = np.zeros(x.shape[1])
    penalty = np.diag([0] + [2] * (len(w) - 1))
    for _ in range(60):
        p = 1 / (1 + np.exp(-x @ w))
        gradient = x.T @ (p - y) + penalty @ w
        hessian = x.T @ ((p * (1 - p))[:, None] * x) + penalty
        if abs(gradient).max() < 1e-9:
            return w
        w -= np.linalg.solve(hessian, gradient)
    raise ArithmeticError("fit did not converge")


def summary(label, days, truth, prediction, detail=False):
    error = (truth[:, None] - prediction) ** 2
    avg = error.mean(axis=0)
    daily = np.stack([error[days == d].mean(axis=0) for d in sorted(set(days))])
    decisions = prediction[:, -1] >= 0.5
    print(
        label,
        "positive / n",
        int(truth.sum()),
        len(truth),
        "dates",
        len(daily),
        "pooled",
        avg.round(6).tolist(),
        "date mean",
        daily.mean(0).round(6).tolist(),
        "prefix gain pooled, date",
        round(float(avg[-2] - avg[-1]), 6),
        round(float((daily[:, -2] - daily[:, -1]).mean()), 6),
        "hits / false alarms",
        int(truth[decisions].sum()),
        int((1 - truth[decisions]).sum()),
    )
    if len(daily) > 1:
        gain = error[:, -2] - error[:, -1]
        loo = [gain[days != d].mean() for d in sorted(set(days))]
        print(
            " omit a date test gain range", np.round([min(loo), max(loo)], 6).tolist()
        )
    if detail:
        for d, z in zip(sorted(set(days)), daily):
            print(
                " day",
                d,
                "positive / n",
                int(truth[days == d].sum()),
                int((days == d).sum()),
                "losses",
                z.round(6).tolist(),
            )


def evaluate(seq, may, mode):
    def eligible(data):
        return [
            w
            for w in windows(data, 4)
            if len(w.calls) == 8 and (mode != "pending" or not w.early)
        ]

    print(
        "mode",
        mode,
        "columns: prevalence, history, +entry (same as history while pending), +prefix",
    )
    main, held = eligible(seq), eligible(may)
    for separate in (False, True):
        train = list(disjoint(main)) if separate else main
        keep = [] if separate else held
        cases = train + keep
        x = np.array(
            [
                features(seq if i < len(train) else may, w, mode)
                for i, w in enumerate(cases)
            ]
        )
        y = np.array([int(w.switch and w.held()) for w in cases])
        ds = np.array([w.day for w in cases])
        mainset = np.arange(len(cases)) < len(train)

        def test(fitrows, testrows, x=x, y=y, ds=ds):
            assert set(ds[fitrows]).isdisjoint(ds[testrows])
            scores = []
            for count in [1, 8, x.shape[1] - 3, x.shape[1]]:
                z = x[:, :count]
                coeff = fit(z[fitrows], y[fitrows])
                scores.append(1 / (1 + np.exp(-z[testrows] @ coeff)))
            return np.array(scores).T

        p = np.full((len(cases), 4), np.nan)
        for d in sorted(set(ds[mainset])):
            p[ds == d] = test(mainset & (ds != d), ds == d)
        assert np.isfinite(p[mainset]).all()
        summary(
            "disjoint" if separate else "all",
            ds[mainset],
            y[mainset],
            p[mainset],
            not separate,
        )
        if separate:
            continue
        early = ds <= "2015-03-31"
        for label, mask in [("later", mainset & ~early), ("May", ~mainset)]:
            summary(label, ds[mask], y[mask], test(early, mask))


def main(root):
    raw = read(root, "S19A")
    seq, _ = prepare(raw, selected(raw))
    may = prepare(read(root, "S04"))[0]
    for mode in ["standard", "preB", "pending"]:
        evaluate(seq, may, mode)


if __name__ == "__main__":
    main(sys.argv[1])
