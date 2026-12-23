"""T-95. Check the fixed forecast and the whole recency family on S160W.

Run with the SHA-256 pinned R data file. No R code, fitting on held-out
animals, geographic positions, imputation or search for a clock offset.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
from math import isfinite, log
from pathlib import Path
import warnings

import numpy as np
import rdata
from scipy.optimize import linprog
from scipy.special import expit, logit

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"), 8: ("255b", "255c"), 9: ("259a", "259b")}
TRAIN = ("248b", "250a", "253b", "253c")
M, P, L = 600, 1_000_000, 2520  # deciseconds/min, probability units, lcm(1..10)


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Use the S160W Supplementary_data.Rdata revision in SOURCES.md")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message='Missing constructor for R class "POSIX')
        src = rdata.read_rda(path)
    tab, keep = src["mtab"], src["fitBool_baseline"]
    assert tab.shape == (17710, 21) and not np.ma.is_masked(keep)
    fields = "ind datetime BUZZ_pres depth_first fluken DW_2h UPAS_2h TS".split()
    records = {t: {} for t in set(TRAIN).union(*PAIRS.values())}
    clocks = defaultdict(list)
    for used, row in zip(keep, tab[fields].itertuples(index=False, name=None), strict=True):
        tag = str(row[0]).removeprefix("sw19_")
        if tag not in records:
            continue
        t = round(row[1] * 10)
        assert abs(t / 10 - row[1]) < 1e-5
        clocks[tag].append(t)
        if used:
            records[tag][t] = tuple(map(float, row[2:]))
    for rec in records:
        assert set(np.diff(sorted(clocks[rec]))) == {M}
    tested = set().union(*PAIRS.values())
    print("B minutes before baseline filter", sum(len(clocks[t]) for t in tested))
    assert not (
        {t // (1440 * M) for x in TRAIN for t in clocks[x]}
        & {t // (1440 * M) for x in tested for t in clocks[x]}
    )
    return records


def complete(past, n):
    return all(x and x[0] in (0, 1) and all(map(isfinite, x[:n])) for x in past)


def b_features(rec, t):
    # Current first depth, all other predictors from earlier completed minutes.
    depth = rec[t][1]
    prev = [rec.get(t - k * M) for k in range(1, 11)]
    if not isfinite(depth) or not complete(prev, 6):
        return None
    y, d, strokes, *exposure = prev[0]
    return [
        depth,
        depth - d,
        depth - prev[2][1],
        abs(depth - d),
        depth >= 50,
        depth >= 200,
        depth >= 600,
        strokes,
        sum(x[2] for x in prev[:3]) / 3,
        y,
        sum(x[0] for x in prev[:3]) / 3,
        sum(x[0] for x in prev) / 10,
        *exposure,
    ]


def fit(x, y, offset, test):
    """Train with intercept and ridge penalty 5 * sum(slopes**2)."""
    avg, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1

    def design(u):
        return np.column_stack([np.ones(len(u)), (u - avg) / sd])

    X = design(x)
    pen = np.diag([0.0] + [10.0] * x.shape[1])
    beta = np.zeros(X.shape[1])
    for _ in range(60):
        p = expit(offset + X @ beta)
        g = X.T @ (p - y) + pen @ beta
        if abs(g).max() < 1e-8:
            return design(test) @ beta
        beta -= np.linalg.solve((X.T * (p * (1 - p))) @ X + pen, g)
    raise RuntimeError("Fit did not converge")


def latest(t, origin, delay):
    # A's last available bin ends between delay and delay + 60 s before B.
    limit = t - delay - M
    return limit - (limit - origin) % M


def sample(rec, delay=M, deep=False):
    flow, rows = Counter(), []
    for group, (one, two) in PAIRS.items():
        for b, a in ((one, two), (two, one)):
            origin = min(rec[a])
            for t, now in sorted(rec[b].items()):
                if not isfinite(now[1]):
                    flow["depth"] += 1
                    continue
                x = b_features(rec[b], t)
                if x is None:
                    flow["B history"] += 1
                    continue
                if deep and (x[0] < 100 or rec[b][t - M][0] or rec[b][t - 2 * M][0]):
                    flow["depth or recent mark"] += 1
                    continue
                start = latest(t, origin, delay)
                p = [rec[a].get(start - i * M) for i in range(10)]
                if not complete(p, 3):
                    flow["A window"] += 1
                    continue
                if now[0] not in (0, 1):
                    flow["outcome"] += 1
                    continue
                marks = [int(r[0]) for r in p]
                d = p[0][1]
                ctx = [sum(marks) / 10, d, d - p[-1][1], sum(r[2] for r in p) / 10, abs(d - x[0])]
                rows.append(((group, b, t, start), int(now[0]), x, ctx, marks))
    print("Baseline B rows", flow.total() + len(rows), "excluded", dict(flow), "used", len(rows))
    keys, y, X, A, marks = zip(*rows)
    return keys, np.array(y), np.array(X), np.array(A), np.array(marks)


def paired(offset, context, y, groups):
    """Both directions of the held-out experiment stay together."""
    adjust = np.zeros(len(y))
    for group in np.unique(groups):
        use = groups != group
        adjust[~use] = fit(context[use], y[use], offset[use], context[~use])
    return expit(offset + adjust)


def blend(offset, context, y, groups, full):
    """Post-score check. Choose the mixture strictly inside each training fold."""
    out = np.empty(len(y))
    for g in PAIRS:
        use = groups != g
        inner = groups[use]
        a = expit(offset[use])
        step = paired(offset[use], context[use], y[use], inner) - a
        lo, hi = 0.0, 1.0
        for _ in range(60):
            k = (lo + hi) / 2
            p = a + k * step
            v = (p - y[use]) * step / (p * (1 - p))
            if np.mean([v[inner == i].mean() for i in np.unique(inner)]) < 0:
                lo = k
            else:
                hi = k
        print("Held out", g, "training mixture", round(hi, 6))
        out[~use] = (1 - hi) * expit(offset[~use]) + hi * full[~use]
    return out


def contrasts(x):
    """Return integers. Divide by L to recover the nine z(k)."""
    return np.cumsum(x, axis=1)[:, :9] * (L // np.arange(1, 10)) - x.sum(axis=1)[:, None] * (L // 10)


def direction(G):
    """Return a positive direction or None for a verified exclusion.

    G has integer row sums. Scaling each row by any positive number
    preserves the question. If no single row or column decides it,
    use a linear program to propose a witness. Check it with integers.
    """
    if (G.max(axis=1) <= 0).any():
        return None
    clear = np.flatnonzero(G.min(axis=0) > 0)
    if len(clear):
        return np.eye(G.shape[1])[clear[0]]
    m, n = G.shape
    bounds = np.column_stack([-G / np.max(abs(G)), np.ones(m)])
    lp = linprog(
        [0] * n + [-1],
        A_ub=bounds,
        b_ub=np.zeros(m),
        A_eq=[[1] * n + [0]],
        b_eq=[1],
        bounds=[(0, None)] * n + [(None, None)],
        method="highs",
    )
    if not lp.success:
        raise ArithmeticError(lp.message)
    # Object arrays use Python integers, avoiding overflow.
    x = np.rint(lp.x[:n] * 10**10).astype(np.int64)
    mix = np.rint(-lp.ineqlin.marginals * 10**10).astype(np.int64)
    exact = G.astype(object)
    if min(x) >= 0 and min(exact @ x) > 0:
        return x / x.sum()
    if min(mix) >= 0 and mix.sum() > 0 and max(mix @ exact) <= 0:
        return None
    raise ArithmeticError("Unresolved sign, no exact certificate")


def loss(eta, y):
    return np.logaddexp(0, (1 - 2 * y) * eta)


def signs(G):
    return [direction(s * G) is not None for s in (1, -1)]


def omissions(keys, terms, sums, gain, labels, forecast, y):
    # These leave out scored terms, keeping every original prediction fixed.
    total = np.stack([gain[labels == g].sum(axis=0) for g in PAIRS])
    for width in (0, 10, 60):
        blocks = defaultdict(list)
        for i, (g, b, t, u) in enumerate(keys):
            blocks[g, t // (width * M) if width else i].append(i)
        passes = np.zeros(3, int)
        for (g, t), ix in blocks.items():
            j = list(PAIRS).index(g)
            test = sums.copy()
            test[j] -= terms[ix].sum(axis=0)
            left = total.copy()
            left[j] -= gain[ix].sum(axis=0)
            fixed = (left > 0).all()
            possible = signs(test)
            passes += [*possible, fixed]
            if width == 0 and any(possible):
                i = ix[0]
                time = datetime.fromtimestamp(keys[i][2] / 10, tz=timezone.utc).isoformat()
                print(
                    "Omit", keys[i][1], time, "opens", possible, "y", y[i], "p", expit(forecast[i, :2])
                )
        print("Omit", width or "one row", "of", len(blocks), "positive, negative, fixed", *passes)


def evaluate(name, keys, y, x, prob, writer):
    print(name)
    labels = np.array([k[0] for k in keys])
    masks = [labels == g for g in PAIRS]
    ppm = np.rint(P * prob).clip(1, P - 1).astype(np.int64)
    z = contrasts(x)
    assert len(x) * L * P < 2**63
    terms = z * (P * y - ppm)[:, None]
    sums = np.array([terms[mask].sum(axis=0) for mask in masks])
    avg = np.array([mask.sum() for mask in masks])[:, None]
    slopes = sums / (avg * L * P)
    unrounded = np.array([((y - prob)[mask] @ z[mask]) / (L * mask.sum()) for mask in masks])
    assert np.max(abs(slopes - unrounded)) < 1e-6
    eta = logit(ppm / P)
    step = log(1.25) * z[:, 0] / L
    forecast = np.column_stack([eta, eta + step, eta - step])
    err = loss(forecast, y[:, None])
    brier = (y[:, None] - expit(forecast)) ** 2
    gain = err[:, [0, 2]] - err[:, [1]]
    for g, mask in zip(PAIRS, masks):
        n, starts = mask.sum(), y[mask].sum()
        varied = (z[mask] != 0).any(axis=1).sum()
        assert n >= 30 and min(starts, n - starts) >= 5 and varied >= 10
        assert {k[1] for k in keys if k[0] == g} == set(PAIRS[g])
        print(g, n, starts, varied, "loss", err[mask].mean(axis=0).round(8))
    print("Equal groups, baseline/update/reverse")
    for kind, values in (("log", err), ("Brier", brier)):
        print(kind, np.mean([values[ix].mean(axis=0) for ix in masks], axis=0).round(9))
    print("Fixed beats both in every group", all(min(gain[m].sum(axis=0)) > 0 for m in masks))
    print("Slopes x 10000", np.round(10000 * slopes, 3), sep="\n")
    for s in (1, -1):
        w = direction(s * sums)
        if w is None:
            print("Excluded sign", s)
            continue
        for k in range(50):
            u = s * (z @ w) / (L * 2**k)
            delta = err[:, 0] - loss(eta + u, y)
            values = [delta[m].mean() for m in masks]
            if min(values) > 1e-15:
                print("Hindsight", s, "weights", w, "scale", 2.0 ** (-k), "gains", np.array(values))
                break
        else:
            raise ArithmeticError("Step not verified")
    if name == "primary":
        delta = np.array([gain[m, 0].mean() for m in masks])
        print("Omit one experiment", (delta.sum() - delta) / 3)
        print("Exact numerators, denominator = n x 2520 x 1000000", sums, sep="\n")
        assert unrounded[2].min() > 0 and unrounded[3].max() < 0
        print("A clock buffers (s)", sorted({(t - u - M) / 10 for _, _, t, u in keys}))
        omissions(keys, terms, sums, gain, labels, forecast, y)
    if writer:
        for key, a, b, q in zip(keys, y, x, ppm):
            writer.writerow([name, *key, a, "".join(map(str, b)), q])


def training_check(tx, ty, donors, X, A, y, groups, marks):
    """Post-score check proposed by vezmenov on PR 374. Keep every test row."""
    z = contrasts(marks) / L
    for omit in (("248b",), ("250a",), ("253b", "253c")):
        keep = ~np.isin(donors, omit)
        offset = fit(tx[keep], ty[keep], 0, X)
        p = np.rint(P * paired(offset, A, y, groups)).clip(1, P - 1) / P
        eta = logit(p)
        slopes = (y[groups == 9] - p[groups == 9]) @ z[groups == 9] / (groups == 9).sum()
        print(
            "Training omission",
            omit,
            "kept",
            keep.sum(),
            "group 9 slopes x 10000",
            np.round(10000 * slopes, 4),
        )
        for name, u in (("Fixed", log(1.25) * z[:, 0]), ("Hindsight", 0.01 * z[:, 6])):
            gains = loss(eta, y) - loss(eta + u, y)
            print(name, "log savings", np.array([gains[groups == g].mean() for g in PAIRS]))


def run(path, writer=None):
    rec = load(path)
    train, donors = [], []
    for tag in TRAIN:
        for t, v in sorted(rec[tag].items()):
            xx = b_features(rec[tag], t)
            if xx is not None and v[0] in (0, 1):
                train.append((xx, v[0]))
                donors.append(tag)
    tx, ty = map(np.array, zip(*train))
    print("B training", len(ty), "marked", int(ty.sum()))
    assert len(ty) == 3499
    for name, lag, deep in [("primary", M, False), ("older", 2 * M, False), ("deep", M, True)]:
        keys, y, X, A, x = sample(rec, lag, deep)
        g = np.array([k[0] for k in keys])
        offset = fit(tx, ty, 0, X)
        full = paired(offset, A, y, g)
        evaluate(name, keys, y, x, full, writer)
        if name == "primary":
            evaluate("B only", keys, y, x, expit(offset), writer)
            evaluate("training mixture", keys, y, x, blend(offset, A, y, g, full), writer)
            training_check(tx, ty, donors, X, A, y, g, x)


def test():
    assert latest(2 * M, 0, M) == 0 and latest(2 * M, 1, M) == 1 - M
    z = contrasts(np.array([[1] * 10, [1] + [0] * 9, [0] * 9 + [1]]))
    assert not z[0].any() and z[1].min() > 0 and z[2].max() < 0
    assert signs(np.array([[2, -1], [-1, 2]])) == [True, False]
    assert signs(np.array([[0, 0], [1, 1]])) == [False, False]
    assert signs(np.array([[1], [-1]])) == [False, False]
    assert not complete([None], 3)
    assert not complete([(1.0, 3.0, np.nan)], 3)
    assert (contrasts(np.array([[0] * 9 + [1]])) != 0).all()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("input", nargs="?", type=Path)
    p.add_argument("--rows", type=Path, help="New private CSV outside the checkout")
    args = p.parse_args()
    test()
    if not args.input:
        print("Clock, contrast and sign checks passed")
    elif args.rows:
        with args.rows.open("x", newline="") as f:
            w = csv.writer(f)
            w.writerow("variant group recipient target_ds source_ds y flags ppm".split())
            run(args.input, w)
    else:
        run(args.input)
