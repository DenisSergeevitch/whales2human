"""Match ten-coda visits by pulse spacing and test whether unknowns can be rejected."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as F
from hashlib import file_digest
from math import degrees, isfinite
from pathlib import Path
from random import Random
from statistics import mean, median

TABLE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
# Thirty seconds before suspected releases, as in dive.py.
FLAGS = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090b': 32485,
         'sw106a': 30655, 'sw106b': 32175, 'sw114b': 23390,
         'sw119a': 33470, 'sw119b': 31620}


SENSORS = {
    'sw114b': ('sw14_114bprh10.mat',
               'f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6'),
    'sw119b': ('sw14_119bprh10.mat',
               '782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e'),
    'sw078a': ('sw15_078aprh10.mat',
               'd5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c'),
    'sw085a': ('sw15_085aprh10.mat',
               '4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc'),
    'sw090b': ('sw15_090bprh10.mat',
               '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8'),
    'sw091a': ('sw15_091aprh10.mat',
               'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e'),
    'sw097a': ('sw15_097aprh10.mat',
               '10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5'),
    'sw100a': ('sw15_100aprh10.mat',
               '7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792'),
    'sw133a': ('sw16_133aprh10.mat',
               '06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261'),
    'sw134a': ('sw16_134aprh13.mat',
               'c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6'),
}


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    day: tuple
    name: str
    unit: str
    start: F
    n: int
    center: F | float
    spread: F | float
    ipis: tuple


def mad(x):
    m = median(x)
    return median(abs(v-m) for v in x)


def verify(path, expected):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(f'Check version of {path.name}')


def read(path):
    verify(path, TABLE)
    counts, calls, marks = Counter(), [], defaultdict(list)
    with path.open(encoding='utf-8', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            counts['rows'] += 1
            if r['Focal'] != '1.0':
                continue
            counts['focal'] += 1
            tag, name = r['Tag'], r['Name']
            day = int(r['Date'][-4:]), int(tag[2:5])
            n, t = int(r['nClicks']), F(r['TsTo'])
            gaps = tuple(F(r[f'ICI{j}'] or '0') for j in range(1, min(n, 41)))
            marks[day, n].append((tag, i, gaps))
            if not name or name == 'UNID' or r['IDN'] in ('0', '9999', ''):
                counts['unnamed'] += 1
                continue
            if tag in FLAGS and t >= FLAGS[tag]-30:
                counts['release'] += 1
                continue
            raw = [r[f'IPI{j}'] for j in range(1, min(40, n)+1)]
            valid = [F(v) for v in raw if v and isfinite(float(v)) and F(v) > 0 and F(v) != 65535]
            if len(valid) < 3:
                counts['pulse'] += 1
                continue
            calls.append(Call(i, tag, day, name, r['Unit'], t, n, median(valid), mad(valid), tuple(valid)))
    disputed = set()
    for (_, n), group in marks.items():
        for k, (tag, i, a) in enumerate(group):
            for other, j, b in group[:k]:
                if len(a) == n - 1 and tag != other and all(abs(x-y) <= F(1, 500) for x, y in zip(a, b)):
                    disputed.update((i, j))
    print('selection', dict(counts), len(calls), 'kept', sum(c.n for c in calls), 'clicks')
    return sorted(calls, key=lambda c: (c.day, c.tag, c.start, c.row)), disputed


def profile(batch):
    loc = [c.center for c in batch]
    return median(loc), mad(loc), median(c.spread for c in batch)


def fmt(values):
    return ','.join(f'{float(x):.9f}' for x in values)


def test(visits, label, fields, details, omit=None, brief=False):
    hits, wrong, known, unseen = defaultdict(list), [], [], []
    profiles = {v[0].tag: profile(v) for v in visits}
    ranks = []
    for part in visits:
        c = part[0]
        # Dictionary overwrites would put later visits into the gallery.
        library = {}
        for other in visits:
            if other[0].day < c.day:
                library.setdefault(other[0].name, other)
        if not library:
            continue
        query = profiles[c.tag]
        distances = {}
        for name, group in library.items():
            ref = profiles[group[0].tag]
            distances[name] = sum(abs(query[k]-ref[k]) for k in fields)
            if details:
                print('distance', label, c.tag, name, fmt([distances[name]]))
        alternatives = sorted((d, name) for name, d in distances.items() if name != c.name)
        alt, rival = alternatives[0] if alternatives else (float('inf'), '-')
        if alternatives:
            wrong.append(alt)
        if c.name not in distances:
            unseen.append(alt)
            if omit is None and not brief:
                print('new', label, c.tag, c.name, rival, fmt([alt]))
            continue
        truth = distances[c.name]
        hits[c.name].append(int(truth < alt))
        known.append((truth, alt))
        ranks.append(sum(d <= truth for d in distances.values()))
        if omit is not None or brief:
            continue
        anchor = profiles[library[c.name][0].tag][0]
        near = [n for n, g in library.items()
                if n != c.name and abs(profiles[g[0].tag][0]-anchor) <= F(1, 10)]
        unit = [n for n, g in library.items() if n != c.name and g[0].unit == c.unit]
        print('return', label, c.tag, c.name, len(library), ranks[-1], rival, fmt([truth, alt]),
              'near', near, 'unit', unit)
    if not known or not wrong:
        return
    # A cutoff accepting a tied wrong distance would already fail rejection.
    closest_wrong = min(wrong)
    ceiling = sum(t < closest_wrong for t, _ in known)
    if brief:
        return ranks, sum(t == a for t, a in known), ceiling
    if omit is not None:
        print('omit', omit, label, len(known), 'hits', sum(t < a for t, a in known),
              'zero-false ceiling', ceiling)
        return
    print('challenge', label, 'ceiling new only', sum(t < a and t < min(unseen) for t, a in known),
          'masked only', sum(t < min(y for _, y in known) for t, _ in known))
    cut = F(1, 20)
    # False acceptance means any candidate within the cutoff, including a tie.
    print('score', label, len(known), 'hits', sum(sum(v) for v in hits.values()),
          'equal-name', round(mean(mean(v) for v in hits.values()), 6),
          'correct at .05', sum(t <= cut and t < a for t, a in known),
          'unknown accepted', sum(d <= cut for d in unseen), '/', len(unseen),
          'masked accepted', sum(a <= cut for _, a in known), '/', len(known),
          'max true, min masked, min wrong', fmt([max(t for t, _ in known),
                                                  min(a for _, a in known), min(wrong)]),
          'zero-false ceiling', ceiling)


def run(calls, case, details):
    groups = defaultdict(list)
    for c in calls:
        groups[c.tag].append(c)
    visits = []
    print('screen', case, len(calls), 'under ten', [(k, len(v)) for k, v in groups.items() if len(v) < 10])
    for name, group in groups.items():
        if len(group) < 10:
            continue
        batch = group[-10:] if case == 'last' else group[:10]
        assert len({(c.day, c.name, c.unit) for c in group}) == 1
        visits.append(batch)
        print('profile', case, name, group[0].name, fmt(profile(batch)), *(c.row for c in batch))
    for label, fields in [('full', (0, 1, 2)), ('median', (0,)), ('spread', (1, 2))]:
        test(visits, label, fields, details)
        if case == 'base' and label != 'spread':
            for day in sorted({g[0].day for g in visits}):
                test([g for g in visits if g[0].day != day], label, fields, False, day)
    return visits


def grid_check(calls, visits):
    """Hold enrollment fixed. Perturb each selected IPI once per replicate."""
    def rate(c):
        return 125 if c.tag == 'sw134a' else 120

    def snapped(x, r):
        return F(round(x*r), r)

    def recalculate(c, transform):
        values = tuple(transform(x, rate(c)) for x in c.ipis)
        return replace(c, center=median(values), spread=mad(values), ipis=values)

    tolerance = F(1, 2_000_000)
    selected = {c.row for v in visits for c in v}
    scored = {v[0].tag for v in visits}
    groups = defaultdict(list)
    for c in calls:
        r = rate(c)
        for x in c.ipis:
            gap = abs(x-snapped(x, r)), c.row
            for label in ('all', c.tag, 'selected' if c.row in selected else 'other',
                          'scored tags' if c.tag in scored else 'excluded tags'):
                groups[r, label].append(gap)
    for key, gaps in sorted(groups.items()):
        worst, row = max(gaps)
        print('grid', *key, 'IPIs', len(gaps), 'off', sum(d > tolerance for d, _ in gaps),
              'max departure ms', float(worst), 'row', row)
    quantized = [[recalculate(c, snapped) for c in v] for v in visits]
    spreads = Counter(c.spread*rate(c) for v in quantized for c in v)
    typical = Counter(profile(v)[2]*rate(v[0]) for v in quantized)
    print('snapped within MAD 0 1 2 steps', spreads[0], spreads[1], spreads[2],
          'of', spreads.total(), 'deployment 0 or 1', typical[0]+typical[1], 'of', typical.total())
    print('one-step MAD by steps per ms',
          dict(Counter(rate(c) for v in quantized for c in v if c.spread*rate(c) == 1)))
    raw = [sum(abs(c.spread-F(k, rate(c))) <= tolerance for v in visits for c in v)
           for k in range(3)]
    near = sum(any(abs(profile(v)[2]-F(k, rate(v[0]))) <= tolerance for k in (0, 1))
               for v in visits)
    print('export within MAD near 0 1 2 steps', *raw, 'deployment near 0 or 1', near)
    for v, w in zip(visits, quantized):
        for c, q in zip(v, w):
            if q.spread*rate(c) in (0, 1, 2) and abs(c.spread-q.spread) > tolerance:
                print('MAD outside tolerance', c.tag, c.row, float(c.spread), float(q.spread))
    rules = [('full', (0, 1, 2)), ('median', (0,))]
    for label, fields in rules:
        ranks, ties, ceiling = test(quantized, label, fields, False, brief=True)
        print('snapped', label, 'ranks', ranks, 'first ties', ties, 'ceiling', ceiling)

    rng = Random(609)

    def dither(x, r):
        return float(x) + (rng.random() - 0.5)/r

    # read() sorts by date, tag, start and CSV line. Keep that draw order.
    counts, gains = Counter(), Counter()
    for _ in range(1000):
        sample = [[recalculate(c, dither) for c in v] for v in visits]
        hits = []
        for label, fields in rules:
            ranks, ties, ceiling = test(sample, label, fields, False, brief=True)
            hits.append(ranks.count(1))
            counts[label, hits[-1], ties, ceiling] += 1
        gains[hits[0]-hits[1]] += 1
    for key, n in sorted(counts.items()):
        print('dither rule hits ties ceiling replicates', *key, n)
    print('full minus median hit frequencies', dict(gains))


def context(calls, folder, details):
    import numpy as np
    from scipy.io import loadmat
    groups, sensor = defaultdict(list), {}
    for c in calls:
        if c.tag in SENSORS:
            groups[c.tag].append(c)
    for tag, (file, digest) in SENSORS.items():
        path = folder / 'S06' / file
        verify(path, digest)
        mat = loadmat(path, variable_names=['fs', 'p', 'pitch'], squeeze_me=True)
        fs = F(float(mat['fs']))
        starts = [c.start * fs // 1 for c in groups[tag]]
        for channel in ('p', 'pitch'):
            trace = mat[channel]
            bad = np.flatnonzero(~np.isfinite(trace))
            outside = sum(not 0 <= i < len(trace) for i in starts)
            invalid = sum(not isfinite(trace[i]) for i in starts if 0 <= i < len(trace))
            bounds = [float(int(i)/fs) for i in bad[[0, -1]]] if len(bad) else []
            print('coverage', tag, channel, 'samples', len(trace), 'nonfinite', len(bad),
                  'first and last s', bounds,
                  'starts', len(starts), 'outside', outside, 'nonfinite', invalid)
            if outside or invalid:
                raise ValueError(f'Sensor gap on {tag} {channel}')
        for c, sample in zip(groups[tag], starts):
            depth, pitch = float(mat['p'][sample]), degrees(float(mat['pitch'][sample]))
            sensor[c.row] = depth, pitch
            if details:
                print('sensor', tag, c.row, sample, depth, pitch, float(c.center))
        first = [sensor[c.row] for c in groups[tag][:10]]
        print('context', tag, len(groups[tag]), 'first ten', *map(median, zip(*first)))

    for index, kind, far in [(0, 'depth', 20), (1, 'pitch', 25)]:
        possible = 0
        triples = []
        for tag, group in groups.items():
            for a in group:
                near_set, far_set = [], []
                for b in group:
                    dt = abs(b.start - a.start)
                    if b.n != a.n or not 2 <= dt <= 300:
                        continue
                    gap = abs(sensor[b.row][index] - sensor[a.row][index])
                    if gap <= 5:
                        near_set.append((dt, b))
                    elif gap >= far:
                        far_set.append((dt, b))
                if not near_set or not far_set:
                    continue
                possible += 1
                pairs = [(abs(x-y), x+y, b.row, c.row, b, c)
                         for x, b in near_set for y, c in far_set if 2*max(x, y) <= 3*min(x, y)]
                if pairs:
                    *_, b, c = min(pairs)
                    delta = abs(a.center - c.center) - abs(a.center - b.center)
                    triples.append((a, b, c, delta))
        print(kind, 'both bands', possible, 'time matched', len(triples))
        for mode in ['all', 'disjoint']:
            by_tag, used = defaultdict(list), set()
            for a, b, c, diff in triples:
                rows = (a.row, b.row, c.row)
                if mode == 'disjoint' and used.intersection(rows):
                    continue
                used.update(rows)
                by_tag[a.tag].append(diff)
                if details:
                    print('triple', kind, mode, a.tag, *rows, float(diff))
            if not by_tag:
                continue
            values = sum(by_tag.values(), [])
            stats = [median(v) for v in by_tag.values()]
            omissions = [mean(stats[:i] + stats[i+1:]) for i in range(len(stats)) if len(stats) > 1]
            print(kind, mode, 'positive negative tied', sum(x > 0 for x in values),
                  sum(x < 0 for x in values), values.count(0), 'wearers',
                  len({groups[t][0].name for t in by_tag}), 'tags', list(by_tag),
                  'counts', list(map(len, by_tag.values())), 'medians', fmt(stats),
                  'mean', float(mean(stats)), 'deletions', fmt(omissions))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table', type=Path)
    ap.add_argument('--details', action='store_true')
    ap.add_argument('--grid', action='store_true', help='replay the IPI resolution check')
    ap.add_argument('--sensors', type=Path, help='parent of S06 directory')
    args = ap.parse_args()
    calls, disputed = read(args.table)
    for tag in sorted({c.tag for c in calls}):
        initial = [c.row for c in calls if c.tag == tag][:10]
        print('timing flags', tag, len(disputed.intersection(initial)), 'of', len(initial))
    base = run(calls, 'base', args.details)
    if args.grid:
        grid_check(calls, base)
    run([c for c in calls if c.row not in disputed], 'clean', args.details)
    run([c for c in calls if c.n == 5], 'five', args.details)
    run(calls, 'last', args.details)
    if args.sensors:
        context(calls, args.sensors, args.details)
