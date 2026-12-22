import hashlib
import math
import sys
from collections import Counter, defaultdict


def read(path, days):
    """S429C. Use the first listed depth at equal elapsed times."""
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
            raise ValueError('check clall.txt revision')
    data, total = defaultdict(dict), 0
    with open(path, 'rb') as f:
        next(f)
        for line in f:
            _, t, name, z = line.split()
            tag = name[1:-1].decode()
            if tag[:8] in days:
                total += 1
                data[tag].setdefault(float(t), math.nan if z == b'NA' else float(z))
    print('input', total, 'unique', sum(map(len, data.values())))
    return {tag: sorted(rows.items()) for tag, rows in data.items()}


from bisect import bisect_right
from pathlib import Path

import numpy as np
from scipy.io import loadmat

PAIRS = [('sw14_119a', 'b', 1870.17), ('sw15_061b', 'c', 3833.84),
         ('sw15_078a', 'b', 1224.22), ('sw15_090a', 'b', 1449.72)]
OFF = {'061b': 26830, '078a': 35600, '090b': 32485, '119a': 33470, '119b': 31620}


class Series:
    def __init__(self, path, times, sha):
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != sha:
                raise ValueError(path.name)
        data = loadmat(path, variable_names=['p', 'fs'])
        assert data['fs'].item() == 10
        self.p = data['p'].flatten().astype(float)
        self.end = min((len(self.p)-1)/10, OFF.get(path.name[5:9], math.inf))-30
        self.clicks = [x for x, _ in times]

    def count(self, t):
        return bisect_right(self.clicks, t) - bisect_right(self.clicks, t-30)

    def z(self, t):
        i = math.floor(10*t)
        return self.p[i-9:i+1].mean()

    def valid(self, start, end):
        i, j = math.floor(10*start)-9, math.floor(10*end)
        if i < 0 or end > self.end:
            return False
        p = self.p[i:j+1]
        return np.isfinite(p).all() and np.abs(np.diff(p)).max() <= 5


def cases(table, spec, delta):
    first, suffix, lag = spec
    second = first[:-1]+suffix
    offsets = {first: 0, second: lag+delta}
    end = min(table[k].end+offsets[k] for k in offsets)
    count = Counter()
    for a, b in ((first, second), (second, first)):
        x, y = table[a], table[b]
        for tick in range(180, int(end)+1, 30):
            u, v = tick-offsets[a], tick-offsets[b]
            if not (x.valid(u-180, u) and y.valid(v-180, v)):
                count['history'] += 1
                continue
            za, zb = x.z(u), y.z(v)
            if min(za, zb) < 150 or max(y.z(v-30), y.z(v-60))-zb > 5:
                count['depth or rise'] += 1
                continue
            na, nb = x.count(u-30), y.count(v-30)
            if min(na, nb) < 10 or y.count(v) < 5:
                count['history counts'] += 1
                continue
            flag = int(x.count(u) == 0)
            features = [za/200, zb/200, (za-x.z(u-30))/30, (zb-y.z(v-30))/30,
                        (za-x.z(u-180))/180, (zb-y.z(v-180))/180, na/50, nb/50, y.count(v)/50]
            if not y.valid(v, v+60):
                count['follow-up', flag] += 1
                continue
            target = int(zb-y.z(v+60) >= 20)
            yield first[:-1], a, tick, features, flag, target
    print(first, 'excluded', dict(count))


def score(data):
    losses = []
    for day in sorted({r[0] for r in data}):
        other = [r for r in data if r[0] != day]
        tx = np.array([r[3] for r in other])
        rates = np.array([r[4:] for r in other])
        bucket = defaultdict(list)
        for d, a, tick, x, flag, target in data:
            if d != day:
                continue
            idx = np.argsort(((tx-x)**2).sum(1), kind='stable')[:40]
            freq, p = rates[idx].mean(0)
            q0, q1 = np.clip(p+.10*(np.arange(2)-freq), 0, 1)
            q = q1 if flag else q0
            if '--rows' in sys.argv:
                print('case', a, tick, flag, target, p, q, (q-target)**2)
            bucket[a].append((flag, target, p, q, q0, q1))
        all_rows = []
        for items in bucket.values():
            f, y, p, q, q0, q1 = np.array(items).T
            mix = (sum(f)-f)/(len(f)-1) if len(f) > 1 else f
            rotated = mix*(q1-y)**2+(1-mix)*(q0-y)**2
            all_rows.extend(zip((p-y)**2, (q-y)**2, rotated, f, y, f*y, (q >= .5) != y))
        scores = np.array(all_rows)
        losses.append(scores[:, :3].mean(0))
        print(day, len(scores), 'cue, rise, both, misses', scores[:, 3:].sum(0), 'loss', losses[-1])
    print('equal date, history cue rotation', np.mean(losses, axis=0))
    gains = np.array(losses)[:, [0, 2]]-np.array(losses)[:, [1]]
    print('drop one scored date (fixed models)', (gains.sum(0)-gains)/(len(gains)-1))


if __name__ == '__main__':
    raw = read(sys.argv[1], {a[:-1] for a, _, _ in PAIRS})
    pins = Path(__file__).with_name('called-off-dives.sha256')
    hashes = {Path(f).name: h for h, f in map(str.split, pins.read_text().splitlines())}
    table = {}
    for first, last, _ in PAIRS:
        for tag in [first, first[:-1]+last]:
            name = tag+'prh10.mat'
            table[tag] = Series(Path(sys.argv[2])/name, raw[tag], hashes[name])
    for delta in [0, -3, 3]:
        print('shift', delta)
        score([r for spec in PAIRS for r in cases(table, spec, delta)])
