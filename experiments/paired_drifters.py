"""Time a detected return on one stereo path. Seek both histories on another buoy."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np

from .drift_stereo import Pulse, R, WAIT, tracks, regular, separate
from .drifter_audio import catalog
from .drifter_pairs import markers, start, select, hits


def read(folder, file):
    with (folder/(file+'.txt')).open() as fp:
        length = int(next(fp))
        pulses = [Pulse(int(i), float(lag), float(c), float(w))
                  for i, lag, c, w in map(str.split, fp)]
    seq = list(tracks(pulses, Counter()))
    return length, seq, [h for h in seq if regular(h)]


def stamps(h):
    return np.array([q.i for q in h])


def matches(hist, templates, shift, warp=False):
    if not len(templates):
        return []
    delta = templates-stamps(hist)+shift
    if warp:
        delta[:, 2] -= round(.070*R)
    return np.flatnonzero((np.abs(delta).max(1) <= 12*R) & (np.ptp(delta, 1) <= .012*R))


def evaluate(a, b, hit):
    steps = np.diff(stamps(b))
    h, recent = np.median(steps), steps[-1]
    prior = np.diff(stamps(a)[:-1])
    own = (h+recent)/2
    shared = own+(prior[-1]-prior.mean())/4
    age = b[-1].i+round(.8*h)-a[-1].i
    warn, early = age < h/4, age >= .75*h
    obs = hit.i-b[-1].i
    update = .02*R
    forecasts = np.array([h, recent, own, shared, shared+update*warn, shared-update*warn,
                          shared+update, shared+update*early])
    return int(warn), np.abs(forecasts-obs)*1000/R


def trials(name, data, overlaps, count):
    size, seq, candidates = data[name]
    remote = {f: np.array([stamps(h) for h in data[f][2]]) for f, *_ in overlaps}

    @lru_cache(maxsize=None)
    def verify(f, h, fake):
        loc = matches(h, remote[f], (start(f)-start(name))*R, fake)
        return data[f][2][loc[0]] if len(loc) == 1 else None

    for j, b in enumerate(seq):
        if not regular(b):
            continue
        count['regular'] += 1
        z = b[-1]
        views = [(f, lo, hi) for f, lo, hi in overlaps if lo <= b[0].i and z.i+1.52*R <= hi]
        if not views:
            count['outside'] += 1
            continue
        f = views[0][0]
        for fake in (False, True):
            if verify(f, b, fake):
                count['distorted' if fake else 'witnessed'] += 1
        h = np.median(np.diff(stamps(b)))
        cutoff = z.i+round(.8*h)
        after = next((q for q in seq[j+1:] if q[-1].i-z.i <= 1.5*R and
                      abs(q[-1].lag-z.lag) <= 16), None)
        if after and after[-1].i <= cutoff:
            count['returned'] += 1
            continue
        eligible = [a for a in candidates if cutoff-h < a[-1].i <= cutoff and separate(a, b)]
        if not eligible:
            count['no A'] += 1
            continue
        a = eligible[-1]
        views = [v for v in views if a[0].i >= v[1]]
        if not views:
            count['A outside'] += 1
            continue
        f = views[0][0]
        flags = []
        for fake in (False, True):
            p, q = verify(f, a, fake), verify(f, b, fake)
            flags.append(int(bool(p and q and separate(p, q))))
        if after is None:
            count['missing'] += 1
        elif after[-1].i <= cutoff+WAIT:
            count['in progress'] += 1
        elif len(after) < 2 or after[-2] != z:
            count['competing'] += 1
        elif after[-1].corr*z.corr <= 0:
            count['polarity'] += 1
        else:
            count['scored'] += 1
            warn, loss = evaluate(a, b, after[-1])
            print("trial", name, f, *flags, warn,
                  *(f"{v.i}:{v.lag:.6f}" for v in a+b+(after[-1],)))
            yield name, flags[0], warn, loss


def report(rows, primary):
    if primary:
        rows = [r for r in rows if r[1]]
    print("verified" if primary else "single", "cases", len(rows), "warn", sum(r[2] for r in rows))
    if not rows:
        return
    loss = np.stack([r[-1] for r in rows])
    print("errors", loss.mean(0).round(5))
    rng = np.random.default_rng(410)
    rotated = np.zeros(999)
    for f in sorted(set(r[0] for r in rows)):
        indices = [i for i, r in enumerate(rows) if r[0] == f]
        w = np.array([rows[i][2] for i in indices])
        for k, shift in enumerate(rng.integers(len(w), size=999)):
            rotated[k] += ((loss[indices, 3]-loss[indices, 6])*np.roll(w, shift)).sum()
        keep = [r[-1][3]-r[-1][4] for r in rows if r[0] != f]
        print("file", f, len(indices), sum(w), loss[indices].mean(0).round(4),
              "omit gain", round(np.mean(keep), 5) if keep else "-")
    gain = (loss[:, 3]-loss[:, 4]).sum()
    print("rotation tail", (1+sum(rotated >= gain-1e-8))/1000)


def study(folder, times, later):
    sites = {n: d for d, n, _, _ in catalog() if ('160928' in n) == later}
    data = {n: read(folder, n) for n in sites}
    overlaps = defaultdict(list)
    for x, y in select([(d, n) for n, d in sites.items()], times):
        lo = max(start(x), start(y))*R
        hi = min(start(f)*R+min(120*R, data[f][0]) for f in (x, y))
        print("pair", x, y, (hi-lo)/R, *(hits(times[sites[f]], lo/R, hi/R) for f in (x, y)))
        for f, g in [(x, y), (y, x)]:
            overlaps[f].append((g, lo-start(f)*R, hi-start(f)*R))
    rows, counts = [], Counter()
    for name in sorted(sites):
        views = sorted(overlaps[name], key=lambda v: (v[1]-v[2], sites[v[0]], v[0]))
        local = Counter()
        rows.extend(trials(name, data, views, local))
        counts.update(local)
        print("histories", name, dict(local))
    print("totals", dict(counts))
    report(rows, True)
    report(rows, False)


if __name__ == '__main__':
    study(Path(sys.argv[1]), markers(Path(sys.argv[2])), '--later' in sys.argv)
