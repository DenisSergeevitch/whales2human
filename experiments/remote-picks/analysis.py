"""How much of local order evidence also appears as remote selections?
Eligibility and endpoint checks adapted from #5905, same sources as #3029.
"""
from random import Random
from statistics import mean
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple
import csv
import gzip

ROOT = Path(__file__).resolve().parents[1]
DIGEST = {
    'who-clicks/voices.csv.gz': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1',
    'who-clicks/decisive-A.csv.gz': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'who-clicks/decisive-B.csv.gz': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
    'who-clicks/delays.csv.gz': 'c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5',
    'who-clicks/development.csv.gz': '18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5',
    'pace-on-new-nights/arrivals.csv': '5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57',
}
LIMIT = 30000
TOL = 400


class Run(NamedTuple):
    site: str
    line: int
    angle: D
    pulse: D | None
    centre: frozenset
    local: tuple
    gap: D


def read(name):
    path = ROOT / name
    assert sha256(path.read_bytes()).hexdigest() == DIGEST[name]
    loader = gzip.open if path.suffix == '.gz' else open
    with loader(path, 'rt', newline='') as fp:
        return list(csv.DictReader(fp))


def key(row):
    return int(row['time']), row['site'], D(row['way'])


def tenths(v):
    x = 10*D(v)
    assert int(x) == x
    return int(x)


def difference(x, y):
    gap = abs(x.angle-y.angle)
    return min(gap, 360-gap)


def allowed(x, y):
    return (x.pulse is not None and y.pulse is not None and
            abs(x.pulse-y.pulse) >= D('.100') and difference(x,y) >= 3)


def groups(panel):
    arr = defaultdict(dict)
    if panel == '2942':
        rows = read('who-clicks/voices.csv.gz')
        index = {key(r): i for i, r in enumerate(rows, 2)}
        assert len(index) == len(rows)
        assert all(key(r) == key(t) for r,t in
                   zip(rows, read('who-clicks/delays.csv.gz'), strict=True))
        for site in 'AB':
            for r in read(f'who-clicks/decisive-{site}.csv.gz'):
                i, channel = index[key(r)], r['hydrophone']
                assert r['site'] == site and channel not in arr[i]
                arr[i][channel] = frozenset(map(tenths, r['clicks'].split()))
    else:
        rows = read('who-clicks/development.csv.gz')
        for r in read('pace-on-new-nights/arrivals.csv'):
            i = int(r['line'])
            assert i not in arr
            arr[i] = {c: frozenset(map(int, r[c].split())) for c in ('A1', 'B1', 'C')}
    represented = set(arr)
    result = defaultdict(list)
    screen = defaultdict(list)
    for i, r in enumerate(rows, 2):
        t, side, angle = key(r)
        if D(r['share']) >= D('0.300'):
            continue
        z = D(r['voice'+side])
        clear = z.is_finite() and z > D('5.75') and D(r['quality'+side]) >= 2
        d = arr.get(i, {})
        row = Run(side, i, angle, z if clear else None, d.get('C', frozenset()),
                  tuple(sorted(d.get(side+'1', ()))), D(r['gap']))
        if int(r['channels']) >= 4:
            screen[t].append(row)
        if row.centre:
            result[t].append(row)
    if panel == '2956':
        valid = {t for t,g in screen.items() if len({r.site for r in g}) == 2
                 and any(x.site == y.site and allowed(x,y) for x,y in combinations(g,2))}
        assert len(valid) == 30
        assert represented == {i for i,r in enumerate(rows, 2) if key(r)[0] in valid}
    # Keep remote selections even for lines omitted from the query roster.
    by_minute = defaultdict(list)
    for i, sensors in arr.items():
        t, s, _ = key(rows[i-2])
        by_minute[t].append((s, sensors))
    return result, by_minute


def choices(runs):
    for q in runs:
        other = [x for x in runs if x.site != q.site]
        plausible = [x for x in other if len(q.centre & x.centre) >= 3]
        if len(plausible) != 1:
            continue
        i = plausible[0]
        k = len(i.centre & q.centre)
        if k < 8 or 2*k < max(len(q.centre), len(i.centre)):
            continue
        if any(x.site == q.site and x != q and len(x.centre & i.centre) >= 3 for x in runs):
            continue
        rivals = [x for x in other if x != i and allowed(x,i) and len(i.centre & x.centre) <= 2]
        if rivals:
            yield q, i, min(rivals, key=lambda x: (difference(x,i), x.line))


def direct(q, r):
    """Independent check using upper lag endpoints and two pointers."""
    lags = {LIMIT}
    for a, b in product(q, r):
        end = a-b+TOL
        if -LIMIT <= end <= LIMIT:
            lags.add(end)
    value = 0
    for lag in lags:
        i = j = n = 0
        while i < len(q) and j < len(r):
            d = q[i]-r[j]-lag
            if d > TOL:
                j += 1
            elif d < -TOL:
                i += 1
            else:
                n += 1
                i += 1
                j += 1
        value = max(value, n)
    return value, max(len(q), len(r))


def outcome(scores, empty):
    if empty:
        return 'empty'
    (a, b), (c, d) = scores
    return 'hit' if a*d > b*c else 'tie' if a*d == b*c else 'rival'


def masks(copies):
    out = {'A':set(), 'B':set()}
    for site, signals in copies:
        other = 'A' if site == 'B' else 'B'
        out[other].update(signals.get(other+'1', ()))
    return out


def masked(row, copies, m):
    flags = tuple(x in m[row.site] for x in row.local)
    assert flags == tuple(any(x in signals.get(row.site+'1', ()) for side,signals in copies
                              if side != row.site) for x in row.local)
    return flags


def threshold(a, b):
    return all(y-x > 2*TOL for z in (a,b) for x,y in zip(z, z[1:]))


class Search:
    """Every possible edge is stored in increasing order of delay.
    If both lists have gaps over 2*TOL then all edges in one admissible
    window are disjoint and ordered. Otherwise take an ordered subset.
    """
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.events = sorted((a-b, 1 << i, 1 << j) for i,a in enumerate(x)
                             for j,b in enumerate(y) if abs(a-b) <= LIMIT+TOL)
        self.simple = threshold(x, y)

    def best(self, xkeep, ykeep):
        n = max(xkeep.bit_count(), ykeep.bit_count())
        best = 0
        if self.simple:
            ds = [d for d,i,j in self.events if xkeep & i and ykeep & j]
            lo = 0
            for hi, d in enumerate(ds):
                while d-ds[lo] > 2*TOL:
                    lo += 1
                if hi-lo+1 > best:
                    best = hi-lo+1
        else:
            edges = [(d,i,j) for d,i,j in self.events if xkeep & i and ykeep & j]
            for start, (d,_,_) in enumerate(edges):
                matches = []
                for z,i,j in edges[start:]:
                    if z-d > 2*TOL:
                        break
                    matches.append((i,j))
                a = b = nused = 0
                for i,j in sorted(matches):
                    if i > a and j > b:
                        a, b = i, j
                        nused += 1
                best = max(best, nused)
        return best, n


def pack(positions):
    return sum(1 << i for i in positions)


def unpack(run, keep):
    return tuple(x for i,x in enumerate(run.local) if keep & (1 << i))


class Batch:
    def __init__(self, t, rows, copies):
        self.time = t
        self.evening = datetime.fromtimestamp(t - 12*3600, timezone.utc).date().isoformat()
        self.rows = rows
        self.unique = sorted({r for group in rows for r in group}, key=lambda x:x.line)
        assert len({r.line for r in self.unique}) == len(self.unique)
        self.search = {(a.line,b.line):Search(a.local,b.local)
                       for a,i,j in rows for b in (i,j)}
        self.masks = {'all':{},'A':{},'B':{},'AB':{},'only':{}}
        marks = masks(copies)
        for r in self.unique:
            i = r.line
            bits = masked(r, copies, marks)
            assert r.local
            all_bits = (1 << len(bits))-1
            shared = pack(j for j,b in enumerate(bits) if b)
            for kind,m in self.masks.items():
                m[i] = shared if kind == 'only' else all_bits ^ shared if r.site in kind else all_bits

    def variants(self, rng, cyclic):
        m = {}
        for r in self.unique:
            keep = self.masks['AB'][r.line]
            n = len(r.local)
            if cyclic:
                shift = rng.randrange(n)
                value = (keep >> shift) | ((keep & ((1 << shift)-1)) << (n-shift))
            else:
                value = pack(rng.sample(range(n), keep.bit_count()))
            assert value.bit_count() == keep.bit_count()
            m[r.line] = value
        return m

    def scores(self, keep, verify=False):
        for task in self.rows:
            a, b, c = [r.line for r in task]
            counts = tuple(keep[x].bit_count() for x in (a,b,c))
            scores = [self.search[a,y].best(keep[a],keep[y]) for y in (b,c)]
            if verify:
                q,i,j = [unpack(r,keep[r.line]) for r in task]
                assert scores == [direct(q,i), direct(q,j)]
            yield (a,b,c), outcome(scores, not min(counts)), counts, scores


def reference(panel, batches, cyclic, obs):
    rng = Random((591200 if cyclic else 591300) + int(panel))
    trials = []
    for k in range(999):
        trials.append(sum(label == 'hit' for b in batches for _,label,_,_ in
                          b.scores(b.variants(rng,cyclic), verify=k == 0)))
    trials.sort()
    print('rotation' if cyclic else 'uniform', 'mean, q025 q975, lower rank/1000',
          f'{mean(trials):.4f}', trials[24], trials[974], 1+sum(x <= obs for x in trials))
    return sum(trials)


def report(panel):
    rows, copies = groups(panel)
    batches = []
    for t, runs in sorted(rows.items()):
        tasks = list(choices(runs))
        if tasks:
            batches.append(Batch(t,tasks,copies[t]))
    n = sum(len(b.rows) for b in batches)
    assert n == {'2942':80, '2956':8}[panel]
    print('Panel, minutes, choices', panel,len(batches),n)
    print('Source side, local lists, total marks, removed, residual empty')
    for sites in ('A','B','AB'):
        counts = [(len(r.local), b.masks['AB'][r.line].bit_count())
                  for b in batches for r in b.unique if r.site in sites]
        total = sum(x for x,y in counts)
        removed = sum(x-y for x,y in counts)
        print(sites, len(counts), total, removed, sum(y == 0 for x,y in counts))
    strong = 5*removed >= total
    sufficient = Counter()
    count_only = Counter()
    nights = defaultdict(Counter)
    raw = Counter()
    jointly = Counter()
    denominator = Counter()
    only_numeric = Counter()
    for kind in ('all','A','B','only','AB'):
        results = Counter()
        for b in batches:
            for lines,label,lens,scores in b.scores(b.masks[kind], verify=True):
                results[label] += 1
                if kind == 'AB':
                    nights[b.evening][label] += 1
                    print('residual', b.time, lines, label, lens, scores)
                    if min(lens) >= 8:
                        sufficient[label] += 1
                    (a,c),(d,f) = scores
                    absolute = 'hit' if a > d else 'tie' if a == d else 'rival'
                    raw[absolute] += 1
                    denominator['hit' if c < f else 'tie' if c == f else 'rival'] += 1
                    jointly[label,absolute] += 1
                    if label == 'hit':
                        only_numeric[a] += 1
                    q,i,j = lens
                    diff = abs(q-i)-abs(q-j)
                    count_only['empty' if not min(lens) else 'hit' if diff < 0 else
                               'tie' if not diff else 'rival'] += 1
        print(kind, sorted(results.items()))
        if kind == 'all':
            assert results['hit'] == n
    obs = results['hit']
    print('Post hoc unnormalized matches', sorted(raw.items()))
    print('Post hoc ratio vs raw label', sorted(jointly.items()))
    print('Post hoc smaller denominator alone', sorted(denominator.items()))
    print('Post hoc wins by numerator', sorted(only_numeric.items()))
    print('Each list >=8', sorted(sufficient.items()))
    print('Closest retained count', sorted(count_only.items()))
    passed = 4*obs >= 3*n
    for night, group in sorted(nights.items()):
        x,y = obs-group['hit'],n-sum(group.values())
        print(night, sorted(group.items()), 'without', x,y)
        passed &= 4*x >= 3*y
    ref = reference(panel, batches, True, obs)
    reference(panel, batches, False, obs)
    print('Removal >=20%, recovery >=75% with omissions, within ten points',
          strong, passed, 10*abs(ref-999*obs) <= 999*n)


def check():
    a = Run('A',1,D(0),None,frozenset(),(0,1,2),D(0))
    data = [('A',{'A1':{1,2}}), ('B',{}), ('B',{'A1':{2}}), ('B',{'A1':{2}})]
    assert masked(a, data, masks(data)) == (False, False, True)
    assert not any(masked(a, [], masks([])))
    for x in [(0, 250, 700, 32000), (0, 6000, 14000, 40000)]:
        y = (0, 3960, 32400)
        s = Search(x,y)
        for i,j in product(range(1 << len(x)), range(1 << len(y))):
            assert s.best(i,j) == direct([v for k,v in enumerate(x) if i & (1<<k)],
                                         [v for k,v in enumerate(y) if j & (1<<k)])
    assert outcome([(3,5),(6,10)], False) == 'tie'
    print('Missing, shared, close marks and tie checks passed')


if __name__ == '__main__':
    check()
    for name in ('2942','2956'):
        report(name)
