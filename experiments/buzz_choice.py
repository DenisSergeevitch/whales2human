"""T-300. Conditional turn choices with fixed movement scores and no fitted intercept."""
import argparse
import json
from itertools import product
from pathlib import Path

import numpy as np

from . import buzz_braking as braking
from . import buzz_grid as grid

MODELS = ('Brake', 'Two', 'Curve', 'Stop', 'Trace')
CUES = ('Earlier', 'Later', 'Stable')


def decisions(track):
    day, k, p, fs, start, lo, hi = track
    entry = np.maximum.accumulate(np.where(p < 100, np.arange(len(p))+1, 0))
    for alarm in braking.alarms(*track, None, 60, True, trigger='Travel'):
        r = alarm.row
        idx = [(s-start)//3 if start else int(s*fs) for s in range(r.t-60, r.t+1, 3)]
        sign = int(np.sign(r.last))
        path = p[idx]*sign
        v, u, w = abs(r.last)/60, abs(r.prev)/60, abs(r.recent)/15
        b = np.log(v/w)
        change = (2*path[10]-path[0]-path[-1])/30
        time = np.arange(-15, 16, 3)
        slope_change = time @ (path[:11]-path[10:])/(time @ time)
        scores = [b, b+np.log(u/v), b+change/v, b+np.mean(np.diff(path[-6:]) <= 0),
                  b+slope_change/v]
        # back = furthest point minus finish, along = finish minus starting point.
        cross = r.turn() and r.along <= -3 and r.back+r.along >= 3
        yield (k, r.t, sign, int(entry[idx[-1]]), r.turn(), int(cross), *scores)


def streams(marks, who, t, cue):
    signals, low, high = marks
    delta = range(-20, 21) if cue == 'Stable' else [0]
    stable = True
    hits = 0
    for k, x in signals.items():
        def flag(offset):
            return grid.labels({k: x}, low, high, who, t, (120 if cue == 'Later' else 180)+offset)
        observed = flag(0)
        hits += observed
        if cue == 'Stable':
            for offset in delta:
                stable &= flag(offset) == observed
    return hits, (hits <= 1) & stable


def average(values):
    valid = [x for x in values if x is not None]
    return float(np.mean(valid)) if valid else None


def compare(day, data, flags, outcome, model):
    who, t, direction, entry = data[:4]
    y, score = data[4+outcome], data[6+model]
    z, ok = flags
    a, b = np.where((y[:, None] > y) & (who[:, None] == who) & (direction[:, None] == direction))
    use = ok[a] & ok[b]
    diff = z[a]-z[b]
    # Negative log probability of correctly choosing the turning member.
    gap = score[b]-score[a]
    base = np.logaddexp(0, gap)
    cue = np.logaddexp(0, gap[:, None]-np.log(1.5)*diff)
    save = base[:, None]-cue
    count = use.sum(axis=0)
    valid = count > 0
    means = np.where(use, save, 0).sum(axis=0)/np.maximum(count, 1)
    keep = use[:, 0]

    def subset(mask):
        s = keep & mask
        return [int(s.sum()), average(base[s]), average(cue[s, 0])]

    marked = ok[:, 0] & (z[:, 0] == 1)
    new = np.ones(len(y), dtype=bool)
    if day == 'May':
        new = (abs(t[:, None]-[2728, 4980, 11935, 15240]) >= 300).all(axis=1)
    return dict(day=day, alarms=len(y), eligible=int(ok[:, 0].sum()), marked=int(marked.sum()),
                turns=int(y[ok[:, 0]].sum()), hits=int(y[marked].sum()),
                informative=len(set(a[keep & (diff[:, 0] == 1)])),
                all=subset(keep), other=subset(diff[:, 0] != 0),
                wins=int((keep & (diff[:, 0] == 1)).sum()),
                apart=subset(abs(t[a]-t[b]) >= 300), dive=subset(entry[a] == entry[b]),
                omit_known=subset(new[a] & new[b]),
                omit={k: subset(who[a] != k) for k in sorted(set(who))},
                tail=[int(((means[1:] >= means[0]-1e-12) & valid[1:]).sum()) if valid[0] else None,
                      int(valid[1:].sum()), len(valid)-1])


def gain(triple):
    n, b, c = triple
    return b-c if n else None


def summary(rows):
    values = [gain(s['all']) for s in rows]
    saved = average(values)
    omit = {s['day']: average(values[:i]+values[i+1:]) for i, s in enumerate(rows)}
    split = average(gain(s['apart']) for s in rows)
    support = sum(s['informative'] for s in rows) >= 3 and sum(s['informative'] > 0 for s in rows) >= 2
    result = 'inconclusive'
    if support and saved <= 0:
        result = 'failed'
    elif (support and saved >= .01 and min(omit.values()) > 0 and split is not None and split > 0
          and all(x*20 < n == total for x, n, total in (s['tail'] for s in rows if s['all'][0]))):
        result = 'candidate'
    return dict(gain=saved, support=support, result=result, apart=split, without_date=omit,
                dive=average(gain(s['dive']) for s in rows),
                omit_known=average(gain(s['omit_known']) for s in rows),
                without_wearer={k: average([gain(v), *values[:i], *values[i+1:]])
                                for i, s in enumerate(rows) for k, v in s['omit'].items()})


def replay(gulf, dominica, cases):
    marks, tracks, _ = grid.inputs(gulf, dominica)
    by_day, labels = {}, {}
    for day in marks:
        rows = [r for track in tracks if track[0] == day for r in decisions(track)]
        data = [np.array(x) for x in zip(*rows)]
        by_day[day] = data
        for cue in CUES:
            z, ok = streams(marks[day], *data[:2], cue)
            labels[day, cue] = z, ok
        if cases:
            for i, row in enumerate(rows):
                state = [z[i, 0] if ok[i, 0] else '-' for z, ok in [labels[day, c] for c in CUES]]
                print('case', day, *row, *state)
    for n, (outcome, cue, model) in enumerate(product(range(2), CUES, range(5)), 1):
        rows = [compare(d, data, labels[d, cue], outcome, model) for d, data in by_day.items()]
        print('pass', json.dumps(dict(n=n, target=('Turn', 'Cross')[outcome], cue=cue, model=MODELS[model],
                                      dates=rows, **summary(rows)), allow_nan=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gulf', type=Path)
    parser.add_argument('dominica', type=Path)
    parser.add_argument('--cases', action='store_true')
    replay(**vars(parser.parse_args()))
