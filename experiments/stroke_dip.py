"""T-228. Forecast a short dip in B's detected strokes. See stroke-dip-plan.md."""
import argparse
import hashlib
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
DEV = {4: ["248b"], 5: ["250a"], 6: ["253b", "253c"]}
PAIRS = {1: ["241a", "241b"], 3: ["244a", "245a"],
         8: ["255b", "255c"], 9: ["259a", "259b"]}
FIELDS = ["depth_first", "fluken", "BUZZ_pres", "DW_2h", "UPAS_2h", "TS"]
STEP = np.log(1.5)


def read(path, pairs):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected supplementary file")
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    src = rdata.read_rda(path, constructor_dict=classes)
    t = src["mtab"].copy()
    t["base"] = src["fitBool_baseline"]
    t["row"] = np.arange(1, len(t) + 1)  # physical order, not R row names
    tags = {}
    for names in (DEV | (PAIRS if pairs else {})).values():
        for tag in names:
            g = t.loc[t.ind == "sw19_" + tag].sort_values("datetime")
            time = np.rint(g.datetime.to_numpy() * 10).astype(np.int64)
            if not len(g) or not np.all(np.diff(time) == 600):
                raise ValueError(f"Check clock on {tag}")
            x = g[FIELDS].to_numpy(dtype=float, na_value=np.nan)
            ok = g.base.to_numpy(bool)
            valid = ok & np.isfinite(x).all(axis=1) & np.isin(x[:, 2], [0, 1])
            tags[tag] = (time, x, ok, valid, g.row.to_numpy())
    return tags


def history(x, i):
    depth, strokes, buzz = x[i-5:i, :3].T
    d = x[i, 0]
    return [d, d-depth[-1], d-depth[-3], abs(d-depth[-1]), strokes[-1],
            strokes[-2], strokes.mean(), strokes.std(), buzz[-1], buzz.mean(),
            *x[i-1, 3:]]


def cases(tags, groups, shift=0):
    records = []
    for exp, names in groups.items():
        for tag in names:
            bt, b, bb, bv, br = tags[tag]
            paired = exp in PAIRS
            if paired:
                other = next(k for k in names if k != tag)
                at, a, ab, av, ar = tags[other]
                at = at + 10 * shift
            count = Counter()
            for i, t in enumerate(bt):
                if not bb[i]:
                    count["outside"] += 1
                    continue
                if i < 5 or not bv[i-5:i].all() or not np.isfinite(b[i, 0]):
                    count["history"] += 1
                    continue
                if b[i, 0] < 100 or b[i-1, 1] < 2:
                    count["shallow_or_low"] += 1
                    continue
                h = history(b, i)
                info = {}
                if paired:
                    # Cue ends 60 to <120 s before prediction. Require the
                    # baseline mask, but no later A behavior, through t.
                    j = bisect_right(at, t - 1200) - 1
                    if (j < 5 or t - at[j] >= 1800 or j + 1 >= len(at)
                            or not av[j-5:j+1].all() or not ab[j+1]):
                        count["donor"] += 1
                        continue
                    age = (t - at[j] - 600) / 10
                    c = h + history(a, j) + [a[j, 1], abs(b[i, 0]-a[j, 0]), age]
                    info = dict(A=ar[j], age=age, flag=a[j, 2], C=c)
                if (i+1 == len(b) or not bb[i+1] or
                        not np.isfinite(b[i:i+2, 1]).all()):
                    count["followup"] += 1
                    continue
                pre, now, post = b[i-1:i+2, 1]
                dip = min(pre, post) - now >= 2 and post >= pre - 1
                records.append(dict(exp=exp, tag=tag, i=i, B=br[i], H=h, y=int(dip),
                                    prev=b[i-2, 1], pre=pre, now=now, post=post,
                                    stable=np.ptp(b[i-3:i, 1]) <= 1, **info))
                count["scored"] += 1
            assert sum(count.values()) == len(b)
            print("flow", shift, exp, tag, len(b), dict(count))
    return pd.DataFrame(records)


def sigmoid(z):
    return np.exp(-np.logaddexp(0, -z))


def logit(train, test, features, label="y"):
    x = np.stack(train[features])
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1

    def design(raw):
        return np.column_stack([np.ones(len(raw)), (raw-mu)/sd])

    x = design(x)
    y = train[label].to_numpy()
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0.] + [10.] * (len(beta)-1))
    for _ in range(60):
        p = sigmoid(x @ beta)
        grad = x.T @ (p-y) + penalty @ beta
        hess = (x.T * (p*(1-p))) @ x + penalty
        step = np.linalg.solve(hess, grad)
        beta -= step
        if abs(step).max() < 1e-10:
            return design(np.stack(test[features])) @ beta
    raise RuntimeError("Check logistic convergence")


def develop(d):
    for k in DEV:
        train, test = d[d.exp != k], d[d.exp == k]
        h = sigmoid(logit(train, test, "H"))
        print("development", k, len(test), test.y.sum(), "constant/H",
              ((test.y-train.y.mean())**2).mean(), ((test.y-h)**2).mean())


def predict(d, dev):
    for k in PAIRS:
        idx = d.exp == k
        train, test = d[~idx], d[idx]
        d.loc[idx, "constant"] = train.y.mean()
        d.loc[idx, "own"] = sigmoid(logit(train, test, "H"))
        d.loc[idx, "base"] = logit(train, test, "C")
        d.loc[idx, "q"] = sigmoid(logit(train, test, "C", "flag"))
    d["single"] = sigmoid(logit(dev, d, "H"))
    d["resid"] = d.flag - d.q
    d["context"] = sigmoid(d.base)
    d["full"] = sigmoid(d.base + STEP * d.resid)
    d["old"] = (d.context-d.y)**2
    d["new"] = (d.full-d.y)**2
    d["gain"] = d.old - d.new
    return d


def weights(d):
    by_exp = d.groupby("exp")
    n = d.groupby(["exp", "tag"]).B.transform("size")
    return (1 / (n * by_exp.tag.transform("nunique") * by_exp.ngroups)).to_numpy()


def report(label, d):
    if not len(d):
        print(label, "empty")
        return
    w = weights(d)
    loss = [(d[c]-d.y)**2 for c in ("constant", "single", "own", "context", "full")]
    print(label, "n/dips/starts", len(d), d.y.sum(), int(d.flag.sum()),
          "scores", *(f"{w @ v:.9f}" for v in loss),
          "gain", f"{w @ d.gain:.9f}", "better/worse", (d.gain > 0).sum(),
          (d.gain < 0).sum())
    # At zero, derivative of log loss is minus this value. The objective
    # is convex along any fixed residual direction.
    print(label, "log-score slope for saving",
          f"{w @ ((d.y-d.context)*d.resid):.9f}")


def rotate(d):
    rng = np.random.default_rng(42)
    gains = np.zeros(999)
    for _, g in d.groupby(["exp", "tag"], sort=True):
        n = len(g)
        offsets = rng.integers(n, size=len(gains))
        idx = (np.arange(n)[:, None] + offsets) % n
        p = sigmoid(g.base.to_numpy()[:, None] + STEP * g.resid.to_numpy()[idx])
        alt = (p-g.y.to_numpy()[:, None])**2
        gains += (g.old.mean()-alt.mean(0)) / (2*len(PAIRS))
    actual = weights(d) @ d.gain
    print("rotation", np.quantile(gains, [.025, .5, .975]),
          "tail", (1 + (gains >= actual-1e-14).sum()) / 1000)


def challenge(d):
    for k, g in d.groupby("exp"):
        report(f"omit {k}", d[d.exp != k])
        print("group", k, "unique cues", g.A.nunique(), "overlaps",
              g.groupby("tag").i.diff().eq(1).sum())
    for tag, g in d.groupby("tag"):
        report(tag, g)
        print("ages", tag, sorted(g.age.unique().tolist()))
    for label, mask in [("not_falling", d.pre >= d.prev), ("stable", d.stable),
                        ("even", d.i % 2 == 0), ("odd", d.i % 2 == 1),
                        ("start", d.flag == 1), ("no_start", d.flag == 0)]:
        report(label, d[mask])
    for flag, g in d[d.y == 0].groupby("flag"):
        print("no dip", int(flag), "fall/flat/rise", (g.now < g.pre).sum(),
              (g.now == g.pre).sum(), (g.now > g.pre).sum())
    rotate(d)


def bound(d, tolerance=1e-7):
    """Post hoc. Enclose the minimum Brier loss for all nonnegative weights."""
    w = weights(d)
    y, base, residual = d.y.to_numpy(), d.base.to_numpy(), d.resid.to_numpy()
    assert np.all(residual != 0)

    def loss(x):
        return (sigmoid(base+x*residual)-y)**2

    left = loss(0)
    right = (d.flag.to_numpy()-y)**2  # limit as coefficient goes to infinity
    best, at = min((w @ left, 0.), (w @ right, np.inf))
    lower = best
    stack = [(0., np.inf, left, right)]
    while stack:
        a, b, la, lb = stack.pop()
        optimistic = w @ np.minimum(la, lb)
        if optimistic >= best - tolerance:
            lower = min(lower, optimistic)
            continue
        mid = max(1., 2*a) if np.isinf(b) else (a+b)/2
        lm = loss(mid)
        best, at = min((best, at), (w @ lm, mid))
        stack.extend([(mid, b, lm, lb), (a, mid, la, lm)])
    assert lower <= best + 1e-14 and best-lower <= tolerance + 1e-14
    print("hindsight loss", lower, best, "attained at", at,
          "max saving (%)", 100*(1-best/(w @ left)), 100*(1-lower/(w @ left)))

    # Follow-up to the coarse enclosure. A logistic p has |p'| <= |r|/4
    # and |p''| <= r²/4. Hence |((p-y)²)''| <= 5 r²/8 on the whole line.
    p = sigmoid(base)
    slope = (2 * w) @ ((p-y)*p*(1-p)*residual)
    curvature = (0.625 * w) @ (residual**2)
    if slope <= 0:
        return
    edge = slope/curvature  # increasing loss between zero and edge
    stack = [(edge, np.inf, loss(edge), right)]
    margin = np.inf
    intervals = 0
    reference = w @ left
    while stack:
        a, b, la, lb = stack.pop()
        gap = w @ np.minimum(la, lb) - reference
        if gap > 1e-11:
            margin = min(margin, gap)
            intervals += 1
            continue
        if b-a < 1e-12 or a > 1e6:
            print("near-zero check inconclusive")
            return
        mid = max(1., 2*a) if np.isinf(b) else (a+b)/2
        lm = loss(mid)
        stack.extend([(mid, b, lm, lb), (a, mid, la, lm)])
    print("slope", slope, "curvature bound", curvature, "edge", edge,
          "remaining intervals", intervals, "minimum excess bound", margin)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--pairs", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = read(args.file, args.pairs)
    dev = cases(tags, DEV)
    develop(dev)
    if not args.pairs:
        return
    for shift in (0, -60, 60):
        d = predict(cases(tags, PAIRS, shift), dev)
        report(f"test {shift}", d)
        for k, g in d.groupby("exp"):
            report(f"exp {k}", g)
        if shift == 0:
            challenge(d)
            bound(d)
        if args.details:
            for r in d.itertuples():
                print("case", shift, r.exp, r.tag, r.B, r.A, r.age,
                      int(r.flag), int(r.prev), int(r.pre), int(r.now), int(r.post),
                      r.y, *(f"{x:.12f}" for x in
                             [r.single, r.own, r.context, r.q, r.full, r.old, r.new]))


if __name__ == "__main__":
    main()
