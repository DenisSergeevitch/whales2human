"""S06 depth bounds from T-3360, commit 92cb69951fc088ea991bb4534062347965cea1da."""
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple
import sys

import numpy as np
from scipy.io import loadmat

from collections import defaultdict
from decimal import Decimal, localcontext
from csv import DictReader
from bisect import bisect_left, bisect_right
S = 10**16

D = 2*S*10**6    # units in a millisecond. All increments and errors exact.
DIGESTS = ('3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
           '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')


class Config(NamedTuple):
    C: int = 1500
    U: int = 10
    V: int = 10
    w: int = 1000       # ms
    error: int = 1000   # mm
    mu: int = 500       # microseconds
    ppm: int = 100


BASE = Config()
LOOSE = Config(1450, 20, 20, 11270, 5000, 1000, 200)


def read_depth(directory):
    out = []
    for tag, check in zip('ab', DIGESTS):
        path = Path(directory)/'S06'/f'sw15_090{tag}prh10.mat'
        assert sha256(path.read_bytes()).hexdigest() == check
        src = loadmat(path, squeeze_me=True, variable_names=['p', 'fs'])
        p = src['p']
        assert src['fs'] == 10 and p.ndim == 1 and np.isfinite(p).all()
        out.append(p)
    return out


def z(p, t, end, cfg):
    i, j = [(t+s*cfg.w*S)//(100*S) for s in (-1, 1)]
    assert 30 < i <= j < min(10*end, len(p))
    a, b = max(0., float(p[i:j+1].max())).as_integer_ratio()
    return (a*1000+b-1)//b + cfg.error + 101*cfg.V


def samples(directory):
    path = Path(directory)/'S19A/dswp-2014-2016-retagged-maor-2025.csv'
    assert sha256(path.read_bytes()).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    views, tags = {}, defaultdict(list)
    with localcontext() as ctx, path.open(newline='', encoding='utf-8-sig') as stream:
        ctx.prec = 55
        for i, row in enumerate(DictReader(stream), 2):
            tag = row['Tag']
            if tag not in ('sw090a','sw090b'):
                continue
            views[i] = tag, row['REC'], row['Bout']
            t = Decimal(row['TsTo'])
            for k in range(int(row['nClicks'])):
                if k:
                    dt = Decimal(row.get(f'ICI{k}') or 0)
                    if not dt.is_finite() or dt <= 0:
                        break
                    t += dt
                stamp = t*1000*S
                assert stamp == int(stamp)
                tags[tag].append((int(stamp), i, k))
    for stream in tags.values():
        stream.sort()

    def side(h, isolated):
        data = tags[views[h][0]]
        for t, i, k in data:
            if views[i] != views[h]:
                continue
            if isolated:
                start = bisect_left(data, (t-S,))
                end = bisect_right(data, (t+S, float('inf')))
                if any(j != i for _, j, _ in data[start:end]):
                    continue
            yield t, i, k

    for h, other, m, mi in ((2092,2377,(173,174),(167,170)), (2173,2460,(311,311),(295,291))):
        for mask, one in [('full',m), ('isolated',mi)]:
            a, b = [list(side(line, mask=='isolated')) for line in (h, other)]
            assert (len(a), len(b)) == one
            for side_no, data in enumerate((a, b)):
                yield f'{h}_{mask}_{"AB"[side_no]}', side_no, data


GAPS = (10000000, 17173325, 25000000, 50000000)   # nanoseconds


def edges(pts, cfg, g, mode):
    # Rows of previous neighbours with small within-tag arrival gap.
    c, u, v = cfg[:3]
    need = (c-u)*g*(D//10**6)
    for j, (x, line, k, a) in enumerate(pts):
        row = {}
        for i in reversed(range(j)):
            y, other, l, b = pts[i]
            t = (x-y)*(D//S)
            err = 2*cfg.mu*(D//1000) + cfg.ppm*(t//10**6)
            lo, hi = t-err, t+err
            if (c+v)*hi >= need:
                break
            if lo <= 0:
                continue
            if (mode == 'within' and line != other) or (mode == 'between' and line == other):
                continue
            s = 4*a*b*D**2
            dr = mode == 'nocap' or (c*c-v*v)*lo**2 <= s
            rd = mode == 'nocap' or (need-c*hi)**2 <= (v*hi)**2+s
            row[i] = (dr, rd)
        yield row


def allowed(x, y, switches):
    # Source is the quotient and ray the remainder after dividing by 2.
    return x == 6 or y == 6 or x//2 != y//2 or (x != y and switches[x % 2])


def optimize(graph, count, delete=True):
    """A state needs to remember only marks with neighbours still unseen."""
    last = {i: j for j, row in enumerate(graph) for i in row}
    starts = {(): (0, '')}
    live = []
    opts = list(range(2*count))+([6] if delete else [])
    for j, row in enumerate(graph):
        links = [(live.index(i), val) for i, val in row.items()]
        keep = [p for p, i in enumerate(live+[j]) if last.get(i, 0) > j]
        out = {}
        for labels, (cost, word) in starts.items():
            for y in opts:
                if all(allowed(labels[p], y, pair) for p, pair in links):
                    assignment = labels+(y,)
                    key = tuple(assignment[k] for k in keep)
                    candidate = cost+(y == 6), word+str(y)
                    if key not in out or candidate < out[key]:
                        out[key] = candidate
        if not out:
            assert not delete
            return None
        live = [(live+[j])[k] for k in keep]
        starts = out
    cost, word = starts[()]
    assert word.count('6') == cost
    assert all(allowed(int(word[i]), int(word[j]), pair)
               for j, row in enumerate(graph) for i, pair in row.items())
    return cost, word


def ceiling(pts, count):
    a, b = 0, 100001
    while b-a > 1:
        g = (a+b)//2
        if optimize(list(edges(pts, BASE, g*1000, 'all')), count, False) is None:
            b = g
        else:
            a = g
    return a


def run(directory, witnesses=False):
    depths = read_depth(directory)
    if witnesses:
        print('sample,mode,g_ns,k,drops,assignment')
    else:
        print('costs for k=1,2,3 at g_ns', *GAPS)
    for name, tag, sample in samples(directory):
        if not witnesses:
            print(name, 'marks', len(sample))
        for mode in ('all', 'between', 'within', 'nocap', 'stress'):
            cfg = LOOSE if mode == 'stress' else BASE
            pts = [(t, i, k, z(depths[tag], t, (36851, 32423)[tag], cfg)) for t, i, k in sample]
            table = []
            for g in GAPS:
                graph = list(edges(pts, cfg, g, mode))
                counts = []
                for k in (1, 2, 3):
                    cost, word = optimize(graph, k)
                    counts.append(cost)
                    if witnesses:
                        print(name, mode, g, k, cost, word, sep=',')
                table.append('/'.join(map(str, counts)))
            if not witnesses:
                print(mode, *table)
                if mode == 'all':
                    print('zero-cost ceilings us 100000=censored', *(ceiling(pts, k) for k in (1, 2, 3)))


if __name__ == '__main__':
    run(sys.argv[1], '--witnesses' in sys.argv)
