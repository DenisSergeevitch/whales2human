"""Own usual-click pace before the first buzz of a hunting dive. See plan.md.

Usage: python3 -I -u score.py CLALL_TXT TAG_LIST [--count]
CLALL_TXT = S429C clall.txt, TAG_LIST = ListOfTagsUsed.txt of the same repository revision.
NumPy, pandas, SciPy.
"""
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

BUZZ_GAP, BUZZ_RUN, BUZZ_MERGE = 0.1, 10, 1.0
USUAL = (0.2, 4.0)
SPLIT_GAP, SURFACE, MIN_CLICKS, DEEP = 480.0, 20.0, 200, 100.0
STEP, CUE_WIN, MIN_GAPS = 10.0, 30.0, 5
rng = np.random.default_rng(1)


def buzz_onsets(t):
    short = np.diff(t) < BUZZ_GAP
    d = np.diff(np.r_[0, short.astype(int), 0])
    s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    keep = (e - s) >= BUZZ_RUN
    out = []
    for a, b in zip(t[s[keep]], t[e[keep]]):
        if out and a - out[-1][1] < BUZZ_MERGE:
            out[-1][1] = b
        else:
            out.append([a, b])
    return np.array([o[0] for o in out])


def hunts(t, z):
    """list of (start, stop) index slices of hunts, first and last segment of the tag dropped"""
    new = np.zeros(len(t), bool)
    new[0] = True
    new[1:] |= np.diff(t) >= SPLIT_GAP
    new |= z < SURFACE
    starts = np.flatnonzero(new)
    stops = np.r_[starts[1:], len(t)]
    segs = list(zip(starts, stops))[1:-1]
    return [(a, b) for a, b in segs if b - a >= MIN_CLICKS and z[a:b].max() >= DEEP]


def site_year(tag, sites):
    year = 2000 + int(tag[2:4])
    site = sites.get(tag)
    if site is None and tag.startswith("sw"):
        site = "Norway"  # absent from the tag list: 3S Norway deployments (dated note in plan.md, 2026-12-23)
    return site or "unlisted", year


def points(tt, zz, fb, gap, win, stale=False):
    """risk-set rows (d, v, e, d0, dmax, cue, y) for one hunt; abstentions counted"""
    rows, abst = [], 0
    t = tt[0] + 30.0
    while True:
        if np.isfinite(fb):
            if not t + gap < fb:
                break
        elif t + gap + win > tt[-1]:
            break
        i = np.searchsorted(tt, t, "right") - 1
        j = np.searchsorted(tt, t - 30.0, "right") - 1
        lo, hi = (t - 90.0, t - 60.0) if stale else (t - CUE_WIN, t)
        a, b = np.searchsorted(tt, lo, "right"), np.searchsorted(tt, hi, "right")
        g = np.diff(tt[a:b])
        g = g[(g >= USUAL[0]) & (g <= USUAL[1])]
        if len(g) < MIN_GAPS or j < 0 or tt[j] <= t - 60.0:
            abst += 1
            t += STEP
            continue
        d = zz[i]
        v = (d - zz[j]) / max(tt[i] - tt[j], 1e-6)
        y = float(np.isfinite(fb) and t + gap < fb <= t + gap + win)
        rows.append((d, v, t - tt[0], zz[0], zz[: i + 1].max(), np.log(np.median(g)), y))
        t += STEP
    return rows, abst


def design(r, cue):
    d, v, e, d0, dm, g = (r[:, k] for k in range(6))
    cols = [d / 100, (d / 100) ** 2, v, np.abs(v), np.log(e), e / 600, d0 / 100, dm / 100, (dm - d) / 100]
    if cue:
        cols.append(g)
    return np.column_stack(cols)


def fit(X, y):
    mu, sd = X.mean(0), X.std(0) + 1e-12
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])

    def f(w):
        p = Z @ w
        ll = np.logaddexp(0, p) - y * p
        grad = Z.T @ (1 / (1 + np.exp(-p)) - y)
        return ll.sum() + 1e-4 * (w[1:] ** 2).sum(), grad + np.r_[0, 2e-4 * w[1:]]

    w = minimize(f, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B").x
    return mu, sd, w


def loss(m, X, y):
    mu, sd, w = m
    p = np.column_stack([np.ones(len(X)), (X - mu) / sd]) @ w
    return np.logaddexp(0, p) - y * p


def build(data, gap, win, stale=False):
    out, abst = [], 0
    for tag, (tt, zz, hs, ons, site, year) in data.items():
        for n, (a, b) in enumerate(hs):
            inside = ons[(ons >= tt[a]) & (ons <= tt[b - 1])]
            fb = inside[0] if len(inside) else np.inf
            rows, ab = points(tt[a:b], zz[a:b], fb, gap, win, stale)
            abst += ab
            for r in rows:
                out.append((tag, site, year, f"{site}:{tag[:8]}", n) + r)
    df = pd.DataFrame(out, columns=["tag", "site", "year", "date", "hunt", "d", "v", "e", "d0", "dmax", "g", "y"])
    return df, abst


def score(df, label, extra=True):
    dev, held = df[df.year <= 2013], df[df.year >= 2014]
    Xd, Xh = dev[["d", "v", "e", "d0", "dmax", "g"]].to_numpy(), held[["d", "v", "e", "d0", "dmax", "g"]].to_numpy()
    yd, yh = dev.y.to_numpy(), held.y.to_numpy()
    R, F = fit(design(Xd, False), yd), fit(design(Xd, True), yd)
    lr, lf = loss(R, design(Xh, False), yh), loss(F, design(Xh, True), yh)
    diff = lr - lf
    gain = diff.mean()
    dates = held.date.to_numpy()
    ud = np.unique(dates)
    sums = np.array([diff[dates == u].sum() for u in ud])
    cnts = np.array([(dates == u).sum() for u in ud])
    bs = []
    for _ in range(2000):
        k = rng.integers(0, len(ud), len(ud))
        bs.append(sums[k].sum() / cnts[k].sum())
    lo, hi = np.percentile(bs, [2.5, 97.5])
    slope = F[2][-1] / F[1][-1]  # per unit of log gap
    print(f"[{label}] dev points {len(dev)} events {int(yd.sum())} | held points {len(held)} events {int(yh.sum())} dates {len(ud)}")
    print(f"[{label}] dev slope of log gap {slope:+.3f} per log unit | held loss R {lr.mean():.5f} F {lf.mean():.5f} gain {gain:+.5f} nats/pt  95% date CI {lo:+.5f} .. {hi:+.5f}")
    by_site = {}
    for s in sorted(held.site.unique()):
        m = held.site.to_numpy() == s
        by_site[s] = diff[m].mean()
        print(f"[{label}]   site {s:10s} points {m.sum():6d} events {int(yh[m].sum()):4d} gain {by_site[s]:+.5f}")
    if extra:
        drops = [(u, (sums.sum() - sums[i]) / (cnts.sum() - cnts[i])) for i, u in enumerate(ud)]
        worst = min(drops, key=lambda x: x[1])
        print(f"[{label}]   without one date: min gain {worst[1]:+.5f} (drop {worst[0]}), max {max(d[1] for d in drops):+.5f}; dates with gain>0: {(sums > 0).sum()}/{len(ud)}")
    return slope, gain, lo, by_site


def main():
    raw = pd.read_csv(sys.argv[1], sep=" ")
    tl = pd.read_csv(sys.argv[2], sep=" ")
    sites = dict(zip(tl.tag, tl.location))
    data, tab = {}, []
    for tag, v in raw.groupby("tag"):
        v = v.drop_duplicates("sss").sort_values("sss")
        tt, zz = v.sss.to_numpy(float), v.z.to_numpy(float)
        ok = np.isfinite(tt) & np.isfinite(zz)
        tt, zz = tt[ok], zz[ok]
        ons = buzz_onsets(tt)
        hs = hunts(tt, zz)
        nb = [((ons >= tt[a]) & (ons <= tt[b - 1])).sum() for a, b in hs]
        site, year = site_year(tag, sites)
        elig = len(hs) >= 3 and np.median(nb) >= 4
        tab.append((tag, site, year, len(tt), len(ons), len(hs), float(np.median(nb)) if nb else 0, elig))
        if elig:
            data[tag] = (tt, zz, hs, ons, site, year)
    tab = pd.DataFrame(tab, columns=["tag", "site", "year", "clicks", "buzzes", "hunts", "median_buzz", "eligible"])
    tab["split"] = np.where(tab.year <= 2013, "dev", "held")
    print(f"tags in table {len(tab)}, eligible {tab.eligible.sum()}")
    for sp, g in tab[tab.eligible].groupby("split"):
        print(f"  {sp}: tags {len(g)} dates {g.assign(d=g.site + ':' + g.tag.str[:8]).d.nunique()} hunts {g.hunts.sum()} sites {dict(g.site.value_counts())}")
    print("  eligible:", ", ".join(f"{r.tag}[{r.site}]({r.hunts}h,{r.median_buzz:g})" for r in tab[tab.eligible].itertuples()))
    print("  not eligible:", ", ".join(f"{r.tag}({r.hunts}h,{r.median_buzz:g})" for r in tab[~tab.eligible].itertuples()))
    nh = sum(len(d[2]) for d in data.values())
    nfb = sum(sum(((d[3] >= d[0][a]) & (d[3] <= d[0][b - 1])).any() for a, b in d[2]) for d in data.values())
    print(f"eligible hunts {nh}, with a buzz {nfb}")
    if "--count" in sys.argv:
        return
    df, ab = build(data, 10.0, 60.0)
    print(f"primary risk set: {len(df)} points, abstained {ab}, hunts contributing {df.groupby(['tag', 'hunt']).ngroups}")
    s1 = score(df, "primary (t+10, t+70]")
    df4, ab4 = build(data, 30.0, 60.0)
    print(f"rule-4 risk set: {len(df4)} points, abstained {ab4}")
    s4 = score(df4, "rule 4 (t+30, t+90]")
    r1 = s1[0] < 0
    r2 = s1[1] > 0 and s1[2] > 0
    r3 = sum(g > 0 for k, g in s1[3].items() if k in ("Dominica", "Norway", "Azores")) >= 2
    r4 = s4[1] > 0
    print(f"PASS RULE: 1 dev slope<0 {r1} | 2 gain>0 & CI lower>0 {r2} | 3 >=2 of 3 sites {r3} | 4 gain at +30 s {r4}")
    print("VERDICT:", "HELD" if all([r1, r2, r3, r4]) else ("INCONCLUSIVE" if r2 else "NOT HELD"))
    print("--- without a vote ---")
    for gap, win, lab in ((10.0, 30.0, "(t+10, t+40]"), (10.0, 120.0, "(t+10, t+130]")):
        d2, _ = build(data, gap, win)
        score(d2, lab, extra=False)
    dfs, abs_ = build(data, 10.0, 60.0, stale=True)
    print(f"stale cue risk set: {len(dfs)} points, abstained {abs_}")
    score(dfs, "stale cue (t-90, t-60]", extra=False)
    dev = df[df.year <= 2013]
    for s in sorted(dev.site.unique()):
        tr, te = dev[dev.site != s], dev[dev.site == s]
        if te.y.sum() < 5:
            continue
        Xt, Xe = tr[["d", "v", "e", "d0", "dmax", "g"]].to_numpy(), te[["d", "v", "e", "d0", "dmax", "g"]].to_numpy()
        R, F = fit(design(Xt, False), tr.y.to_numpy()), fit(design(Xt, True), tr.y.to_numpy())
        gn = (loss(R, design(Xe, False), te.y.to_numpy()) - loss(F, design(Xe, True), te.y.to_numpy())).mean()
        print(f"dev leave-one-site-out {s:13s} points {len(te):6d} events {int(te.y.sum()):4d} gain {gn:+.5f}")


if __name__ == "__main__":
    main()
