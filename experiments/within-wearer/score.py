"""T-3022. A same-wearer contrast and the opportunities to observe a return switch."""
from bisect import bisect_left
from collections import Counter, defaultdict
from copy import copy
import csv
from dataclasses import dataclass, replace
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import sys

EXP = Path(__file__).resolve().parents[1]
for script, pin in [
    ('lead_placebo.py', 'a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c'),
    ('lead_placebo_may.py', 'cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8')
]:
    if sha256((EXP/script).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != pin:
        raise ValueError('Check T-865 reader '+script)
sys.path.insert(0, str(EXP))
import lead_placebo as L
import lead_placebo_may as M


@dataclass(frozen=True)
class Case:
    unit: str
    day: str
    ident: str
    cluster: int
    begin: int
    stop: int
    y: int
    g: bool
    x: bool
    own: bool
    longer: bool
    previous: bool
    clean: tuple
    phase: tuple


def group(items, key):
    groups = defaultdict(list)
    for x in items:
        groups[key(x)].append(x)
    return groups


def eligible(rows, o, sec):
    e = o.end
    if sum(r.focal == 1 and r.complete and r.end == e for r in rows) != 1:
        return False
    if any(r.flag and r.start <= e and r.reach >= e-60*sec for r in rows):
        return False
    if any(r.block is not None and r.block <= e <= r.reach+7*sec for r in rows):
        return False
    return not any(r.focal == 1 and (o.start, o.line) < (r.start, r.line)
                   and r.start <= e for r in rows)


def truncate(rows, e):
    for r in rows:
        if r.start > e:
            continue
        a = copy(r)
        a.clicks = [c for c in r.clicks if c <= e]
        a.reach = min(r.reach, e)
        if r.end is not None and r.end > e:
            a.end, a.complete = None, False
        yield a


def metadata(root):
    def load(file, pin):
        path = EXP/'behaviour-labels'/file
        assert sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == pin
        with path.open() as f:
            return list(csv.DictReader(f))

    att = load('deployments.csv', 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    phases = load('bouts.csv', 'faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7')
    with (root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv').open(encoding='utf-8-sig') as f:
        ids = {i: r['IDN'].strip() for i, r in enumerate(csv.DictReader(f), 2)}
    return ids, {r['tag']: r for r in att}, group(phases, lambda r: r['tag'])


def features(rr, b, e, sec):
    aa = [r for r in rr if r.focal == 0]
    bs = [r for r in rr if r.focal == 1]
    before = [r for r in aa if b-7*sec < r.start <= b-sec]
    overlap = [r for r in aa if b-sec < r.start <= b and any(b <= t <= e for t in r.clicks)]
    own = any(b-7*sec < r.start <= b-sec for r in bs)
    previous = any(b-13*sec < r.start <= b-7*sec for r in aa)

    def clean(rows, limit):
        marks = sorted(t for r in bs for t in r.clicks if t <= limit)
        tol = sec//1000
        for r in rows:
            for c in r.clicks:
                if c > limit:
                    continue
                i = bisect_left(marks, c-tol)
                if i < len(marks) and marks[i] <= c+tol:
                    break
            else:
                return True
        return False
    return bool(before), bool(overlap), own, previous, (clean(before, b-sec), clean(overlap, e))


def read(root, may):
    if may:
        rows, dates = M.load(root), M.DATES
    else:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
        ids, wear, motion = metadata(root)
    sec = L.SEC
    L.flag_duplicates(rows, dates)
    iv, _ = L.build_intervals(rows, dates)
    assert len(iv) == (258 if may else 1002)
    intervals = {(u, e): (t, event) for u, e, t, event, *_ in iv}
    assert len(iv) == len(intervals)
    keep, counts, status = [], Counter(), Counter()
    for u, rr in sorted(group(rows, lambda r: r.unit).items()):
        rr.sort(key=lambda r: (r.start, r.line))
        if not any(r.focal == 1 for r in rr):
            continue
        day = dates[rr[0].tag]
        if not may:
            ident, = {ids[r.line] for r in rr if r.focal == 1}
            tag = 'sw'+day[-2:]+'_'+u[2:]
            on = int(wear[tag]['on_whale_s'])*sec
            off = int(wear[tag]['off_whale_s'])*sec
        else:
            ident = '?'
        cluster, reach = -1, None
        for o in rr:
            if reach is None or o.start > reach+30*sec:
                cluster += 1
                start = o.start
            reach = o.reach if reach is None else max(reach, o.reach)
            if not o.complete or o.focal != 1:
                continue
            b, e = o.start, o.end
            prefix = list(truncate(rr, e))
            valid = eligible(rr, o, sec)
            assert valid == eligible(prefix, o, sec)
            if not valid:
                continue
            t, hit = intervals.pop((u, e), (0, False))
            y = int(t <= 4*sec) if hit else (0 if t >= 4*sec else -1)
            status[y] += 1
            if not may:
                if int(ident) <= 0 or ident == '9999':
                    counts['unidentified'] += 1
                    continue
                counts['off-tie'] += int(e+4*sec == off)
                if b-7*sec < on or e+4*sec >= off:
                    counts['attachment'] += 1
                    continue
            if start > b-7*sec:
                counts['short history'] += 1
                continue
            g, x, pace, prior, safe = features(rr, b, e, sec)
            assert (g, x, pace, prior, safe) == features(prefix, b, e, sec)
            longer = start <= b-13*sec and (may or on <= b-13*sec)
            phases = []
            if not may:
                for delta in (0, -11, 11):
                    at = b//sec-1+delta
                    z = [r for r in motion[tag] if int(r['start_s']) <= at < int(r['end_s'])]
                    assert len(z) <= 1
                    phases.append(z[0]['phase'] if z else None)
                    if delta == 0:
                        phases.append(z[0]['phase'] if z and z[0]['phase'] == z[0]['phase_b']
                                      and z[0]['tag_position'] == 'ok' else None)
            keep.append(Case(u, day, ident, cluster, b-7*sec, e+4*sec, y, g, x, pace,
                             longer, prior, safe, tuple(phases)))
    assert not intervals
    assert [status[y] for y in (-1, 0, 1)] == ([16, 110, 146] if may else [61, 367, 624])
    print('parent', sorted(status.items()), 'excluded / ties', sorted(counts.items()))
    print('retained', len(keep), 'units', len(set(r.unit for r in keep)),
          'dates', len(set(r.day for r in keep)), 'IDs', len(set(r.ident for r in keep)-{'?'}))
    return keep


def fmt(*x):
    return ' '.join(f'{float(v):+.8f}' for v in x)


def counts(rr):
    return [[sum(r.y == k for r in rr if 2*r.g+r.x == i) for k in (0, 1, -1)]
            for i in range(4)]


def effects(c, missing=False):
    # Assign unknown outcomes adversarially at fixed group memberships.
    n = [a+b+missing*m for a, b, m in c]
    if not min(n):
        return None
    p = [F(b, z) for (_, b, _), z in zip(c, n)]
    q = [F(b+missing*m, z) for (_, b, m), z in zip(c, n)]
    lo, hi = p[1]-q[0], q[1]-p[0]
    a, b = p[3]-q[2], q[3]-p[2]
    return (lo, hi, a, b, a-hi, b-lo), 1/sum(F(1, z) for z in n)


def unit(r):
    return r.unit


def summary(label, rr, key=unit, minimum=1, equal=False, missing=False, detail=False):
    terms, days, ids = [], set(), set()
    for name, g in sorted(group(rr, key).items()):
        c = counts(g)
        n = [a+b+missing*m for a, b, m in c]
        if detail:
            print('unit', name, g[0].day, g[0].ident,
                  *(f'{b}/{a+b}/{m}' for a, b, m in c))
        if min(n) < minimum:
            continue
        values, w = effects(c, missing)
        terms.append((values, 1 if equal else w, sum(n)))
        days.add(g[0].day)
        ids.add(g[0].ident)
    print(label, len(terms), len(days), len(ids-{'?'}), sum(n for _, _, n in terms), end=' ')
    if not terms:
        print('unsupported')
        return
    result = [sum(v[i]*w for v, w, n in terms)/sum(w for _, w, n in terms) for i in range(6)]
    print(fmt(*(result if missing else result[::2])))


def separate(rows):
    for g in (False, True):
        part = [r for r in rows if r.g == g and r.y >= 0]
        terms = []
        for rr in group(part, unit).values():
            a, b = [[r.y for r in rr if r.x == x] for x in (0, 1)]
            if a and b:
                terms.append((F(sum(b), len(b))-F(sum(a), len(a)), F(len(a)*len(b), len(rr))))
        if terms:
            print('separate', int(g), len(terms), fmt(sum(d*w for d, w in terms)/sum(w for d, w in terms)))


def chronology(rows):
    triples = Counter()
    sparse = []
    for block in group(rows, lambda r: (r.unit, r.cluster)).values():
        last = None
        runs = []
        for r in block:
            if last is None or r.begin > last:
                sparse.append(r)
                last = r.stop
            if not runs or runs[-1][0].g != r.g:
                runs.append([])
            runs[-1].append(r)
        triples['spells'] += len(runs)
        for i in range(len(runs)-2):
            triples['all'] += 1
            tr = runs[i:i+3]
            if all(len({r.x for r in a}) == 2 for a in tr):
                triples['both if complete'] += 1
            signs = []
            for a in tr:
                c, d = [[r.y for r in a if r.x == x and r.y >= 0] for x in (0, 1)]
                if c and d:
                    signs.append((sum(d)*len(c)-sum(c)*len(d))*(1 if a[0].g else -1))
            if len(signs) == 3:
                triples['both known'] += 1
                triples['predicted'] += min(signs) > 0
                triples['opposite'] += max(signs) < 0
                triples['tied'] += 0 in signs
    print('chronology', len(rows), sorted(triples.items()))
    return sparse


def study(rows, may):
    print('unit day IDN hits/known/unknown in low0 lowX high0 highX')
    print('variant strata dates IDs N low high interaction (bounds have two endpoints each)')
    summary('main', rows, detail=True)
    summary('all-bounds', rows, missing=True)
    summary('three', rows, minimum=3)
    summary('equal', rows, equal=True)
    separate(rows)
    sparse = chronology(rows)
    summary('disjoint', sparse)
    chronology(sparse)
    summary('cluster', rows, key=lambda r: (r.unit, r.cluster))
    summary('byB', rows, key=lambda r: (r.unit, r.own))
    summary('ownG', [replace(r, g=r.own) for r in rows])
    summary('earlier-base', [r for r in rows if r.longer])
    summary('earlier-G', [replace(r, g=r.previous) for r in rows if r.longer])
    summary('screen', [replace(r, g=r.clean[0], x=r.clean[1]) for r in rows])
    if may:
        summary('source-check', [r for r in rows if r.unit not in ('sw140b_Coda_27', 'sw143a_Coda_8')])
    else:
        for i, name in enumerate(['phase', 'phase-strict', 'phase-11', 'phase+11']):
            summary(name, [r for r in rows if r.phase[i]], key=lambda r: (r.unit, r.phase[i]))
        summary('without-061b', [r for r in rows if r.unit != 'sw061b'])
        for name in sorted(set(r.ident for r in rows)):
            summary('omit-ID-'+name, [r for r in rows if r.ident != name])
    for date in sorted(set(r.day for r in rows)):
        summary('omit-'+date, [r for r in rows if r.day != date])


if __name__ == '__main__':
    for may in (False, True):
        print('May' if may else 'early')
        study(read(Path(sys.argv[1]), may), may)
