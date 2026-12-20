"""Select exits independently of call marks. Score movement alone at 10 m."""
from bisect import bisect_left
from itertools import product
from math import ceil, log1p
from statistics import mean

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from forecast import SEC as S

PRESSURE = ["v2", "v5", "v10", "range30", "log_shallow"]
PITCH = ["angle", "change"]
OLD = ["old_angle", "old_change"]


def runs(mask, samples):
    """Half-open [start, end) indices of runs at least samples long."""
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    intervals = edges.reshape(-1, 2)
    return intervals[intervals[:, 1] - intervals[:, 0] >= samples]


def stop_points(depth, step):
    """First sample within each >20 m stretch with a further 10 s there."""
    result = []
    hold = 10 * S // step
    for a, b in runs(depth > 20, hold + 1):
        indices = np.flatnonzero(depth[a:b-hold] >= 30)
        if len(indices):
            result.append(int(a + indices[0]))
    return result


def exits(tag, depth, angles, step):
    """The selection and predictors see no call annotations."""
    starts = runs(depth <= 10, ceil(5 * S / step))
    crossed = stop_points(depth, step)
    missing = np.r_[0, np.cumsum(~(np.isfinite(depth) & np.isfinite(angles)))]

    def full(a, b):
        return 0 <= a <= b < len(depth) and missing[b+1] == missing[a]

    def idx(t):
        return t // step

    def angle(t):
        return float(angles[idx(t-S)+1:idx(t)+1].mean())

    rows, rejected = [], []
    for n, (a, k) in enumerate(starts.tolist()):
        if k == len(depth) or not depth[k] > 10:
            continue
        t = k * step
        if not full(idx(t - 90*S), idx(t + 70*S)):
            rejected.append(dict(tag=tag, sample=k, t=t/S, reason="edge_or_missing"))
            continue
        next_start = int(starts[n+1, 0]) if n+1 < len(starts) else len(depth)
        pos = bisect_left(crossed, k+1)
        tau = crossed[pos] if pos < len(crossed) else len(depth)
        hit = tau < next_start and tau * step <= t + 60*S
        long = None
        if full(k, idx(t+1205*S)):
            long = int(next_start * step >= t + 1200*S)
        row = dict(tag=tag, sample=k, t=t/S, fs=S/step,
                   target=int(hit), tau=tau*step/S if hit else None,
                   lead=(tau-k)*step/S if hit else None, away20=long,
                   return_sample=next_start if next_start < len(depth) else None)
        for seconds in (2, 5, 10):
            row[f"v{seconds}"] = float((depth[k]-depth[idx(t-seconds*S)]) / seconds)
        row["range30"] = float(np.ptp(depth[idx(t-30*S):k+1]))
        row["log_shallow"] = log1p(min(60, (k-a)*step/S))
        for ago, names in ((0, PITCH), (20, OLD)):
            u = t - ago*S
            row[names[0]] = angle(u)
            row[names[1]] = angle(u) - angle(u-5*S)
        row["wide"] = int(full(idx(t - 90*S), idx(t + 120*S)))
        rows.append(row)
    return rows, rejected


def fit(train, test, target, features):
    """One fold. Total weight per training day is constant."""
    dates = np.array([r["tag"] for r in train])
    counts = {d: np.sum(dates == d) for d in set(dates)}
    w = np.array([len(train) / (len(counts) * counts[d]) for d in dates])
    y = np.array([r[target] for r in train])
    if len(set(y)) < 2:
        raise ValueError("Training requires both states")

    def design(group):
        return np.array([[r[f] for f in features] for r in group])

    X = design(train)
    center, scale = X.mean(axis=0), X.std(axis=0)
    scale[scale == 0] = 1

    def transform(raw):
        return np.column_stack((np.ones(len(raw)), (raw-center)/scale))

    X = transform(X)
    penalty = np.r_[0., np.ones(len(features))]

    def loss(b):
        z = X @ b
        error = np.sum(w * (np.logaddexp(0, z)-y*z))
        return error + .5 * np.dot(penalty*b, b), X.T@(w * (expit(z)-y)) + penalty*b

    fitted = minimize(loss, np.zeros(X.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-8})
    if np.max(np.abs(fitted.jac)) > 1e-5:
        raise RuntimeError(fitted.message)
    return expit(transform(design(test)) @ fitted.x)


def evaluate(rows, early, target="target"):
    """One tag per day. Return the date analysis and the individual predictions."""
    valid = [r for r in rows if r[target] is not None]
    train = [r for r in valid if r["tag"] in early]
    test = [r for r in valid if r["tag"] not in early]
    train_tags = {r["tag"] for r in train}
    rate = mean(mean(r[target] for r in train if r["tag"] == tag) for tag in sorted(train_tags))
    methods = {"pressure": PRESSURE, "tilt": PRESSURE + PITCH, "earlier": PRESSURE + OLD}
    pred = [dict(tag=r["tag"], sample=r["sample"], outcome=r[target], lead=r["lead"],
                 rate=rate, speed_rule=int(r["v5"] >= .9)) for r in test]
    for method, fields in methods.items():
        for r, p in zip(pred, fit(train, test, target, fields), strict=True):
            r[method] = float(p)

    scores = ["rate", *methods]
    days = {}
    for tag in dict.fromkeys(r["tag"] for r in test):
        group = [r for r in pred if r["tag"] == tag]
        days[tag] = {m: mean((r["outcome"] - r[m])**2 for r in group) for m in scores}
    delta = [d["pressure"] - d["tilt"] for d in days.values()]
    drops = [mean(delta[:i] + delta[i+1:]) for i in range(len(delta))]
    signs = sum(np.dot(s, delta) >= sum(delta)-1e-12 for s in product([-1, 1], repeat=len(delta)))
    summary = dict(train=len(train), train_hits=sum(r[target] for r in train),
                   test=len(test), hits=sum(r[target] for r in test), days=days,
                   gain=mean(delta), drop_day=[min(drops), max(drops)],
                   sign_flips=[int(signs), 2**len(days)])
    for m in scores + ["speed_rule"]:
        called = [r for r in pred if r[m] >= .5]
        tp = sum(r["outcome"] for r in called)
        summary[m] = dict(tp=tp, fp=len(called)-tp, fn=summary["hits"]-tp)
        if m in scores:
            summary[m]["brier"] = mean(d[m] for d in days.values())
        if target == "target" and tp:
            summary[m]["lead_s"] = float(np.median([r["lead"] for r in called if r["outcome"]]))
    return summary, pred
