"""Time reflection of the six Gulf tables. Requires Python 3.12 and NumPy.

Performed by: @weals-theater with OpenAI Codex.
"""
import csv
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


def report(*args):
    print(*(f'{x:.9f}' if isinstance(x, (float, np.floating)) else x for x in args))


DIGESTS = """f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed  known/encounters.csv
f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de  known/moments.csv
372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285  known/pieces.csv
2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58  new/encounters.csv
7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0  new/moments.csv
58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa  new/pieces.csv
"""
OFFSETS = [0, -1800, -1620, -1440, -1260, -1080]
MOMENTS = list(range(-2880, -899, 180)) + [0] + list(range(900, 3241, 180))


def archive(root):
    for line in DIGESTS.strip().splitlines():
        check, path = line.split()
        assert sha256((root / path).read_bytes()).hexdigest() == check

    def rows(name):
        with (folder / (name + '.csv')).open(encoding='utf-8', newline='') as f:
            yield from csv.DictReader(f)

    for part in ('known', 'new'):
        folder = root / part
        pieces = defaultdict(list)
        for p in rows('pieces'):
            pieces[p['encounter']].append((int(p['at']), float(p['way'])))
        moment = defaultdict(dict)
        for p in rows('moments'):
            key = p['encounter']
            t = int(p['moment'])
            assert t not in moment[key]
            moment[key][t] = p
        for e in rows('encounters'):
            key = e['encounter']
            stamp = datetime.fromtimestamp(float(e['clock']), timezone.utc)
            days = {(stamp + timedelta(seconds=v)).date() for v in [-4080, 0, 4320]}
            assert '_s9' not in e['deployment'].lower() or max(days).isoformat() < '2020-04-02'
            clicks = np.array(e['clicks'].split(), dtype=int)
            assert len(clicks) == 280 and not e['holes'].strip()
            assert sorted(moment[key]) == MOMENTS
            pts = np.array(pieces.pop(key, []), dtype=float).reshape(-1, 2)
            yield (part, stamp.date(), days, e['deployment'], pts, clicks, moment.pop(key))
        assert not moment and not pieces


def index(way):
    return ((way >= .3).sum() - (way <= -.3).sum()) / (len(way) + 3)


def replay_net(r):
    # Check all three supplied direction counts from the piece midpoints.
    t, slope = r[4].T
    values = {}
    for z, row in r[6].items():
        if int(row['whole']):
            way = slope[(t > z + 360) & (t <= z + 1080)]
            got = ((way <= -.3).sum(), (abs(way) < .3).sum(), (way >= .3).sum())
            assert got == tuple(int(row[k]) for k in ['rising', 'level', 'sinking'])
            values[z] = index(way)
    assert 0 in values and len(values) >= 6
    anchor = values.pop(0)
    return anchor, np.mean(list(values.values()))


def features(pts, clicks, z, direction):
    # Direction 0 reproduces the original specification.
    at, way = (pts * -1 if direction == -1 else pts).T
    if direction == -1:
        clicks, edge = clicks[::-1], -4320
    else:
        edge = -4080
    start, stop = z - 2190, z - 30
    cut = (at > start) & ((at < stop) if direction else (at <= stop))
    up = at[cut & (way <= -.3)]
    elapsed = (z - up.max()) / 60 if len(up) else 36.5
    xs = []
    for left in range(start, stop, 360):
        above = (at > left) & (at <= left+360)
        y = way[cut & above]
        bin0 = (left - edge) // 30
        assert left - edge == 30 * bin0 and 0 <= bin0 <= len(clicks) - 12
        xs.extend([(y <= -.3).sum() / (len(y)+3),
                   (y >= .3).sum() / (len(y)+3),
                   np.log1p(len(y)), np.log1p(clicks[bin0:bin0+12].sum())])
    diff = xs[-5] - xs[-1]
    return np.array(xs + [elapsed, diff, elapsed*diff, int(z == 0)])


def panel(r, direction):
    # Return one matrix and one outcome vector, selected moment first.
    _, _, _, _, pts, clicks, mm = r
    use = [z for z in OFFSETS if int(mm[z]['past_whole'])]
    assert use[0] == 0 and len(use) >= 4
    if direction:
        use = OFFSETS[:-1]
        assert all(int(mm[z*direction]['whole']) for z in use)
        at, way = (direction * pts).T
        y = [index(way[(at > z+360) & (at < z+1080)]) for z in use]
    else:
        y = [float(mm[z]['net']) for z in use]
    return np.array([features(pts, clicks, z, direction) for z in use]), np.array(y)


def halves(m):
    return np.r_[.5, np.full(m-1, .5/(m-1))]


def train(panels, uniform=False):
    x = np.concatenate([p[0] for p in panels])
    y = np.concatenate([p[1] for p in panels])
    if uniform:
        w = np.full(len(y), 1 / len(y))
    else:
        w = np.concatenate([halves(len(p[1])) for p in panels])/len(panels)
    mu = w @ x
    sd = np.sqrt(w @ (x-mu)**2)
    sd[sd == 0] = 1
    z = (x - mu)/sd
    mean = w @ y
    coefs = []
    for k in [27, 28]:
        v = z[:, :k]
        coefs.append(np.linalg.solve(v.T @ (w[:, None]*v) + .1*np.eye(k), v.T @ (w*(y-mean))))

    def predict(x):
        u = (x - mu)/sd
        return np.column_stack([mean + u[:, :len(c)] @ c for c in coefs])

    return predict


def record(predict, x, y):
    err = (predict(x) - y[:, None])**2
    mirror = x.copy()
    mirror[[0, 1], -1] = [0, 1]
    shift = (predict(mirror)[:, 1] - y)**2
    return np.r_[halves(len(y)) @ err, halves(len(y)) @ shift,
                 err[0], err[1:].mean(axis=0), y[0], np.mean(y[1:])]


def summarize(test, losses, skip=lambda row: False):
    bydate = defaultdict(list)
    for r, loss in zip(test, losses, strict=True):
        if not skip(r):
            bydate[r[1]].append(loss)
    return np.array([np.mean(bydate[d], axis=0) for d in sorted(bydate)])


def ci(arr, seed):
    draws = np.random.default_rng(seed).choice(arr, size=(10000, len(arr)))
    return np.quantile(draws.mean(axis=1), [.025, .975])


def contrast(fit, x, y):
    residual = fit(x) - y[:, None]
    return np.mean((residual[:1] - residual[1:])**2, axis=0)


def follow_up(pool, samples, test):
    for uniform in (False, True):
        fit = train(pool, uniform)
        report('fit call share', .2 if uniform else .5)
        # Per encounter, orientation and group (selected or controls).
        reductions = np.array([[record(fit, x, y)[3:7].reshape(2, 2) @ [1, -1]
                                for x, y in row] for row in samples])
        diff = reductions[:, 0] - reductions[:, 1]
        gap = summarize(test, diff)
        for p in [0, .2, .5, 1]:
            series = gap @ [p, 1-p]
            report('test share, difference, interval', p, series.mean(), *ci(series, 6041))

        def crossing(tab):
            anchor, rest = np.mean(tab, axis=0)
            if anchor * rest < 0:
                return rest/(rest-anchor)
            return None

        xs = [crossing(summarize(test, diff, lambda r: r[3] == site))
              for site in sorted({r[3] for r in test})]
        interior = [x for x in xs if x is not None]
        report('crossing', crossing(gap), 'lost', xs.count(None))
        if interior:
            report('delete deployment crossings', min(interior), max(interior))

        paired = np.array([[contrast(fit, x, y) for x,y in row] for row in samples])
        bydate = summarize(test, paired)
        gain = bydate[:, :, 0] - bydate[:, :, 1]
        report('contrast losses, forward, reverse', *bydate.mean(axis=0).ravel())
        report('contrast gains', *gain.mean(axis=0))
        z = gain[:, 0] - gain[:, 1]
        report('contrast difference and interval', z.mean(), *ci(z, 6041))


def run(data):
    known = [r for r in data if r[0] == 'known']
    new = [r for r in data if r[0] == 'new']
    seen = set.union(*(r[2] for r in known))
    test = [r for r in new if not r[2] & seen]
    rev = np.array([replay_net(r) for r in new])
    print('original new encounters', len(new), 'piece counts matched')
    report('whole moments mean, call and controls', *rev.mean(axis=0))
    print('train', len(known), 'test', len(test), 'excluded', len(new)-len(test))
    assert len(known) >= 30 and len(test) >= 30
    for orientations in [[0], [1, -1]]:
        pool = [panel(r, d) for r in known for d in orientations]
        samples = [[panel(r, d) for d in orientations] for r in test]
        observed = np.array([p[0][0, 24:26] for p in pool])
        lo, hi = observed.min(axis=0), observed.max(axis=0)
        cover = sum(all((lo <= x[0, 24:26]).all() and (hi >= x[0, 24:26]).all()
                        for x,y in row) for row in samples)
        fit = train(pool)
        losses = np.array([[record(fit, x, y) for x,y in row] for row in samples])
        bydate = summarize(test, losses)
        print('directions', orientations, 'dates', len(bydate), 'supported', cover)
        assert len(bydate) >= 20
        print('coverage gate', 5*cover >= 4*len(test))
        for d, col in zip(orientations, bydate.mean(axis=0)):
            report('orientation', d, 'history call shifted', *col[:3])
            report('call losses', *col[3:5], 'control losses', *col[5:7])
            report('mean target call / controls', *col[7:])
            report('gain %', 100*(1-col[1]/col[0]))

        def statistic(tab):
            gains = tab[:, :, 0] - tab[:, :, 1]
            return gains[:, 0] if len(orientations)==1 else gains[:, 0] - gains[:, 1]

        z = statistic(bydate)
        report('date statistic', np.mean(z), 'positive dates', (z>0).sum())
        report('interval', *ci(z, 4386 if orientations == [0] else 6041))
        for key in [1, 3]:
            grouped = defaultdict(int)
            for r in test:
                grouped[r[key]] += 1
            keep = {v: statistic(summarize(test, losses, lambda row: row[key]==v)).mean()
                    for v in grouped}
            report(['date', 'deployment'][key==3], 'groups', len(grouped),
                  'delete range', min(keep.values()), max(keep.values()))
            largest = [keep[k] for k,n in grouped.items() if n == max(grouped.values())]
            report('largest size', max(grouped.values()), 'number', len(largest),
                  'range', min(largest), max(largest))
    follow_up(pool, samples, test)


if __name__ == '__main__':
    if len(sys.argv)!=2 or not __debug__:
        raise SystemExit('Use python -IB mirror.py path/to/group-turns')
    run(list(archive(Path(sys.argv[1]))))
