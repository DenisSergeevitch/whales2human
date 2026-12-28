"""Second program, no shared code: events instead of seconds. recount.py S06 clall.txt retag.csv

Events of a caller: it falls silent for 60 s or more after at least 60 clicks in two minutes; it begins after 120 s of silence; a
coda is listed on its tag, first of a bout. At each event, for each companion with a sound compass: the angle between its course of
the minute before and the three minutes after, and how much nearer it comes to the caller's course. Compared with the same
numbers of the same pair at other times of the listener's record, 10 minutes or more away, when both are as deep as at the event
(both below 200 m or not). Chance: one random shift of the caller's record for each date."""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat

START = {"119a": 0, "119b": 1870.17, "061b": 0, "061c": 3833.84, "078a": 0, "078b": 1224.22, "078c": 2466.84, "090a": 0, "090b": 1449.72, "091a": 0, "091b": 2011.47, "133a": 0, "133b": 109.28}
click = pd.read_csv(sys.argv[2], sep=" ", usecols=["sss", "tag"])
coda = pd.read_csv(sys.argv[3], usecols=["Tag", "TsTo"], encoding="utf-8-sig")
late = lambda k, s: s + START[k] + (11.23 * (s > 6432) if k == "091a" else 0)
V, Z, E = {}, {}, {}
for k in START:
    m = loadmat(glob.glob(f"{sys.argv[1]}/*{k}prh*.mat")[0], variable_names=["pitch", "head", "fs", "p"])
    f, p = float(m["fs"].item()), m["p"].ravel()
    n = 16346 if k == "078c" else int(len(p) / f) - 1
    i = (np.arange(n) * f).astype(int)
    T = np.round(late(k, np.arange(n))).astype(int)
    v, z = np.full(30000, np.nan + 0j), np.full(30000, np.nan)
    ok = T < 30000
    v[T[ok]] = (np.cos(m["pitch"].ravel()[i]) * np.exp(1j * m["head"].ravel()[i]))[ok]
    z[T[ok]] = p[i][ok]
    V[k], Z[k] = v, z
    c = np.sort(late(k, click[click.tag.str.endswith(k)].sss.to_numpy()))
    ev = {}
    if len(c) > 100:
        g = np.diff(np.r_[c, np.inf])
        many = np.arange(len(c)) - np.searchsorted(c, c - 120) >= 60
        ev["falls silent"] = c[(g >= 60) & many] + 60
        ev["begins"] = c[np.r_[False, np.diff(c) >= 120]] + 30
    q = np.sort(late(k, coda[coda.Tag == "sw" + k].TsTo.to_numpy(float)))
    if len(q):
        ev["coda"] = q[np.r_[True, np.diff(q) > 60]] + 5
    E[k] = ev


def mean(v, a, b):
    x = v[a:b]
    return np.nanmean(x) if len(x) and np.isfinite(x.real).mean() > .8 else np.nan


def at(l, c, tl, tc):
    """turn of the listener, and approach to the caller's course, listener's second tl and caller's second tc"""
    if min(tl, tc) < 60 or max(tl, tc) > 29800:
        return np.nan, np.nan, 0
    x, y, a = mean(V[l], tl - 60, tl), mean(V[l], tl, tl + 180), mean(V[c], tc - 60, tc)
    g = lambda p, q: np.degrees(abs(np.angle(p * np.conj(q))))
    return g(x, y), g(x, a) - g(y, a), int(Z[l][tl] > 200) + 2 * int(Z[c][tc] > 200)


pairs = [(l, c) for l in START for c in START if l != c and l[:3] == c[:3] and l not in ("119b", "133b")]
rng = np.random.default_rng(12)
for name in ("falls silent", "begins", "coda"):
    real, sea, ns, days = [], [[] for _ in range(300)], 0, {}
    shift = {d: rng.choice([-1, 1], 300) * rng.integers(600, 2401, 300) for d in sorted({k[:3] for k in START})}
    for l, c in pairs:
        for t in E[c].get(name, []):
            t = int(t)
            x = at(l, c, t, t)
            if np.isfinite(x[0]) and (np.isfinite(x[1]) and c not in ("119b", "133b")):
                real.append(x[:2]); days.setdefault(l[:3], []).append(x[1])
                for s in range(300):
                    y = at(l, c, t + shift[l[:3]][s], t)
                    if np.isfinite(y[0]) and np.isfinite(y[1]) and y[2] == x[2]:
                        sea[s].append(y[:2])
    real, m = np.mean(real, 0), np.array([np.mean(s, 0) for s in sea if len(s) >= 5])
    n = sum(map(len, days.values()))
    print(f"caller {name}: {n} events; listener turns {real[0]:.0f} degrees (at other times {m[:, 0].mean():.0f}, p {(1 + (abs(m[:, 0] - m[:, 0].mean()) >= abs(real[0] - m[:, 0].mean())).sum()) / (len(m) + 1):.3f}); comes {real[1]:+.1f} nearer to the caller's course (at other times {m[:, 1].mean():+.1f}, p {(1 + (abs(m[:, 1] - m[:, 1].mean()) >= abs(real[1] - m[:, 1].mean())).sum()) / (len(m) + 1):.3f}); by date " + ", ".join(f"{d} {np.mean(v):+.0f} ({len(v)})" for d, v in sorted(days.items())))
