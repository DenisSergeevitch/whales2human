"""One late return between two complete B gaps. Times in decimal ms."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import product
from pathlib import Path
from statistics import median, mean

ROOT = Path(__file__).resolve().parents[2]
TAGS = '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'.split()
GROUP = dict(zip(TAGS, '106 114 119 061 078 085 090 090 097 097 103 115 133 133'.split()))


def read(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'wrong input version: {path}')
    return csv.DictReader(data.decode().splitlines())


def load(path):
    masks = read(ROOT / 'experiments/behaviour-labels/deployments.csv',
                 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    wear = {r['tag'][-4:]: (1000*D(r['on_whale_s']), 1000*D(r['off_whale_s']))
            for r in masks if r['tag'][-4:] in TAGS}
    wear['091a'] = (0, 6431000)
    pairs = read(ROOT / 'tools/coda-pairs.csv',
                 '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    linked = {int(r[k]) for r in pairs if r['table'] == 'S19A' for k in ('line', 'other_line')}
    rows = read(path, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    calls = {}
    broken = []
    for line, row in enumerate(rows, 2):
        tag = row['Tag'][2:]
        if tag not in GROUP:
            continue
        role = int(row['Whale'])
        kind = {('0.0', True): 'A', ('1.0', False): 'B'}.get((row['Focal'], role != 1))
        t = [1000*D(row['TsTo'])]
        for i in range(1, int(row['nClicks'])):
            if i > 40 or D(row[f'ICI{i}'] or 0) <= 0:
                broken.append(line)
                break
            t.append(t[-1] + 1000*D(row[f'ICI{i}']))
        calls[line] = (tag, row['REC'], row['Bout']), role, kind, t
    print('selected, truncated', len(calls), broken)
    return calls, wear, linked


def gaps(t):
    return [b-a for a, b in zip(t, t[1:])]


def select(inputs, shift=0):
    calls, wear, linked = inputs
    scenes, marks, library = defaultdict(list), defaultdict(list), defaultdict(list)
    times, intervals, bad = {}, {}, {}
    for n, (scene, role, kind, raw) in calls.items():
        tag = scene[0]
        t = times[n] = [x + (shift if kind == 'A' else 0) for x in raw]
        intervals[n] = gaps(t)
        scenes[scene].append(n)
        marks[tag].extend((x, n) for x in t)
        lo, hi = wear[tag]
        for i, x in enumerate(t[:5], 1):
            if i < len(t) and lo <= t[0] and x+550 <= hi:
                library[kind, i].append(n)
    # First instant when another row has made a shared mark observable.
    for seq in marks.values():
        seq.sort()
        for k, (x, n) in enumerate(seq):
            h = k-1
            while h >= 0 and x-seq[h][0] <= 2:
                m = seq[h][1]
                if n != m:
                    bad.setdefault(m, x)
                    bad.setdefault(n, x)
                h -= 1

    def predict(n, i):
        scene, role, kind, _ = calls[n]
        start = times[n][0]
        local, train = [], []
        for m in library[kind, i]:
            other, label, _, _ = calls[m]
            if (other == scene and label == role and start-60000 <= times[m][0] < start
                    and times[m][i] < start):
                local.append((-times[m][0], m, intervals[m][i-1]))
            if other[0] in TAGS[:7] and GROUP[other[0]] != GROUP[scene[0]]:
                dist = sum(math.log(x/y)**2 for x, y in
                           zip(intervals[n][:i-1], intervals[m][:i-1]))
                train.append((round(dist, 12), m, intervals[m][i-1]))
        if not train:
            return None
        base = median(z for _, _, z in sorted(train)[:21 if i > 1 else None])
        if local:
            base = (base + median(z for _, _, z in sorted(local)[:3])) / 2
        return base

    def issue(b, j, t):
        scene = calls[b][0]
        L, R = t[b][j-2:j]
        others = [(x, m, k) for m in scenes[scene] if m != b
                  for k, x in enumerate(t[m], 1) if x <= R]
        prior = sorted(p for p in others if p[0] < L)
        if not prior:
            return 'no prior'
        last, a, i = prior[-1]
        if (len(prior) > 1 and prior[-2][0] == last) or any(x in (L, R) for x, _, _ in others):
            return 'tie'
        if calls[a][2] != 'A' or i not in (2, 3, 4):
            return 'role/position'
        lo, hi = wear[scene[0]]
        if min(t[a][0], t[b][0]) < lo or R+550 > hi:
            return 'mask'
        if any(bad.get(m, R+1) <= R or any(g < 15 for g in gaps([x for x in t[m] if x <= R]))
               for m in (a, b)):
            return 'shared/short'
        period = predict(a, i)
        if period is None:
            return 'training'
        due = last + period
        if not L < due < R:
            return 'deadline outside'
        if len(t[a]) <= i or t[a][i] >= R:
            return 'no return by R'
        if t[a][i] <= due:
            return 'on time'
        after, before = predict(b, j), predict(b, j-2)
        if after is None or before is None:
            return 'training'
        return a, i, due, after, before

    counts = Counter()
    scores = []
    for b, (scene, _, kind, _) in calls.items():
        if kind != 'B':
            continue
        t = times[b]
        for j in range(3, min(len(t), 5)+1):
            case = issue(b, j, times)
            if isinstance(case, str):
                counts[case] += 1
                continue
            L, R = t[j-2:j]
            cut = {n: [x for x in times[n] if x <= R] for n in scenes[scene]}
            assert issue(b, j, cut) == case
            a, i, due, after, before = case
            internal = len(times[a]) > i+1
            counts['issued'] += 1
            counts['internal issued'] += internal
            if len(t) <= j or t[j]-R > 550:
                counts['absent' if len(t) <= j else 'long'] += 1
                print('unscored', scene[0], b, j, a, i+1, internal)
                continue
            x = times[a][i]
            echo = len(t) == len(times[a]) and all(abs(u-v) <= 10 for u, v in
                                                    zip(intervals[a], intervals[b]))
            clean = not echo and all(n not in linked and n not in bad and min(intervals[n]) >= 15
                                     for n in (a, b))
            tag = scene[0]
            scores.append(dict(tag=tag, group=GROUP[tag], b=b, j=j, a=a, k=i+1,
                               internal=internal, clean=clean, X=float(x-due),
                               post=float(t[j]-R-after), pre=float(L-t[j-3]-before),
                               repeat=float(abs(t[j]-R-(R-L))),
                               leads=list(map(float, (L-due, R-due, L-x, R-x, t[j]-x)))))
    print('shift', shift, counts)
    return scores


def order(d, extra=0):
    a, b = sorted((d/1.0001, d/.9999))
    if a-15-30/1.435-extra > 0:
        return 'prior'
    if b+15+20/1.435+extra < 0:
        return 'late'
    return 'unclear'


def weighted(rows):
    by_row = Counter((c['group'], c['b']) for c in rows)
    per_group = Counter(g for g, b in by_row)
    for c in rows:
        g, b = c['group'], c['b']
        yield c, 1/(per_group[g]*by_row[g, b])


def metrics(rows, w=.5):
    totals = defaultdict(lambda: [0.]*5)
    for c, weight in weighted(rows):
        z = w*c['X']
        losses = (abs(c['post']), abs(c['post']-z), c['repeat'], abs(c['pre']), abs(c['pre']-z))
        for i, loss in enumerate(losses):
            totals[c['group']][i] += weight*loss
    return totals


def constraints(rows, w):
    table = metrics(rows, w)
    out = []
    for omit in [None, *table]:
        kept = [v for k, v in table.items() if k != omit]
        if kept:
            m, u, _, r, s = map(mean, zip(*kept))
            out.extend((m-u, m-u-r+s))
    return out


def ceiling(rows):
    knots = {0., 1.}
    for c in rows:
        for side in ('pre', 'post'):
            x = c[side]/c['X']
            if 0 < x < 1:
                knots.add(x)
    values = [(w, constraints(rows, w)) for w in sorted(knots)]
    best = (0., 0.)
    for (x, a), (y, b) in zip(values, values[1:]):
        candidates = [0., 1.]
        for i in range(len(a)):
            for j in range(i):
                left, right = a[i]-a[j], b[i]-b[j]
                if left*right < 0:
                    candidates.append(left/(left-right))
        for p in candidates:
            score = min(u+p*(v-u) for u, v in zip(a, b))
            best = max(best, (score, x+p*(y-x)))
    return best


def show(label, rows):
    t = metrics(rows)
    if t:
        values = list(map(mean, zip(*t.values())))
        print(label, len(rows), len({c['b'] for c in rows}), len(t),
              *(f'{x:.5f}' for x in values+constraints(rows, .5)[:2]))
    else:
        print(label, 0)


if __name__ == '__main__':
    data = load(sys.argv[1])
    rows = select(data)
    for c in rows:
        print('case', c['tag'], c['b'], c['j'], c['a'], c['k'],
              c['internal'], c['clean'], *(round(x, 6) for x in
              [c['X'], c['post'], c['pre'], c['repeat'], *c['leads']]))
    print('sample scores B-rows groups own updated repeat pre updated-pre gain advantage')
    for tag in TAGS:
        show(tag, [c for c in rows if c['tag'] == tag])
    print('improved, worse, tied', Counter(
        'win' if c['post'] > c['X']/4 else 'loss' if c['post'] < c['X']/4 else 'tie'
        for c in rows))
    print('unique A rows', len({c['a'] for c in rows}))
    show('all', rows)
    show('internal', [c for c in rows if c['internal']])
    show('clean', [c for c in rows if c['clean']])
    show('without061', [c for c in rows if c['tag'] != '061b'])
    for extra in (0, 50):
        for i, name in enumerate(('L-D', 'R-D', 'L-Xclick', 'R-Xclick', 'next-Xclick')):
            print(extra, name, Counter(order(c['leads'][i], extra) for c in rows))
        show(f'ordered+{extra}', [c for c in rows if order(c['leads'][0], extra) == 'late'
                                and order(c['leads'][3], extra) == 'prior'])
    for shift in (-5, 5):
        show(f'shift{shift}', select(data, shift))
    gains = [m-u for m, u, *_ in metrics(rows).values()]
    tail = sum(sum(x*y for x, y in zip(gains, signs)) >= sum(gains)-1e-10
               for signs in product([-1, 1], repeat=len(gains)))
    print('tail', tail, 2**len(gains))
    print('omissions: group saving advantage')
    for i, group in enumerate(metrics(rows), 1):
        print(group, *constraints(rows, .5)[2*i:2*i+2])
    print('robust ceiling, fraction', ceiling(rows))

    # Diagnostic recorded after the separate checks. No change to forecasts.
    subset = [c for c in rows if c['internal'] and c['clean']
              and order(c['leads'][0]) == 'late' and order(c['leads'][3]) == 'prior']
    for label, panel in [('history', [c for c in rows if c['j'] >= 4]),
                         ('joint', subset),
                         ('joint-history', [c for c in subset if c['j'] >= 4])]:
        show(label, panel)
        for omit in metrics(panel):
            show(label+' minus '+omit, [c for c in panel if c['group'] != omit])
