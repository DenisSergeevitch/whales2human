"""Background rate of exclusions in complete two-minute blocks."""
from collections import Counter, defaultdict
import sys
import numpy as np

from inputs import TAGS, MIRROR, exclusion, day, group, tag_data, valid, windows
from limits import CAP, budget, field, floors, project, reject

STRATA = ('all', 'shallow', 'deep', 'mixed')
SIZE = 1200
FIELDS = 'N D J J_only N_soft J_soft M_fail J_soft_M_pass'
SOFT = budget(10, .01)


def score(a, m):
    n, d, c = floors(project(a, m))
    j = c.upper
    exact = [reject(v, CAP) for v in (n, d, j)]
    flags = exact + [int(exact == [0, 0, 1]), reject(n, SOFT[0]), reject(j, SOFT[1])]
    fail = field(m)[-1]
    flags.extend((fail, flags[-1]*(1-fail)))
    return np.array(flags, dtype=int), c


def blocks(a, m, p, tag, attach, counts):
    for i in range(0, len(a)-SIZE+1, SIZE):
        counts['complete'] += 1
        j = i+SIZE
        reason = exclusion(tag, i, j-1, attach)
        if not reason and not valid(a[i:j], m[i:j], p[i:j]):
            reason = 'invalid'
        if reason:
            counts[reason] += 1
            continue
        counts['kept'] += 1
        z = p[i:j]
        kind = 'shallow' if z.max() <= 25 else 'deep' if z.min() >= 100 else 'mixed'
        yield i, a[i:j], m[i:j], kind


def average(values):
    return np.mean(list(values), axis=0)


def group_values(dates):
    result = defaultdict(list)
    for d, rate in dates.items():
        result[group(d)].append(rate)
    return {g: average(v) for g, v in result.items()}


def rates(v):
    return ' '.join(f'{x:.6f}' for x in v)


def report(kind, by_tag):
    print(kind, 'day tags blocks', FIELDS, 'fractions')
    by_day, days = defaultdict(list), {}
    for t, rows in sorted(by_tag.items()):
        by_day[day(t)].append(rows)
    for d, sets in by_day.items():
        days[d] = average(average(s) for s in sets)
        print(d, len(sets), sum(map(len, sets)), rates(days[d]))
    groups = group_values(days)
    if not groups:
        print('no blocks')
        return
    pooled = np.vstack([np.array(rows) for rows in by_tag.values()])
    print('counts', len(pooled), *pooled.sum(axis=0))
    print('groups', len(groups), rates(average(groups.values())))
    for label, mapping in [('day', days), ('group', groups)]:
        if len(mapping) < 2:
            continue
        results = []
        for k in mapping:
            subset = {d: v for d, v in mapping.items() if d != k}
            if label == 'day':
                subset = group_values(subset)
            results.append(average(subset.values()))
        print('omit_'+label+'_min', rates(np.min(results, axis=0)))
        print('omit_'+label+'_max', rates(np.max(results, axis=0)))


def main(data):
    attach, counts = windows(), Counter()
    strata = {k: defaultdict(list) for k in STRATA}
    worst, support, examples = 0., Counter(), {}
    print('tag complete limits primary skip fault invalid kept shallow deep mixed', FIELDS, 'counts')
    keys = 'complete limits primary skip fault invalid kept'.split()
    for t in TAGS:
        a, m, p = tag_data(data, t)
        local = Counter()
        unflipped = []
        for first, u, v, k in blocks(a, m, p, t, attach[t], local):
            flags, c = score(u, v)
            worst = max(worst, c.upper-c.lower)
            support[len(c.indices)] += 1
            for pos in (3, 7):
                name = FIELDS.split()[pos]
                if flags[pos] and name not in examples:
                    n, d, _ = floors(project(u, v))
                    examples[name] = (t, first, *(f'{x:.8f}' for x in (n, d, c.upper)))
            strata[k][t].append(flags)
            strata['all'][t].append(flags)
            if t in MIRROR:
                unflipped.append(score(u, v*[-1, 1, 1])[0])
        counts.update(local)
        assert local['kept'] and local['complete'] == sum(local[k] for k in keys[1:])
        print(t, *(local[k] for k in keys), *(len(strata[k].get(t, [])) for k in STRATA[1:]),
              *np.sum(strata['all'][t], axis=0))
        if unflipped:
            print('as_deposited', t, len(unflipped), *np.sum(unflipped, axis=0))
    print('total', *(counts[k] for k in keys))
    print('support_sizes', *sorted(support.items()), 'certificate_gap_below_1e-10', worst < 1e-10)
    for label, example in examples.items():
        print('first_example', label, 'tag index N D J', *example)
    for k in STRATA:
        report(k, strata[k])


if __name__ == '__main__':
    main(*sys.argv[1:])
