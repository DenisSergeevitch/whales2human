"""Forecast a 10 m rise while already hearing marked nonwearer codas."""
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from itertools import accumulate
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from numpy.lib.stride_tricks import sliding_window_view

FILES = {
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
    "dswp-2014-2016-retagged-maor-2025.csv":
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "sperm-whale-dialogues.csv":
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
S = 10**9


class Call(NamedTuple):
    row: int
    times: tuple
    role: int
    ipi: float


def calls(path, tag):
    retag = path.name.startswith("dswp")
    with path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            name = r["Tag"] if retag else r["REC"][:6]
            if name[2:5] != tag[:3]:
                continue
            # There is only one annotation stream per date in this subset.
            assert name == "sw"+tag, (tag, name)
            n = int(float(r["nClicks"]))
            if retag and (n > 41 or any(float(r[f"ICI{k}"]) <= 0 for k in range(1, n))):
                print("incomplete S19A", tag, i)
                continue
            vals = [r["TsTo"]]+[r[f"ICI{k}"] for k in range(1, n)]
            times = tuple(accumulate(round(Decimal(x)*S) for x in vals))
            role = int(r["Whale"])
            ipi = np.nan
            if retag:
                assert (float(r["Focal"]) == 1) == (role == 1)
                pulses = [float(r[f"IPI{k}"]) for k in range(1, min(n, 40)+1)
                          if r[f"IPI{k}"] and float(r[f"IPI{k}"]) > 0]
                if len(pulses) >= 3:
                    ipi = float(np.median(pulses[:3]))
            yield Call(i, times, role, ipi)


def motion(file, tag):
    m = loadmat(file, variable_names=["fs", "p", "pitch"], squeeze_me=True)
    hz = float(m["fs"])
    assert hz in (10, 12.5)
    def smooth(a):
        return np.r_[np.full(4, np.nan), np.median(sliding_window_view(a, 5), axis=1)]
    d, p = smooth(m["p"]), smooth(np.rad2deg(m["pitch"]))
    end = np.flatnonzero(d > 10)[-1]+1 if d[-1] <= 10 else len(d)
    if tag == "061b":
        end = min(end, 268000)
    grid = np.arange(0, len(d), int(10*hz))
    count = Counter(grid=len(grid))
    idx = grid[(grid >= 30*hz+4) & (grid+60*hz < end)]
    count["coverage"] = len(grid)-len(idx)
    i = idx[d[idx] >= 50]
    count["shallow or missing"] = len(idx)-len(i)
    t = (i/hz).astype(int)
    step = int(10*hz)
    speed = (d[i]-d[i-3*step])/30
    v = (d[i]-d[i-step])/10
    x = np.column_stack((d[i], v, speed, p[i], p[i]-p[i-step]))
    window = i[:, None]+np.arange(1, 6*step+1)
    lo = d[window].min(1)
    # Never fill a missing prediction or target with a zero.
    assert np.isfinite(x).all() and np.isfinite(lo).all()
    return t, x, lo <= d[i]-10, count


def prior(t, series, who, width=30, lag=0):
    ends = np.sort([r.times[-1] for r in series if (r.role != 1) == who])
    stop = (t-lag)*S
    return np.searchsorted(ends, stop, "right")-np.searchsorted(ends, stop-width*S, "right")


def forecast(t, x, y, i):
    available = np.flatnonzero(t <= t[i]-180)
    order = np.argsort(((x[available]-x[i])**2).sum(axis=1), kind="stable")
    keep = []
    for j in available[order]:
        if all(abs(t[j]-t[k]) >= 60 for k in keep):
            keep.append(j)
            if len(keep) == 12:
                break
    return keep, int(y[keep].sum())


def collision(marked, series, sec):
    for a in marked:
        for b in series:
            if a.row != b.row and b.times[0] <= sec*S and b.times[-1] >= a.times[0]-2000000:
                if any(abs(u-v) <= 2000000 for u in a.times for v in b.times if v <= sec*S):
                    return True
    return False


class Case(NamedTuple):
    sec: int
    run: int
    rising: bool
    conflict: bool
    motion: float
    context: float
    change: int
    guard: int
    y: bool


def select(t, x, y, count, series, verbose):
    b = prior(t, series, False)
    a = prior(t, series, True)
    delta = 2*prior(t, series, True, 15)-a
    guard = 2*prior(t, series, True, 15, 1)-prior(t, series, True, lag=1)
    state = np.column_stack((x, b, a))/[100, .3, .3, 15, 15, 3, 5]
    last, run = -100, 0
    used = set()
    rows = []
    for i, sec in enumerate(t):
        if not -.1 <= x[i, 2] <= .3:
            count["moving"] += 1
            continue
        if not a[i]:
            count["no recent A"] += 1
            continue
        marked = [r for r in series if r.role != 1 and (sec-30)*S < r.times[-1] <= sec*S]
        assert len(marked) == a[i]
        probs = []
        for model in (state[:, :5], state):
            chosen, hits = forecast(t, model, y, i)
            if len(chosen) < 4:
                break
            probs.append((hits+1)/(len(chosen)+2))
        if len(probs) != 2:
            count["few controls"] += 1
            continue
        if sec-last > 10:
            run += 1
        last = sec
        used.update(marked)
        r = Case(sec, run, x[i, 1] < 0, collision(marked, series, sec),
                 *probs, delta[i], guard[i], bool(y[i]))
        rows.append(r)
        if verbose:
            print("trial", sec, run, int(y[i]), a[i], b[i], delta[i], guard[i],
                  int(r.conflict), *np.round(x[i], 4), *np.round(probs, 7))
    print("counts", dict(count), "trials", len(rows), "distinct incoming", len(used))
    return rows, used


def scores(rows, label, full=False):
    if not rows:
        print(label, "no trials")
        return
    t, run, _, _, m, b, delta, guard, y = map(np.array, zip(*rows))
    cue = delta >= 2
    pred = [m, b, m+.15*cue, b+.15*cue, b+.15, b+.15*(delta <= -2), b+.15*(guard >= 2)]
    err = np.mean((np.minimum(1, pred)-y)**2, axis=1)
    print(label, "n, cues, cued rises, other rises", len(rows), cue.sum(),
          (cue & y).sum(), (~cue & y).sum(), "errors", err.round(7))
    if full:
        rng = np.random.default_rng(370)
        draws = np.zeros(9999)
        for k in np.unique(run):
            ix = run == k
            n = ix.sum()
            flags = cue[ix][(np.arange(n)-rng.integers(n, size=(len(draws), 1))) % n]
            draws += ((np.minimum(1, b[ix]+.15*flags)-y[ix])**2).sum(1)
            print("run, start, end, size, cues, rises", k, t[ix][0], t[ix][-1], n,
                  cue[ix].sum(), y[ix].sum(), "omitting it")
            scores([r for r in rows if r.run != k], "omit")
        print("rotated error, lower tail", draws.mean()/len(rows),
              (1+(draws <= err[3]*len(rows)+1e-12).sum())/10000)


def audit(used, other, start):
    ref = [r.ipi for r in other if r.role == 1 and r.times[-1] <= start*S and np.isfinite(r.ipi)]
    values = []
    flags = Counter()
    for r in used:
        matches = [q for q in other if abs(q.times[0]-r.times[0]) <= 1000000
                   and len(q.times) == len(r.times)]
        flags["matches "+str(len(matches))] += 1
        if len(matches) == 1:
            q = matches[0]
            flags["same local role"] += int(q.role == r.role)
            if np.isfinite(q.ipi):
                values.append(q.ipi)
    print("source check", dict(flags), "prior B with IPI", len(ref), "incoming", len(values))
    if values and ref:
        mid = np.median(ref)
        print("B median, MAD", mid, np.median(abs(np.array(ref)-mid)),
              "A quartiles", np.percentile(values, [25, 50, 75]), "within .1 of B",
              sum(abs(x-mid) <= .1 for x in values))


def main(root):
    for name, digest in FILES.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check release of {name}")
    for name in FILES:
        if not name.endswith(".mat"):
            continue
        tag = name[5:9]
        print("tag", tag)
        other = list(calls(root/"dswp-2014-2016-retagged-maor-2025.csv", tag))
        series = other if tag == "103a" else list(calls(root/"sperm-whale-dialogues.csv", tag))
        t, x, y, counts = motion(root/name, tag)
        rows, used = select(t, x, y, counts, series, True)
        scores(rows, "primary", True)
        if rows:
            scores([r for r in rows if not r.rising], "flat")
            scores([r for r in rows if not r.conflict], "clean")
            thinned = []
            for r in rows:
                if not thinned or r.sec >= thinned[-1].sec+60:
                    thinned.append(r)
            scores(thinned, "thinned")
            if tag != "103a":
                audit(used, other, rows[0].sec)
                scores(select(t, x, y, Counter(), other, False)[0], "retag")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
