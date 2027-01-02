"""Independent reconstruction from S19A. No imports from the two scorers."""

import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

VIEWS = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 134a'.split()
T = 10**18
MS = T//1000
N = 64


def ticks(s):
    t = Decimal(s)*T
    assert int(t) == t
    return int(t)


def marks(folder):
    raw = (folder/'retagged.csv').read_bytes()
    assert sha256(raw).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    tags = defaultdict(list)
    for line, r in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines()), 2):
        n = int(float(r['nClicks']))
        if n < 3:
            continue
        gaps = [ticks(r['ICI%d' % i]) for i in range(1, min(41, n))]
        if min(gaps) <= 0:
            continue
        clicks = [ticks(r['TsTo'])]
        for gap in gaps:
            clicks.append(clicks[-1]+gap)
        tag = r['Tag'].strip()[2:]
        who = int(r['Whale'])
        assert (who == 1) == (r['Focal'] == '1.0')
        tags[tag].append((clicks[0], line, who, r['REC'].strip(), gaps, clicks))
    bad = set()
    for x in sorted(tags):
        for y in sorted(tags):
            if x >= y or x[:3] != y[:3]:
                continue
            pairs = [(a, b, b[0]-a[0]) for a in tags[x] for b in tags[y] if len(a[4]) == len(b[4])
                     and all(abs(i-j) <= 2*MS for i, j in zip(a[4], b[4]))]
            if not pairs:
                continue
            top, count = Counter(round(d/T) for _, _, d in pairs).most_common(1)[0]
            for a, b, d in pairs:
                if a[2] == b[2] == 1 and (count < 5 or 2*abs(d-top*T) <= 3*T):
                    bad.update([a[1], b[1]])
    by_rec = defaultdict(list)
    for tag in VIEWS:
        for row in tags[tag]:
            by_rec[tag, row[3]].append(row)
    return bad, by_rec


def copied(c, w, now):
    x, y = [[t for t in mark[5] if t <= now] for mark in (c, w)]
    shared = sum(min(abs(i-j) for j in y) <= 2*MS for i in x)
    common = len(x) == len(y) >= 3 and all(abs(i-j) <= 2*MS for i, j in
                                          zip(c[4][:len(x)-1], w[4]))
    return shared >= 2 or common


def choices(folder):
    bad, groups = marks(folder)
    history, cases = [], []
    for (tag, _), group in groups.items():
        rows = sorted(group)
        past = {}
        for i, w in enumerate(rows):
            t, line, who = w[:3]
            others = [r for r in rows if r[2] != who]
            prev = (t-past[who][0])/T if who in past else None
            past[who] = (t, prev)
            if line not in bad and all(abs(r[0]-t) > T for r in others):
                nxt = next((r[0] for r in rows[i+1:] if r[2] == who), None)
                seen = nxt is not None and nxt-t < 30*T
                span = ((nxt if nxt is not None else rows[-1][0])-t)/T
                history.append((tag, who == 1, prev, min(30., span), seen))
            if (line in bad or who != 1 or any(abs(r[0]-t) < 10*MS for r in others)
                    or not any(10*MS <= t-r[0] <= 15*T for r in others)):
                continue
            now = t+T
            incoming = [r for r in others if 10*MS <= r[0]-t <= T]
            real = [r for r in incoming if not copied(r, w, now)]
            if incoming and not real:
                continue
            runners = {}
            for m in rows:
                if m[0] > now:
                    break
                age = (now-m[0])/T
                prior = runners.get(m[2])
                gap = (m[0]-prior[0])/T if prior else None
                runners[m[2]] = (m[0], age, gap)
            active = {v: (a, g) for v, (_, a, g) in runners.items() if a <= 30}
            nxt = next((r for r in rows if now < r[0] <= now+15*T), None)
            y = int(nxt[2] != 1) if nxt else None
            wait = (nxt[0]-now)/T if nxt else min(15., max(0, rows[-1][0]-now)/T)
            fresh = bool(nxt and nxt[2] not in active)
            cases.append((tag, line, bool(real), active, wait, y, fresh))
    return history, cases


def train(tag, history, cases):
    def learn(rows, base=None):
        intervals = np.array([r[3] for r in rows])
        events = np.array([r[4] for r in rows], dtype=bool)
        times = np.arange(120)[:, None]/4
        inside = (intervals >= times) & (intervals < times+.25)
        risk = (intervals >= times).sum(1) - .5*(inside & ~events).sum(1)
        hits = (inside & events).sum(1)
        if base is None:
            return hits/np.maximum(risk, .5)
        return np.r_[-4*np.log1p(-np.minimum(.99, (hits+10*base)/(risk+10))), 0.]
    plain = [c for c in cases if c[0] != tag and not c[2]]
    new = sum(c[-1] for c in plain)/sum(c[4] for c in plain)
    clock = {}
    for side in (True, False):
        sample = [r for r in history if r[0] != tag and r[1] == side]
        cut = median(r[2] for r in sample if r[2] is not None and r[2] <= 15)
        base = learn(sample)
        parts = [[] for _ in range(3)]
        for r in sample:
            parts[bucket(r[2], cut)].append(r)
        clock[side] = (cut, [learn(part, base) for part in parts])
    return new, clock


def bucket(x, cut):
    return 2 if x is None or x > 15 else int(x > cut)


def curves(active, clocks):
    new, clock = clocks
    tracks = []
    for who, (age, prev) in active.items():
        cut, rates = clock[who == 1]
        tracks.append((int(who != 1), age, rates[bucket(prev, cut)]))
    t = np.array(sorted({0., 3., 15.} |
                        {k/4-a for _, a, _ in tracks for k in range(1, 121) if 0 < k/4-a < 15}))
    rates = np.zeros((len(t)-1, 2))
    rates[:, 1] = new
    for side, age, rate in tracks:
        ix = np.minimum(np.floor(4*age+2*(t[1:]+t[:-1])).astype(int), 120)
        rates[:, side] += rate[ix]
    hazards = np.vstack([np.zeros(2), np.cumsum(rates*np.diff(t)[:, None], axis=0)])
    return t, rates, hazards


QUAD, WEIGHT = np.polynomial.legendre.leggauss(10)


def replay(t, rates, hazards):
    """Integrate C's density at t times the fraction of W ranks still waiting."""
    w, c = terminal = -np.expm1(-hazards[-1])
    d = w+c-w*c
    boundary = -np.log1p(-np.arange(1, N)[:, None]*terminal/N)
    edges = [np.interp(b, h, t) for b, h in zip(boundary.T, hazards.T)]
    cuts = np.unique(np.concatenate([t]+edges))
    left, width = cuts[:-1], np.diff(cuts)
    nodes = (left[:, None] + .5*width[:, None]*(QUAD+1)).ravel()
    hz_w, hz_c = [np.interp(nodes, t, h) for h in hazards.T]
    col = np.clip(np.floor(-np.expm1(-hz_c)*N/c).astype(int), 0, N-1)
    mark = -np.expm1(-hz_w)*N/w
    row = np.clip(np.floor(mark).astype(int), 0, N-1)
    density = np.exp(-hz_c)*rates[np.searchsorted(t, nodes, side='left')-1, 1]
    # Integral over a C rank strip. W's rank has to exceed 'mark'.
    mass = density * (.5*width[:, None]*WEIGHT).ravel() * w*N/d
    def add(values):
        return np.bincount(row*N + col, weights=values, minlength=N*N).reshape(N, N)
    table = c*(1-w)/d + add(mass*(row+1-mark))
    table[1:] += add(mass).cumsum(axis=0)[:-1]
    # Check early C lower bound independently at rate edges plus dense interpolation.
    steps = np.unique(np.r_[np.linspace(0., 3., 3001), t[t <= 3]])
    fw, fc = [-np.expm1(-np.interp(steps, t, h)) for h in hazards.T]
    return table, (fc-fw).max()/min(1., w+c), fw[-1]


def main():
    history, cases = choices(Path(sys.argv[1]))
    print('training starts', len(history), 'anchors/with outcome', len(cases),
          sum(c[5] is not None for c in cases))
    clock = {tag: train(tag, history, cases) for tag in VIEWS}
    law = np.loadtxt(sys.argv[2])
    assert law.shape == (N, N) and law.min() >= -1e-9
    assert max(abs(law.sum(axis=k)-1/N).max() for k in (0, 1)) < 1e-8
    surfaces, goals = [], []
    for joined in (True, False):
        missing = [r for r in cases if r[2] == joined and r[5] is None]
        print('unresolved', len(missing), 'REC ends early', sum(r[4] < 15 for r in missing))
        print('first early W/C examples by CSV line',
              *(min(r[1] for r in cases if r[2] == joined and r[4] <= 3 and r[5] == y)
                for y in (0, 1)))
        matrix = np.zeros_like(law)
        wins, resolved = 0, 0
        lower, upper = 0., 0.
        early = [0, 0]
        for tag, line, cue, active, wait, y, _ in cases:
            if cue != joined:
                continue
            cells, c_lower, w_raw = replay(*curves(active, clock[tag]))
            upper += w_raw
            if y is None:
                continue
            resolved += 1
            wins += y
            matrix += cells
            lower += c_lower
            early[y] += int(wait <= 3)
        assert (wins, resolved) == ((98, 262) if joined else (323, 544))
        print('C %d/%d independent %.6f witness %.6f' % (
              wins, resolved, matrix.mean(), (matrix*law).sum()))
        print('early W %d upper all %.6f C %d lower %.6f' % (early[0], upper, early[1], lower))
        surfaces.append(matrix / resolved)
        goals.append(wins / resolved)
    for sym, weight in ((False, .5406638263), (True, 1.)):
        cost = sum(a*(m-g) for m, g, a in zip(surfaces, goals, (weight, 1-weight)))
        delta = surfaces[0]-surfaces[1]
        if sym:
            cost = (cost+cost.T)/2
            delta = (delta+delta.T)/2
        print('symmetric' if sym else 'free', 'lower %.9f contrast %.9f to %.9f' % (
            cost[linear_sum_assignment(cost)].mean(), delta[linear_sum_assignment(delta)].mean(),
            delta[linear_sum_assignment(-delta)].mean()))


if __name__ == '__main__':
    main()
