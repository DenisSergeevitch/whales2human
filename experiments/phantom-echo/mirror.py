"""Rebuild the six arrival times and compare gaps with Sette depth ceilings."""
from datetime import datetime, timedelta
from hashlib import file_digest
from itertools import combinations, product
from pathlib import Path
import csv
import sys
import urllib.request

import numpy as np

NAME = '1706_20170719_004046_861'
START = datetime(2017, 7, 19, 0, 40, 46, 861000)
LOG = 'DCLDE_SetteArrayDepth.csv'
BASE = 'https://storage.googleapis.com/noaa-pifsc-bioacoustic/'
PINS = {
    NAME+'.flac': 'd6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda',
    LOG: 'da68f6be018922bca7fb89643a2c19aff61c371fd1436429f4fbcc15d33f44df',
    'parent/detect.py': '36c1d24e839032fc0be06eec9ed984a67785f33a659e1c38fe73b84bf3c9adc6',
    'parent/paths.py': '776079a3c0f01604ea46d37f7cfc2a54bb64c093843f191d5c8d8d99c35ac5eb',
}
MS = 500
PIVOTS = (29120657, 29135585, 29143344)
ERROR = np.array([0, .25, .5, 1, 2])
EXTRA = np.arange(4)
SPEED = 1.44  # (c_min - U_max), m/ms


def setup(folder):
    for name, digest in PINS.items():
        path = folder/name
        if not path.exists() and '/' not in name:
            subdir = 'metadata/' if name == LOG else '1706_FLAC/'
            urllib.request.urlretrieve(BASE+subdir+name, path)
        with path.open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(name)
    sys.path.insert(0, str(folder/'parent'))
    import detect
    import paths
    return detect, paths


def depth_log(folder):
    out = {}
    with (folder/LOG).open() as f:
        for row in csv.DictReader(f):
            if row['UTCTime'].startswith('7/19/2017 0:4'):
                t = datetime.strptime(row['UTCTime'], '%m/%d/%Y %H:%M:%S')
                if START-timedelta(seconds=1) <= t < START+timedelta(seconds=61):
                    assert t not in out
                    out[t] = np.repeat([float(row[k]) for k in ('InlineDepth', 'EndDepth')], 3)
    assert len(out) == 62 and np.isfinite(list(out.values())).all()
    return out


def depths(log, sample):
    t = START+timedelta(microseconds=int(sample)*2+500000)
    center = t.replace(microsecond=0)
    return np.max([log[center+timedelta(seconds=i)] for i in (-1, 0, 1)], axis=0)


def ceiling(h, extra=1, error=.25):
    return 2*(h+extra)/SPEED + 2*error


def windows(folder, paths):
    a, b = paths.inputs(folder, NAME)
    links = paths.join(a, b, paths.config(NAME), 0)
    assert len(links) == 148
    with (folder/(NAME+'.csv')).open() as f:
        second = {(r['set'], int(r['t'])): int(r['l2']) for r in csv.DictReader(f)}

    def centers(x, y):
        return np.array([x.t+x.lag, x.t+second['A', x.t], y.t+y.lag,
                         y.t, y.t+second['B', y.t], x.t])

    for start, sizes in [(43.25, [5, 4, 3]), (57., [6, 5, 6])]:
        w, = [v for v in paths.scan(links, single=True) if v.time == start]
        assert list(map(len, w.groups)) == sizes
        groups = [[centers(x, y) for x, y in g] for g in w.groups]
        if start == 57:
            assert all(t in [row[5] for row in g] for t, g in zip(PIVOTS, groups))
        yield start, groups


def contradictions(gap, h):
    # Number of phones inconsistent, rows = error per mark, columns = depth allowance.
    e = ERROR[:, None, None]
    limits = ceiling(h, EXTRA[None, :, None], e)
    return np.sum((gap > limits+1e-10) | (gap < -2*e-1e-10), axis=2)


def evaluate(log, windows):
    # Allow neighbors just outside the minute for the local three-second windows.
    inside = [v for t, v in log.items() if START <= t < START+timedelta(seconds=60)]
    assert len(inside) == 60
    minute = np.max(inside, axis=0)
    print('depths min and max', np.min(inside, axis=0), minute)
    print('table errors', ERROR, 'extra depths', EXTRA)
    for start, groups in windows:
        for i, j in combinations(range(3), 2):
            counts = []
            for a, b in product(groups[i], groups[j]):
                x, y = sorted([a, b], key=lambda v: v[5])
                gap = (y-x)/MS
                h = depths(log, x[5])
                c = contradictions(gap, h)
                counts.append(c[1, 1])
                if x[5] in PIVOTS and y[5] in PIVOTS:
                    print('critical', i+1, j+1, 'gaps ms', gap, 'depths m', h)
                    print('ceilings', ceiling(h).round(6), 'excess ms', (gap-ceiling(h)).round(6))
                    for scope, z in [('local', h), ('minute', minute)]:
                        print(scope, 'extra m at e=.25', ((gap-.5)*SPEED/2-z).round(6),
                              'error ms at +1m', ((gap-ceiling(z, 1, 0))/2).round(6))
                        print(scope, 'contradictions', contradictions(gap, z))
            print(start, 'groups', i+1, j+1, 'pairs', len(counts),
                  'rejected', np.count_nonzero(counts), 'all phones', counts.count(6))


if __name__ == '__main__':
    folder = Path(sys.argv[1]).resolve()
    det, paths = setup(folder)
    log = depth_log(folder)
    det.write(folder, NAME)
    evaluate(log, windows(folder, paths))
