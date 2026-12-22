"""W17-3 matched repeats. Run from repository root with the input folder."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import log
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from masked import T, DAYS, checked, data, matches, read_table


def types(folder):
    key = 'Assayag/roles.csv'
    by_tag = defaultdict(list)
    with checked(folder, key).open(encoding='utf-8-sig', newline='') as f:
        labels = {f'retag:{i}': r['guy_coda_type'].strip()
                  for i, r in enumerate(csv.DictReader(f), 2)}
    for rec, call in read_table(folder, key, 'retag', DAYS, 2):
        by_tag[rec[:6]].append(call)

    def lookup(rec, c):
        hits = [a for a in by_tag[rec[:6]]
                if abs(a.start-c.start) <= 1000 and matches(a, c, 2, 1000)]
        return labels[hits[0].key] if len(hits) == 1 else ''
    return lookup


@dataclass
class Repeat:
    ids: tuple
    gap: int
    first: int
    second: int
    shape: tuple
    activity: tuple
    marked: bool


def collect(recordings, label):
    groups = defaultdict(list)
    flow = Counter()
    for (day, rec), seq in recordings.items():
        ids = [i for i, c in enumerate(seq) if c.role == 1]
        flow.update(files=1, calls=len(seq), clicks=sum(len(c.us) for c in seq),
                    wearer=len(ids), terminal=int(bool(ids)))
        for i, j in zip(ids, ids[1:]):
            a, b = seq[i], seq[j]
            gap = b.start-a.us[-1]
            if not T//10 <= gap <= 10*T:
                flow['gap'] += 1
            elif not all(c.good for c in seq[i:j+1]):
                flow['qc'] += 1
            elif (any(c.us[-1]+2000 >= a.start for c in seq[:i]) or
                  any(x.us[-1]+2000 >= y.start for x, y in zip(seq[i:j], seq[i+1:j+1]))):
                flow['overlap'] += 1
            elif len(a.us) < 3 or len(a.us) != len(b.us):
                flow['count'] += 1
            elif not (kind := label(rec, a)) or kind != label(rec, b):
                flow['type'] += 1
            else:
                duration = a.us[-1]-a.start
                shape = tuple((y-x)/duration for x, y in zip(a.us, a.us[1:]))
                past = [c for c in seq[:i] if c.start >= a.start-10*T]
                own = sum(c.role == 1 for c in past)
                marked = j > i+1
                flow['marked' if marked else 'empty'] += 1
                groups[day, rec, kind, len(a.us)].append(Repeat(
                    (a.key, b.key), gap, duration, b.us[-1]-b.start, shape,
                    (own, len(past)-own), marked))
    print(flow)
    return groups


def pair(groups):
    edges = []
    for (day, rec, kind, _), rows in groups.items():
        for a in rows:
            for b in rows:
                if a.marked or not b.marked or set(a.ids) & set(b.ids):
                    continue
                costs = [abs(log(a.gap/b.gap))/.5, abs(log(a.first/b.first))/.1,
                         max(abs(x-y) for x, y in zip(a.shape, b.shape))/.05,
                         *(abs(x-y)/2 for x, y in zip(a.activity, b.activity))]
                if max(costs) <= 1:
                    edges.append((sum(costs), a.ids, b.ids, day, rec, kind, a, b))
    used = set()
    for _, left, right, day, rec, kind, a, b in sorted(edges):
        if used.isdisjoint(left+right):
            used.update(left+right)
            yield day, rec, kind, a, b


def check(folder, pairs):
    # Recalculate contrasts from raw CSV fields using decimal interval sums.
    from decimal import Decimal
    with checked(folder, 'S01/sperm-whale-dialogues.csv').open(encoding='utf-8-sig') as f:
        rows = {f'S01:{i}': r for i, r in enumerate(csv.DictReader(f), 2)}

    def span(key):
        r = rows[key]
        return sum(round(Decimal(r[f'ICI{i}'])*T) for i in range(1, int(r['nClicks'])))

    for _, rec, _, a, b in pairs:
        for x in (a, b):
            assert all(rows[k]['REC'] == rec for k in x.ids)
            assert tuple(map(span, x.ids)) == (x.first, x.second)
        p, q, r, s = map(span, a.ids+b.ids)
        assert abs(log(q*r/(p*s))-gain(a, b)) < 1e-12
    print('checked', len(pairs))


def gain(a, b):
    return log(a.second/a.first)-log(b.second/b.first)


def report(pairs):
    days = defaultdict(list)
    files = Counter()
    for d, rec, kind, a, b in pairs:
        files[rec] += 1
        days[d].append((log(a.second/a.first), log(b.second/b.first),
                        gain(a, b), log(a.second/b.second), log(a.gap/b.gap)))
        print('match', d, rec, kind, *a.ids, *b.ids, a.gap, b.gap, round(gain(a, b), 6))
    print('files', files)
    for d in sorted(DAYS):
        rows = days.get(d, [])
        print(d, len(rows), sum(x[2] <= 0 for x in rows), *map(mean, zip(*rows)))
    if not days:
        return
    scores = [list(map(mean, zip(*rows))) for rows in days.values()]
    print('balanced', *map(mean, zip(*scores)))
    g = [s[2] for s in scores]
    hits = sum(sum(x*y for x, y in zip(g, signs)) >= sum(g)-1e-12
               for signs in product([-1, 1], repeat=len(g)))
    print('tail', hits, 2**len(g))
    for idx, key in [(0, max(days, key=lambda d: len(days[d]))), (1, max(files, key=files.get))]:
        rest = defaultdict(list)
        for row in pairs:
            if row[idx] != key:
                rest[row[0]].append(gain(*row[-2:]))
        print('without', key, mean(map(mean, rest.values())) if rest else None)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    pairs = list(pair(collect(data(folder, False), types(folder))))
    check(folder, pairs)
    report(pairs)
