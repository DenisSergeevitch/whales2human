"""Pressure-only fit on one double instrument deployment, then run-start checks."""
from bisect import bisect_right
from decimal import Decimal
import hashlib
from pathlib import Path
from runpy import run_path
from statistics import mean, median
import sys
import warnings

import numpy as np
import rdata

WENSVEEN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
READER = "756b6254ba2e4805f9bd257f39e5679e1449c4fbd71a71fcb0d2b10320148218"
TAGS = ("sw19_248a", "sw19_248b")
GRID = [(b, k) for b in range(-60, 61) for k in (-20, -10, 0, 10, 20)]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sources(w, archive, click_file):
    reader = Path("experiments/transit-dive-boundaries/score.py")
    sha = hashlib.sha256(reader.read_text(encoding="utf-8").encode()).hexdigest()
    require(sha == READER, "T-2960 reader version")
    rd = run_path(str(reader))
    rd["verify"](w, WENSVEEN)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Missing constructor for R class.*")
        m = rdata.read_rda(w)["mtab"]
    tab = rd["tables"](archive)
    clicks = dict(rd["clicks"](click_file, TAGS))
    pressure, events = [], []
    for tag in TAGS:
        d, _ = tab[tag]
        d = d[d[:, 2].argsort()]
        x, y, lo, hi = d.T
        require(np.isfinite(d).all() and (hi > lo).all() and
                (lo[1:] >= hi[:-1]).all(), "dive intervals")
        origin = np.median(lo-x)
        deviation = abs(np.r_[lo-x, hi-y]-origin).max()
        require(deviation <= .1, "inconsistent dive origins")
        t, z = m.loc[m.ind == tag, ["datetime", "depth_first"]].to_numpy(float).T
        require(np.isfinite(t).all() and (np.diff(t) > 0).all(), "minute order")
        u, depth = clicks[tag].T
        n, med, p90 = rd["clock"](u, depth, np.column_stack([t-origin, z]))
        print(tag, "dives, minutes, finite clicks, unique times",
              len(d), len(t), len(u), len(np.unique(u)))
        print(f"max origin error s {deviation:.6f} pressure check {n} median/p90 m {med:.6f} {p90:.6f}")
        require(n >= 100 and med <= 1 and p90 <= 3, "pressure screen")
        pressure.append((t, z, d[:, 2:]))
        events.append((np.unique(u), origin))
    return pressure, events


def support(a, b, half):
    """Units are seconds relative to the overlap midpoint."""
    t, z, dives = a
    v, y, _ = b
    start, stop = half
    out = {}
    for i, (l, r) in enumerate(dives, 1):
        if l < start or r > stop:
            continue
        rows = []
        for j in np.flatnonzero((t[:-1] >= l) & (t[1:] <= r)):
            x, w = t[j:j+2]
            if abs(w-x-60) > .001 or not np.isfinite(z[j:j+2]).all():
                continue
            p = v.searchsorted(x-61, "right")-1
            q = v.searchsorted(w+61)
            if p < 0 or q >= len(v) or v[p] < start or v[q] > stop:
                continue
            if not np.isfinite(y[p:q+1]).all() or (np.diff(v[p:q+1]) > 60.001).any():
                continue
            rows.append((x, w, z[j+1]-z[j]))
        print("complete A dive", i, "supported changes", len(rows))
        if len(rows) >= 3:
            out[i] = np.array(rows).T
    return out


def fit(cells, b, grid):
    v, y, _ = b
    shifts, rates = np.asarray(grid, float).T[:, :, None]
    def interp(x):
        shift = shifts + rates*1e-6*x
        require(np.max(abs(shift)) <= 61, "outside support")
        return np.interp(x+shift, v, y)
    predict = {i: interp(w)-interp(x) for i, (x, w, _) in cells.items()}
    loss = {i: np.median(abs(predict[i]-d), axis=1) for i, (_, _, d) in cells.items()}
    return predict, loss


def direct_loss(cells, b, model):
    """Independent linear interpolation by a weighted sum of two endpoints."""
    v, y, _ = b
    shift, ppm = model
    def height(t):
        x = t + shift + t*ppm/1_000_000
        j = bisect_right(v, x)
        return (y[j-1]*(v[j]-x) + y[j]*(x-v[j-1])) / (v[j]-v[j-1])
    return [median(abs((height(r)-height(l))-d) for l, r, d in c.T)
            for c in cells.values()]


def best(loss, fixed_rate=False):
    def key(j):
        b, k = GRID[j]
        return (loss[j], abs(k), abs(b), k, b)
    return min((j for j, (_, k) in enumerate(GRID) if not fixed_rate or k == 0), key=key)


def runs(events, mid):
    t, origin = events
    # A common origin cancels. Evaluate boundary gaps before adding a UTC epoch.
    s = [Decimal(str(x)) for x in t]
    cuts = [0] + [i for i in range(1, len(s))
                  if not Decimal("0.3") <= s[i]-s[i-1] <= 2] + [len(s)]
    idx = np.array([l for l, r in zip(cuts, cuts[1:]) if r-l >= 8], dtype=int)
    return t[idx]+(origin-mid), t[idx+7]+(origin-mid)


def nearest(x, y):
    j = y.searchsorted(x)
    u, v = y[np.maximum(0, j-1)], y[np.minimum(len(y)-1, j)]
    winners = np.where(abs(u-x) <= abs(v-x), u, v)
    check = [min(y, key=lambda s: (abs(s-t), s)) for t in x]
    require(np.array_equal(winners, check), "direct nearest comparison")
    return abs(winners-x)


def fmt(row):
    return " ".join(f"{x:.6f}" for x in row)


def improvement(losses, label):
    keys = list(losses)
    success = len(keys) >= 2
    for omit in [None]+keys:
        scores = [w for k, w in losses.items() if k != omit]
        if scores:
            u, v, w = np.mean(scores, axis=0)
            print(label, "omit", omit, fmt((u, v, w)))
            success &= w < min(u, v)
    return success


def main(*paths):
    pressure, events = sources(*paths)
    l = max(max(t[0], d[0, 0]) for t, _, d in pressure)
    r = min(min(t[-1], d[-1, 1]) for t, _, d in pressure)
    require(l < r, "empty overlap")
    mid = (l+r)/2
    a, b = [(t-mid, z, d-mid) for t, z, d in pressure]
    print(f"overlap s {r-l:.6f} midpoint UTC {mid:.6f}")
    print("grid b = -60..60 s, step 1; k = -20..20 ppm, step 10")
    early = support(a, b, (l-mid, 0))
    late = support(a, b, (0, r-mid))
    require(min(len(early), len(late)) >= 2, "insufficient qualifying dives")
    _, train = fit(early, b, GRID)
    values = np.array(list(train.values()))
    loss = values.mean(axis=0)
    chosen = [GRID.index((0, 0)), best(loss, True), best(loss)]
    models = [GRID[j] for j in chosen]
    print("order printed, shift, drift", models)
    print("early mean m", fmt(loss[chosen]))
    for i, losses in train.items():
        print("early dive", i, "m", fmt(losses[chosen]))
    close = np.array([x for j, x in enumerate(GRID) if loss[j] <= loss[chosen[2]]+.1])
    print("within 0.1 m", len(close), "drift ppm", sorted(set(close[:, 1].tolist())))
    for caption, x in zip(("start", "mid", "end"), (l-mid, 0, r-mid)):
        offset = close[:, 0]+x*close[:, 1]*1e-6
        print("offset range s", caption, fmt([min(offset), max(offset)]))
    pred, late_loss = fit(late, b, models)
    for j, model in zip(chosen, models):
        np.testing.assert_allclose(direct_loss(early, b, model), values[:, j], atol=1e-8, rtol=0)
        np.testing.assert_allclose(direct_loss(late, b, model),
                                   np.array(list(late_loss.values()))[:, models.index(model)],
                                   atol=1e-8, rtol=0)
    print("direct depth checks passed")
    wrong = []
    for i, j in zip(late, list(late)[1:]+list(late)[:1]):
        n = min(len(late[i][2]), len(pred[j][0]))
        wrong.append(np.median(abs(late[i][2][:n]-pred[j][0, :n])))
        print("late dive", i, "m", fmt(late_loss[i]), "wrong partner", j,
              "changes", n, "wrong m", fmt(wrong[-1:]))
    print("wrong-dive mean m", fmt([mean(wrong)]))
    ok = improvement(late_loss, "depth m")
    (starts, eighth), (other, _) = [runs(q, mid) for q in events]
    print("maximal runs A B", len(starts), len(other))
    all_errors, starts_loss = [], {}
    for i in late:
        lo, hi = a[2][i-1]
        x = starts[(starts >= lo+61) & (starts <= hi-61) & (eighth < hi)]
        y = other[(other >= lo) & (other < hi)]
        print("dive", i, "A B missing", len(x), len(y), 0 if len(y) else len(x))
        if not len(x) or not len(y):
            continue
        errors = np.array([nearest(x+(shift+x*k*1e-6), y) for shift, k in models])
        all_errors.append(errors)
        med, p95 = np.percentile(errors, [50, 95], axis=1, method="linear")
        starts_loss[i] = med
        print("run start median s", fmt(med), "p95 s", fmt(p95))
    if all_errors:
        pooled = np.column_stack(all_errors)
        med, p95 = np.percentile(pooled, [50, 95], axis=1, method="linear")
        print("pooled", pooled.shape[1], "median s", fmt(med), "p95 s", fmt(p95))
    ok &= improvement(starts_loss, "run s")
    print("Direct nearest-start checks passed")
    print("drift advantage" if ok else "withhold drift advantage")


    if "--audit" in sys.argv:
        # Post hoc rival from shared-click timing, never included in model selection.
        model = (-1, -10)
        print("post hoc offset -1s drift -10ppm, depth m early late",
              fmt([loss[GRID.index(model)], mean(direct_loss(late, b, model))]))
        errors = []
        for i in late:
            lo, hi = a[2][i-1]
            x = starts[(starts >= lo+61) & (starts <= hi-61) & (eighth < hi)]
            y = other[(other >= lo) & (other < hi)]
            if len(x) and len(y):
                errors.append(median(nearest(x - 1 - x*1e-5, y)))
        print("post hoc run-start median s by dive", fmt(errors))


if __name__ == "__main__":
    main(*sys.argv[1:4])
