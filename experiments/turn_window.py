"""One marked series on two wearers. Which turn forecast improves?"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

NS = 10**9
TICK = NS//10
PAIRS = [('14_119a', '14_119b', -1870161), ('15_078a', '15_078c', -2466838),
         ('15_090a', '15_090b', -1449715), ('15_091a', '15_091b', -2000202)]
STOP = {'119a': 33470, '119b': 31620, '078a': 35600, '090b': 32485}


def checked(root, name):
    for pin in ('inputs.sha256', 'paired-opening.sha256', 'recipient-pace.sha256'):
        for row in Path(__file__).with_name(pin).read_text().splitlines():
            if row and row.split()[-1].split('/')[-1] == name:
                assert sha256((root/name).read_bytes()).hexdigest() == row.split()[0]
                return root/name
    raise KeyError(name)


@dataclass(frozen=True)
class Mark:
    i: int
    tag: str
    time: int
    gaps: tuple
    focal: str
    role: int
    name: str


def read(root):
    rec = defaultdict(list)
    with checked(root, 'dswp-2014-2016-retagged-maor-2025.csv').open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            def ns(key):
                return round(Decimal(r[key])*NS)
            k, t, n = r['Tag'][2:], ns('TsTo'), int(r['nClicks'])
            g = tuple(ns('ICI'+str(j)) for j in range(1, n)) if 3 <= n <= 41 else ()
            a = r['Focal']
            role = 1 if a == '1.0' and r['Whale'] == '1' else (
                0 if a == '0.0' and r['Whale'] not in ('', '1') else -1)
            rec[k].append(Mark(i, k, t, g, a, role, r['Name']))
    return rec


def align(left, right, dt):
    assert all(any(v.role == 1 for v in group) for group in (left, right))
    ambiguous, count, hits = set(), Counter(), []
    for x, y in product(left, right):
        if not x.gaps or len(x.gaps) != len(y.gaps) or min(x.gaps+y.gaps) <= 0:
            continue
        if any(abs(a-b) > 2000000 for a, b in zip(x.gaps, y.gaps)):
            continue
        if x.role == y.role == 1:
            ambiguous.update([x.i, y.i])
        start = y.time-x.time-dt*10**6
        err = max(abs(start), abs(start+sum(y.gaps)-sum(x.gaps)))
        if err <= NS//2:
            count.update([x.i, y.i])
            hits.append((x, y, err))
    for x, y, e in sorted(hits, key=lambda a: a[0].time):
        if count[x.i] == count[y.i] == 1 and not ambiguous.intersection([x.i, y.i]):
            if {x.role, y.role} == {0, 1}:
                yield (x, y) if x.role else (y, x), (x.time, y.time), e


def posture(root, code, marks, sign):
    data = loadmat(checked(root, 'sw'+code+'prh10.mat'), squeeze_me=True,
                   variable_names=['head', 'pitch', 'roll', 'p', 'fs'])
    assert data['fs'] == 10
    stop = 10*(STOP.get(code[3:], 100000)-30)
    depth = data['p'][:stop]
    ang = np.column_stack([data[k][:stop] for k in ('head', 'pitch', 'roll')])
    ang[:, 1] *= sign
    finite = np.isfinite(ang).all(1) & np.isfinite(depth)
    ang[~finite] = 0.
    rot = Rotation.from_euler('ZYX', ang).as_matrix()
    starts = [[r.time for r in marks if r.focal == voice] for voice in ('1.0', '0.0')]

    @lru_cache(None)
    def motion(t):
        def distance(stride, axis=False):
            m = rot[t:t+21:stride]
            overlap = m[:-1]*m[1:]
            c = overlap[:, :, 0].sum(1) if axis else (overlap.sum((1, 2))-1)/2
            return np.degrees(np.arccos(c.clip(-1, 1))).sum()/2
        return np.array([distance(5), distance(20), distance(1), distance(10), distance(5, True)])

    @lru_cache(None)
    def history(t):
        if t < 40 or t+40 >= len(depth) or not finite[t-40:t+41].all():
            return
        flags = [any((t-40)*TICK <= x < t*TICK for x in group) for group in starts]
        return np.r_[depth[t]/10, (depth[t]-depth[t-40])/2, np.log1p(motion(t-40)[:2]),
                     np.log1p(motion(t-20)[:2]), flags]

    def forecast(t):
        h = history(t)
        if h is None:
            return
        scores = []
        for lag in range(120, 1201, 60):
            target = history(t-lag)
            if target is not None:
                scores.append((np.round(abs(h-target).sum(), 8), lag))
        if len(scores) >= 5:
            lags = [k for _, k in sorted(scores)[:5]]
            median = np.median([motion(t-k+20) for k in lags], axis=0)
            return lags, np.stack([motion(t-20), motion(t+20), median])
    return forecast


def effect(data):
    # Roles x origins (call, -6, +6) x fields (prior, observed, forecast).
    observed, base = data[:, :, 1], data[:, :, 2]
    error = np.log1p(observed)
    loss = (error-np.log1p(base))**2
    cut = (error-np.log1p(.9*base))**2
    gain = loss-cut
    centered = gain[..., 0]-gain[..., 1:].mean(-1)
    a, b = gain[..., 0]
    return np.r_[data[:, 0, :].flatten(), loss[:, 0], cut[:, 0], a, b, b-a,
                 centered[0], centered[1], centered[1]-centered[0]]


def collect(root, rec, x, y, offset, sign):
    left, right = rec[x[3:]], rec[y[3:]]
    funcs = {code[3:]: posture(root, code, rec[code[3:]], sign) for code in (x, y)}
    issue, taken, rows = Counter(), None, []
    for (a, b), times, err in align(left, right, offset):
        grp = rec[b.tag]
        if any(r.i != b.i and r.time == b.time for r in grp):
            issue['tie'] += 1
            continue
        if any(r.focal == '0.0' and 0 < b.time-r.time <= 4*NS for r in grp):
            issue['recent'] += 1
            continue
        pairs = [[funcs[v.tag](v.time//TICK+lag) for lag in (0, -60, 60)] for v in (a, b)]
        if any(z is None for views in pairs for z in views):
            issue['coverage'] += 1
            continue
        issue['score'] += 1
        data = np.array([[z[1] for z in views] for views in pairs])
        lags = [','.join(map(str, z[0])) for views in pairs for z in views]
        isolated = taken is None or min(t-u for t, u in zip(times, taken)) >= 12*NS
        if isolated:
            taken = times
        reply = any(r.role == 1 and 0 < r.time-b.time <= 4*NS for r in grp)
        flags = int(err <= TICK), int(isolated), int(reply)
        name, = {v.name for v in grp if v.role == 1}
        print('case', sign, a.i, b.i, *flags, *lags, *data[:, :, :, 0].flatten())
        rows.append((flags, a.name, name, data))
    print('flow', sign, x[3:6], sum(issue.values()), dict(issue))
    return rows


def summary(label, byday, j=0, screen=None):
    results = []
    for day, rows in byday.items():
        subset = [r for r in rows if screen is None or r[0][screen]]
        if not subset:
            print('empty', label, day)
            continue
        z = np.array([effect(v[-1][:, :, :, j]) for v in subset])
        v = z.mean(0)
        results.append(v)
        print('date', label, day, len(z), sum(z[:, -4] > 1e-10), sum(z[:, -4] < -1e-10),
              *v)
    if not results:
        return
    results = np.array(results)
    mean = results.mean(0)
    d = results[:, -4]
    tail = np.mean([np.mean(d*s) >= d.mean()-1e-10
                    for s in product([-1, 1], repeat=len(results))])
    print('summary', label, len(results), *mean, 'tail', tail)
    if len(d) > 1:
        for i, row in enumerate(results):
            print('omit', label, i, *((mean*len(d)-row)/(len(d)-1))[-6:])


def run(root, late):
    rec = read(root)
    for sign in (-1, 1):
        panel = {a[3:6]: collect(root, rec, a, b, dt, sign)
                 for a, b, dt in (PAIRS if late else PAIRS[:-1])}
        summary('primary' if sign < 0 else 'positive', panel)
        if sign < 0:
            for j, label in enumerate(['net', 'fine', 'coarse', 'axis'], 1):
                summary(label, panel, j)
            for i, label in enumerate(['tight', 'spaced', 'reply']):
                summary(label, panel, screen=i)
            print('wearers', Counter((a, b) for rows in panel.values() for _, a, b, _ in rows))


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--april' in sys.argv)
