"""T-300. Five-minute blocks, three pressure-only fits per cut, held out by date."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import expit

from . import buzz_braking as braking
from . import buzz_grid as grid

MODELS = {'Pace': 4, 'Path': 8, 'Dive': 12}


def opportunities(track):
    day, k, p, fs, start, lo, hi = track
    entry = np.maximum.accumulate(np.where(p < 100, np.arange(len(p))+1, 0))
    for a in braking.alarms(*track, None, 0, True, trigger='Travel'):
        r = a.row
        if r.t % 3:
            continue
        i = (r.t-start)//3 if start else int(r.t*fs)
        sign = int(np.sign(r.last))
        path = sign*p[[i-int(fs*60), i-int(fs*30), i]]
        speed = abs(r.last)/60
        fall = -np.diff(path, 2).item()/30
        recent = sign*(p[i]-p[(r.t-3-start)//3 if start else int((r.t-3)*fs)])
        dive = p[entry[i]:i+1]
        x = [1, sign, np.log(speed*15/abs(r.recent)), np.log(r.prev/r.last),
             p[i]/500, speed, recent/3, fall/speed,
             (i-entry[i])/fs/600, (p[i]-dive.min())/500, (dive.max()-p[i])/500,
             -np.log(4*a.features[-1]/10)]
        cross = r.turn() and r.along <= -3 and r.back+r.along >= 3
        peak = start+(i+round(r.peak_s*fs))/fs
        yield day, k, r.t, r.turn(), int(cross), peak, x


def fit(x, y):
    # Strictly convex penalized logistic loss. Use damped Newton steps.
    center = np.zeros(x.shape[1])
    center[0] = -np.log(9)

    def loss(b):
        z = x @ b
        return np.logaddexp(0, z).sum()-y @ z + .5*((b-center)**2).sum()

    beta = center.copy()
    for _ in range(60):
        q = expit(x @ beta)
        gradient = x.T @ (q-y)+beta-center
        if abs(gradient).max() < 1e-8:
            return beta
        h = (x.T*(q*(1-q))) @ x+np.eye(len(beta))
        step = np.linalg.solve(h, gradient)
        while loss(beta-step) > loss(beta)+1e-12:
            step *= .5
        beta -= step
    raise ArithmeticError('check convergence')


def mean(values):
    values = [v for v in values if v is not None]
    return float(np.mean(values)) if values else None


def evaluate(keys, prob, marks, n, cases):
    who, t, y, cross, peak = map(np.array, zip(*(row[1:6] for row in keys)))
    day = keys[0][0]
    signals, lo, hi = marks
    labels = grid.labels(signals, lo, hi, who, t, 180)
    z = labels[:, 0]
    use = z <= 1
    marked = z == 1
    later = grid.labels(signals, lo, hi, who, t, -60)[:, 0]
    common = use & (t+120 <= hi) & (later <= 1)
    known = np.zeros_like(use)
    if day == 'May':
        known = (abs(t[:, None]-[2728, 4980, 11935, 15240]) < 300).any(axis=1)
    raised = 1.5*prob/(1+.5*prob)
    updated = np.where(marked, raised, prob)
    base = (y-prob)**2
    gain = base-(y-updated)**2
    all_gain = base-(y-raised)**2
    strict = (cross-prob)**2-(cross-updated)**2
    count = (labels <= 1).sum(axis=0)
    shifted = ((labels == 1)*all_gain[:, None]).sum(axis=0)/np.maximum(count, 1)
    valid = count[1:] > 0
    tail = int(np.sum(valid & (shifted[1:] >= shifted[0]-1e-12))) if use.any() else None
    if cases:
        for i, k in enumerate(who):
            print('case', n, day, k, t[i], y[i], cross[i], round(peak[i], 3), z[i],
                  prob[i], updated[i] if use[i] else '-', later[i] if common[i] else '-')

    def result(mask):
        return [int(mask.sum()), mean(gain[mask])]

    return dict(day=day, rows=len(keys), used=int(use.sum()), marked=int(marked.sum()),
                turns=int(y[use].sum()), hits=int(y[marked].sum()), base=mean(base[use]),
                cue=mean((base-gain)[use]), gain=mean(gain[use]), uniform=mean(all_gain[use]),
                strict=mean(strict[use]), omit_known=result(use & ~known),
                omit={k: result(use & (who != k)) for k in sorted(set(who))},
                future=[*result(common), mean((all_gain*(later == 1))[common])],
                tail=[tail, int(valid.sum()), len(valid)])


def decision(rows):
    contributions = [r['gain'] for r in rows]
    gain = mean(contributions)
    uniform = mean(r['uniform'] for r in rows)
    omit = {s['day']: mean(contributions[:i]+contributions[i+1:]) for i, s in enumerate(rows)}
    support = sum(s['marked'] for s in rows) >= 10 and sum(s['hits'] > 0 for s in rows) >= 2
    result = 'inconclusive'
    if support and gain <= 0:
        result = 'failed'
    elif (support and gain >= .01 and min(omit.values()) > 0 and gain > uniform
          and all(k*20 < valid == possible for k, valid, possible in
                  (s['tail'] for s in rows if s['used']))):
        result = 'candidate'
    return dict(gain=gain, uniform=uniform, drop=omit, support=support, result=result,
                strict=mean(r['strict'] for r in rows),
                omit_known=mean(r['omit_known'][1] for r in rows),
                without_wearer={k: mean([v[1], *contributions[:i], *contributions[i+1:]])
                                for i, r in enumerate(rows) for k, v in r['omit'].items()})


def replay(gulf, dominica, cases):
    marks, tracks, _ = grid.inputs(gulf, dominica)
    cuts = {h: [] for h in range(0, 300, 3)}
    for track in tracks:
        for row in opportunities(track):
            cuts[row[2] % 300].append(row)
    totals = {model: [] for model in MODELS}
    for h, cut in cuts.items():
        days = np.array([r[0] for r in cut])
        y = np.array([r[3] for r in cut])
        features = np.array([r[6] for r in cut])
        for n, (model, size) in enumerate(MODELS.items(), h+1):
            rows = []
            for day in marks:
                train = days != day
                group = [r for r in cut if r[0] == day]
                if not group:
                    continue
                beta = fit(features[train, :size], y[train])
                prob = expit(features[~train, :size] @ beta)
                data = evaluate(group, prob, marks[day], n, cases)
                data['donors'] = [int(train.sum()), int(y[train].sum())]
                rows.append(data)
            totals[model].extend(rows)
            print('pass', json.dumps(dict(n=n, phase=h, model=model, dates=rows,
                                          empty=sorted(set(marks)-set(days)),
                                          **decision(rows)), allow_nan=False))
    for model, rows in totals.items():
        dates = {}
        for day in marks:
            subset = [s for s in rows if s['day'] == day and s['used']]
            gains = [s['gain'] for s in subset]
            dates[day] = [float(np.average(gains, weights=[s['used'] for s in subset])),
                          min(gains), max(gains)]
        print('aggregate', model, json.dumps(dates), 'equal', np.mean(list(dates.values()), axis=0))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gulf', type=Path)
    parser.add_argument('dominica', type=Path)
    parser.add_argument('--cases', action='store_true')
    replay(**vars(parser.parse_args()))
