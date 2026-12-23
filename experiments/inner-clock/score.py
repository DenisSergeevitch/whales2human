"""Are neighboring gaps of a call less or more alike than gaps two apart? See plan.md.

Usage: python3 -I experiments/inner-clock/score.py S02.csv S782M.csv S01.csv S19A.csv --planted | --real
Needs NumPy, SciPy and pandas. --planted shuffles the order of gaps first.
"""
import collections
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.stats

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"]
SEAS = ["Pacific", "Mediterranean", "Dominica"]


def read(paths):
    """Groups of calls: (sea, place, date) and an array of gaps in ms, calls by position."""
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b, c = (pd.read_csv(p, low_memory=False) for p in paths[:3])
    a = a[a.date.str.len() == 10].assign(sea=SEAS[0], place=a["loc"], clan=a.clan_name, kind=a.coda_type, n=a.nclicks, day=a.date)
    b = b[b.codacontam == "clean"].assign(sea=SEAS[1], place=b["loc"], clan=b.dialectname, kind=b.codatype, n=b.nclicks, day=b.date)
    c = c.assign(sea=SEAS[2], place="DOM", clan=c.Clan, kind=c.CodaType, n=c.nClicks, day=c.Date.str.replace("-", "/"))
    c = c[~c.kind.astype(str).str.contains("NOISE|i$")]
    out = []
    for d in (a, b, c):
        d = d[d.n.between(5, 10)]
        for (sea, place, day, _clan, _kind, n), g in d.groupby(["sea", "place", "day", "clan", "kind", "n"], dropna=False):
            x = 1000 * g[[f"ICI{k}" for k in range(1, int(n))]].to_numpy(float)
            x = x[np.isfinite(x).all(1) & (x > 0).all(1)]
            if len(x):
                x = x[(np.abs(x / np.median(x, 0) - 1) <= .5).all(1)]
            if len(x) >= 8 and (x.std(0) > 0).all():
                out.append(((sea, place, day), x))
    return out


def order(x, rank=False):
    """Mean correlation of neighboring gaps minus that of gaps two apart."""
    c = np.corrcoef((scipy.stats.rankdata(x, axis=0) if rank else x).T)
    return np.diag(c, 1).mean() - np.diag(c, 2).mean()


def scatter(groups, d):
    """Scatter of single clicks in ms that would give each date its D. Negative squares count as such."""
    top = size = 0
    for key, x in groups:
        s = x.std(0, ddof=1)
        top += len(x) * -d[key] * np.mean(s[1:] * s[:-1])
        size += len(x)
    return np.sign(top) * np.sqrt(abs(top / size))


def by_date(groups, rank=False):
    top, size = collections.Counter(), collections.Counter()
    for key, x in groups:
        top[key] += len(x) * order(x, rank)
        size[key] += len(x)
    return {k: top[k] / size[k] for k in top}


def flip(v, rng, k=20000):
    v = np.asarray(v)
    null = np.abs(rng.choice([-1, 1], (k, len(v))) @ v)
    return (1 + np.sum(null >= abs(v.sum()) - 1e-15)) / (k + 1)


def planted(groups):
    rng = np.random.default_rng(1)
    pacific = [g for g in groups if g[0][0] == SEAS[0]]
    for ms in (0, 1, 2, 3, 5, 8):
        hits, size = [], []
        for _ in range(200):
            fake = []
            for key, x in pacific:
                mean, spread = x.mean(0), x.std(0)
                z = rng.permuted((x - mean) / spread, axis=1) * spread + mean
                click = rng.normal(0, ms, (len(x), x.shape[1] + 1))
                fake.append((key, z + np.diff(click, axis=1)))
            v = list(by_date(fake).values())
            size.append(np.mean(v))
            hits.append(flip(v, rng, 1000) < .05)
        print(f"clicks moved by {ms} ms  found in {np.mean(hits):.3f} of sets  mean D {np.mean(size):+.4f}", flush=True)


def report(name, groups, rng, rank=False):
    d = by_date(groups, rank)
    v = np.array(list(d.values()))
    half = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
    print(f"{name:34} D {v.mean():+.4f} ({v.mean() - half:+.4f} to {v.mean() + half:+.4f})  p {flip(v, rng):.4f}  dates {len(v)}"
          f"  below 0 {np.sum(v < 0)}  groups {len(groups)}  calls {sum(len(x) for _, x in groups)}"
          + ("" if rank else f"  click scatter {scatter(groups, d):+.1f} ms"))
    return v.mean()


def rows(groups):
    """Target gap, mean of earlier gaps, last gap minus the mean before it, in SD of their position."""
    out = []
    for key, x in groups:
        z = (x - x.mean(0)) / x.std(0, ddof=1)
        for k in range(2, z.shape[1]):
            out.append(np.c_[z[:, k], z[:, :k].mean(1), z[:, k - 1] - z[:, :k - 1].mean(1), np.full(len(z), hash(key) % 2 ** 40)])
    return np.concatenate(out)


def marking(path):
    """Marking error of one click from calls marked on two tags of one date, paired by clock and click count."""
    d = pd.read_csv(path)
    d = d[d.nClicks.between(3, 40)]
    gaps, best = [f"ICI{k}" for k in range(1, 40)], []
    for _, g in d.groupby(d.Tag.str[:-1]):
        tags = sorted(g.Tag.unique())
        for i, first in enumerate(tags):
            for second in tags[i + 1:]:
                a, b = g[g.Tag == first], g[g.Tag == second]
                lag = a.TsTo.values[:, None] - b.TsTo.values[None]
                close = np.array([[p == q and np.abs(u - v).max() < .002 for q, v in zip(b.nClicks, b[gaps].fillna(0).values)]
                                  for p, u in zip(a.nClicks, a[gaps].fillna(0).values)])
                if close.sum() < 5:
                    continue
                clock = np.median(lag[close])
                for r, s in zip(*np.nonzero((np.abs(lag - clock) < .3) & (a.nClicks.values[:, None] == b.nClicks.values[None]))):
                    n = int(a.nClicks.values[r]) - 1
                    best.append(1000 * (a[gaps].values[r, :n] - b[gaps].values[s, :n]))
    v = np.concatenate(best)
    print(f"marked on two tags: {len(best)} calls, {len(v)} gaps, exactly equal {np.mean(np.abs(v) < 1e-6):.3f}")
    print(f"  error of one click {np.sqrt(np.mean(v ** 2)) / 2:.2f} ms, from the middle 95% {np.sqrt(np.mean(v[np.abs(v) <= np.quantile(np.abs(v), .95)] ** 2)) / 2:.2f} ms")


def real(groups, twice):
    rng = np.random.default_rng(2)
    part = {s: [g for g in groups if g[0][0] == s] for s in SEAS}
    for s in SEAS:
        report(s, part[s], rng)
    big = collections.Counter(k[1] for k in {g[0] for g in part[SEAS[0]]}).most_common(1)[0][0]
    report(f"Pacific without {big}", [g for g in part[SEAS[0]] if g[0][1] != big], rng)
    for s in SEAS:
        report(s + ", ranks", part[s], rng, True)
    fit = rows(part[SEAS[0]])
    low = np.linalg.lstsq(fit[:, 1:2], fit[:, 0], rcond=None)[0]
    high = np.linalg.lstsq(fit[:, 1:3], fit[:, 0], rcond=None)[0]
    print(f"forecast fitted in the Pacific: mean {low[0]:.3f}, or mean {high[0]:.3f} and last gap {high[1]:+.3f}")
    for s in SEAS:
        r = rows(part[s])
        date = pd.factorize(r[:, 3])[0]
        a, b = ((r[:, 0] - r[:, 1:1 + len(c)] @ c) ** 2 for c in (low, high))
        a, b = (np.bincount(date, e) / np.bincount(date) for e in (a, b))
        print(f"  {s:14} squared error {a.mean():.6f} to {b.mean():.6f}, {100 * (b.mean() / a.mean() - 1):+.2f}%, lower on {np.sum(b < a)} of {len(a)} dates")
    marking(twice)


if __name__ == "__main__":
    found = read(sys.argv[1:5])
    planted(found) if "--planted" in sys.argv else real(found, sys.argv[4])
