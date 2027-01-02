"""Reportable pairs in the selected S09 train lists. All internal times in 0.01 ms."""
import argparse
import csv
import gzip
import hashlib
import io
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from contextlib import ExitStack
from datetime import datetime, timezone
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

SECOND = 100_000
PERIOD = SECOND * 10
WHOLE = [(0, PERIOD)]
CHANNELS = ('A1', 'A2', 'A3', 'C', 'B1', 'B2', 'B3')
MOVED = int(datetime(2023, 12, 11, 10, tzinfo=timezone.utc).timestamp())
MODES = {
    # close lower inclusive, upper exclusive, wide closed, window radius
    'M': (600, 2600, 3400, 15000, 150),
    'N': (600, 2600, 3400, 5400, 150),
    'B': (600, 2600, 3400, 15000, 150),
    'S': (800, 2300, 3700, 15000, 300),
    'F': (6600, 8600, 9400, 15000, 150),
}


def ms(t):
    return F(t, 100)


def parse(t):
    # Caller supplies a signed decimal string with one or two fractional digits.
    body, part = t.lstrip('-').split('.')
    if not 1 <= len(part) <= 2:
        raise ValueError(t)
    return (-1 if t.startswith('-') else 1) * int(body + part.ljust(2, '0'))


def evening(t):
    if 4 * 3600 <= t % 86400 < 20 * 3600:
        raise ValueError('expected 20:00-04:00 UTC')
    return datetime.fromtimestamp(t - 72000, tz=timezone.utc).date().isoformat()


class Exports:
    """Optional local checker interface, never needed by the score."""
    heads = {
        'projections': 'line i r p h15 h30',
        'pairs': 'a b i j r p q h k',
        'trials': 'mode a b i j r arm h k matched',
        'witnesses': 'f r x y',
        'phases': 'f r width',
        'bounds': 'mode matched f r n m free hits',
        'events': 'mode a b i j c c2 w w2',
    }

    def __init__(self, folder, stack):
        self.files = {}
        if folder:
            folder.mkdir(exist_ok=True, parents=True)
            for name, head in self.heads.items():
                gz = gzip.GzipFile(folder / (name + '.csv.gz'), 'wb', mtime=0)
                writer = csv.writer(stack.enter_context(io.TextIOWrapper(gz, encoding='ascii', newline='')))
                writer.writerow(head.split())
                self.files[name] = writer

    def put(self, name, *row):
        if self.files:
            self.files[name].writerow(row)


def arc(a, b):
    """Closed intervals on [0,PERIOD]. Always represent zero even for a stop at PERIOD."""
    width = b-a
    if not 0 <= width < PERIOD:
        raise ValueError(width)
    a %= PERIOD
    b = a + width
    return [(a, b)] if b < PERIOD else [(0, b-PERIOD), (a, PERIOD)]


def intersect(a, b):
    return [(max(i, k), min(j, l)) for i, j in a for k, l in b if max(i, k) <= min(j, l)]


def capacity(arcs, allowed):
    """Maximum closed-arc depth at a single allowed phase, starts before stops."""
    events = []
    for a in arcs:
        for x, y in intersect(a, allowed):
            events.extend(((x, -1), (y, 1)))
    result = level = 0
    for _, sign in sorted(events):
        level -= sign
        result = max(result, level)
    assert level == 0
    return result


def restart_witnesses(points):
    t = sorted(set(points))
    for i, x in enumerate(t):
        for j in range(i+1, len(t)):
            gap = t[j] - x
            if gap >= 2970:
                break
            if gap >= 20:
                yield x, t[j]


def clocks(pool, export):
    allowed = {}
    observed = 0
    evidence = []
    for key, points in sorted(pool.items()):
        region = WHOLE
        for x, y in restart_witnesses(points):
            observed += 1
            region = intersect(region, arc(x-15, y+15))
            export.put('witnesses', *key, ms(x), ms(y))
        if not region:
            raise ValueError(('contradictory restart constraints', key))
        allowed[key] = region
        width = sum(y-x for x, y in region)
        export.put('phases', *key, ms(width))
        if region != WHOLE:
            evidence.append((key, ms(width)))
    print('sensor-files witnesses constrained contradictory', len(pool), observed, len(evidence), 0)
    print('constrained widths in ms, file index, receiver')
    for (f, r), width in evidence:
        print(f'{float(width):.2f}', f, r)
    return allowed


class Projection(NamedTuple):
    ordinal: int
    time: F
    h15: int
    h30: int
    mark: int | None = None


def project(anchor, remote, tau, counts):
    """One remote list. Find mutual unambiguous flank candidates before checking hits."""
    marks = sorted(remote)
    flank = []
    aligned = {}
    for v in anchor:
        a = bisect_left(marks, v+tau-15000)
        b = bisect_right(marks, v+tau+15000)
        if b-a == 1:
            u = marks[a]
            if bisect_right(anchor, u-tau+15000)-bisect_left(anchor, u-tau-15000) == 1:
                flank.append(v)
                aligned[v] = u-v

    for i, x in enumerate(anchor, 1):
        if not 4*SECOND <= x <= 56*SECOND:
            continue
        counts['requested'] += 1
        j = bisect_right(flank, x-50000)-1
        k = bisect_left(flank, x+50000)
        if j < 0 or k >= len(flank) or x-flank[j] > 4*SECOND or flank[k]-x > 4*SECOND:
            counts['no_flanks'] += 1
            continue
        left, right = flank[j], flank[k]
        y, z = aligned[left], aligned[right]
        if abs(y-z)*200 > 220*200 + right-left:
            counts['lag_change'] += 1
            continue
        p = x + y + F((x-left)*(z-y), right-left)
        h = [bisect_right(marks, p+w)-bisect_left(marks, p-w) for w in (150, 300)]
        counts['projected'] += 1
        mark = marks[bisect_left(marks, p-150)] if h[0] == 1 else None
        yield Projection(i, p, *h, mark)


def key(row):
    return int(row['time']), row['site'], row['way']


def read(root, name):
    with gzip.open(root / (name + '.csv.gz'), 'rt', encoding='ascii', newline='') as f:
        yield from csv.DictReader(f)


def load(root, export):
    for line in Path(__file__).with_name('input.sha256').read_text().splitlines():
        sha, name = line.split()
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != sha:
            raise ValueError('changed input ' + name)
    groups = defaultdict(lambda: defaultdict(list))
    pool = defaultdict(set)
    for s in 'AB':
        for row in read(root, 'decisive-'+s):
            t, site, _ = k = key(row)
            r = row['hydrophone']
            assert site == s and r in CHANNELS and t % 60 == 30
            times = tuple(map(parse, row['clicks'].split()))
            groups[k][r].append(times)
            offset = (t % 600 - 30)*SECOND
            pool[t//600, r].update(offset + x for x in times)
    allowed = clocks(pool, export)
    voices = list(read(root, 'voices'))
    delays = list(read(root, 'delays'))
    assert list(map(key, voices)) == list(map(key, delays))
    unique = Counter(map(key, voices))
    stats = Counter()
    minutes = defaultdict(list)
    for line, (row, delay) in enumerate(zip(voices, delays), 2):
        t, s, _ = k = key(row)
        if unique[k] != 1:
            stats['duplicate_key'] += 1
            continue
        if k not in groups:
            stats['not_exported'] += 1
            continue
        if F(row['share']) >= F(3, 10):
            stats['share'] += 1
            continue
        local = [groups[k].get(s+c, []) for c in '123']
        if any(len(z) != 1 for z in local):
            stats['local_missing_or_duplicate'] += 1
            continue
        triplet = tuple(z[0] for z in local)
        if any(len(z) != int(row['clicks']) or list(z) != sorted(set(z)) for z in triplet):
            stats['length_or_order'] += 1
            continue
        minutes[t, s].append((line, triplet, groups[k], delay))
        stats['kept'] += 1
    print('voice lines', len(voices), 'exported keys', len(groups),
          'without voice', len(groups.keys() - unique.keys()))
    print('sequential line outcomes', sorted(stats.items()))
    return minutes, allowed


def opportunities(minutes, export):
    stats = Counter()
    for (t, site), group in sorted(minutes.items()):
        if len(group) < 2:
            continue
        stats['minutes'] += 1
        data = []
        for line, local, lists, delay in group:
            stats['trains'] += 1
            predicted = {}
            for r in CHANNELS:
                if r.startswith(site):
                    continue
                if len(lists.get(r, [])) > 1:
                    stats['remote_duplicate'] += 1
                    continue
                if not delay[r] or not lists.get(r):
                    stats['remote_absent'] += 1
                    continue
                predicted[r] = list(project(local[0], lists[r][0], parse(delay[r]), stats))
                if export.files:
                    for i, p, h, k, _ in predicted[r]:
                        export.put('projections', line, i, r, ms(p), h, k)
            data.append((line, local, predicted))

        for (a, left, uu), (b, right, vv) in combinations(data, 2):
            stats['train_pairs'] += 1
            events = defaultdict(dict)
            for r in sorted(uu.keys() & vv.keys()):
                v = sorted(vv[r], key=lambda w: w.time)
                stamp = [w.time for w in v]
                for u in uu[r]:
                    i, p = u.ordinal, u.time
                    for w in v[bisect_left(stamp, p-15000):bisect_right(stamp, p+15000)]:
                        j, q = w.ordinal, w.time
                        if abs(p-q) < 600:
                            continue
                        if any(abs(x[i-1]-y[j-1]) < 6000 for x, y in zip(left, right)):
                            stats['too_close_locally'] += 1
                            continue
                        event = a, b, i, j
                        events[event][r] = u, w
                        if export.files:
                            export.put('pairs', *event, r, ms(p), ms(q), u.h15, w.h15)
            for event, predicted in events.items():
                yield t, site, event, predicted
    print('projections and pairs', sorted(stats.items()))


def coverage(t, mode, targets):
    lo, hi, wide, top, radius = MODES[mode]
    for r, (u, v) in targets.items():
        if mode == 'B' and t < MOVED and r == 'B3':
            continue
        d = abs(u.time-v.time)
        if lo <= d < hi:
            arm = 'C'
        elif wide <= d <= top:
            arm = 'W'
        else:
            continue
        h, k = (u.h15, v.h15) if radius == 150 else (u.h30, v.h30)
        assert d > 2*radius
        yield r, arm, h, k


def decimal(x):
    return f'{float(x):.7f}'


def summarize(mode, events, reciprocal, table):
    print('\nmode', mode, 'receiver arm all: zero one two multiple / matched: zero one two multiple')
    for key, cells in sorted(table.items()):
        print(*key, *cells)
    for arm in ('C', 'W'):
        cells = [z for (receiver, kind), z in table.items() if kind == arm]
        print('total', arm, *(sum(v) for v in zip(*cells)))
    daily = {}
    for d, rows in sorted(events.items()):
        c, w = map(mean, zip(*rows))
        daily[d] = w-c
        print(d, len(rows), 'close wide difference', decimal(c), decimal(w), decimal(w-c))
    n = sum(map(len, events.values()))
    k = len(events)
    avg = mean(daily.values()) if k else 0
    leave = [(k*avg-x)/(k-1) for x in daily.values()] if k >= 2 else []
    print('events nights', n, k, 'difference', decimal(avg) if k else 'NA', 'deletions',
          *(map(decimal, (min(leave), max(leave))) if leave else ['NA']))
    if mode == 'M':
        switched = defaultdict(list)
        for (d, *_), (first, second) in reciprocal.items():
            if first and second:
                switched[d].append((mean(first)+mean(second))/2)
        print('strata with both orientations', sum(map(len, switched.values())), 'nights',
              len(switched), 'difference',
              decimal(mean(map(mean, switched.values()))) if switched else 'NA')
    return n >= 30 and k >= 3, avg, bool(leave) and min(leave) > 0


def bounds(mode, matched, offers, allowed, export):
    by_receiver = defaultdict(Counter)
    for key, trials in sorted(offers.items()):
        f, r = key
        selected = [(region, hit) for region, hit, has_other in trials if not matched or has_other]
        if not selected:
            continue
        arcs, hits = zip(*selected)
        n = len(arcs)
        m = capacity(arcs, allowed[key])
        free = capacity(arcs, WHOLE)
        assert sum(hits) <= m <= free <= n
        export.put('bounds', mode, int(matched), f, r, n, m, free, sum(hits))
        by_receiver[r].update(files=1, n=n, forced=n-m, free=n-free, misses=n-sum(hits))
    total = sum(by_receiver.values(), Counter())
    print('bound', mode, 'matched' if matched else 'all',
          'receiver files close forced forced-free missed')
    for r, c in [*sorted(by_receiver.items()), ('total', total)]:
        print(r, *(c[k] for k in ('files', 'n', 'forced', 'free', 'misses')))
    return total['forced']


def run(root, export):
    minutes, allowed = load(root, export)
    events = {m: defaultdict(list) for m in MODES}
    counts = {m: defaultdict(lambda: [0]*8) for m in MODES}
    reciprocal = defaultdict(lambda: ([], []))
    source_minutes, source_groups, source_pairs = set(), set(), set()
    post_hoc = defaultdict(list)
    post_counts = defaultdict(lambda: [0]*8)
    exceptions = []
    offers = {m: defaultdict(list) for m in 'MS'}
    for t, site, event, targets in opportunities(minutes, export):
        night = evening(t)
        for mode in MODES:
            rows = list(coverage(t, mode, targets))
            if not rows:
                continue
            c, w = {}, {}
            for r, arm, h, k in rows:
                (c if arm == 'C' else w)[r] = int(h > 0 and k > 0)
            matched = int(bool(c and w))
            for r, arm, h, k in rows:
                export.put('trials', mode, *event, r, arm, h, k, matched)
                x = counts[mode][r, arm]
                for offset in range(0, 4*matched+1, 4):
                    x[offset + int(h > 0) + int(k > 0)] += 1
                    x[offset+3] += int(h > 1) + int(k > 1)
                # Post hoc. Omit early B3 as a local triplet member as well as a target.
                if mode == 'B' and (site != 'B' or t >= MOVED):
                    x = post_counts[r, arm]
                    for offset in range(0, 4*matched+1, 4):
                        x[offset + int(h > 0) + int(k > 0)] += 1
                        x[offset+3] += int(h > 1) + int(k > 1)
                if mode in offers and arm == 'C':
                    u, v = targets[r]
                    if mode == 'M' and h == k == 1:
                        lo, hi = sorted((u.mark, v.mark))
                        # Report offsets to the nearest nominal boundary, not absolute stamps.
                        base = (lo + PERIOD//2)//PERIOD * PERIOD
                        exceptions.append((*event, r, matched, float(ms(hi-lo)),
                                           float(ms(lo-base)), float(ms(hi-base))))
                    radius = MODES[mode][-1] + 15
                    # The minute start is an integer number of ten-second periods.
                    region = arc(min(u.time, v.time)-radius, max(u.time, v.time)+radius)
                    offers[mode][t//600, r].append((region, c[r], matched))
            if not matched:
                continue
            events[mode][night].append((F(sum(c.values()), len(c)), F(sum(w.values()), len(w))))
            if mode == 'B' and (site != 'B' or t >= MOVED):
                post_hoc[night].append(events[mode][night][-1])
            export.put('events', mode, *event, len(c), sum(c.values()), len(w), sum(w.values()))
            if mode == 'M':
                source_minutes.add(t)
                source_groups.add((t, site))
                source_pairs.add(event[:2])
                for r, x in c.items():
                    for s, y in w.items():
                        stratum = night, site, t, event[:2], tuple(sorted((r, s)))
                        reciprocal[stratum][int(r > s)].append(y-x)
    print('matched primary UTC minutes, site-minutes, train pairs',
          len(source_minutes), len(source_groups), len(source_pairs))
    print('main close double hits with one mark per window, lines ordinals receiver matched gap offsets in ms')
    for row in sorted(exceptions):
        print(*row)
    result = {}
    forced = {}
    for mode in MODES:
        result[mode] = summarize(mode, events[mode], reciprocal, counts[mode])
        if mode in offers:
            bounds(mode, False, offers[mode], allowed, export)
            forced[mode] = bounds(mode, True, offers[mode], allowed, export)
    supported = result['M'][0] and result['F'][0]
    passes = result['M'][2] and result['F'][1] < result['M'][1] and forced['M'] > 0
    print('decision', ('pass' if passes else 'fail') if supported else 'insufficient support')
    print('post hoc, B3 also omitted as part of the local triplet before move')
    summarize('X', post_hoc, {}, post_counts)


def test():
    assert evening(int(datetime(2023, 12, 2, 2, tzinfo=timezone.utc).timestamp())) == '2023-12-01'
    assert list(restart_witnesses([0, 0, 10, 2000, 4970])) == [(0, 2000), (10, 2000)]
    # A reset at corrected time +5 ms can separate this 20 ms pair.
    witness = arc(100-15, 2100+15)
    assert capacity([witness], [(500, 500)]) == 1
    assert capacity([witness], [(0, 0)]) == 0
    assert not intersect(witness, arc(3000, 5000))
    assert capacity([arc(-2, 0), arc(0, 2), arc(-2, 2)], WHOLE) == 3
    assert capacity([arc(-2, 0), arc(3, 4)], WHOLE) == 1
    assert capacity([arc(10, 20), arc(20, 30)], [(20, 20)]) == 2
    anchor = [3*SECOND, 4*SECOND, 5*SECOND]
    projected = list(project(anchor, [3*SECOND+50, 4*SECOND+100, 5*SECOND+150], 100, Counter()))
    assert projected == [Projection(2, 4*SECOND+100, 1, 1, 4*SECOND+100)]
    assert not list(project(anchor, [3*SECOND, 3*SECOND, 5*SECOND], 0, Counter()))
    m = [(0, 600), (1, 2599), (2, 2600), (3, 3400), (4, 15000)]
    hits = list(coverage(0, 'M', {k: (Projection(1, 0, 1, 1), Projection(1, d, 0, 1)) for k, d in m}))
    assert [x[0] for x in hits] == [0, 1, 3, 4]
    print('synthetic checks passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='experiments/who-clicks')
    parser.add_argument('--out', type=Path, help='optional private comparison tables')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('please enable assertions')
    test()
    with ExitStack() as stack:
        run(args.folder, Exports(args.out, stack))
