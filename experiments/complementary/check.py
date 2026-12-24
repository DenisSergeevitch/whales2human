"""Independent S01 reconstruction from a single CSV. No imports from run.py."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, pairwise
from math import cos, sin, sqrt, tau
from pathlib import Path
from statistics import mean

import numpy as np

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
T = 10_000_000
L = 16*T
records = defaultdict(list)
with path.open(newline='') as f:
    for number, r in enumerate(csv.DictReader(f), 2):
        if r['REC'][2:6] in '106a 114b 119b 061b 078a 085a 090a'.split():
            ticks = [round(Decimal(r['TsTo'])*T)]
            for k in range(1, int(r['nClicks'])):
                ticks.append(ticks[-1] + round(Decimal(r[f'ICI{k}'])*T))
            records[r['REC']].append((ticks[0], number, int(r['Whale']), ticks))


def variation(points):
    seq = sorted(points)
    ss = sum((v-u)**2 for u, v in pairwise(seq + [seq[0]+L]))
    return sqrt(len(seq)*ss/L**2 - 1)


gaps, blocks, feats = defaultdict(list), defaultdict(list), []
any_click, coarse = defaultdict(list), defaultdict(list)
for rec, events in records.items():
    day = rec[2:5]
    start = min(events)[0]
    onsets, clicks = defaultdict(list), defaultdict(list)
    for s, i, a, xs in sorted(events):
        onsets[(s-start)//L, a].append((s-start, xs[-1]-start))
        for t in xs:
            clicks[(t-start)//L, a].append((t-start) % L)
    for w in range((max(r[-1][-1] for r in events)-start)//L):
        roles = sorted(a for (b, a), seq in onsets.items() if b == w and len(seq) >= 3)
        for a, b in combinations(roles, 2):
            x, y = clicks[w, a], clicks[w, b]
            scores = [variation(y + [(u+d) % L for u in x]) for d in range(0, L, T//8)]
            best = min(variation(x), variation(y))
            blocks[day].append([scores[0] < best, scores[0], best, mean(scores)])
            # Post-score diagnostic. Use only starts for regularity.
            sa, sb = ([p % L for p, _ in onsets[w, role]] for role in (a, b))
            union = [variation(sb + [(p+d) % L for p in sa]) for d in range(0, L, T//8)]
            single = min(variation(sa), variation(sb))
            coarse[day].append([union[0] < single, union[0], single, mean(union)])
            for h, j in [(a, b), (b, a)]:
                seq = onsets[w, h]
                for (_, u), (v, _) in pairwise(seq):
                    if v-u >= T//2:
                        offsets = {d for p, _ in onsets[w, j] for d in range(0, L, T//8)
                                   if u-w*L < (p+d) % L < v-w*L}
                        gaps[day].append([0 in offsets, len(offsets)/128])
                        landed = {d for p in clicks[w, j] for d in range(0, L, T//8)
                                  if u-w*L < (p+d) % L < v-w*L}
                        any_click[day].append([0 in landed, len(landed)/128])

    for s, i, a, xs in events:
        if len(xs) < 3:
            continue
        t = xs[2]
        own = sorted(r for r in events if r[2] == a and r[0] >= t-L)
        idx = own.index((s, i, a, xs))
        if not 0 < idx < len(own)-1:
            continue
        prev, nxt = own[idx-1], own[idx+1]
        u = nxt[0]
        if not max(t, xs[-1]) < u <= t+8*T:
            continue
        before = [v for v in prev[3] if v <= t]
        other = sorted(r for r in events if r[2] != a and t-L <= r[0] <= t)
        if len(before) < 3 or before[-1] >= s or not other or other[-1][0] == t:
            continue
        b = other[-1][2]
        past = [r[0] for r in other if r[2] == b]
        if len(past) < 2:
            continue
        freq = Counter(r[0] for r in events)
        if any(freq[v] != 1 for v in [s, prev[0], *past[-2:]]) or sum(r[0] == u for r in own) > 1:
            continue
        age, period = t-past[-1], past[-1]-past[-2]
        angle = tau*age/period
        y = int(xs[-1]-t <= T//2 <= u-xs[-1])
        feats.append((day, y, [(xs[1]-s)/T, (t-xs[1])/T, (s-prev[0])/T, len(before),
                               (before[-1]-prev[0])/T, idx+1, len(other), age/T,
                               period/T, sin(angle), cos(angle)]))

for label, data in [('fill', gaps), ('CV', blocks),
                    ('any click', any_click), ('starts CV', coarse)]:
    print(label, sum(len(v) for v in data.values()), sum(r[0] for v in data.values() for r in v),
          np.mean([np.mean(v, axis=0) for v in data.values()], axis=0))
days, y, features = map(np.asarray, zip(*feats))
print('forecasts', len(y), sum(y))
for width in [8, 11]:
    scores = []
    for d in sorted(set(days)):
        train = days != d
        X = features[:, :width]
        z = (X-X[train].mean(0))/X[train].std(0)
        system = np.vstack((z[train], sqrt(10)*np.eye(width)))
        baseline = y[train].mean()
        beta = np.linalg.lstsq(system, np.r_[y[train]-baseline, np.zeros(width)], rcond=None)[0]
        pred = np.clip(baseline+z[~train]@beta, 0, 1)
        scores.append(mean((pred-y[~train])**2))
    print(width, mean(scores), np.round(scores, 6))
