"""Check synthetic split controls by sweeping integer phase interval endpoints."""
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from random import Random
from statistics import mean, median
import sys

FILES = {
    'voices': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1',
    'delays': 'c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5',
    'decisive-A': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'decisive-B': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
}
N = 100000


def read(root, name):
    path = root/(name+'.csv.gz')
    assert sha256(path.read_bytes()).hexdigest() == FILES[name]
    with gzip.open(path, 'rt', encoding='utf-8-sig', newline='') as f:
        yield from DictReader(f)


def key(row):
    return int(row['time']), row['site'], Decimal(row['way'])


def anchors(root):
    streams = {}
    for site in 'AB':
        for row in read(root, 'decisive-'+site):
            if row['hydrophone'] != site+'1':
                continue
            k = key(row)
            assert k not in streams and k[1] == site
            marks = [Decimal(v)*10 for v in row['clicks'].split()]
            times = list(map(int, marks))
            assert times == marks and times == sorted(set(times))
            streams[k] = times
    seen = set()
    counts = Counter()
    for i, (row, check) in enumerate(zip(read(root, 'voices'), read(root, 'delays'), strict=True), 2):
        k = key(row)
        assert k not in seen and k == key(check)
        seen.add(k)
        t = k[0]
        day = (date(1970, 1, 1)+timedelta(days=(t+14400)//86400-1)).isoformat()
        assert ('2023-11-21' <= day <= '2023-12-15' or '2023-12-29' <= day <= '2024-01-10')
        assert (t+14400) % 86400 < 28800
        if k not in streams:
            continue
        ts = streams[k]
        assert len(ts) == int(row['clicks'])
        if not (float(row['share']) < .30 and float(row['quality']) >= 2 and float(row['voice']) > 5.75):
            counts['screen'] += 1
        elif min(ts) < 0 or max(ts) >= 6*N:
            counts['range'] += 1
        elif len(ts) < 36:
            counts['short'] += 1
        else:
            counts['used'] += 1
            yield i, day, ts
    assert streams.keys() <= seen
    print('anchored', len(streams), sorted(counts.items()))


def check_lists(x, y):
    if min(len(x), len(y)) < 15:
        return 'short'
    gaps = [[b-a for a, b in pairwise(v)] for v in (x, y)]
    if any(10*sum(g < 3000 for g in seq) >= len(seq) for seq in gaps):
        return 'too_close'
    if not all(3500 < median(seq) < 25000 for seq in gaps):
        return 'gap'
    a, b = [Counter(t//N for t in v) for v in (x, y)]
    if sum(a[j] >= 2 and b[j] >= 2 for j in range(6)) < 2:
        return 'exposure'
    return 'scored'


def ranks(x, y, placebo):
    # On shifting y by s, count a pair if x-y-s falls in either closed arc.
    events = defaultdict(int)
    events[0] = events[N] = 0
    baseline = pairs = 0
    for a in x:
        for b in y:
            if a//N != b//N:
                continue
            pairs += 1
            for left in (a-b-2500, a-b+600):
                lo, past = left % N, (left+1901) % N
                baseline += lo > past
                events[lo] += 1
                events[past] -= 1
    weights = Counter()
    c = baseline
    for lo, hi in pairwise(sorted(events)):
        c += events[lo]
        weights[c] += hi-lo
        if lo == 0:
            original = c
        if lo <= placebo < hi:
            rotated = c
    assert sum(weights.values()) == N and sum(n*w for n, w in weights.items()) == 3802*pairs

    def rank(z):
        return weights[z]+2*sum(w for n, w in weights.items() if n > z)
    return rank(original), rank(rotated)


def summarize(view):
    return tuple(map(mean, zip(*view)))


def show(row):
    return ' '.join(f'{float(z):.9f}' for z in row)


def run(root, detail):
    coins, offsets = Random(33351), Random(33352)
    counts = [Counter(), Counter()]
    nights = [defaultdict(list), defaultdict(list)]
    anchor_days = set()
    for i, day, ts in anchors(root):
        anchor_days.add(day)
        scores = [[], []]
        for j in range(33):
            kind = int(j > 0)
            if j == 0:
                x, y = ts[::2], ts[1::2]
            else:
                x, y = [], []
                for mark in ts:
                    (x, y)[coins.randrange(2)].append(mark)
            status = check_lists(x, y)
            counts[kind][status] += 1
            if status != 'scored':
                continue
            s, p = ranks(x, y, offsets.randrange(N))
            scores[kind].append((Fraction((s >= p)+(s > p), 2), int(5*s >= 9*N), int(5*p >= 9*N),
                                 Fraction(s, 2*N), Fraction(p, 2*N)))
        for kind, rows in enumerate(scores):
            if rows:
                avg = summarize(rows)
                nights[kind][day].append(avg)
                if detail:
                    print(' train', kind, i, day, len(rows), show(avg))
    print('input nights', len(anchor_days))
    print('comparison, original >=.90, rotated >=.90, mean original, mean rotated')
    for k, name in enumerate(('alternating', 'coins')):
        print(name, 'attempts', sum(counts[k].values()), sorted(counts[k].items()))
        daily = []
        for day, trains in sorted(nights[k].items()):
            daily.append(summarize(trains))
            print(' ', day, len(trains), show(daily[-1]))
        print(name, 'trains nights mean', sum(map(len, nights[k].values())), len(daily), show(summarize(daily)))

    a = list(range(1000, 6*N, 12000))
    b = list(range(7000, 6*N, 12000))
    print('alternating .6 s counterexample', len(a), len(b), ranks(a, b, 0)[0]/(2*N))


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--trains' in sys.argv)
