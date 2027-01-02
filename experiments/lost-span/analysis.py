"""Shared missing interval against the two-hydrophone-group timing choices."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal as D
from functools import lru_cache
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
WIDTHS = (1, 5, 10, 20)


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
    return result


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


class Comparison:
    """A variable-side list X can lose a single consecutive slice. Precompute
    the compatible edges at each distinct lag entering the original graph.
    A cut only removes edges, and any new graph change was already an event.
    """
    def __init__(self, x, y):
        self.n, self.m = len(x), len(y)
        events = defaultdict(list)
        for i, a in enumerate(x):
            for j, b in enumerate(y):
                lo, hi = a-b-TOL, a-b+TOL
                if lo <= LIMIT and hi >= -LIMIT:
                    events[max(-LIMIT, lo)].append((i,j,hi))
        active = []
        simple, complex_graphs = set(), set()
        for lag, entries in sorted(events.items()):
            active = [e for e in active if e[2] >= lag] + entries
            edges = tuple(sorted((i,j) for i,j,_ in active))
            if all(i < u and j < v for (i,j),(u,v) in zip(edges, edges[1:])):
                simple.add(sum(1 << i for i,j in edges))
            else:
                complex_graphs.add(edges)
        self.simple = sorted(simple, key=int.bit_count, reverse=True)
        self.complex = sorted(complex_graphs, key=len, reverse=True)

    @lru_cache(maxsize=80000)
    def count(self, lo, hi):
        keep = ~((1 << hi)-(1 << lo))
        best = 0
        for mask in self.simple:
            if mask.bit_count() <= best:
                break
            best = max(best, (mask & keep).bit_count())
        for graph in self.complex:
            if len(graph) <= best:
                break
            a = b = -1
            score = 0
            for i, j in graph:
                if i > a and j > b and not lo <= i < hi:
                    score += 1
                    a, b = i, j
            best = max(best, score)
        return best, max(self.n-hi+lo, self.m)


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


def verify(tasks, cut):
    side, start, stop = cut
    labels = []
    for rows in tasks:
        a, b, c = [[t for t in r.local if r.site != side or t < start or t > stop] for r in rows]
        labels.append(outcome((direct(a,b), direct(a,c)), not (a and b and c)))
    return tuple(labels)


def windows(times):
    for l, start in enumerate(times):
        for u in range(l, len(times)):
            end = times[u]
            if end-start > WIDTHS[-1]*10000:
                break
            yield start, end


def worst(tasks):
    clean = verify(tasks, ('-', 0, 0))
    assert all(s == 'hit' for s in clean)
    baseline = (0, 0, ('-', 0, 0), clean)
    winners = {w: baseline for w in WIDTHS}
    earliest = [10**9]*len(tasks)
    count = 0
    for side in 'AB':
        variable = {r for group in tasks for r in group if r.site == side}
        times = sorted({t for r in variable for t in r.local})
        maps = {}
        for q, i, j in tasks:
            for r in (i, j):
                a, b = (q, r) if q.site == side else (r, q)
                maps[q, r] = a, Comparison(a.local, b.local)
        for start, end in windows(times):
            count += 1
            span = end-start
            cuts = {r: (bisect_left(r.local, start), bisect_right(r.local, end)) for r in variable}
            empty = {r for r,(l,h) in cuts.items() if h-l == len(r.local)}
            labels = []
            for k, (q, i, j) in enumerate(tasks):
                scores = [m.count(*cuts[r]) for r,m in (maps[q,i], maps[q,j])]
                label = outcome(scores, bool(empty.intersection((q, i, j))))
                labels.append(label)
                if label != 'hit':
                    earliest[k] = min(earliest[k], span)
            loss = len(labels)-labels.count('hit')
            if loss:
                choice = (loss, -span, (side, start, end), tuple(labels))
                for w in WIDTHS:
                    if span <= w*10000 and choice[:2] > winners[w][:2]:
                        winners[w] = choice
        Comparison.count.cache_clear()
    for loss, neg, cut, labels in set(winners.values()):
        assert verify(tasks, cut) == labels
    return winners, earliest, count


def tests():
    x = (0, 250, 700, 32000)
    y = (0, 396, 32400)
    compare = Comparison(x, y)
    for lo in range(len(x)+1):
        for hi in range(lo, len(x)+1):
            q = x[:lo]+x[hi:]
            assert compare.count(lo, hi) == direct(q, y)
    def run(s, i, times):
        return Run(s, i, D(0), None, frozenset(), times, D(0))
    a = run('A', 1, (0, 3000, 10000, 20000))
    b = run('B', 2, (0, 3000, 10000, 20000))
    c = run('B', 3, (0, 3000, 10000, 25000))
    d = run('A', 4, (0, 3000, 10000, 25000))
    linked = [(a,b,c), (c,d,a)]
    found, single, _ = worst(linked)
    for w in WIDTHS:
        all_cuts = [(s,l,h) for s in 'AB' for l,h in product(sorted(set(a.local+d.local)),repeat=2)
                    if 0 <= h-l <= w*10000]
        labels = [verify(linked, cut) for cut in all_cuts]
        assert found[w][0] == max(len(linked)-p.count('hit') for p in labels)
    assert outcome([(3,4),(3,4)], False) == 'tie'
    # Removing an unmatched end can improve normalized support.
    assert direct(a.local[:3], b.local[:3]) == (3,3)
    assert direct(a.local, b.local[:3]) == (3,4)
    print('Toy overlap, tie, beneficial cut and competition checks passed')


def example(tasks, cut):
    site, low, high = cut
    for task in tasks:
        before = [r.local for r in task]
        after = [[t for t in r.local if r.site != site or t < low or t > high] for r in task]
        if verify([task], cut) != ('hit',):
            print('Lengths before and after, ratios as (hits, denominator)',
                  [len(x) for x in before], [len(x) for x in after],
                  [direct(before[0], z) for z in before[1:]],
                  [direct(after[0], z) for z in after[1:]])


def panel(name):
    byday = defaultdict(list)
    pace = total = enumerated = 0
    print('Panel', name, 'times in ticks of 0.1 ms from minute start')
    for t, group in sorted(groups(name).items()):
        tasks = list(choices(group))
        if not tasks:
            continue
        pace += sum(abs(q.gap-i.gap) < abs(q.gap-j.gap) for q,i,j in tasks)
        total += len(tasks)
        best, separate, examined = worst(tasks)
        enumerated += examined
        evening = datetime.fromtimestamp(t - 12*3600, timezone.utc).date().isoformat()
        byday[evening].append((len(tasks), best, separate))
        for w in WIDTHS:
            loss, neg, cut, labels = best[w]
            if loss:
                print('minute', t, 'limit_s', w, 'cut', *cut, 'lost', loss, 'of', len(tasks),
                      'misses q/i/j, result',
                      [(tuple(r.line for r in rows), l) for rows,l in zip(tasks,labels) if l != 'hit'])
                if w == 10:
                    example(tasks, cut)
    assert (total, pace) == {'2942': (80,68), '2956': (8,8)}[name]
    print('Intact, pace, evenings, minutes, nonempty cuts', total, pace, len(byday),
          sum(map(len, byday.values())), enumerated)
    for width in WIDTHS:
        rates = {}
        statuses = Counter()
        nightloss = 0
        spans = []
        for day, batch in sorted(byday.items()):
            n = sum(k for k,win,solo in batch)
            lost = sum(win[width][0] for k,win,solo in batch)
            rates[day] = (n-lost, n)
            nightloss += max(win[width][0] for k,win,solo in batch)
            for k, win, solo in batch:
                spans.extend(v for v in solo if v <= width*10000)
                statuses.update(win[width][3])
        hits = statuses['hit']
        print('limit_s', width, 'shared_hits', hits, 'independent_hits', total-len(spans),
              'one_per_evening_hits', total-nightloss, 'shortest_ticks', min(spans, default='>limit'),
              'chosen outcomes', sorted(statuses.items()))
        if width == 10:
            for day,(x,y) in rates.items():
                print(day, x, y, 'without', hits-x, total-y)
            print('Pass including all omissions', 4*hits >= 3*total and
                  all(4*(hits-x) >= 3*(total-y) for x,y in rates.values()))


if __name__ == '__main__':
    tests()
    panel('2942')
    panel('2956')
