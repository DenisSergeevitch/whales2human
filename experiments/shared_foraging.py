"""T-95. Conditional forecasts for three simultaneous Norwegian tags."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path
from statistics import fmean

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

SHA = 'a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797'
ON = {'sw05_199a': 13*3600+5*60+47,
      'sw05_199b': 14*3600+43*60+15,
      'sw05_199c': 16*3600+57*60+12}


def read(path, recording=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Check version of sonar state series')
    rows = defaultdict(dict)
    with path.open(newline='') as source:
        for r in csv.DictReader(source):
            name = r['tagid']
            t = round(float(r['sfromtot']))+ON.get(name, 0)
            if recording and name in ON:
                t -= 7200
            assert t not in rows[name] and r['buzz'] in ('0', '1')
            rows[name][t] = (float(r['depth']), np.log1p(float(r['ODBA'])),
                             r['experiment'] != 'Baseline',
                             float(r['RL']) if r['RL'] != 'NA' else np.nan,
                             int(r['buzz']))
    return rows


def features(seq, t):
    current = seq[t][0]
    prior = [seq.get(t-i*60) for i in range(1, 11)]
    if None in prior:
        return None
    d, effort, phase, level, buzz = np.array(prior).T
    if not np.all(np.isfinite(level)):
        return None
    return [current, current-d[0], current-d[2], abs(current-d[0]),
            current >= 50, current >= 200, current >= 600,
            effort[0], effort[:3].mean(), phase.mean(), max(level) > 0,
            buzz[0], buzz[:3].mean(), buzz.mean()]


def fit(x, y):
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1

    def design(m):
        return np.column_stack((np.ones(len(m)), (m-mu)/sd))

    z = design(x)

    def cost(w):
        s = z @ w
        loss = np.sum(np.logaddexp(0, s)-s*y)+5*np.sum(w[1:]**2)
        return loss, z.T @ (expit(s)-y)+10*np.r_[0, w[1:]]

    sol = minimize(cost, np.zeros(z.shape[1]), method='L-BFGS-B', jac=True,
                   options={'ftol': 1e-14, 'gtol': 1e-8, 'maxiter': 1000})
    if not sol.success or max(abs(sol.jac)) > .001:
        raise ValueError(sol.message)
    return lambda m: expit(design(m) @ sol.x)


def prepare(raw):
    x, y = [], []
    held = {}
    for tag, seq in sorted(raw.items()):
        valid = {t: row for t in sorted(seq) if (row := features(seq, t)) is not None}
        missing = (max(seq)-min(seq))//60+1-len(seq)
        print(tag, 'rows absent history exclusions', len(seq), missing, len(seq)-len(valid))
        if tag in ON:
            assert list(valid) == sorted(seq)[10:] and missing == 0
            held[tag] = valid
        else:
            for t, row in valid.items():
                x.append(row)
                y.append(seq[t][-1])
    print('training', len(x), 'positive', sum(y))
    model = fit(np.array(x), np.array(y))
    simple = fit(np.array(x)[:, :-3], np.array(y))
    signals = {}
    for tag, valid in held.items():
        m = np.array(list(valid.values()))
        actual = np.array([raw[tag][t][-1] for t in valid])
        p = model(m)
        signals[tag] = dict(t=np.array(list(valid)), y=actual, p=p, residual=actual-p,
                            simple=simple(m[:, :-3]), quiet=m[:, -2] == 0)
    return signals, np.mean(y)


def level_free(seq, t):
    # Ten complete minutes immediately before the recipient boundary.
    end = t-(t-min(seq)) % 60
    return all(end-60*j in seq and seq[end-60*j][3] == 0 for j in range(1, 11))


def trials(raw, signals, lag=0, future=False):
    data = {}
    for b, s in signals.items():
        t = s['t']
        keep = np.ones(len(t), dtype=bool)
        indices = {}
        for a, v in signals.items():
            if a == b:
                continue
            if future:
                j = np.searchsorted(v['t'], t+120)
            else:
                j = np.searchsorted(v['t'], t-120-lag, side='right')-2
            keep &= (j >= 0) & (j+1 < len(v['t']))
            if not future:
                keep &= t-(v['t'][0]+(j+2)*60)-lag < 120
            indices[a] = j
        row = {key: value[keep] for key, value in s.items()}
        row['indices'] = {a: v[keep] for a, v in indices.items()}
        row['free'] = np.array([all(level_free(seq, int(u)) for seq in
                                    (raw[k] for k in ON)) for u in row['t']])
        data[b] = row
    return data


def donor(row, shifts, signals, field, omit=None):
    vals = []
    for a, j in row['indices'].items():
        if a != omit:
            v = signals[a][field]
            k = j+shifts.get(a, 0)
            vals.append((v[k % len(v)]+v[(k+1) % len(v)])/2)
    return np.mean(vals, axis=0)


def mean_by_tag(data, field, key=None):
    return fmean(np.mean(r[field][r[key]] if key else r[field]) for r in data.values())


def compare(data, signals, prevalence):
    for r in data.values():
        z = donor(r, {}, signals, 'residual')
        h = donor(r, {}, signals, 'p')-prevalence
        r['cue'] = donor(r, {}, signals, 'y') > 0
        r['no cue'] = ~r['cue']
        for field, change in [('F', z), ('negative', -z), ('shared', h), ('both', z+h)]:
            r[field] = expit(logit(r['p'])+.5*change)
        for field in ('simple', 'p', 'F', 'negative', 'shared', 'both'):
            p = r[field]
            r[field+' loss'] = (r['y']-p)**2
            r[field+' log'] = -np.where(r['y'], np.log(p), np.log1p(-p))
        r['gain'] = r['p loss']-r['F loss']


def gain(data, signals, shifts, omit=None, direction=1):
    values = []
    for r in data.values():
        q = expit(logit(r['p'])+direction*.5*donor(r, shifts, signals, 'residual', omit))
        values.append(np.mean(r['p loss']-(r['y']-q)**2))
    return fmean(values)


def matched(main, alt):
    # Only the same recipient minutes may enter a side-by-side comparison.
    a, b = [], []
    for k in main:
        _, i, j = np.intersect1d(main[k]['t'], alt[k]['t'], return_indices=True)
        a.append(main[k]['gain'][i])
        b.append(alt[k]['gain'][j])
    return sum(map(len, a)), fmean(map(np.mean, a)), fmean(map(np.mean, b))


def report(data, signals, details):
    for b, r in data.items():
        print(b, 'eligible start end', len(r['t']), *(str(timedelta(seconds=int(t)))
                                                    for t in r['t'][[0, -1]]))
        print('B positives, cues, cue positives, Brier C F gain',
              sum(r['y']), sum(r['cue']), sum(r['cue'] & (r['y'] == 1)),
              *[round(np.mean(r[key]), 8) for key in ('p loss', 'F loss', 'gain')])
        print('false alarms / misses, C then F',
              [(int(sum((r[k] >= .5) & (r['y'] == 0))), int(sum((r[k] < .5) & (r['y'] == 1))))
               for k in ('p', 'F')])
        for i in (np.argmin(r['gain']), np.argmax(r['gain'])):
            print('case', int(r['t'][i]), int(r['y'][i]), bool(r['cue'][i]),
                  round(r['p'][i], 5), round(r['F'][i], 5), round(r['gain'][i], 6))
        if details:
            for i, t in enumerate(r['t']):
                print('minute', b, t, *(signals[a]['t'][j[i]] for a, j in r['indices'].items()),
                      int(r['cue'][i]), r['y'][i], *(round(r[k][i], 10) for k in
                                                   ['simple', 'p', 'F', 'negative', 'shared', 'both']))
    for k in ('simple', 'p', 'F', 'negative', 'shared', 'both'):
        print(k, 'Brier log loss', *(round(mean_by_tag(data, k+m), 8) for m in [' loss', ' log']))
    for key in ['cue', 'no cue', 'quiet', 'free']:
        print(key, 'n rate C F saving', sum(sum(r[key]) for r in data.values()),
              *(round(mean_by_tag(data, j, key), 8) for j in ['y', 'p', 'F', 'gain']))
    for b in data:
        remaining = {k: v for k, v in data.items() if k != b}
        print('without', b, 'recipient donor', round(mean_by_tag(remaining, 'gain'), 8),
              round(gain(data, signals, {}, b), 8))
    for h in sorted({t//3600 for r in data.values() for t in r['t']}):
        n = 0
        scores = []
        for r in data.values():
            r['rest'] = r['t']//3600 != h
            use = r['gain'][~r['rest']]
            n += len(use)
            if len(use):
                scores.append(np.mean(use))
        print('hour on selected clock', h, n, 'saving without', round(fmean(scores), 8),
              round(mean_by_tag(data, 'gain', 'rest'), 8))
    rng = random.Random(94)
    ref = mean_by_tag(data, 'gain')
    rotated = [gain(data, signals, {a: rng.randrange(len(signals[a]['t'])) for a in sorted(ON)})
               for _ in range(999)]
    print('saving, shift mean, upper tail', round(ref, 8), round(fmean(rotated), 8),
          (1+sum(v >= ref-1e-12 for v in rotated))/1000)


def clock(raw, main):
    for i, a in enumerate(ON):
        tag = raw[a]
        print('RL positive', a, sum(row[3] > 0 for row in tag.values()))
        for b in list(ON)[i+1:]:
            nearby = raw[b]
            out = []
            for shift in (-600, 0, 600):
                pairs = []
                for t in tag:
                    other = min(nearby)+(t+shift-min(nearby)+30)//60*60
                    if other in nearby:
                        pairs.append((tag[t][3] > 0, nearby[other][3] > 0))
                out.append((sum(x and y for x, y in pairs), sum(x or y for x, y in pairs)))
            print('RL intersection / union', a, b, out)
    for b, r in main.items():
        gaps = [r['t']-signals_time for a, j in r['indices'].items()
                for signals_time in [min(raw[a])+(j+12)*60]]
        print('last donor minute ends before target by', b,
              min(map(min, gaps)), max(map(max, gaps)))
        r['interior'] = (r['free'] & (r['t'] >= r['t'][0]+900)
                         & (r['t'] <= r['t'][-1]-900))
    print('interior without RL', sum(sum(r['interior']) for r in main.values()),
          round(mean_by_tag(main, 'gain', 'interior'), 8))


def diagnostic(data, signals, direction):
    rng = random.Random(94)
    ref = gain(data, signals, {}, direction=direction)
    rotated = [gain(data, signals, {a: rng.randrange(len(signals[a]['t'])) for a in sorted(ON)},
                    direction=direction) for _ in range(999)]
    print('diagnostic by B', [round(gain({k: r}, signals, {}, direction=direction), 8)
                              for k, r in data.items()], 'tail',
          (1+sum(v >= ref-1e-12 for v in rotated))/1000)


def restrict(data, reference):
    result = {}
    for k, row in data.items():
        mask = np.isin(row['t'], reference[k]['t'])
        result[k] = {field: values[mask] for field, values in row.items() if field != 'indices'}
        result[k]['indices'] = {a: j[mask] for a, j in row['indices'].items()}
    return result


def challenge(variants, signals):
    older = variants['older'][0]
    target = gain(older, signals, {})
    rng = random.Random(94)
    exceed = Counter()
    for _ in range(999):
        shifts = {a: rng.randrange(len(signals[a]['t'])) for a in sorted(ON)}
        results = {name: gain(data, signals, shifts, direction=direction)
                   for name, (data, direction) in variants.items()}
        for name, value in results.items():
            exceed[name] += value >= target-1e-12
        exceed['any'] += max(results.values()) >= target-1e-12
    print('older threshold exceeded', dict(exceed), 'family tail', (1+exceed['any'])/1000)
    print('older leaving out each B', [round(mean_by_tag(
        {k: r for k, r in older.items() if k != b}, 'gain'), 8) for b in older])
    gains = []
    for h in sorted({t//3600 for r in older.values() for t in r['t']}):
        for r in older.values():
            r['rest'] = r['t']//3600 != h
        gains.append(mean_by_tag(older, 'gain', 'rest'))
    print('older hour deletion range', min(gains), max(gains))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--recording', action='store_true',
                        help='Use the minute archive origin, two hours before Table 1')
    opt = parser.parse_args()
    raw = read(opt.csv, opt.recording)
    forecasts, base = prepare(raw)
    main = trials(raw, forecasts)
    compare(main, forecasts, base)
    report(main, forecasts, opt.details)
    clock(raw, main)
    print('opposite')
    diagnostic(main, forecasts, -1)
    variants = {'main': (main, 1), 'opposite': (main, -1)}
    for label, lag in [('earlier', 60), ('later', -60), ('older', 600), ('future', 0)]:
        other = trials(raw, forecasts, lag, label == 'future')
        compare(other, forecasts, base)
        print(label, 'n primary alternative savings', *matched(main, other))
        variants[label] = (restrict(other, main), 1)
    diagnostic(variants['older'][0], forecasts, 1)
    challenge(variants, forecasts)
    for lag in (540, 660):
        other = trials(raw, forecasts, lag)
        compare(other, forecasts, base)
        print('older clock check', lag, *matched(main, other))
