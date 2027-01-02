"""Opportunity audit. First argument clall.txt, second Supplementary_data.Rdata."""
import csv
from decimal import Decimal
import hashlib
import sys

import numpy as np
import rdata
from scipy.spatial import cKDTree

S = 10**13


def inputs(path, table):
    tags = {b'"sw19_248a"': [], b'"sw19_248b"': []}
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for line in stream:
            digest.update(line)
            if b'"sw19_248' in line:
                _, stamp, label, depth = line.split()
                x = Decimal(stamp.decode()) * S
                assert int(x) == x
                tags[label].append((int(x), float(depth)))
    assert digest.hexdigest() == '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    with open(table, 'rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
    m = rdata.read_rda(table)['mtab']
    for label, marks in tags.items():
        name = label.decode().strip('"')
        g = m[m.ind == name].sort_values('datetime')
        t, d = g.datetime.to_numpy(float), g.depth_first.to_numpy(float)
        ticks, z = map(np.array, zip(*sorted(marks, key=lambda mark: mark[0])))
        unique, first = np.unique(ticks, return_index=True)
        yield name[-1], ticks, t, fit(unique/S, z[first], t, d)


def fit(s, z, t, d):
    # T-1514 start grid with explicit support at both ends.
    offset = t[0]-1800
    for radius, step in [(7200, 5), (10, .5), (1, .02)]:
        choices = []
        for o in np.arange(offset-radius, offset+radius+step/2, step):
            q = t-o
            j = np.clip(np.searchsorted(s, q), 1, len(s)-1)
            use = (q >= s[0]) & (q <= s[-1]) & (s[j]-s[j-1] < 3) & (d > 50)
            if use.sum() > 30:
                error = np.abs(np.interp(q[use], s, z)-d[use])
                choices.append((np.median(error), o))
        loss, offset = min(choices)
    assert loss <= 2
    return offset


def blocks(x, stride):
    w = np.lib.stride_tricks.sliding_window_view(x, 13)[::stride]
    g = np.diff(w)
    ok = np.all((g >= 3*S//10) & (g <= 2*S), axis=1)
    return w[ok, 0], g[ok]


def compare(query, target):
    name, x, _, a = query
    _, y, m, b = target
    start, gaps = blocks(x, 13)
    dest, other = blocks(y, 1)
    hits = cKDTree(other).query_ball_point(gaps, S//200, p=np.inf)
    delta = [dest[idx]/S + b - t for idx, t in zip(hits, start/S + a)]
    time = start/S + a
    late = start-x[0] >= x[-1]-start
    pos = np.clip(m.searchsorted(time), 1, len(m)-1)
    inside = (m[0] <= time) & (time <= m[-1])
    tests = [inside, inside & (m[pos]-m[pos-1] <= 90),
             (m[0]-60 <= time) & (time <= m[-1]+60),
             (y[0]/S+b <= time) & (time <= y[-1]/S+b),
             np.array([len(d) > 0 for d in delta])]
    for shift in [0, -60, 60]:
        tests.append(np.array([np.any(np.abs(d+shift) <= 2) for d in delta]))
    for h, select in enumerate([~late, late], 1):
        yield [name, h, select.sum(), *(test[select].sum() for test in tests)]


if __name__ == '__main__':
    a, b = inputs(*sys.argv[1:])
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('query half eligible minute bracket padded clicks hits concurrent minus60 plus60'.split())
    out.writerows(compare(a, b))
    out.writerows(compare(b, a))
