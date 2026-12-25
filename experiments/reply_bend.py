"""Test the lag of a matched return between two marks with the opposite credit."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from statistics import median

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


@dataclass(frozen=True)
class Call:
    row: int
    day: str
    tag: str
    rec: str
    t: D
    focal: str
    gaps: tuple
    ipi: D | None


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Use the S19A file in SOURCES.md')
    with path.open(encoding='utf-8', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            date = r['Date'].replace('מרץ', '03').replace('מאי', '05')
            n = int(r['nClicks'])
            g = tuple(D(r.get(f'ICI{j}') or 0) for j in range(1, n))
            ok = n >= 4 and min(g) > 0
            ipi = [D(r.get(f'IPI{j}') or 0) for j in range(1, n+1)]
            valid = [x for x in ipi if x.is_finite() and x > 0]
            yield Call(i, date, r['Tag'], r['REC'], D(r['TsTo']), r['Focal'],
                       g if ok else (), median(valid) if valid else None)


def match(calls):
    groups, options, disputed = defaultdict(list), defaultdict(list), set()
    for c in calls:
        if c.gaps:
            groups[c.day, len(c.gaps)].append(c)
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.tag == b.tag or any(abs(x-y) > D('.002') for x, y in zip(a.gaps, b.gaps)):
                continue
            options[a, b.tag].append(b)
            options[b, a.tag].append(a)
            if a.focal == b.focal == '1.0':
                disputed.update([a, b])
    links = {(a, bs[0]) for (a, _), bs in options.items()
             if len(bs) == len(options[bs[0], a.tag]) == 1}
    print('calls, valid, links, disputed', len(calls), sum(bool(m.gaps) for m in calls),
          len(links)//2, len(disputed))
    return links, disputed


def near(x, y, limit=8, local=True):
    a, b = x
    c, d = y
    return (a.day == c.day and a.tag == c.tag and b.tag == d.tag
            and (not local or (a.rec == c.rec and b.rec == d.rec))
            and 0 < c.t-a.t <= limit and 0 < d.t-b.t <= limit
            and abs((c.t-a.t)-(d.t-b.t)) <= D('.100'))


def next_mark(calls, x, focal):
    f = sorted([m for m in calls if m.day == x.day and m.tag == x.tag and x != m
                and m.focal in ('', focal) and 0 <= m.t-x.t <= 8], key=lambda m: m.t)
    if f and f[0].t != x.t and f[0].focal and (len(f) == 1 or f[0].t < f[1].t):
        return f[0]


def brackets(calls):
    links, bad = match(calls)
    own = {(a, b) for a, b in links if a.focal == '1.0' and b.focal == '0.0' and a not in bad}
    neither = {(a, b) for a, b in links if a.focal == b.focal == '0.0'}
    origins = [(a, b) for a, b in own if any(near(q, (a, b), 60, False) for q in links)]
    multi = Counter(a for a, b in origins)
    eligible = {(a, b) for a, b in origins if multi[a] == 1}
    previous = defaultdict(list)
    stats = Counter()
    for a, b in sorted(eligible, key=lambda x: x[0].row):
        u = next_mark(calls, a, '0.0')
        v = next_mark(calls, b, '1.0')
        if not (u and v):
            stats['A only' if u else 'B only' if v else 'neither'] += 1
        elif (u, v) not in links or not near((a, b), (u, v), local=False):
            stats['unlinked'] += 1
        elif v in bad:
            stats['disputed'] += 1
        elif not near((a, b), (u, v)):
            stats['excerpt'] += 1
        else:
            stats['linked'] += 1
            previous[u, v].append((a, b))
    print('own, anchored, single partner', len(own), len(origins), len(eligible), dict(stats))
    print('distinct linked returns', len(previous))
    # Controls have the same flanking windows without requiring opposite credits.
    for name, group in [('reply', previous), ('repeat', own), ('neither', neither)]:
        triples, absent = [], Counter()
        for x in sorted(group, key=lambda p: p[0].row):
            lefts = previous[x] if name == 'reply' else [q for q in eligible if near(q, x)]
            rights = [q for q in own if near(x, q)]
            if not lefts or not rights:
                absent['no left' if not lefts else 'no right'] += 1
                continue
            left = max(lefts, key=lambda q: q[0].t)
            right = min(rights, key=lambda q: q[0].t)
            if (sum(q[0].t == left[0].t for q in lefts) != 1 or
                    sum(q[0].t == right[0].t for q in rights) != 1):
                absent['tie'] += 1
                continue
            triples.append((left, x, right))
        print(name, 'candidates, exclusions, triples', len(group), dict(absent), len(triples))
        yield name, triples


def lag(link, all_clicks):
    a, b = link
    offsets = list(accumulate((y-x for x, y in zip(a.gaps, b.gaps)), initial=b.t-a.t))
    return 1000*(median(offsets) if all_clicks else offsets[0])


def score(times, lags, error):
    # s on tag A. Lags in ms. A-time observations treated as fixed.
    h, k = times[1]-times[0], times[2]-times[1]
    bend = (lags[0]*k+lags[2]*h)/(h+k)-lags[1]
    limit = 2*error+h*k/2
    excess = max(abs(lags[j]-lags[i])-2*error-6*max(times[j]-times[i],
                 times[j]-times[i]+(lags[j]-lags[i])/1000) for i, j in combinations(range(3), 2))
    curvature = 2*max(0, abs(bend)-2*error)/(h*k)
    flag = 'fast' if excess > 0 else 'low' if bend > limit else 'high' if bend < -limit else 'inside'
    return flag, bend, limit, excess, curvature


def points(a, b):
    return [(s, 1000*(t-s), f'{a.row}.{i}') for i, (s, t) in enumerate(
        zip(accumulate(a.gaps, initial=a.t), accumulate(b.gaps, initial=b.t)), 1)]


def required(seq):
    """Error per lag needed to avoid individual pair/triple contradictions."""
    ordered = sorted(seq)
    for (s, u, _), (t, v, _) in zip(ordered, ordered[1:]):
        if s >= t or 1000*s+u >= 1000*t+v:
            return 'order', (), ()
    pair = max(((abs(v-u)-6*(t-s)-D('.006')*max(0, v-u))/2, i, j)
               for (s, u, i), (t, v, j) in combinations(ordered, 2))
    triple = max(((abs((u-v)*(r-t)+(w-v)*(t-s))/(r-s)-(t-s)*(r-t)/2)/2, i, j, k)
                 for (s, u, i), (t, v, j), (r, w, k) in combinations(ordered, 3))
    state = 'fast' if pair[0] > 1 else 'bend' if triple[0] > 1 else 'inside'
    return state, pair, triple


def certificate(seq, curvature):
    """Exact minimax certificate when a quadratic attains the three-point bound."""
    from fractions import Fraction as F
    data = [(F(t-seq[0][0]), F(y), label) for t, y, label in seq]

    def gap(points):
        (s, u, _), (t, v, _), (r, w, _) = points
        return ((u-v)*(r-t)+(w-v)*(t-s))/(r-s)

    def bound(points):
        s, t, r = (p[0] for p in points)
        return (abs(gap(points))-curvature*(t-s)*(r-t)/2)/2

    pivot = max(combinations(data, 3), key=bound)
    e = bound(pivot)
    sign = 1 if gap(pivot) > 0 else -1
    (s, u, _), _, (r, w, _) = pivot
    a = F(sign*curvature, 2)
    b = (w-u)/(r-s)-a*(s+r)
    c = u-sign*e-a*s*s-b*s
    worst = max(abs(a*t*t+b*t+c-y) for t, y, _ in data)
    slopes = b, 2*a*data[-1][0]+b
    print('cap', curvature, 'pivots', *(p[2] for p in pivot), 'lower', float(e),
          'attained', worst == e, 'a,b,c', *map(float, (a, b, c)), 'slopes', *map(float, slopes))
    assert worst == e and max(map(abs, slopes)) <= 6


def challenge(name, triples, calls):
    counts, planted = Counter(), Counter()
    for tri in triples:
        t = [a.t for a, b in tri]
        lags = [lag(z, False) for z in tri]
        sets = [points(a, b) for a, b in tri]
        seq = sum(sets, [])
        state, pair, triple = required(seq)
        counts[state] += 1
        original = score(t, lags, 1)[0]
        lags[1] -= 5
        planted[score(t, lags, 1)[0]] += 1
        if state != 'inside' or original == 'low':
            print('full', tri[1][0].row, state, 'pair', pair, 'triple', triple)
        if name == 'reply' and original == 'low':
            for cap in (1, 0):
                certificate(seq, cap)
            print('remove one', dict(Counter(required(seq[:j]+seq[j+1:])[0]
                                             for j in range(len(seq)))))
            for group in zip(*sets):
                result = score([z[0] for z in group], [z[1] for z in group], 1)
                print('position', *(z[2] for z in group), result[0], *map(float, result[1:]))
            for row in zip(*tri):
                print('pulse medians (post hoc)', row[0].tag, *[c.ipi for c in row])
                same = [c for c in calls if c.tag == row[0].tag and c.day == row[0].day]
                times = {c: list(accumulate(c.gaps, initial=c.t)) for c in same}
                distance = min((abs(x-y), c.row, d.row) for c in row for d in same if c != d
                               for x in times[c] for y in times[d])
                print('nearest other row, s', row[0].tag, distance, 'incomplete nearby',
                      [c.row for c in same if not c.gaps and row[0].t-8 <= c.t <= row[-1].t+8])
    print(name, 'full', dict(counts), 'injected', dict(planted))


def run(calls):
    assert score([D(0), D(1), D(2)], [D(0), D(-3), D(0)], 1)[0] == 'low'
    assert score([D(0), D(1), D(2)], [D(0), D(-2), D(0)], 1)[0] == 'inside'
    seen = set()
    for name, triples in brackets(calls):
        challenge(name, triples, calls)
        used = {tuple(sorted([a.row, b.row])): 1+len(a.gaps) for tri in triples for a, b in tri}
        print(name, 'excerpts', dict(Counter(tuple(sorted((a.rec, b.rec))) for _, (a,b), _ in triples)))
        print(name, 'distinct linked calls, clicks', len(used), sum(used.values()))
        for tri in triples:
            identity = tuple(tuple(sorted([a.row, b.row])) for a, b in tri)
            assert identity not in seen
            seen.add(identity)
        for all_clicks, e in [(False, 1), (False, D('.5')), (False, 2), (True, 1)]:
            results = []
            for tri in triples:
                times = [a.t for a, b in tri]
                lags = [lag(z, all_clicks) for z in tri]
                flag, bend, limit, excess, curvature = score(times, lags, e)
                day = tri[1][0].day
                results.append((day, flag))
                if e == 1 and not all_clicks:
                    print(day, *[f'{a.row}/{b.row}' for a, b in tri], flag, 'h k',
                          times[1]-times[0], times[2]-times[1], 'lags', *lags,
                          'bend limit speed_excess min_abs_curvature',
                          *[round(z, 6) for z in (bend, limit, excess, curvature)])
            print(name, 'median' if all_clicks else 'first', e, dict(Counter(x for d, x in results)))
            if e == 1 and not all_clicks:
                for day in sorted({d for d, x in results}):
                    print('omit', day, dict(Counter(x for d, x in results if d != day)))


if __name__ == '__main__':
    run(list(load(Path(sys.argv[1]))))
