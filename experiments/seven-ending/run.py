"""Score the six positions of historical 7i using the same training days."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from math import dist, log
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from role_from_voice import LABELS

LATER = {'2014-04-16', '2014-04-24', '2015-03-02', '2015-03-19', '2015-03-26'}
SHA = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Expected pinned DominicaCodas.csv')
    days = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if int(r['nClicks']) != 7:
                continue
            d = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date().isoformat()
            if '2005' <= d[:4] <= '2010' or d in LATER:
                days[d].append((i, r, tuple(float(r[f'ICI{k}']) for k in range(1, 7))))
    old, later = [], []
    for d, records in days.items():
        copies = Counter(x for _, _, x in records)
        for i, r, x in records:
            name, unit = r['IDN'], r['Unit']
            if (r['CodaType'] != '7i' or len(name) != 4 or not name.isdigit()
                    or int(name) in (0, 9999) or len(unit) != 1 or not unit.isalpha()
                    or min(x) <= 0 or float(r['Duration']) <= 0 or copies[x] > 1):
                continue
            if d in LATER and any(j != i and max(abs(a-b) for a, b in zip(x, y)) < .002
                                  for j, _, y in records):
                continue
            (later if d in LATER else old).append((i, d, name, tuple(map(log, x))))
    return old, later


def mean(rows):
    return tuple(map(fmean, zip(*rows)))


def features(x):
    yield x[:4]
    yield x
    yield x[2:]
    yield x[:2]
    yield x[4:]
    yield (fmean(x[2:]),)
    yield (x[1]-x[0],)
    yield (x[5]-x[4],)
    for z in (x[:4], x[2:]):
        yield tuple(v-fmean(z) for v in z)
    for v in x:
        yield (v,)
    for k in range(2, 6):
        yield x[2:k]+x[k+1:]


def profiles(rows):
    by = defaultdict(lambda: defaultdict(list))
    for i, d, w, x in rows:
        by[w][d].append(x)
    return {w: {d: mean(xs) for d, xs in dates.items()} for w, dates in by.items() if len(dates) >= 2}


def show(prefix, values):
    print(prefix, *(round(v, 6) for v in values))


def score(name, train, test, mode='usual'):
    refs = profiles(train)
    daily = defaultdict(lambda: defaultdict(list))
    days = set()
    n = 0
    for i, d, w, x in test:
        candidates = {}
        for user, dates in refs.items():
            if mode == 'peer' and LABELS[user][1:3] != LABELS[w][1:3]:
                continue
            use = [v for day, v in dates.items() if (day[:4] < d[:4] if mode == 'past' else day != d)]
            if use:
                candidates[user] = list(features(mean(use)))
        if w not in candidates or len(candidates) < 2:
            continue
        hits = []
        for k, sample in enumerate(features(x)):
            cost = {u: dist(sample, vector[k]) for u, vector in candidates.items()}
            best = min(cost.values())
            hits.append((cost[w]-best <= 1e-10)/sum(v-best <= 1e-10 for v in cost.values()))
        hits.append(1/len(candidates))
        daily[w][d].append(hits)
        n += 1
        days.add(d)
        if name in ('base', 'past', 'peer'):
            show(f'case {name} {i} {d} {w}', hits)
    per_id = {w: mean(mean(v) for v in dates.values()) for w, dates in daily.items()}
    if name in ('base', 'past', 'peer'):
        for w, result in sorted(per_id.items()):
            show(f'ID {name} {w}', result)
    result = mean(per_id.values())
    show(f'{name} {n} calls {len(per_id)} IDs {len(days)} dates', result)
    return result


def shared(refs):
    for a, b in combinations(sorted(refs), 2):
        if LABELS[a][1] != LABELS[b][1]:
            continue
        for d, e in combinations(sorted(set(refs[a]) & set(refs[b])), 2):
            def difference(t, u, k):
                return fmean(abs(refs[a][t][j]-refs[b][u][j]) for j in (k, k+1))
            for k in (0, 4):
                same = (difference(d, d, k)+difference(e, e, k))/2
                crossed = (difference(d, e, k)+difference(e, d, k))/2
                show(f'shared {a} {b} {d} {e} gap{k+1}', (same, crossed))


if __name__ == '__main__':
    old, later = read(Path(sys.argv[1]))
    refs = profiles(old)
    rows = [r for r in old if r[2] in refs]
    print('eligible old and later before roster', len(old), len(later))
    assert len(rows) == 37 and len(refs) == 5
    print('columns opening full closing pair12 pair56 tempo36 ratio12 ratio56 '
          'shape14 shape36 gap1..6 closingWithout3..6 chance')
    base = score('base', rows, rows)
    assert tuple(round(x, 6) for x in base[:3]) == (.387879, .487879, .727273)
    for omit in sorted(set(refs) | {r[1] for r in rows}):
        kept = [r for r in rows if omit not in r[1:3]]
        score('omit-'+omit, kept, kept)
    score('peer', rows, rows, 'peer')
    shared(refs)
    score('past', rows, rows, 'past')
    score('later', rows, later, 'past')
