"""T-2898. Score both possible recipients before assigning any names."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import itertools
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('effort', HERE.parent/'shared-effort/run.py')
effort = importlib.util.module_from_spec(spec)
spec.loader.exec_module(effort)
PAIRS = [
    ('sw14_119a', 'sw14_119b', 1870.17, (697, 33363), (0, 31572)),
    ('sw15_061b', 'sw15_061c', 3833.84, (0, 26738), (0, 21743)),
    ('sw15_090a', 'sw15_090b', 1449.72, (0, 36851), (0, 32423)),
    ('sw15_091a', 'sw15_091b', 2011.47, (0, 31504), (5373, 29500)),
]


def check(path, digest):
    with open(path, 'rb') as f:
        if not __debug__ or hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError('Check pinned versions and enable assertions')


def amplitude(a):
    assert a.shape == (300, 3) and np.isfinite(a).all()
    u = np.arange(300)-149.5
    residual = a-a.mean(axis=0)-np.outer(u, (u@a)/(u@u))
    power = np.sum(abs(np.fft.rfft(residual, axis=0)[3:10])**2)
    assert power > 0
    return np.sqrt(power)


def history(a, p, j):
    e, h = amplitude(a[j-300:j]), amplitude(a[j:j+300])
    z = p[j+299]
    assert np.isfinite([z, p[j]]).all()
    return h, (h-e)/(h+e), z, z-p[j]


def side(name, wear, a, p, marks, banned, t, k, shift):
    def window(move):
        start, end = t-65+move+shift, k+30+move+shift
        if name == 'sw15_091a':
            if start <= 6443.23 and end >= 6432:
                return
            if start > 6443.23:
                start, end = start-11.23, end-11.23
        if start < wear[0]+30 or end > wear[1]-30:
            return
        if name == 'sw14_119b' and any(start <= hi and end >= lo for lo, hi in
                                      [(1020, 1023), (2818, 2821)]):
            return
        j, l = round((start+30)*10), round((end-30)*10)
        if j < 300 or l+300 > len(a):
            return
        h, trend, depth, travel = history(a, p, j)
        count = marks.searchsorted(t+move)-marks.searchsorted(t+move-30)
        return j, l, np.array([np.log(h), trend, depth, travel, count]), h

    real = window(0)
    if real is None:
        return 'coverage', {}
    options = []
    for move in range(-10800, 10801, 30):
        if abs(move) < 120:
            continue
        if banned.searchsorted(t-65+move) != banned.searchsorted(k+30+move, 'right'):
            continue
        c = window(move)
        if c is not None:
            cost = sum(abs(c[2]-real[2])/[.5, .2, 100, 20, 20])
            options.append((cost, abs(move), move, c))
    if not options:
        return 'no control', {}
    _, _, move, ctrl = min(options)
    out = dict(move=move, options=len(options))
    for prefix, (j, l, features, h) in [('', real), ('control_', ctrl)]:
        assert j+300 <= l
        assert history(a[:l], p[:l], j)[0] == h
        assert history(np.vstack((a[:l], [0, 0, 0])), p[:l], j)[0] == h
        y = amplitude(a[l:l+300])
        out[prefix+'D'] = (y-h)/(y+h)
        out[prefix+'P'] = features[1]
        out[prefix+'gain'] = (abs(y-h)-abs(y-.8*h))/(y+h)
    out.update(dict(zip(('log_gap','trend_gap','depth_gap','travel_gap','count_gap'),
                        abs(real[2]-ctrl[2]))))
    return 'ok', out


def reconstruct(x, y):
    _, pairs = effort.templates(x, y)
    return pairs, effort.groups(x, y, pairs)


def confirmed(x, y, run, k):
    role = effort.source(x, y, run[0])
    for insert in (False, True):
        s = [t[t < k] for t in (x, y)]
        if insert:
            s = [np.append(t, k) for t in s]
        if not any(r[:12] == run[:12] for r in reconstruct(*s)[1]):
            return False
        if effort.source(*s, run[0]) != role:
            return False
    return True


def summarize(rows, label, combine=False):
    eligible = [r for r in rows if r['included']]
    if not eligible:
        print(label, 'empty')
        return
    values, dates = [], []
    for r in eligible:
        d = r['D']-r['control_D']
        values.append([r['D'], d, d-r['P']+r['control_P'], r['gain'],
                       r['gain']-r['control_gain']])
        dates.append(r['day'])
    v = np.array(values).reshape(-1, 2, 5)
    days = dates[::2]
    choices = np.array(list(itertools.product([0, 1], repeat=len(v))))
    scores = v[np.arange(len(v)), choices]
    means = {day: scores[:, np.array(days) == day].mean(axis=1) for day in sorted(set(days))}
    if combine:
        means['spring'] = (means.pop('090')+means.pop('091'))/2
    table = np.mean(list(means.values()), axis=0)
    print(label, 'n', len(v), 'assignments', len(table),
          'negative contrast', int((table[:, 1] < 0).sum()))
    print('min', table.min(axis=0).round(6), 'max', table.max(axis=0).round(6))


def main(file, folder):
    check(file, '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    pins = {f: h for h, f in (l.split() for l in
            (HERE.parent/'behaviour-labels/inputs.sha256').read_text().splitlines() if l.strip())}
    clicks = {name: set() for pair in PAIRS for name in pair[:2]}
    with open(file, 'rb') as f:
        for line in f:
            if b'sw14_' in line or b'sw15_' in line:
                _, t, name, _ = line.decode().replace('"', '').split()
                if name in clicks and np.isfinite(float(t)):
                    clicks[name].add(float(t))
    rows = []
    for first, second, offset, w1, w2 in PAIRS:
        day = first[5:8]
        times = [np.array(sorted(clicks[name])) for name in (first, second)]
        x, y = times[0], times[1]+offset
        print(day, 'trains at -120,-60,60,120,0',
              [len(reconstruct(x, y+s)[1]) for s in (-120, -60, 60, 120, 0)])
        pairs, runs = reconstruct(x, y)
        sensors, blocked = [], []
        for b, tag in enumerate((first, second)):
            path = Path(folder)/(tag+'prh10.mat')
            check(path, pins[path.name])
            mat = loadmat(path, variable_names=['A','p','fs'], squeeze_me=True)
            assert mat['fs'] == 10 and mat['A'].shape == (len(mat['p']), 3)
            sensors.append((mat['A'], mat['p']))
            blocked.append(np.unique([times[b][z[b]+i] for z in pairs for i in range(5)]))
        for n, r in enumerate(runs, 1):
            k = max(x[r[11][0]], y[r[11][1]])+3
            valid = confirmed(x, y, r, k)
            print(day, n, 'prefix', valid, 'initial maker', effort.source(x, y, r[0]))
            for shift in (0, -1, 1):
                both = []
                for b, (name, wear) in enumerate([(first,w1), (second,w2)]):
                    status, result = ('prefix', {})
                    if valid:
                        status, result = side(name, wear, *sensors[b], times[b], blocked[b],
                                              times[b][r[0][b]], k-b*offset, shift)
                    both.append(dict(day=day, train=n, shift=shift, B=name,
                                     status=status, **result))
                for row in both:
                    row['included'] = int(all(z['status']=='ok' for z in both))
                    rows.append(row)
    for shift in (0, -1, 1):
        chosen = [r for r in rows if r['shift'] == shift]
        print('exclusions', [(r['B'], r['train'], r['status']) for r in chosen if not r['included']])
        summarize(chosen, str(shift))
        if not shift:
            for day in sorted(set(r['day'] for r in chosen)):
                summarize([r for r in chosen if r['day'] == day], day)
                summarize([r for r in chosen if r['day'] != day], 'omit '+day)
            if {'090','091'} <= {r['day'] for r in chosen if r['included']}:
                summarize(chosen, 'combined', True)
    with (HERE/'cases.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in rows for k in r),
                                lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(float(v), 8) if isinstance(v, np.floating) else v
                             for k, v in row.items()})


if __name__ == '__main__':
    main(*sys.argv[1:])
