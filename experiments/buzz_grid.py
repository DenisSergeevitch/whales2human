"""T-300. Test the same fixed cue forecast under 30 movement and timing choices."""
import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.io import loadmat

from . import buzz_braking as braking
from . import buzz_origins as origins

CLOCKS = ('Quarter', 'Minute', 'Travel')
MODELS = ('Pace', 'Shape', 'Dive', 'Trend', 'Companion')
LAGS = (180, 120)


def inputs(gulf, dominica):
    depths, columns, calves = origins.read(gulf, dominica)

    def clock(col):
        return 39600+(col-249)*14400/717

    left = int(np.ceil(clock(max(u for u, v, cols in columns.values()))))
    right = int(np.floor(clock(min(v for u, v, cols in columns.values()))))
    marks = {'Gulf': ({k: clock(cols) for k, (_, _, cols) in columns.items()}, left, right)}
    tracks = [('Gulf', k, depths[id_], 1/3, 40182, left, right)
              for k, id_ in zip(columns, 'BCA')]
    for day, fs, p, lo, hi, times in calves:
        marks[day] = ({'adult': times}, lo, hi)
        tracks.append((day, day, p, fs, 0, lo, hi))
    mat = loadmat(dominica/'sw16_133aprh10.mat', variable_names=['p', 'fs'])
    assert mat['fs'].item() == 10
    return marks, tracks, mat['p'].ravel()


def features(tracks, adult, clock):
    rows = {model: [] for model in MODELS}
    for day, k, p, fs, start, lo, hi in tracks:
        # Track start can precede plotted audio. Only use pressures up to t.
        assert np.isfinite(p[:int((hi-start)*fs)+1]).all()
        entry = np.maximum.accumulate(np.where(p < 100, np.arange(len(p))+1, 0))
        for alarm in braking.alarms(day, k, p, fs, start, lo, hi, None, 60, True, trigger=clock):
            t = alarm.row.t
            ticks = np.array([(s-start)//3 if start else int(s*fs) for s in range(t-120, t+1, 15)])
            i = ticks[-1]
            steps = np.diff(p[ticks])
            pace = alarm.features
            common = np.delete(pace, 3)
            shape = np.r_[common, steps[-4:]/10]
            dive = np.r_[shape, (i-entry[i])/fs/300, (p[entry[i]:i+1].max()-p[i])/100]
            variants = dict(Pace=pace, Shape=shape, Dive=dive, Trend=np.r_[common, np.diff(steps)/10])
            if day != 'April':
                if day == 'May':
                    pair = adult[(t+109-np.array([240, 180]))*10]
                else:
                    pair = np.mean([q[[i-80, i-60]] for date, name, q, *_ in tracks
                                    if date == day and name != k], axis=0)
                variants['Companion'] = np.r_[dive, pair[1]/200, (pair[1]-pair[0])/60]
            for model, x in variants.items():
                assert np.isfinite(x).all()
                rows[model].append(replace(alarm, features=x))
    return rows


def labels(times, lo, hi, who, t, lag):
    # Backshift the query, equivalent to a joint forward rotation of the marks.
    width = hi-lo
    shifts = np.arange(0, width, 60) if lag > 0 else np.array([0])
    a = lo+(t[:, None]-lag-lo-shifts) % width
    hits = np.zeros_like(a)
    for k, x in times.items():
        x = np.sort(x[(x >= lo) & (x < hi)])
        xx = np.r_[x, x+width]
        hits += (who[:, None] != k) & (np.searchsorted(xx, a+60) > np.searchsorted(xx, a))
    return hits


def rank(y, who, t, direction, use, base, new, gap):
    # One comparison per turning vs nonturning alarm within wearer and direction.
    a, b = np.where((y[:, None] > y) & (who[:, None] == who)
                    & (direction[:, None] == direction) & use[:, None] & use
                    & (np.abs(t[:, None]-t) >= gap))

    def wins(p):
        return float(np.sum(p[a] > p[b])+.5*np.sum(p[a] == p[b]))

    return [len(a), wins(base), wins(new)]


def evaluate(day, rows, marks, lag, cases, n):
    signals, low, high = marks
    who = np.array([a.row.who for a in rows])
    t = np.array([a.row.t for a in rows])
    direction = np.sign([a.row.last for a in rows])
    y = np.array([a.row.turn() for a in rows])
    base = np.array([a.base for a in rows])
    raised = 1.5*base/(1+.5*base)
    before = (y-base)**2
    saving = before-(y-raised)**2
    flags = labels(signals, low, high, who, t, lag)
    eligible = (flags < 2) & np.isfinite(base[:, None])
    z = flags[:, 0]
    use = eligible[:, 0]
    marked = use & (z == 1)
    new = np.where(marked, raised, base)
    gain = np.where(flags == 1, saving[:, None], 0)
    assert eligible.any(axis=0).all()
    rotations = np.where(eligible, gain, 0).sum(axis=0)/eligible.sum(axis=0)
    future = labels(signals, low, high, who, t, -60)[:, 0]
    covered = use & (t+120 <= high) & (future < 2)
    delta = gain[:, 0]
    if cases:
        for i, alarm in enumerate(rows):
            print('case', n, day, who[i], t[i], int(direction[i]), y[i], z[i], int(use[i]),
                  base[i], new[i], future[i] if covered[i] else '-', alarm.row.peak_s)

    def mean(x, keep):
        return float(x[keep].mean()) if keep.any() else None

    omit = {}
    if day == 'Gulf':
        omit = {k: mean(delta, use & (who != k)) for k in signals}
    if day == 'May':
        fresh = use & (np.abs(t[:, None]-[2728, 4980, 11935, 15240]) >= 300).all(axis=1)
        omit = dict(known=mean(delta, fresh), left=int(fresh.sum()), hits=int(y[fresh & marked].sum()))
    return dict(day=day, kept=len(rows), no_ref=int(np.isnan(base).sum()), double=int((z > 1).sum()),
                used=int(use.sum()), marked=int(marked.sum()), turns=int(y[use].sum()),
                hits=int(y[marked].sum()), wearers=sorted(set(who[marked & (y == 1)])),
                base=mean(before, use), cue=mean((y-new)**2, use), gain=float(rotations[0]),
                all=mean(saving, use), omit=omit,
                tail=[int((rotations[1:] >= rotations[0]-1e-12).sum()), len(rotations)-1],
                future=[int(covered.sum()), mean(delta, covered), mean(np.where(future == 1, saving, 0), covered)],
                rank=rank(y, who, t, direction, use, base, new, 0),
                apart=rank(y, who, t, direction, use, base, new, 300))


def decide(scores):
    dates = [s for s in scores if s['hits']]
    enough = (sum(s['marked'] for s in scores) >= 10 and len(dates) >= 2
              and len({w for s in dates for w in s['wearers']}) >= 2)
    gains = [s['gain'] for s in scores]
    avg = float(np.mean(gains))
    omissions = [float(np.mean(gains[:i]+gains[i+1:])) for i in range(len(gains))]
    ranks = [s['rank'] for s in scores if s['rank'][0]]
    result = 'inconclusive'
    if enough and avg <= 0:
        result = 'failed'
    elif (enough and avg >= .01 and min(omissions) > 0
          and all(s['tail'][0]*20 < s['tail'][1] for s in scores)
          and len(ranks) >= 2 and all(b > a for _, a, b in ranks)):
        result = 'candidate'
    return dict(gain=avg, drop=omissions, support=enough, result=result)


def replay(gulf, dominica, cases):
    marks, tracks, adult = inputs(gulf, dominica)
    for i, clock in enumerate(CLOCKS):
        variants = features(tracks, adult, clock)
        for j, model in enumerate(MODELS):
            rows = variants[model]
            braking.predict(rows)
            for h, lag in enumerate(LAGS):
                n = 1+10*i+2*j+h
                scores = []
                for day, streams in marks.items():
                    group = [a for a in rows if a.day == day]
                    if group:
                        scores.append(evaluate(day, group, streams, lag, cases, n))
                print('pass', json.dumps(dict(n=n, clock=clock, model=model, lag=lag, dates=scores,
                                              **decide(scores)), allow_nan=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gulf', type=Path)
    parser.add_argument('dominica', type=Path)
    parser.add_argument('--cases', action='store_true')
    replay(**vars(parser.parse_args()))
