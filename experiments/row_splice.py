"""Can two complete annotation rows recover one row on another recorder?"""
import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import median

import xlrd

MS = 10**6
S = 1000*MS
HERE = Path(__file__).resolve().parent
PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


@dataclass(frozen=True)
class Row:
    stream: str
    rec: str
    line: int
    t: tuple
    role: str = ''

    @property
    def key(self):
        return self.stream + '/' + str(self.line)


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Check bytes of {path.name}')
    return path


def read(root):
    def ns(x):
        return round(Decimal(str(x))*S)

    streams = defaultdict(lambda: defaultdict(list))
    counts, partial = Counter(), defaultdict(list)
    with checked(root/'S19A/roles.csv', PIN).open(encoding='utf-8', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day = r['Date'].replace('מרץ', '03').replace('מאי', '05')
            n = int(r['nClicks'])
            gaps = [ns(r.get(f'ICI{j}') or 0) for j in range(1, n)]
            if n < 2 or min(gaps) <= 0:
                known = gaps[:next((j for j, g in enumerate(gaps) if g <= 0), len(gaps))]
                partial[r['Tag']].extend((tick, i) for tick in accumulate(known, initial=ns(r['TsTo'])))
                counts['S19A omitted'] += 1
                continue
            t = tuple(accumulate(gaps, initial=ns(r['TsTo'])))
            streams[day][r['Tag']].append(Row(r['Tag'], r['REC'], i, t, r['Whale']))
            counts['S19A retained'] += 1
    sheets = {}
    for manifest in ('inputs.sha256', 'sensor-shape.sha256'):
        for line in (HERE/manifest).read_text().splitlines():
            h, rel = line.split()
            f = Path(rel).name
            if f.startswith('sw140') and f.endswith('.xls'):
                sheets[f] = h
    assert len(sheets) == 21
    for f, h in sorted(sheets.items()):
        p = checked(root/'S04'/f, h)
        sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
        for i in range(1, sh.nrows):
            v = sh.row_values(i)
            t = tuple(ns(x) for x in v[4:] if x != '')
            if len(t) != int(v[0]) or len(t) < 2 or not all(a < b for a, b in pairwise(t)):
                counts['S04 omitted'] += 1
                continue
            streams['20-05-2018'][p.stem].append(Row(p.stem, p.stem, i+1, t))
            counts['S04 retained'] += 1
    print('input', dict(counts), len(streams), 'dates')
    return streams, partial


def links(left, right):
    pairs = []
    for a in left:
        if len(a.t) < 4:
            continue
        for b in right:
            if len(a.t) == len(b.t) and all(abs((y-x)-(v-u)) <= 2*MS
                    for (x, y), (u, v) in zip(pairwise(a.t), pairwise(b.t))):
                pairs.append((a, b))
    n = Counter(z for pair in pairs for z in pair)
    return [(a, b) for a, b in pairs if n[a] == n[b] == 1]


def bracket(x, links):
    l = sorted((x.t[0]-a.t[0], b.t[0], b.line) for a, b in links if 0 < x.t[0]-a.t[0] <= 60*S)
    r = sorted((a.t[0]-x.t[0], b.t[0], b.line) for a, b in links if 0 < a.t[0]-x.t[0] <= 60*S)
    if not l or not r:
        return 'missing anchor'
    if any(len(z) > 1 and z[0][0] == z[1][0] for z in (l, r)):
        return 'tie'
    h, start, u = l[0]
    k, end, v = r[0]
    if start >= end or abs(end-start-h-k) > 100*MS:
        return 'clock'
    # Numerator and denominator of predicted time on the other recorder.
    return start*k+end*h, h+k, {u, v}


def span(x, y):
    d = [b-a for a, b in zip(x, y, strict=True)]
    return max(d)-min(d)


def test(x, y, size, pos, denominator, edit):
    """Return all integer-second shifts passing both tests."""
    if len(x) == len(y):
        trials = [(x, y)]
    elif edit and len(x) == len(y)+1:
        trials = [(x[:i]+x[i+1:], y) for i in range(len(x))]
    elif edit and len(y) == len(x)+1:
        trials = [(x, y[:i]+y[i+1:]) for i in range(len(y))
                  if not size or (size if i < size else len(y)-size) >= 3]
    else:
        return set()
    offsets = set()
    for a, b in trials:
        delta = (b[0]-a[0]+x[0])*denominator-pos
        unit = S*denominator
        shift = (delta+unit//2)//unit
        if abs(shift) <= 10 and abs(delta-shift*unit) <= 50*MS*denominator and span(a, b) <= 4*MS:
            offsets.add(shift)
    return offsets


def alternatives(rows, maximum):
    # Include overlapping and nonadjacent rows for the clock-free bound only.
    free = defaultdict(list)
    candidates = [((r,), r.t, 0) for r in rows]
    for u, v in combinations(sorted(rows, key=lambda r: r.t[0]), 2):
        n = len(u.t)+len(v.t)
        if n > maximum+1:
            continue
        t = tuple(sorted(u.t+v.t))
        free[n].append((t, u, v))
        if u.rec == v.rec and 0 < v.t[0]-u.t[-1] < 600*MS:
            candidates.append(((u, v), t, len(u.t)))
    return candidates, free


def minimum_rows(x, marks, pos, den, shift):
    """Find an ordered subset with the onset constraint and lag spread <=4 ms."""
    base = pos//den+shift*S
    around = marks[bisect_left(marks, (base-50*MS,)):bisect_left(marks, (base+50*MS+1,))]
    best = set()
    for first, key in around:
        if abs((first-shift*S)*den-pos) > 50*MS*den:
            continue
        paths = [(first, 0, 0, (key,))]
        for t in x[1:]:
            mid = first+t-x[0]
            options = marks[bisect_left(marks, (mid-4*MS,)):bisect_left(marks, (mid+4*MS+1,))]
            paths = [(tick, min(lo, tick-mid), max(hi, tick-mid), ids + (row,))
                     for tick, row in options for prev, lo, hi, ids in paths
                     if tick > prev and hi-4*MS <= tick-mid <= lo+4*MS]
            if not paths:
                break
        for *_, ids in paths:
            best.add(ids)
    if not best:
        return []
    size = min(len(set(ids)) for ids in best)
    return sorted(ids for ids in best if len(set(ids)) == size)


def inspect_edit(u, v, mark_index):
    long, short = sorted([u, v], key=lambda m: -len(m.t))
    possibilities = []
    for i, t in enumerate(long.t):
        other = long.t[:i]+long.t[i+1:]
        if span(other, short.t) > 4*MS:
            continue
        lag = [b-a for a, b in zip(other, short.t)]
        low, high = min(lag), max(lag)
        # The extra point must be between its surviving neighbors and within the same lag band.
        covers = [(s, row) for s, row in mark_index[short.stream] if row != short.line and
                  high-4*MS <= s-t <= low+4*MS and (i == 0 or s > short.t[i-1])
                  and (i == len(short.t) or s < short.t[i])]
        possibilities.append((i+1, len(long.t), covers))
    return long.key, short.key, possibilities


def run(root):
    streams, partial = read(root)
    totals = Counter()
    all_whole, all_edits = set(), set()
    placed, orphans = set(), set()
    marks = {name: sorted((t, r.line) for r in rows for t in r.t)
             for files in streams.values() for name, rows in files.items()}
    crowded = set()
    mutual = {}
    for name, events in marks.items():
        for j, (t, line) in enumerate(events):
            for k in range(j+1, len(events)):
                tick, other = events[k]
                if tick > t+2*MS:
                    break
                if line != other:
                    crowded.update([f'{name}/{line}', f'{name}/{other}'])

    for day, files in sorted(streams.items()):
        counts, present, nearest = Counter(), set(), []
        for left, right in combinations(files.values(), 2):
            if left[0].stream[:6] == right[0].stream[:6]:
                continue
            found = links(left, right)
            counts['pairs'] += 1
            counts['anchors'] += len(found)
            for a, b, pairs in [(left, right, found), (right, left, [(y, x) for x, y in found])]:
                name = b[0].stream
                by_line = {r.line: r for r in b}
                extra = sorted(marks[name]+partial[name])
                floor = min(len(z.t) for z in b)
                cands, free = alternatives(b, max(len(q.t) for q in a))
                for row in a:
                    if len(row.t) < 4:
                        continue
                    counts['queries'] += 1
                    n = len(row.t)
                    if free[n]:
                        best, u, v = min(((span(row.t, t), u, v) for t, u, v in free[n]),
                                         key=lambda z: z[0])
                        counts['count possible'] += 1
                        counts['free hit'] += best <= 4*MS
                        nearest.append((best, row.key, u.key, v.key))
                    place = bracket(row, pairs)
                    if isinstance(place, str):
                        counts[place] += 1
                        continue
                    pos, den, banned = place
                    present.add(row.key)
                    placed.add(row.key)
                    counts['short'] += n < 2*floor
                    counts['placed'] += 1
                    counts['clicks'] += n
                    hits = defaultdict(list)
                    for rs, t, cut in cands:
                        if abs(len(t)-n) > 1 or any(z.line in banned for z in rs):
                            continue
                        kind = 'two' if cut else 'one'
                        if len(t) != n:
                            kind += ' edit'
                        for shift in test(row.t, t, cut, pos, den, True):
                            hits[kind, shift].append(rs)
                    single = hits['one', 0]
                    counts['whole'] += bool(single)
                    counts['multiple whole'] += len(single) > 1
                    for kind in ('one', 'two', 'one edit', 'two edit'):
                        counts[kind+' decoys'] += sum(bool(hits[kind, j]) for j in range(-10, 11) if j)
                    if single:
                        if len(single) == 1:
                            y = single[0][0].t
                            i = n//2
                            counts['plants'] += 1
                            all_whole.add(tuple(sorted([row.key, single[0][0].key])))
                            counts['plausible plant'] += min(i, n-i) >= floor and y[i]-y[i-1] < 600*MS
                            counts['recovered'] += (0 < y[i]-y[i-1] < 600*MS and
                                                    0 in test(row.t, y, i, pos, den, False))
                        continue
                    counts['unmatched'] += 1
                    orphans.add(row.key)
                    counts['too short unmatched'] += n < 2*floor
                    possible = any(cut and len(t) == n and not any(z.line in banned for z in rs)
                                   for rs, t, cut in cands)
                    if possible:
                        print('structural query', row.key, name)
                    cover = minimum_rows(row.t, marks[name], pos, den, 0)
                    extended = minimum_rows(row.t, extra, pos, den, 0)
                    ids = set(cover[0]) if cover else set()
                    counts['cover '+str(len(ids))] += 1
                    counts['with prefixes '+str(len(set(extended[0])) if extended else 0)] += 1
                    if len(ids) == 2:
                        counts['multiple assignments'] += len(cover) > 1
                        counts['adjacent rows'] += max(ids)-min(ids) == 1
                        counts['same roles'] += len({by_line[i].role for i in ids}) == 1
                        counts['only singletons'] += all(min(Counter(path).values()) == 1
                                                         for path in cover)
                        counts['uses anchor'] += bool(ids & banned)
                        if not ids & banned and len(cover) == 1:
                            mutual[row] = frozenset(by_line[i] for i in ids)
                        if len({tuple(sorted(set(x))) for x in cover}) != 1:
                            print('alternative pairs', row.key, name, cover)
                    counts['cover decoys'] += sum(bool(minimum_rows(row.t, marks[name], pos, den, j))
                                                  for j in range(-10, 11) if j)
                    if cover or extended:
                        print('cover', row.key, name, cover, 'anchor', sorted(ids & banned))
                    counts['unmatched counts possible'] += bool(free[n])
                    counts['structural'] += possible
                    for kind in ('two', 'one edit', 'two edit'):
                        z = hits[kind, 0]
                        if z:
                            decoys = sum(bool(hits[kind, j]) for j in range(-10, 11) if j)
                            counts[kind+' hit'] += 1
                            counts[kind+' clean'] += len(z) == 1 and not decoys
                            if kind == 'one edit':
                                for (other,) in z:
                                    pair = tuple(sorted([row.key, other.key]))
                                    if pair not in all_edits:
                                        print('edit', *inspect_edit(row, other, marks),
                                              'shared', bool(set(pair) & crowded))
                                    all_edits.add(pair)
                            else:
                                print('found', row.key, kind, [[r.key for r in rs] for rs in z], decoys)
        totals.update(counts)
        if counts['pairs']:
            print(day, dict(counts), 'placed source rows', len(present))
            if nearest:
                print('minimum free error ms', min(nearest)[0]/(2*MS), *min(nearest)[1:])
    # Descriptive follow-up. Seek the same rearrangement in reverse.
    for pair in sorted(set(mutual.values()), key=lambda z: sorted(x.key for x in z)):
        u, v = pair
        other = mutual.get(u)
        if not other or mutual.get(v) != other or any(mutual.get(r) != pair for r in other):
            continue
        if u.stream > next(iter(other)).stream:
            continue
        unions, row_order = [], []
        for group in (pair, other):
            a, b = sorted(group, key=lambda z: z.t[0])
            unions.append(sorted(a.t+b.t))
            row_order.append((a.t, b.t))
            print('reciprocal', a.key, b.key, 'pause ms', (b.t[0]-a.t[-1])/MS)
        if len(unions[0]) == len(unions[1]):
            print('pooled lag spread ms', span(*unions)/MS)
        if all(len(t) == 5 for rows in row_order for t in rows):
            # Post hoc diagnostic on the two five-click rows. Hold out the boundary.
            (a, b), (c, d) = row_order
            shift = median(x-y for x, y in zip(a[:-1]+b[1:], c[:-1]+d[1:]))
            for mode, boundary in [('by row', (c[-1], d[0])), ('swapped', (d[0], c[-1]))]:
                residuals = [(y+shift-x)/MS for x, y in zip((a[-1], b[0]), boundary)]
                print('boundary residuals ms', mode, residuals)
    for kind in ('two', 'two edit'):
        totals[kind+' hit'] += 0
    print('total', dict(totals))
    print('distinct placed, unmatched, whole pairs, edit pairs', len(placed), len(orphans),
          len(all_whole), len(all_edits))
    print('crowded whole pairs', sum(bool(set(pair) & crowded) for pair in all_whole))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
