"""T-4059. Usage: python -I experiments/return-latency-turn/score.py RDATA CLICKS"""

import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import B_ONLY, NO_A_MOTION, enumerate_cases
from read_inputs import read


def ridge(train, test, y):
    """Free intercept. Solve for several responses on the same training rows."""
    center, sd = train.mean(axis=0), train.std(axis=0)
    active = sd >= 1e-9
    x = ((train-center)[:, active] / sd[active])
    z = ((test-center)[:, active] / sd[active])
    avg = y.mean(axis=0)
    beta = np.linalg.solve(x.T @ x + 0.1*len(train)*np.eye(x.shape[1]), x.T @ (y-avg))
    return avg + z @ beta


def rotations(cases, cue, draws):
    """One draw at a time in lexicographic sender order. Column 0 is real."""
    rng = np.random.default_rng(429)
    a = np.array([v.issue.a for v in cases])
    pairs = [np.flatnonzero(a == key) for key in sorted(set(a))]
    r = np.empty((len(cue), 1+draws))
    r[:, 0] = cue
    for j in range(1, draws+1):
        for ix in pairs:
            r[ix, j] = np.roll(cue[ix], rng.integers(len(ix)))
    return r


def forecast(cases, pre=False, draws=0, close=False):
    """Columns: training mean, previous turn, B, shared, timing, then rotations."""
    width = NO_A_MOTION if close else None
    x = np.array([(v.issue.pre if pre else v.issue.x)[:width] for v in cases])
    y = np.array([v.issue.y0 if pre else v.y for v in cases])
    cue = np.array([v.issue.early for v in cases])
    g = np.array([v.issue.group for v in cases])
    c = rotations(cases, cue, draws)
    preds = np.full((len(g), 5+draws), np.nan)
    targets = np.column_stack((y, c))
    for group in (["241"] if close else sorted(set(g))):
        test = g == group
        train = ~test
        if not train.any() or not test.any():
            raise ValueError(f"No training or test rows for {group}")
        preds[test, 0] = y[train].mean()
        preds[test, 1] = x[test, 13]
        preds[test, 2] = ridge(x[train, :B_ONLY], x[test, :B_ONLY], y[train]).clip(0, 180)
        fitted = ridge(x[train], x[test], targets[train])
        shared = fitted[:, :1].clip(0, 180)
        preds[test, 3:4] = shared
        preds[test, 4:] = (shared + 10*(c[test] - fitted[:, 1:].clip(0, 1))).clip(0, 180)
    keep = g == "241" if close else np.ones(len(g), dtype=bool)
    if not np.isfinite(preds[keep]).all():
        raise ValueError("Nonfinite prediction")
    return g[keep], cue[keep], y[keep], preds[keep]


def losses(fit, keep=None):
    g, cue, y, pred = fit
    error = (pred - y[:, None])**2
    if keep is None:
        keep = np.ones(len(g), dtype=bool)
    groups = sorted(set(g[keep]))
    return np.mean([error[keep & (g == k)].mean(axis=0) for k in groups], axis=0)


def gain(loss):
    return 100 * (1 - loss[4]/loss[3])


def summarize(name, fit, keep=None):
    g, cue, y, pred = fit
    k = np.ones(len(g), dtype=bool) if keep is None else keep
    mse = losses(fit, k)
    delta = (pred[k, 4]-y[k])**2 - (pred[k, 3]-y[k])**2
    wins, ties, misses = (np.sum(delta < 0), np.sum(delta == 0), np.sum(delta > 0))
    print(f"{name:14} {len(set(g[k])):1} {cue[k].sum():4}/{sum(k):4}",
          " ".join(f"{z:9.3f}" for z in mse[:5]), f"{gain(mse):+8.4f}",
          f"{wins:4} {ties:4} {misses:4}")
    return mse


def breakdown(counts):
    print("SENDER (241 separate), first exclusions and follow-up")
    print(f"{'':24}", *counts)
    for reason in dict.fromkeys(k for c in counts.values() for k in c):
        print(f"{reason:24}", " ".join(f"{v[reason]:4}" for v in counts.values()))


def examples(cases, fit):
    """Report one largest loss and one largest win per arm, plus event locators."""
    _, cue, y, pred = fit
    extra = (pred[:, 4]-y)**2 - (pred[:, 3]-y)**2
    print("A B B-boundary(UTC) C buzz-age(s) RC-lag(s) shared timing observed(deg) excess(deg2)")
    for c in (1, 0):
        ix = np.flatnonzero(cue == c)
        for i in [ix[extra[ix].argmax()], ix[extra[ix].argmin()]]:
            q = cases[i].issue
            utc = datetime.fromtimestamp(q.t/1000, timezone.utc).isoformat(timespec="milliseconds")
            print(q.a, q.b, utc, c, f"{(q.t-q.e)/1000:.3f} {(q.r-q.e)/1000:.3f}",
                  f"{pred[i, 3]:.3f} {pred[i, 4]:.3f} {y[i]:.3f} {extra[i]:+.3f}")


def main(db):
    cases, _, counts = enumerate_cases(db)
    breakdown(counts)
    core = [v for v in cases if v.issue.group != "241"]
    fit = forecast(core, draws=999)
    g, cue, y, pred = fit
    print("test           G early/all      mean      last         B    shared    timing    gain%  win  tie miss")
    groups = sorted(set(g))
    by_group = [summarize(k, fit, g == k) for k in groups]
    obs = summarize("primary", fit)
    earlier = summarize("past turn", forecast(core, pre=True))
    masks = {
        "small prior": [v.issue.straight for v in core],
        "no B end": [v.issue.quiet for v in core],
        "pitch": [v.level for v in core],
        "copy screen": [v.issue.copies == "clear" for v in core],
    }
    subsets = [summarize(key, fit, np.array(mask)) for key, mask in masks.items()]
    omitted = [summarize("omit " + k, forecast([v for v in core if v.issue.group != k]))
               for k in groups]
    checks, nchecks = [], []
    for label, kwargs in [("buffer 30", {"buffer": 30000}), ("labels only", {"check": False})]:
        other, _, _ = enumerate_cases(db, **kwargs)
        alt = forecast([v for v in other if v.issue.group != "241"])
        nchecks.append(len(set(alt[0])))
        checks.append(summarize(label, alt))
    summarize("close 241", forecast(cases, close=True))
    n = int(np.sum(obs[5:] <= obs[4]))
    print(f"Rotations at least as good {n}/999, add-one {(1+n)/1000:.3f}")
    print("B triplet screen", dict(sorted(Counter(v.issue.copies for v in core).items())))
    print("Omission gain range %.4f to %.4f" % (min(map(gain, omitted)), max(map(gain, omitted))))
    adequate = (len(groups) == 6 and min(np.bincount(cue, minlength=2)) >= 100
                and sum(min(np.bincount(cue[g == k], minlength=2)) >= 5 for k in groups) >= 4)
    passes = (gain(obs) >= .5 and obs[4] < min(obs[0], obs[2])
              and sum(gain(z) > 0 for z in by_group) >= 4
              and min(map(gain, omitted)) > 0 and n+1 <= 50)
    guards = (gain(obs) > gain(earlier) and nchecks[0] >= 4 and gain(checks[0]) > 0
              and all(len(set(g[mask])) >= 4 for mask in masks.values())
              and all(gain(z) > 0 for z in subsets))
    verdict = "inconclusive"
    if adequate and not passes:
        verdict = "retire"
    elif adequate and guards:
        verdict = "candidate"
    print("Support", adequate, "primary criteria", passes, "guards", guards, "verdict", verdict)
    examples(core, fit)


if __name__ == "__main__":
    main(read(*sys.argv[1:]))
