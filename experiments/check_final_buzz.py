"""Reconstruct T-571 by complete dives, verify primary --details output."""
import csv
import sys
from pathlib import Path

import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

data = rdata.read_rda(Path(sys.argv[1])/'Supplementary_data.Rdata')
tracks = {}
for use, row in zip(data['fitBool_baseline'], data['mtab'].itertuples()):
    tracks.setdefault(str(row.ind)[5:], {})[row.datetime] = (
        row.Index, row.depth_first, row.fluken, row.BUZZ_pres, use)


def usable(rows):
    return (all(r[4] and np.isfinite(float(r[1])) for r in rows)
            and all(r[3] in (0, 1) for r in rows[:-1])
            and all(np.isfinite(float(r[2])) for r in rows[-6:-1]))


def movement(rows):
    z = rows[-1][1]
    return [z, z-rows[-2][1], z-rows[-6][1], rows[-2][2],
            sum(r[2] for r in rows[-6:-1])/5]


def reconstruct(b, a):
    boundaries = [t for t in b if b[t][1] <= 10]
    origin = min(a)
    for left, right in zip(boundaries, boundaries[1:]):
        dive = [b[t] for t in np.arange(left, right+1, 60)]
        marks = [k for k, r in enumerate(dive[:-1]) if r[3] == 1]
        for n, k in enumerate(marks):
            past = dive[:k+2]
            z = past[-1][1]
            if k < 4 or z < 100 or not usable(past):
                continue
            if not all(r[4] and np.isfinite(r[1]) for r in dive[k+1:]):
                continue
            if any(r[3] not in (0, 1) for r in dive[k+1:-1]):
                continue
            stop = origin + 60*((left+60*k-origin)//60)
            if stop not in a or stop-600 not in a:
                continue
            donor = [a[stop+60*q] for q in range(-10, 1)]
            if not usable(donor):
                continue
            flags = [r[3] for r in donor[-6:-1]]
            features = movement(past) + [
                k+1, max(past[-2][1]-z, 0), max(r[1] for r in past)-z,
                sum(m >= k-4 for m in marks[:n]), n+1]
            features += movement(donor) + [sum(flags), abs(z-a[stop][1]),
                                           int(any(flags) and sum(flags[-2:]) == 0)]
            yield dive[k][0], int(k == marks[-1]), features


raw = Path(sys.argv[2]).read_text().split('pair,tag,')[1].split('\n\n')[0]
ref = {int(r['mark']): r for r in csv.DictReader(('pair,tag,'+raw).splitlines())}
rows = []
for g, pair in enumerate(['241a 241b', '244a 245a', '255b 255c', '259a 259b']):
    for b, a in (pair.split(), pair.split()[::-1]):
        for key, y, x in reconstruct(tracks[b], tracks[a]):
            assert y == int(ref[key]['y']) and x[-1] == int(ref[key]['lull'])
            rows.append([g, key, y, *x])
assert len(rows) == len(ref)
matrix = np.asarray(rows, dtype=float)
group, keys, target = matrix[:, :3].T
print(len(rows), target.sum(), target[matrix[:, 4] > -10].sum())
for width, label in [(10, 'own'), (17, 'shared'), (18, 'cue')]:
    scores = []
    for g in range(4):
        fit = group != g
        x = matrix[:, 3:3+width]
        sd = x[fit].std(0)
        sd[sd == 0] = 1
        x = (x-x[fit].mean(0))/sd

        def objective(w):
            linear = x[fit] @ w[:-1]+w[-1]
            residual = expit(linear)-target[fit]
            loss = np.logaddexp(0, linear).sum()-linear @ target[fit]
            return (loss + w[:-1] @ w[:-1]/2,
                    np.r_[residual @ x[fit]+w[:-1], residual.sum()])

        result = minimize(objective, np.zeros(width+1), jac=True, method='BFGS')
        assert np.max(abs(result.jac)) < 2e-5
        p = expit(x[~fit] @ result.x[:-1]+result.x[-1])
        expected = [float(ref[k][label]) for k in keys[~fit]]
        assert max(abs(p-expected)) < 1e-5
        scores.append(np.mean((target[~fit]-p)**2))
    print(label, np.round(scores, 6), round(float(np.mean(scores)), 6))
