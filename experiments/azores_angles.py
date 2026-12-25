"""Azores 2010. Check wearer clocks before forecasting a break in diving."""
from collections import Counter
import hashlib
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from pypdf import PdfReader


class Panel(NamedTuple):
    tag: str
    x: int
    top: int
    bottom: int
    scale: int
    zero: int
    end: int
    minutes: int


PANELS = [
    Panel("211b", 88, 33, 193, 222, 12, 791, 884),
    Panel("222a", 797, 33, 198, 483, 99, 474, 374),
    Panel("222b", 88, 262, 422, 200, 186, 790, 908),
    Panel("226a", 797, 262, 426, 168, 273, 1055, 1023),
    Panel("228a", 88, 490, 650, 150, 360, 1265, 1193),
]
# The archive stamps a download date on the cover. Pin the JPEG bytes
# and the RGB stream of the second plot instead of the PDF wrapper.
HASHES = ("83556d9418abdf0b3c5431d445e738b218ee4833469c8e45480ccfa697406d1b",
          "6642aafbd6070d6ba641d4c9b9f2a85f0f06226e60dcb31a075d8613c9c626a1")
STEP = 60 / 52.8


def load(path):
    images = sorted(PdfReader(path).pages[5].images, key=lambda x: -x.image.height)
    for k, expected in zip(images, HASHES, strict=True):
        if hashlib.sha256(k.indirect_reference.get_object().get_data()).hexdigest() != expected:
            raise ValueError("Check SDU version")
    a, d = (np.asarray(k.image.convert("RGB"), int) for k in images)
    assert a.shape == (733, 1403, 3) and d.shape == (677, 1403, 3)
    return a, d


def groups(columns, gap):
    if len(columns):
        yield from np.split(columns, np.flatnonzero(np.diff(columns) > gap+1)+1)


def centers(mask, count, x0, step):
    cols = np.flatnonzero(mask.sum(axis=0) >= count)
    return np.array([((g[0]+g[-1])/2-x0)*step for g in groups(cols, 2)])


def orange(image):
    r, g, b = image.transpose(2, 0, 1)
    return (r-b > 100) & (r-g > 45)


def wearer(a, d, p):
    s = orange(a[p.top:p.bottom+1])
    s[:, :p.x] = False
    s[:, p.x+601:] = False
    y = orange(d[p.zero-5:p.zero+81])
    y[:, :104] = False
    y[:, p.end:] = False
    return centers(s, 3, p.x, 60/p.scale), centers(y, 3, 104, STEP)


def match(u, v):
    # Earliest compatible partner, consuming each cluster at most once.
    i = j = 0
    delta = []
    while i < len(u) and j < len(v):
        if u[i] < v[j]-10:
            i += 1
        elif v[j] < u[i]-10:
            j += 1
        else:
            delta.append(round(float(u[i]-v[j]), 2))
            i += 1
            j += 1
    return delta


def clock(a, d):
    total = np.zeros(5, int)
    keep = []
    for p in PANELS:
        u, v = wearer(a, d, p)
        trials = [match(times, v) for times in (u, u*5-30, u*5+30, u*5)]
        counts = [len(u), *map(len, trials)]
        total += counts
        print(p.tag, "orange figures 1, 2", len(u), len(v),
              "literal, early, late, x5", *counts[1:], "differences", trials[-1])
        if len(u) and 2*counts[-1] >= len(u):
            keep.append(p)
    n = total[0]
    print("totals", total.tolist(), "per tag pass", [p.tag for p in keep])
    if total[-1] < .7*n or total[-1]-max(total[1:-1]) < .2*n:
        raise ValueError("No pooled clock")
    return keep


def incoming(a, p):
    s = np.max(a[p.top+6:p.bottom-5], axis=2) < 130
    s[:, :p.x+6] = False
    s[:, p.x+595:] = False
    # The short tick can extend into the crop on the right-hand panels.
    mid = int(round((p.bottom-p.top)/2))-6
    s[mid-2:mid+3, :p.x+8] = False
    return centers(s, 1, p.x, 300/p.scale)


def depths(d, p):
    z = np.full(d.shape[1], np.nan)
    ink = np.min(d[p.zero-2:p.zero+75], axis=2) < 190
    for x in range(110, p.end-5):
        row = np.flatnonzero(ink[:, x])
        if len(row):
            z[x] = (np.median(row)-2)*500/31
    return z


class Decision(NamedTuple):
    tag: str
    x: int
    issue: float
    depth: float
    deep: float
    own: bool
    cue: bool
    delay: bool


def select(p, z, own, other, counts, horizon=26, shift=0, guard=6):
    stop = min(p.minutes, 600*300/p.scale)
    for run in groups(np.flatnonzero(z >= 500), 0):
        left, right = run[0], run[-1]
        issue, last = right+13, right+horizon
        if len(run) < 10:
            counts["brief"] += 1
        elif not np.isfinite(z[left-1]) or not np.isfinite(z[right+1]):
            counts["crossing"] += 1
        elif ((last-104)*STEP > stop or (p.tag == "226a" and last > 1005)
              or not np.isfinite(z[right+1:last+1]).all()):
            counts["coverage"] += 1
        elif np.any(z[right+1:issue+1] >= 500):
            counts["returned"] += 1
        elif z[issue] >= 300:
            counts["descending"] += 1
        else:
            t = (issue-104)*STEP
            def marked(m):
                return bool(np.any((m >= t-36) & (m <= t-guard)))
            counts["scored"] += 1
            yield Decision(p.tag, int(issue), float(t), float(z[issue]),
                           len(run)*STEP, marked(own), marked(other+shift),
                           bool(np.all(z[issue+1:last+1] < 500)))


def analyze(rows, verbose=False):
    if not rows:
        print("no cases")
        return
    dates = np.array([r.tag[:3] for r in rows])
    tags = np.array([r.tag for r in rows])
    days = np.unique(dates)
    motion = np.array([(.2 if r.depth < 100 else .1)+.15*(r.deep >= 40) for r in rows])
    s = motion+.15*np.array([r.own for r in rows])
    f = np.array([r.cue for r in rows])
    y = np.array([r.delay for r in rows])
    errors = (np.array([motion, s, s+.20*f, s+.20])-y)**2
    table = []
    for day in days:
        ix = dates == day
        table.append(errors[:, ix].mean(axis=1))
        if verbose:
            print("date, n, cues, delayed if cue, delayed otherwise, errors",
                  day, ix.sum(), f[ix].sum(), (y[ix] & f[ix]).sum(),
                  (y[ix] & ~f[ix]).sum(), np.round(table[-1], 6))
    avg = np.mean(table, axis=0)
    print("trials, cues, delays, cued delays", len(y), f.sum(), y.sum(), sum(y & f),
          "motion shared cue always", np.round(avg, 6))
    if verbose:
        g = np.array(table)[:, 1]-np.array(table)[:, 2]
        print("omit date gains", np.round((g.sum()-g)/(len(g)-1), 6))
        rng = np.random.default_rng(365)
        rot = np.empty((999, len(y)))
        for tag in np.unique(tags):
            mask = tags == tag
            n = mask.sum()
            rot[:, mask] = f[mask][(np.arange(n)-rng.integers(n, size=(999, 1))) % n]
        err = (s+.20*rot-y)**2
        scores = np.mean([err[:, dates == d].mean(1) for d in days], axis=0)
        print("shift mean, lower tail", scores.mean(),
              (1+(scores <= avg[2]+1e-12).sum())/1000)


def run(angles, profiles, selected):
    inputs = []
    for p in selected:
        other = incoming(angles, p)
        own = wearer(angles, profiles, p)[0]*5
        inputs.append((p, depths(profiles, p), own, other))
        print("incoming midpoints, pixels", p.tag, np.round(p.x+other*p.scale/300, 1))
    for options in ({}, {"shift": -5}, {"shift": 5}, {"guard": 10},
                    {"horizon": 22}, {"horizon": 31}):
        rows = []
        print("settings", options)
        for data in inputs:
            counts = Counter()
            rows.extend(select(*data, counts, **options))
            if not options:
                print(data[0].tag, dict(counts))
        if not options:
            for r in rows:
                print("trial", r.tag, r.x, round(r.issue, 2), round(r.depth, 2),
                      round(r.deep, 2), int(r.own), int(r.cue), int(r.delay))
        analyze(rows, not options)
        if not options:
            print("under 100 m")
            analyze([r for r in rows if r.depth < 100])


if __name__ == "__main__":
    angles, profiles = load(Path(sys.argv[1]))
    run(angles, profiles, clock(angles, profiles))
