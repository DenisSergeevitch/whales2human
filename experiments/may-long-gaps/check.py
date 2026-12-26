"""Independent recount using exact fractions, direct B triples and arc unions.

Run from repository root with python3 -I experiments/may-long-gaps/check.py DIR.
No forecast code or intermediate data needed. Only aggregates are printed.
The two neighbouring waits are formed directly from three successive B rows.
H and S are the indicators at the long and short ends, C is phase coverage
of the long wait and R = H - C. A mark anywhere in the long wait sets "any".
Differences are early minus May, or recent A minus no recent A for state.
"""

import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations, pairwise
from operator import attrgetter
from pathlib import Path
from statistics import fmean

import xlrd


@dataclass(eq=False)
class Call:
    unit: str
    day: str
    role: int | None
    size: int
    times: tuple
    segment: tuple
    complete: bool
    flag: bool = False
    cluster: int = -1

    @property
    def begin(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]


def pinned(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Check input {path.name}')
    return path


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def early(root):
    source = pinned(root / 'S01' / 'DominicaCodas.csv',
                    '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    dates = {x['codaNUM2018']: x['Date'].replace('/', '-') for x in rows(source)}
    table = pinned(root / 'S19A' / 'dswp-2014-2016-retagged-maor-2025.csv',
                   '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    data = list(rows(table))
    votes = defaultdict(Counter)
    for x in data:
        day = dates.get(x['codaNUM2018'].removesuffix('.0'))
        if day:
            votes[x['Tag']][day] += 1
    for x in data:
        size = int(float(x['nClicks']))
        times = [Q(x['TsTo'])]
        for j in range(1, min(size, 41)):
            gap = Q(x[f'ICI{j}'] or 0)
            if gap <= 0:
                break
            times.append(times[-1] + gap)
        role = int(float(x['Focal'])) if x['Focal'] else None
        assert all(10**22 % t.denominator == 0 for t in times)
        yield Call(x['Tag'], votes[x['Tag']].most_common(1)[0][0], role, size,
                   tuple(times), (x['REC'], x['Bout']), size == len(times) <= 40)


def may(root, variant):
    pins = {}
    for manifest in ('inputs', 'sensor-shape'):
        if manifest == 'sensor-shape' and variant != 'views':
            continue
        for line in Path('experiments', manifest + '.sha256').read_text().splitlines():
            if line.endswith('.xls') and 'sw14' in line:
                digest, name = line.split()
                pins[Path(name).stem] = digest
    assert len(pins) == (30 if variant == 'views' else 27)
    for unit, digest in sorted(pins.items()):
        if variant == 'clean' and unit in {'sw140b_Coda_27', 'sw143a_Coda_8'}:
            continue
        path = pinned(root / 'S04' / (unit + '.xls'), digest)
        page = xlrd.open_workbook(str(path)).sheet_by_index(0)
        data = []
        for i in range(1, page.nrows):
            n, role, _, _, *cells = page.row_values(i)
            times = tuple(Q(t) for t in cells if isinstance(t, (int, float)))
            assert all(2**64 % t.denominator == 0 for t in times)
            if n != '' and times:
                data.append((int(n), role, times))
        labelled = all(r in (0, 1) for _, r, _ in data)
        day = {'sw140': '20-05-2018', 'sw143': '23-05-2018'}[unit[:5]]
        for size, role, times in data:
            yield Call(unit, day, int(role) if labelled else None, size, times,
                       (unit,), size == len(times) >= 2)


def group(items, key):
    groups = defaultdict(list)
    for item in items:
        groups[key(item)].append(item)
    return groups


def flag_views(calls):
    for batch in group(calls, lambda c: (c.day, c.size, len(c.times))).values():
        gaps = {c: tuple(y-x for x, y in pairwise(c.times)) for c in batch}
        for p, q in combinations(batch, 2):
            if (p.unit[:6] != q.unit[:6] and 1 in (p.role, q.role)
                    and all(abs(x-y)*500 <= 1 for x, y in zip(gaps[p], gaps[q]))):
                p.flag = q.flag = True


def edges(batch, is_may):
    """Scan adjacent observed B transitions. A failed transition resets parity."""
    calls = sorted(batch, key=attrgetter("begin"))
    spans, flagged, blocked = [], [], []
    for c in calls:
        if not spans or c.begin > spans[-1][1] + 30:
            spans.append([c.begin, c.end])
        c.cluster = len(spans)-1
        spans[-1][1] = max(spans[-1][1], c.end)
        if c.flag:
            flagged.append((c.begin, c.end))
        if not c.complete and (is_may or c.role == 0):
            blocked.append((c.begin if is_may else c.end, c.end+7))
    series = [c for c in calls if c.role == 1]
    parity = 0
    before = None
    for x, y in pairwise(series):
        e, t = x.end, y.begin
        # Any censoring strictly before t prevents a completed transition.
        if (not x.complete or x.flag or y.flag or x.cluster != y.cluster
                or not e < t <= e+60
                or any(start < t and stop >= e-60 for start, stop in flagged)
                or any(start < t and stop >= e for start, stop in blocked)):
            before = None
            parity = 0
            continue
        if before is not None:
            if x.begin-before.end != t-e:
                yield (before, x, y), parity, spans[x.cluster]
            parity ^= 1
        before = x


def union(offsets, length, width):
    """Sweep the phase windows, splitting at the circular seam."""
    pieces = []
    for a in offsets:
        lo = a % length
        pieces.append((lo, min(lo+width, length)))
        if lo+width > length:
            pieces.append((0, lo+width-length))
    end = covered = 0
    for lo, hi in sorted(pieces):
        covered += max(0, hi-max(lo, end))
        end = max(end, hi)
    # A second identity catches errors at the seam, including coincident starts.
    points = sorted(offsets)
    if points:
        points.append(points[0]+length)
    assert covered == sum(min(width, y-x) for x, y in pairwise(points))
    return covered / length


def observations(batch, is_may):
    row = Counter()
    for b in batch:
        if b.role == 1:
            row[b.end, 'end'] += 1
            row[b.begin, 'start'] += 1
    rest = sorted((a for a in batch if a.role == 0), key=attrgetter("begin"))
    a_times = [a.begin for a in rest]
    b_times = sorted(t for b in batch if b.role == 1 for t in b.times)

    def shared(t):
        j = bisect_right(b_times, t)
        return any(abs(t-u)*1000 <= 1 for u in b_times[max(0,j-1):j+1])

    reject = {a for a in rest if any(map(shared, a.times))}
    for (x, y, z), parity, (first, last) in edges(batch, is_may):
        left = x.end, y.begin
        right = y.end, z.begin
        forward = left[1]-left[0] < right[1]-right[0]
        short, long = (left, right) if forward else (right, left)
        e, t = long
        s, length = short[1]-short[0], t-e
        locators = ((x.end, 'end'), (y.begin, 'start'), (y.end, 'end'), (z.begin, 'start'))
        local = (all(row[k] == 1 for k in locators) and all(x.segment)
                 and x.segment == y.segment == z.segment)
        base = dict(day=x.day, unit=x.unit, parity=parity, key=long, order=forward,
                    focus=length > 2*s-1, s=s, length=length, same=local,
                    cell=(bisect_right([1, 2, 4, 8, 16], s),
                          bisect_right([1, 2, 4, 8, 16], length), forward))
        # Change only cue membership, never the choice of pairs.
        nearby = rest[bisect_right(a_times, x.end-6):bisect_right(a_times, z.begin+1)]
        for mode, source in [('main', nearby), ('buffer', nearby),
                             ('screen', [a for a in nearby if a not in reject]),
                             ('unflagged', [a for a in nearby if not a.flag]),
                             ('local', [a for a in nearby if a.segment == x.segment])]:
            starts = [a.begin for a in source]

            def hit(at, size=1):
                return int(any(at-size < a <= at for a in starts))

            shift = Q(1, 5) if mode == 'buffer' else 0
            width = 1-shift
            vals = dict(base, H=hit(t-shift, width), S=hit(short[1]-shift, width))
            if length >= 1:
                hits = [a-e for a in starts if e < a <= t]
                c = union(hits, length, width)
                vals.update(C=float(c), R=float(vals['H']-c), any=int(bool(hits)),
                            first=hit(e+1), past=hit(t-1), older=hit(t-2),
                            future=hit(t+1) if last >= t+1 else None,
                            prior=hit(x.end, 6) if first <= x.end-6 else None)
            yield mode, vals


def load(root, variant):
    calls = list(early(root) if variant == 'early' else may(root, variant))
    flag_views(calls)
    out = defaultdict(list)
    for name, batch in group(calls, attrgetter("unit")).items():
        if name in {'sw140b_Coda_19', 'sw140b_Coda_21', 'sw140b_Coda_26'}:
            continue
        for mode, case in observations(batch, variant != 'early'):
            out[mode].append(case)
    return out


def focus(rows):
    return [x for x in rows if x['focus'] and 'C' in x]


def subset(records, field, target, invert=False):
    return [x for x in records if (x[field] == target) != invert]


def columns(values):
    return ' '.join(f'{v:+.7f}' for v in values)


def recount(rows):
    return (len(rows), sum(x['S'] for x in rows), sum(x['H'] for x in rows),
            sum(x['S'] > x['H'] for x in rows), sum(x['S'] < x['H'] for x in rows))


def contrast(title, left, right, by=('cell',), detail=False):
    """Each left edge in a shared cell gets weight n_right / n_both."""
    keys = ('H', 'C', 'R', 'any', 'S')

    def key(x):
        return tuple(x[f] for f in by)

    a, b = Counter(map(key, left)), Counter(map(key, right))
    total = a+b
    print(title, len(a.keys() & b.keys()), end=' ')
    if not a.keys() & b.keys():
        print('no shared cells')
        return

    def average(data, other):
        use = [x for x in data if key(x) in other]
        weights = [other[key(x)]/total[key(x)] for x in use]
        result = [fmean((x[k] for x in use), weights=weights) for k in keys]
        return len(use), result

    n, first = average(left, b)
    m, second = average(right, a)
    delta = [x-y for x, y in zip(first, second)]
    print(n, m, columns(delta))
    assert abs(delta[0]-delta[1]-delta[2]) < 1e-12
    if detail:
        print(' left', columns(first))
        print(' right', columns(second))
        u, v = first[3], second[3]
        p, q = first[0]/u, second[0]/v
        print(' H from prevalence and conditional hits', columns([(u-v)*(p+q)/2, (u+v)*(p-q)/2]))


def one_long(rows):
    seen = {}
    for x in rows:
        seen.setdefault((x['unit'], x['key']), x)
    return list(seen.values())


def state(title, rows):
    prior = subset(rows, 'prior', 1)
    none = subset(rows, 'prior', 0)
    contrast(title+' within unit', prior, none, ('unit',))
    contrast(title+' within unit and cell', prior, none, ('unit', 'cell'))


def windows(panel, rows):
    print(panel, 'overlapping first and last windows', sum(x['length'] < 2 for x in rows))
    for field in ('first', 'past', 'older', 'future'):
        min_span = {'first': 1, 'past': 2, 'older': 3, 'future': 2}[field]
        same = [x for x in rows if x['length'] >= min_span and x[field] is not None]
        print(panel, field, 'n, last, other', len(same), sum(x['H'] for x in same),
              sum(x[field] for x in same))


def split_margin(early_rows, may_rows):
    """Decompose the early-minus-May difference in the mean S-H."""
    mix = within = 0
    for target in (False, True):
        a = subset(early_rows, 'focus', target)
        b = subset(may_rows, 'focus', target)
        u, v = len(a)/len(early_rows), len(b)/len(may_rows)
        p, q = (fmean(x['S']-x['H'] for x in rows) for rows in (a, b))
        mix += (u-v)*(p+q)/2
        within += (u+v)*(p-q)/2
    print('margin mix and within', columns([mix, within]))


def run(root):
    # Synthetic empty, uniform, clustered, endpoint and wraparound cases.
    for starts, expected in [([], 0), ([1, 2, 3, 4], 1), ([1, Q(3, 2)], Q(3, 8)),
                             ([4], Q(1, 4)), ([Q(1, 4), Q(15, 4)], Q(3, 8))]:
        assert union(starts, Q(4), 1) == expected
    a, b = load(root, 'early'), load(root, 'may')
    for batch, n, totals in [(a, 871, (245, 75, 82, 40, 47)),
                             (b, 223, (89, 28, 8, 22, 2))]:
        assert len(batch['main']) == n
        assert recount(subset(batch['main'], 'focus', True)) == totals
        for arm in (batch['main'], subset(batch['main'], 'focus', True),
                    subset(batch['main'], 'focus', False)):
            print('n S H short-only long-only', *recount(arm))
    split_margin(a['main'], b['main'])
    left, right = focus(a['main']), focus(b['main'])
    print('no phase support', 245-len(left), 89-len(right))
    print('comparison, shared cells, left n, right n, differences H C R any S')
    contrast('pooled', left, right, (), True)
    cells = {x['cell'] for x in left} & {x['cell'] for x in right}
    contrast('pooled shared', [x for x in left if x['cell'] in cells],
             [x for x in right if x['cell'] in cells], (), True)
    contrast('matched', left, right, detail=True)
    for day in sorted({x['day'] for x in right}):
        contrast(day, left, subset(right, 'day', day))
    for k in (True, False):
        contrast('short first' if k else 'long first',
                 subset(left, 'order', k), subset(right, 'order', k))
    for mode in ('main', 'local'):
        contrast('same REC and Bout '+mode, subset(focus(a[mode]), 'same', True), right)
    contrast('both >=1', [x for x in left if x['s'] >= 1], [x for x in right if x['s'] >= 1])
    for mode in ('buffer', 'screen', 'unflagged'):
        contrast(mode, focus(a[mode]), focus(b[mode]))
    for version in ('clean', 'views'):
        contrast(version, left, focus(load(root, version)['main']))
    for j in (0, 1):
        contrast(f'parity {j}', subset(left, 'parity', j), subset(right, 'parity', j))
    contrast('unique long', one_long(left), one_long(right))
    for panel, records in [('early', left), ('may', right)]:
        windows(panel, records)
        state(panel, records)
    for cases in (a['main'], b['main']):
        for day in sorted({x['day'] for x in cases}):
            state(day, subset(focus(cases), 'day', day))
    for month in (True, False):
        contrast('early May' if month else 'other months',
                 [x for x in left if ('-05-' in x['day']) == month], right)
    for day in sorted({x['day'] for x in a['main']}):
        contrast('omit '+day, subset(left, 'day', day, True), right)
    for sheet in sorted({x['unit'] for x in b['main']}):
        contrast('omit '+sheet, left, subset(right, 'unit', sheet, True))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
