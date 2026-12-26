"""After a slow click on the climb: the caller's surface time (first question, development only) and its next deep dive.

Post hoc note after review: rests() puts log surface minutes in column 2; for the scored test outcome() replaces
column 2 by the next dive's log(1 + buzzes), and fit()/residual() use whatever column 2 holds.

Shared rules: dives, cases, the rival and the score. Minute tables and slow clicks are read by the T-2258 programs in
../slow-click-hunt-over (tables.py, plots.py, thesis.py, rule.py), unchanged."""
import os
import sys
from itertools import product

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "slow-click-hunt-over"))
from rule import dives, marked, moments  # noqa: E402

DEEP_DIVE = 100      # m, a dive counts as deep if it reaches this depth
LAST = 3             # rows before surfacing used for the climb speed
CAP = 60             # minutes, cap of time since the last buzz
RIVAL = ["log dive minutes", "max depth / 100 m", "climb m/min, last 3 rows / 10", "log(1 + buzzes)", "log(1 + min since last buzz)"]


def rests(T):
    """One row per deep dive that has a heard climbing moment and a next deep dive with contiguous rows in between.
    Columns: dive number, surfacing row, log rest minutes, slow (0/1), then the rival features."""
    t, z, buzz = T["t"], T["z"], T["buzz"]
    D = dives(t, z)
    M = moments(T)
    on = marked(T, M) if len(M) else np.zeros(0, bool)
    out, skip = [], {"not deep": 0, "no heard climb": 0, "no next deep dive": 0, "gap before next deep dive": 0}
    for n, (a, b) in enumerate(D):
        if z[a:b].max() < DEEP_DIVE:
            skip["not deep"] += 1
            continue
        rows = M[:, 0] == n if len(M) else np.zeros(0, bool)
        if not rows.any():
            skip["no heard climb"] += 1
            continue
        nxt = next(((a2, b2) for a2, b2 in D[n + 1:] if z[a2:b2].max() >= DEEP_DIVE), None)
        if nxt is None:
            skip["no next deep dive"] += 1
            continue
        a2 = nxt[0]
        step = np.diff(t[b:a2 + 1])
        if len(step) and (abs(step - 60).max() >= 5 or np.isnan(z[b:a2 + 1]).any()):
            skip["gap before next deep dive"] += 1
            continue
        rest = (t[a2] - t[b]) / 60
        slow = float(on[rows].any())
        dur = (t[b] - t[a]) / 60
        climb = (z[b - LAST] - z[b]) / LAST if b - LAST >= a else (z[a:b].max() - z[b]) / (b - a)
        nb = buzz[a:b].sum()
        k = np.flatnonzero(buzz[:b] > 0)
        since = min(CAP, (t[b] - t[k[-1]]) / 60) if len(k) else CAP
        out.append([n, b, np.log(rest), slow, np.log(dur), z[a:b].max() / 100, climb / 10, np.log1p(nb), np.log1p(since)])
    return np.array(out, float).reshape(-1, 4 + len(RIVAL)), skip


def nextdive(T, R):
    """For each row of rests(): log minutes, max depth / 100 m and log(1 + buzzes) of the next deep dive, hours since the
    first row of the table at surfacing, and whether any row from the dive start to the end of the next deep dive lies in a
    listed sound session. Buzzes are NaN unless every minute of the next deep dive had usable sound."""
    t, z, buzz = T["t"], T["z"], T["buzz"]
    D = dives(t, z)
    out = []
    for row in R:
        n, s = int(row[0]), int(row[1])
        a, b = next((a, b) for a, b in D[n + 1:] if z[a:b].max() >= DEEP_DIVE)
        ok = T["heard"][a:b].all()
        out.append([np.log((t[b] - t[a]) / 60), z[a:b].max() / 100, np.log1p(buzz[a:b].sum()) if ok else np.nan,
                    (t[s] - t[0]) / 3600, float(T["session"][D[n][0]:b].any())])
    return np.array(out, float).reshape(-1, 5)


def outcome(R, Y, j, extra=None):
    """Rows of rests() with column 2 replaced by outcome j of nextdive(); rows without it dropped. extra: added rival columns."""
    out = {}
    for w in R:
        ok = ~np.isnan(Y[w][:, j])
        if ok.any():
            x = R[w][ok].copy()
            x[:, 2] = Y[w][ok, j]
            if extra is not None:
                x = np.c_[x, Y[w][ok][:, extra]]
            out[w] = x
    return out


def fit(R):
    """Rival OLS on dev: log rest on the features with one intercept per whale, without the slow flag. R: whale -> rows."""
    ws = sorted(R)
    X = np.vstack([np.c_[R[w][:, 4:], np.eye(len(ws))[[i] * len(R[w])]] for i, w in enumerate(ws)])
    if X[:, :R[ws[0]].shape[1] - 4].std(0).min() == 0:      # a constant added column (no sound session anywhere) cannot be fitted
        raise ValueError("constant rival column")
    y = np.concatenate([R[w][:, 2] for w in ws])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return beta[:R[ws[0]].shape[1] - 4]


def residual(rows, beta):
    return rows[:, 2] - rows[:, 4:] @ beta


def per_whale(R, beta, flags=None):
    """Whale -> (marked dives, unmarked dives, mean residual of marked minus unmarked). Only whales with both."""
    out = {}
    for w, rows in R.items():
        s = rows[:, 3] if flags is None else flags[w]
        if s.any() and (~s.astype(bool)).any():
            r = residual(rows, beta)
            out[w] = (int(s.sum()), int((1 - s).sum()), float(r[s == 1].mean() - r[s == 0].mean()))
    return out


def signflip(d, sign):
    """One-sided chance of a mean this far in the stated direction if each whale's sign could be the other. Exact."""
    d = np.asarray(d, float) * sign
    if not len(d):
        return 1.
    s = np.array(list(product((-1, 1), repeat=len(d))))
    return float(((s * d).sum(1) >= d.sum() - 1e-12).mean())


def shifted(R, beta, sign, draws=20000, seed=1):
    """One-sided chance from rolling each whale's slow flags along its own sequence of deep dives."""
    rng = np.random.default_rng(seed)
    real = per_whale(R, beta)
    obs = sign * np.mean([v[2] for v in real.values()])
    keep = list(real)
    hits = 0
    for _ in range(draws):
        f = {w: np.roll(R[w][:, 3], rng.integers(len(R[w]))) for w in keep}
        v = per_whale({w: R[w] for w in keep}, beta, f)
        # a roll that leaves a whale without marked or unmarked dives cannot happen: counts are kept
        hits += sign * np.mean([x[2] for x in v.values()]) >= obs - 1e-12
    return (1 + hits) / (1 + draws)
