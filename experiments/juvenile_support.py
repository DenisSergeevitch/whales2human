"""Same-day, same-unit rhythm dispersion. Run with the path to DominicaCodas.csv."""
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from role_from_voice import A, I, LABELS, OLD, STRICT, load


def select(path):
    counts, ids, cells = Counter(), defaultdict(list), defaultdict(list)
    for r in load(path):
        if r['era'] != OLD:
            continue
        counts['old'] += 1
        if r['type'] not in ('1+1+3', '5R1') or r['nclicks'] != 5:
            continue
        gaps = tuple(r['icis'][:4])
        if min(gaps) <= 0:
            counts['invalid'] += 1
            continue
        ids[r['date'], gaps].append(r)
    for (date, gaps), group in ids.items():
        counts['eligible marks'] += len(group)
        if len(group) > 1:
            counts['repeated rows'] += len(group)
            counts['cross ID keys'] += len({r['idn'] for r in group} - {'0'}) > 1
            continue
        r, = group
        who = r['idn']
        if who == '0':
            counts['unknown'] += 1
        elif '/' in who:
            counts['pooled'] += 1
        elif who not in LABELS or LABELS[who][2] not in (A, I):
            counts['unlabelled'] += 1
        elif LABELS[who][1] != r['unit_col']:
            counts['unit mismatch'] += 1
        else:
            counts[LABELS[who][2]] += 1
            cells[date, r['unit_col'], r['type'], who].append(gaps)
    print(counts)
    return cells


def close(a, b):
    return max(a, b) <= 1.10 * min(a, b) + 1e-12


def pairs(calls, guard):
    for x, y in combinations(calls, 2):
        a, b = sum(x), sum(y)
        if guard and not close(a, b):
            continue
        yield (a+b)/2, sum(abs(i/a-j/b) for i, j in zip(x, y))


def contrasts(cells, mode, omit=None):
    pool = defaultdict(dict)
    for (date, unit, kind, who), calls in cells.items():
        if who == omit:
            continue
        if mode == 'strict-age' and who in STRICT and int(date[:4]) not in STRICT[who]:
            continue
        values = list(pairs(calls, mode == 'guard'))
        if values:
            pool[date, unit, kind][who] = values
    for (date, unit, kind), group in sorted(pool.items()):
        adults = {w: g for w, g in group.items() if LABELS[w][2] == A}
        for who, young in group.items():
            if LABELS[who][2] != I or not adults:
                continue
            deltas = []
            for duration, score in young:
                reference = []
                for values in adults.values():
                    matches = [v for d, v in values if mode != 'matched' or close(duration, d)]
                    if matches:
                        reference.append(mean(matches))
                if reference:
                    deltas.append(score-mean(reference))
            if deltas:
                if mode == 'primary' and omit is None:
                    print(date, unit, kind, LABELS[who][0], len(young),
                          {LABELS[k][0]: len(v) for k,v in adults.items()}, round(mean(deltas), 6))
                yield who, date, mean(deltas)


def score(rows, exclude=None, verbose=False):
    by_day, by_id = defaultdict(list), defaultdict(list)
    for w, day, value in rows:
        if exclude not in (w, day):
            by_day[w, day].append(value)
    for (w, day), values in by_day.items():
        by_id[w].append(mean(values))
    if verbose:
        print({LABELS[w][0]: (len(v), round(mean(v), 6)) for w, v in by_id.items()})
    return mean(mean(v) for v in by_id.values()) if by_id else None


cells = select(Path(sys.argv[1]))
for mode in ('primary', 'guard', 'matched', 'strict-age'):
    rows = list(contrasts(cells, mode))
    names, days = {w for w, _, _ in rows}, {d for _, d, _ in rows}
    print(mode, 'cells, young, units, days', len(rows), len(names),
          len({LABELS[w][1] for w in names}), len(days), score(rows, verbose=True))
    for group in (names, days):
        print('omit', {k: score(rows, k) for k in sorted(group)})
    if mode == 'primary':
        print('adult omissions', {k: score(list(contrasts(cells, mode, k)))
                                  for k in LABELS if LABELS[k][2] == A})

# Post hoc support audit. Repeat after excluding sparse individual cells.
for minimum in (5, 10):
    rows = list(contrasts({k: v for k, v in cells.items() if len(v) >= minimum}, 'count'))
    print('minimum', minimum, len(rows), len({d for w, d, x in rows}), score(rows, verbose=True))
for kind in ('1+1+3', '5R1'):
    rows = list(contrasts({k: v for k, v in cells.items() if k[2] == kind}, 'type'))
    print(kind, len(rows), score(rows, verbose=True))
