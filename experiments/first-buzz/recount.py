"""Independent recount of the first-buzz verdict. Shares no code with score.py; written from plan.md only.

Recomputes rules 1-4: dev slope sign, held-out gain with a date bootstrap (other random draws),
gain by site, and the +30 s version; then the verdict.
Usage: python3 -I -u recount.py CLALL_TXT TAG_LIST
"""
import csv
import sys
from collections import defaultdict

import numpy as np


def read(path_clicks, path_tags):
    loc = {}
    with open(path_tags) as f:
        r = csv.reader(f, delimiter=" ")
        next(r)
        for row in r:
            loc[row[1]] = row[2]
    clicks = defaultdict(dict)
    with open(path_clicks) as f:
        r = csv.reader(f, delimiter=" ")
        next(r)
        for row in r:
            if "NA" in row[1:4:2]:
                continue  # one row in the file has no depth; score.py drops it too
            t, z = float(row[1]), float(row[3])
            if np.isfinite(t) and np.isfinite(z):
                clicks[row[2]].setdefault(t, z)
    out = {}
    for tag, d in clicks.items():
        ts = np.array(sorted(d))
        out[tag] = (ts, np.array([d[x] for x in ts]), loc.get(tag, "Norway" if tag[:2] == "sw" else "?"))
    return out


def onsets(ts):
    res, run, start, last_end = [], 0, None, None
    for k in range(1, len(ts)):
        if ts[k] - ts[k - 1] < 0.1:
            if run == 0:
                start = k - 1
            run += 1
            continue
        if run >= 10:
            if res and ts[start] - last_end < 1.0:
                pass
            else:
                res.append(ts[start])
            last_end = ts[k - 1]
        run = 0
    if run >= 10:
        if not (res and ts[start] - last_end < 1.0):
            res.append(ts[start])
    return np.array(res)


def segments(ts, zs):
    bounds = [0]
    for k in range(1, len(ts)):
        if ts[k] - ts[k - 1] >= 480 or zs[k] < 20:
            bounds.append(k)
    if zs[0] < 20 and bounds[0] != 0:
        bounds.insert(0, 0)
    bounds.append(len(ts))
    segs = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]
    segs = segs[1:-1]
    return [(a, b) for a, b in segs if b - a >= 200 and zs[a:b].max() >= 100]


def rows_for(ts, zs, first, lead):
    res = []
    t = ts[0] + 30
    while (t + lead < first) if np.isfinite(first) else (t + lead + 60 <= ts[-1]):
        last = ts[ts <= t]
        prev = ts[ts <= t - 30]
        win = ts[(ts > t - 30) & (ts <= t)]
        gaps = np.diff(win)
        gaps = gaps[(gaps >= 0.2) & (gaps <= 4)]
        if len(gaps) >= 5 and len(prev) and prev[-1] > t - 60:
            i, j = len(last) - 1, len(prev) - 1
            d = zs[i]
            v = (d - zs[j]) / (ts[i] - ts[j])
            e = t - ts[0]
            dm = zs[: i + 1].max()
            hit = 1.0 if (np.isfinite(first) and t + lead < first <= t + lead + 60) else 0.0
            res.append([d / 100, (d / 100) ** 2, v, abs(v), np.log(e), e / 600, zs[0] / 100, dm / 100, (dm - d) / 100, np.log(np.median(gaps)), hit])
        t += 10
    return res


def run(data, lead):
    tab = defaultdict(list)
    for tag, (ts, zs, site) in data.items():
        yr = 2000 + int(tag[2:4])
        ons = onsets(ts)
        hs = segments(ts, zs)
        counts = [int(((ons >= ts[a]) & (ons <= ts[b - 1])).sum()) for a, b in hs]
        if len(hs) < 3 or np.median(counts) < 4:
            continue
        for a, b in hs:
            o = ons[(ons >= ts[a]) & (ons <= ts[b - 1])]
            for r in rows_for(ts[a:b], zs[a:b], o[0] if len(o) else np.inf, lead):
                tab["dev" if yr <= 2013 else "held"].append((site, site + tag[:8], r))
    dev = np.array([r for _, _, r in tab["dev"]])
    held = np.array([r for _, _, r in tab["held"]])
    sites = np.array([s for s, _, _ in tab["held"]])
    dates = np.array([d for _, d, _ in tab["held"]])
    return dev, held, sites, dates


def logloss_models(dev, held):
    out = []
    for cols in (9, 10):
        X, y = dev[:, :cols], dev[:, 10]
        mu, sd = X.mean(0), X.std(0)
        A = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
        w = np.zeros(A.shape[1])
        pen = np.r_[0, np.full(cols, 2e-4)]
        for _ in range(100):
            p = 1 / (1 + np.exp(-A @ w))
            step = np.linalg.solve((A * (p * (1 - p))[:, None]).T @ A + np.diag(pen), A.T @ (p - y) + pen * w)
            w -= step
            if np.abs(step).max() < 1e-10:
                break
        B = np.hstack([np.ones((len(held), 1)), (held[:, :cols] - mu) / sd])
        eta = B @ w
        out.append((np.logaddexp(0, eta) - held[:, 10] * eta, w[-1] / sd[-1]))
    return out


def report(data, lead, label, rng):
    dev, held, sites, dates = run(data, lead)
    (lr, _), (lf, slope) = logloss_models(dev, held)
    diff = lr - lf
    ud = sorted(set(dates))
    idx = {u: np.flatnonzero(dates == u) for u in ud}
    bs = []
    for _ in range(2000):
        pick = rng.choice(len(ud), len(ud))
        sel = np.concatenate([idx[ud[k]] for k in pick])
        bs.append(diff[sel].mean())
    lo, hi = np.quantile(bs, [0.025, 0.975])
    print(f"{label}: dev {len(dev)} pts {int(dev[:, 10].sum())} ev; held {len(held)} pts {int(held[:, 10].sum())} ev, {len(ud)} dates")
    print(f"{label}: dev slope {slope:+.3f}; held loss R {lr.mean():.5f} F {lf.mean():.5f} gain {diff.mean():+.5f} CI {lo:+.5f} .. {hi:+.5f}")
    bysite = {}
    for s in sorted(set(sites)):
        bysite[s] = diff[sites == s].mean()
        print(f"   {s:9s} {int((sites == s).sum()):6d} pts gain {bysite[s]:+.5f}")
    return slope, diff.mean(), lo, bysite


def main():
    data = read(sys.argv[1], sys.argv[2])
    rng = np.random.default_rng(20261223)
    s1 = report(data, 10, "primary", rng)
    s4 = report(data, 30, "+30 s", rng)
    r = [s1[0] < 0, s1[1] > 0 and s1[2] > 0, sum(v > 0 for v in s1[3].values()) >= 2, s4[1] > 0]
    print("rules", r, "->", "HELD" if all(r) else ("INCONCLUSIVE" if r[1] else "NOT HELD"))


if __name__ == "__main__":
    main()
