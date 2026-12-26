"""Independent exact-rank replay of observed paths. Only Python's standard library."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction as F
import gzip
from hashlib import sha256
from itertools import combinations, groupby
from pathlib import Path
from random import Random
from statistics import mean
import sys

DIGESTS = {
    'voices': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1',
    'delays': 'c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5',
    'decisive-A': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'decisive-B': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
}
SENSORS = 'A1 A2 A3 C B1 B2 B3'.split()


def read(root, name):
    p = root / (name+'.csv.gz')
    assert sha256(p.read_bytes()).hexdigest() == DIGESTS[name]
    with gzip.open(p, 'rt') as f:
        yield from csv.DictReader(f)


def key(r):
    return int(r['time']), r['site'], Decimal(r['way'])


def load(root):
    marks = defaultdict(list)
    for site in 'AB':
        for r in read(root, 'decisive-'+site):
            assert r['site'] == site
            if r['hydrophone'] == site+'1':
                marks[key(r)].append([int(10*Decimal(x)) for x in r['clicks'].split()])
    paired = list(zip(read(root, 'voices'), read(root, 'delays'), strict=True))
    n = Counter(key(v) for v, _ in paired)
    bins = defaultdict(list)
    for i, (v, d) in enumerate(paired, 2):
        assert key(v) == key(d)
        t, site, _ = k = key(v)
        if not (float(v['share']) < .3 and float(v['quality']) >= 2 and float(v['voice']) > 5.75):
            continue
        links = marks[k]
        if n[k] != 1 or len(links) > 1:
            train = 'ambiguous'
        elif not links:
            train = 'missing'
        else:
            train = links[0]
            assert len(train) == int(v['clicks']) and train == sorted(set(train))
            train = [x for x in train if 0 <= x < 600000]
        bins[t, site].append((i, d, train, int(Decimal(v['voice'])*1000),
                              int(v['clicks']), int(Decimal(v['gap'])*1000)))
    return bins


def label(d, e, omit='', floating=False):
    common = [h for h in SENSORS if h != omit and d[h] and e[h]]
    if len(common) < 4:
        return 'short'
    v = float if floating else lambda x: int(Decimal(x)*100)
    a = sorted(v(d[h])-v(e[h]) for h in common)
    width = 1.5 if floating else 150
    # Adding the upper tolerance to the lower endpoint mirrors #2686.
    count = max(sum(lo <= y <= lo+width for y in a) for lo in a)
    return '+' if count >= 4 else '-' if count <= 2 else '?'


def ranks(events, start, stop, unit):
    # Each event carries a signed change in contacts plus unit times
    # the change in the number of near-collisions. unit exceeds all C.
    events[start] += 0
    events[stop] += 0
    observed = sum(v for t, v in events.items() if t <= 0)
    target = observed % unit
    active, point = 0, start
    above, clean, kept = 0, 0, 0
    for t in sorted(events):
        near, count = divmod(active, unit)
        weight = (t-point) * ((count > target) + (count >= target))
        above += weight
        if not near:
            kept += t-point
            clean += weight
        active += events[t]
        point = t
    assert not active
    regular = F(above, 2*(stop-start))
    screened = None if observed >= unit or kept < 1000 else F(clean, 2*kept)
    return regular, screened, observed >= unit, kept, target


def circle(a, b, period):
    events = Counter()
    unit = len(a)*len(b)+1

    def add(first, last, weight):
        left, right = first % period, last % period
        events[left] += weight
        events[right+1] -= weight
        if left > right:
            events[0] += weight
            events[period] -= weight

    for x in a:
        for y in b:
            if x//period == y//period:
                z = x-y
                add(z-2500, z-600, 1)
                add(z+600, z+2500, 1)
                if period == 100000:
                    add(z-299, z+299, unit)
    return ranks(events, 0, period, unit)


def translation(a, b):
    events = Counter()
    inner = [x for x in a if 22500 <= x < 577500]
    if len(inner) < 5:
        return None
    for x in inner:
        for y in b:
            z = x-y
            if abs(z) > 22500:
                continue
            for lo, hi in ((z-2500, z-600), (z+600, z+2500)):
                left = max(-2000, (lo+9)//10)
                right = min(2000, hi//10)
                if left <= right:
                    events[left] += 1
                    events[right+1] -= 1
    return ranks(events, -2000, 2001, len(a)*len(b)+1)[0]


def exposed(a, b):
    left = Counter(x//100000 for x in a)
    right = Counter(y//100000 for y in b)
    return sum(k >= 2 for k in (left & right).values()) >= 2


def rows(bins):
    # Inventory all pairs including unresolved and missing rows.
    for (t, site), block in sorted(bins.items()):
        night = date(1970, 1, 1) + timedelta(days=(t+14400)//86400-1)
        for (i, d, a, x, m, g), (j, e, b, y, n, h) in combinations(block, 2):
            lab = label(d, e)
            alt = label(d, e, omit=site+'1')
            old = label(d, e, floating=True)
            ipi = abs(x-y)
            band = 'close' if ipi < 100 else 'apart'
            flags = [k for k in (a, b) if isinstance(k, str)]
            reason = ('ambiguous' if 'ambiguous' in flags else 'missing' if flags
                      else 'sparse' if not exposed(a, b) else 'ok')
            yield (night, site), (i, j), band, lab, alt, old, reason, a, b, (-ipi, -m-n, -abs(g-h)), 10*max(g, h) <= 11*min(g, h)


def auc(groups):
    positive = [p for k, p in groups if k == '+']
    negative = [p for k, p in groups if k == '-']
    if not (positive and negative):
        return None
    result = []
    for column in range(4):
        order = sorted(p[column] for p in negative)
        twice = sum(bisect_left(order, p[column])+bisect_right(order, p[column]) for p in positive)
        result.append(F(twice, 2*len(positive)*len(negative)))
    return tuple(result)


def fmt(values):
    return ' '.join('%.9f' % x for x in values)


def summarize(name, panel):
    print(name, 'all', sorted(Counter(k for _, k, _ in panel).items()))
    print('  means: S, negative IPI gap (0.001 ms), negative count, negative gap difference (0.001 s)')
    for lab in '+-':
        vals = [v for _, k, v in panel if k == lab]
        if vals:
            print(' ', lab, fmt(map(mean, zip(*vals))))
    raw = auc([(k, v) for _, k, v in panel])
    if raw is None:
        return
    print('  AUC: S, -IPI, -count, -gap, count, gap')
    print('  pooled', fmt((*raw, 1-raw[2], 1-raw[3])))
    by = defaultdict(list)
    counts = Counter()
    for (day, s), group in groupby(sorted(panel), key=lambda z: z[0]):
        choices = [(k, v) for _, k, v in group]
        scores = auc(choices)
        if scores:
            counts.update(k for k, _ in choices)
            by[day].append(scores)
    print('  matched', sorted(counts.items()), 'sites', sum(map(len, by.values())), 'nights', len(by))
    nights = []
    for day in sorted(by):
        a, b, c, d = map(mean, zip(*by[day]))
        nights.append((a, b, c, d, 1-c, 1-d))
        print(' ', day, len(by[day]), fmt(nights[-1]))
    if nights:
        print('  equal night', fmt(map(mean, zip(*nights))))
    if len(nights) >= 2:
        scores = [row[0] for row in nights]
        loo = [(sum(scores)-z)/(len(scores)-1) for z in scores]
        rng = Random(3335)
        n = len(scores)
        # Use the same whole-night indices for all alternatives.
        draws = [Counter(rng.randrange(n) for _ in range(n)) for _ in range(20000)]
        limits = [[], []]
        for col in zip(*nights):
            means = sorted(sum(float(col[j])*k for j,k in draw.items())/n for draw in draws)
            for values, idx in zip(limits, (499, 19500)):
                values.append(means[idx])
        print('  bootstrap low', fmt(limits[0]))
        print('  bootstrap high', fmt(limits[1]))
        print('  omit-night S', fmt([min(loo), max(loo)]))


def run(root, details):
    panels = defaultdict(list)
    different = []
    worst = defaultdict(list)
    timing = Counter()
    inventory = defaultdict(list)
    if details:
        print('line1 line2 night site band path omitted status C S minute kept veto strict ordinary tempo')
    for key_, lines, band, lab, alt, old, status, a, b, controls, same in rows(load(root)):
        if old != lab:
            different.append((lines, lab, old))
        for labelname, path in [('main', lab), ('omit', alt)]:
            inventory[labelname, band, path, status].append(key_)
        if status != 'ok' or (lab not in '+-' and alt not in '+-'):
            continue
        s, strict, veto, count, c = circle(a, b, 100000)
        minute = circle(a, b, 600000)[0]
        ab, ba = translation(a, b), translation(b, a)
        ordinary = (ab+ba)/2 if None not in (ab, ba) else None
        if details:
            print(*lines, *key_, band, lab, alt, status, c, s, minute, count, int(veto), strict, ordinary, int(same))
        if lab in '+-':
            timing[band, lab, 'identity veto' if veto else 'few shifts' if count < 1000 else 'retained'] += 1
            if band == 'close':
                worst[lab].append((s if lab == '+' else -s, lines))
        for name, path, score in [('main', lab, s), ('minute', lab, minute), ('strict', lab, strict),
                                  ('ordinary', lab, ordinary), ('omit', alt, s), ('tempo', lab, s if same else None)]:
            if path in '+-' and score is not None:
                for sample in ('all', band):
                    panels[name, sample].append((key_, path, (score, *controls)))
    if details:
        return
    print('floating class differences', different)
    print('inventory: screen, IPI, path, status, pairs, site-nights, nights')
    for name, items in sorted(inventory.items()):
        print(*name, len(items), len(set(items)), len(set(day for day,_ in items)))
    for name, v in sorted(timing.items()):
        print('strict', *name, v)
    for lab in '+-':
        print('extreme', lab, [(i, j, round(float(abs(s)), 6)) for s, (i,j) in sorted(worst[lab])[:10]])
    for name in ('main', 'minute', 'strict', 'ordinary', 'omit', 'tempo'):
        for band in ('close', 'all', 'apart'):
            summarize(name+' '+band, panels[name, band])


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--pairs' in sys.argv)
