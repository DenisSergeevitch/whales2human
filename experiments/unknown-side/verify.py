"""Second calculation, using scalar interval matching and direct sine projections."""
from bisect import bisect_left as left, bisect_right as right
from collections import Counter
import csv
import hashlib
from itertools import product
from math import log, isfinite
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent
PAIRS = [
    ('sw14_119a', 'sw14_119b', 1870.17, (697, 33363), (0, 31572)),
    ('sw15_061b', 'sw15_061c', 3833.84, (0, 26738), (0, 21743)),
    ('sw15_090a', 'sw15_090b', 1449.72, (0, 36851), (0, 32423)),
    ('sw15_091a', 'sw15_091b', 2011.47, (0, 31504), (5373, 29500)),
]
index = np.arange(300)
basis = np.column_stack((index, np.ones(300)))
wave = np.outer(np.arange(3, 10), index)*np.pi/150
freq = np.vstack((np.cos(wave), np.sin(wave)))
# Regress time and intercept out of the basis instead of the samples.
project = freq-(basis@np.linalg.lstsq(basis, freq.T, rcond=None)[0]).T


def digest(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def trains(x, y):
    hits = set()
    for i in range(len(x)-4):
        dx = [x[u+1]-x[u] for u in range(i, i+4)]
        if min(dx) <= .2:
            continue
        for j in range(left(y, x[i]-3), min(len(y)-4, left(y, x[i]+3))):
            if all(abs(y[j+k+1]-y[j+k]-d) < .002 for k, d in enumerate(dx)):
                hits.update((i+k, j+k) for k in range(5))
    runs = []
    for i, j in sorted(hits):
        for run in reversed(runs):
            u, v = run[-1]
            if x[i]-x[u] <= 60 and abs(y[j]-x[i]-(y[v]-x[u])) < .02:
                run.append((i, j))
                break
        else:
            runs.append([(i, j)])
    return hits, runs


def candidate(data, sensor, wear, marks, ban, first, issue, shift):
    a, z = data
    options = []
    for step in (0, *range(-360, -3), *range(4, 361)):
        u, v = first+step*30, issue+step*30
        if step and left(ban, u-65) != right(ban, v+30):
            continue
        start, stop = u-65+shift, v+30+shift
        if sensor == 'sw15_091a':
            if stop >= 6432 and start <= 6443.23:
                continue
            if start > 6443.23:
                start -= 11.23
                stop -= 11.23
        if start < wear[0]+30 or stop > wear[1]-30:
            continue
        if sensor == 'sw14_119b' and any(start <= hi and stop >= lo
                                          for lo, hi in [(1020,1023),(2818,2821)]):
            continue
        i = round(start*10)
        j = round((stop-30)*10)
        e, h = [np.linalg.norm(project@a[k:k+300]) for k in (i, i+300)]
        features = (z[i+599], z[i+599]-z[i+300], log(h), (h-e)/(h+e),
                    left(marks, u)-left(marks, u-30))
        if not step:
            real = features, h, j
        else:
            loss = sum(abs(p-q)/s for p, q, s in zip(features, real[0], (100,20,.5,.2,20)))
            options.append((loss, abs(step), step, features, h, j))
    _, _, step, features, h, j = min(options)
    out = {'move': step*30, 'options': len(options)}
    for pre, (f, amp, at) in [('',real), ('control_', (features,h,j))]:
        ratio = np.linalg.norm(project@a[at:at+300])/amp
        out[pre+'D'] = (ratio-1)/(ratio+1)
        out[pre+'gain'] = (abs(ratio-1)-abs(ratio-.8))/(ratio+1)
        out[pre+'P'] = f[3]
    return out


def bounds(values, days):
    weights = np.array([1/(4*Counter(days)[day]) for day in days])
    spread = weights*abs(values[:, 0, 0]-values[:, 1, 0])
    print('contrast widths by train', spread.round(6))
    patterns = list(product((0, 1), repeat=len(days)))
    # Zero-based B index is 1 for maker position 1, otherwise 0.
    edge = (None,1,1,1,0,1,None,1)
    accel = (0,0,0,0,1,1,0,1)
    groups = {'all': [], 'edge': [], 'one error allowed': [], 'sensor': [], 'fixed per day': []}
    for p in patterns:
        score = weights@values[np.arange(len(days)), p]
        errors = sum(w is not None and w != b for w, b in zip(edge, p))
        groups['all'].append(score)
        if errors == 0:
            groups['edge'].append(score)
        if errors <= 1:
            groups['one error allowed'].append(score)
        if p == accel:
            groups['sensor'].append(score)
        if len(set(zip(days, p))) == 4:
            groups['fixed per day'].append(score)
    for name, scores in groups.items():
        s = np.array(scores)
        print(name, len(s), 'negative', int(sum(s[:,0] < 0)),
              'contrast and gain', s.min(axis=0).round(7), s.max(axis=0).round(7))


def main(file, folder):
    if not __debug__ or digest(file) != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError('Check CLALL and enable assertions')
    with (ROOT/'cases.csv').open() as f:
        results = {(r['B'], int(r['train']), int(r['shift'])):r for r in csv.DictReader(f)}
    pins = (ROOT.parent/'behaviour-labels/inputs.sha256').read_text().splitlines()
    tags = {tag:set() for row in PAIRS for tag in row[:2]}
    with open(file, 'rb') as f:
        for line in f:
            if b'sw14_' in line or b'sw15_' in line:
                _, t, name, _ = line.split()
                tag = name.decode().strip('"')
                if tag in tags and isfinite(float(t)):
                    tags[tag].add(float(t))
    values, days, checked = [], [], 0
    for first, second, dt, w, v in PAIRS:
        x, y = sorted(tags[first]), sorted(tags[second])
        both = [u+dt for u in y]
        hits, runs = trains(x, both)
        sensors, banned = [], []
        for b, tag in enumerate((first, second)):
            path = Path(folder)/(tag+'prh10.mat')
            assert digest(path)+'  '+path.name in pins
            obj = loadmat(path, variable_names=['p','A','fs'])
            assert obj['fs'].item() == 10
            sensors.append((obj['A'], obj['p'].flatten()))
            banned.append(sorted({(x,y)[b][h[b]] for h in hits}))
        for n, run in enumerate([r for r in runs if len(r) >= 12], 1):
            k = max(x[run[11][0]], both[run[11][1]])+3
            support = []
            for extra in ([], [k]):
                _, parts = trains(x[:left(x,k)]+extra, both[:left(both,k)]+extra)
                support.append(max([len(set(run[:12]).intersection(p)) for p in parts]+[0]))
            if min(support) < 12:
                print('prefix failure', first, n, support)
            else:
                days.append(first[5:8])
            for b, tag in enumerate((first, second)):
                marks = (x,y)[b]
                for shift in (0,-1,1):
                    r = results[tag,n,shift]
                    checked += 1
                    if min(support) < 12:
                        assert r['status'] == 'prefix'
                        continue
                    out = candidate(sensors[b], tag, (w,v)[b], marks, banned[b],
                                    marks[run[0][b]], k-b*dt, shift)
                    assert r['status'] == 'ok' and int(r['included']) == 1
                    for col, val in out.items():
                        assert abs(float(r[col])-val) < 1e-8, (tag,n,shift,col,val,r[col])
                    if not shift:
                        values.append([out['D']-out['control_D'], out['gain']])
    assert checked == len(results)
    print('verified', checked)
    bounds(np.array(values).reshape(-1,2,2),days)


if __name__ == '__main__':
    main(*sys.argv[1:])
