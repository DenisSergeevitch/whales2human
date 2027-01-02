"""T-4315. Compare the same starts and condition on the number of W/O changes."""
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise, permutations, product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import MS, Roster, shifted
from exchange import convolve, positions, sequences


def order(times, others):
    """The count of earlier O determines every W-O onset comparison without ties."""
    ranks = tuple(bisect_left(others, t) for t in times)
    assert all(i == len(others) or others[i] > t for t, i in zip(times, ranks))
    v = sum(x != y for x, y in pairwise(ranks))
    merged = sorted([(t, 1) for t in times] + [(t, 0) for t in others if times[0] < t < times[-1]])
    assert sum(a[1] != b[1] for a, b in pairwise(merged)) == 2*v
    return ranks, v


def summarize(cluster, ws):
    obs = tuple(w.t for w in ws)
    other = sorted(o.t for o in cluster.o)
    initial, _ = order(obs, other)
    schedules = []
    pauses = tuple(y.t-x.end for x, y in pairwise(ws))
    screen = cluster.screen
    for p in sorted(set(permutations(pauses))):
        times = positions(ws, p)
        if all(screen.signature(w, t) == screen.observed[w.line] for w, t in zip(ws, times)):
            ranks, v = order(times, other)
            schedules.append((times, ranks, v))
    assert obs in [a for a, _, _ in schedules]
    schedules.sort(key=lambda slot: slot[0] != obs)
    broad = {i for i in range(len(ws)) if any(a[i] != obs[i] for a, _, _ in schedules)}
    fixed = {i for i in broad if any(a[i] != obs[i] and r == initial for a, r, _ in schedules)}
    crosses = sum(any(r[i] != initial[i] for _, r, _ in schedules) for i in broad)
    groups = {'A': broad, 'B': fixed, 'rest': broad-fixed}
    for key, indices in groups.items():
        wide = sum((shifted(cluster, obs[i], cluster.o) for i in indices), F(0))
        for restrict in (False, True):
            if key == 'rest' and restrict:
                continue
            rows = []
            for times, ranks, v in schedules:
                if not restrict or initial == ranks:
                    gaps = [abs(times[i]-o) for i in indices for o in other]
                    rows.append((v, sum(g < 150*MS for g in gaps), sum(g < 300*MS for g in gaps)))
            yield key, restrict, len(indices), wide, rows, crosses


def hist(parts, condition, measure):
    """One day's exact histogram. Pack coefficients in a base exceeding all schedule counts."""
    bits = prod(len(row) for row in parts).bit_length()
    mask = (1 << bits)-1

    def key(row):
        return row[0] if 'V' in condition else 0, row[2] if 'T' in condition else 0

    target = tuple(map(sum, zip(*(key(row[0]) for row in parts)))) if parts else (0, 0)
    states = {(0, 0): 1}
    for rows in parts:
        counts = Counter((*key(row), row[measure]) for row in rows)
        out = defaultdict(int)
        for (v, t, n), weight in counts.items():
            for (a, b), polynomial in states.items():
                if a+v <= target[0] and b+t <= target[1]:
                    out[a+v, b+t] += (weight*polynomial) << (bits*n)
        states = out
    packed = states[target]
    result = Counter()
    j = 0
    while packed:
        if packed & mask:
            result[j] = packed & mask
        packed >>= bits
        j += 1
    assert sum(row[0][measure] for row in parts) in result
    if not condition:
        assert result.total() == prod(map(len, parts))
    return result


def selftest():
    rows = [[(0, 1, 2), (1, 0, 1), (0, 1, 2)], [(1, 2, 2), (0, 0, 0)],
            [(0, 0, 0), (0, 0, 1), (1, 1, 1)]]
    for condition in ('', 'T', 'V', 'VT'):
        for index in (1, 2):
            brute = Counter()
            for chosen in product(*rows):
                keep = all(sum(v[i] for v in chosen) == sum(r[0][i] for r in rows)
                           for i, flag in ((0, 'V'), (2, 'T')) if flag in condition)
                if keep:
                    brute[sum(v[index] for v in chosen)] += 1
            assert hist(rows, condition, index) == brute


def report(summary, days):
    totals = {}
    print('rows order W inner N total T wide-shift N')
    for (name, restrict), data in summary.items():
        records = [item for day in days for item in data[day]]
        size = sum(rec[0] for rec in records)
        wide = sum(rec[1] for rec in records)
        n, t = [sum(rec[2][0][i] for rec in records) for i in (1, 2)]
        print(name, 'fixed' if restrict else 'free', size, n, t, f'{float(wide):.6f}')
        for condition in (['', 'T', 'V', 'VT'] if name == 'A' and not restrict else ['', 'T']):
            for i, observed in [(1, n)] + ([(2, t)] if 'T' not in condition else []):
                byday = [hist([r[2] for r in data[day]], condition, i) for day in days]
                all_counts = convolve(byday)
                avg = F(sum(x*y for x, y in all_counts.items()), all_counts.total())
                tail = F(sum(y for x, y in all_counts.items() if x >= observed), all_counts.total())
                varying = sum(len(row)>1 for row in byday)
                totals[name, restrict, condition, i] = observed, avg, tail
                print(' ', condition or 'none', 'N' if i == 1 else 'T', 'varying', varying,
                      'mean', f'{float(avg):.6f}', 'upper', f'{float(tail):.9f}')
    for cond in ('', 'T'):
        a, b = [totals[g, True, cond, 1] for g in 'AB']
        assert a[2] == b[2] and a[1]-b[1] == a[0]-b[0]
    for i in (1, 2):
        a, b, c = [totals[g, False, '', i] for g in ('A', 'B', 'rest')]
        assert a[1] == b[1]+c[1] and a[0] == b[0]+c[0]


def main(path, calendar):
    if not __debug__:
        raise RuntimeError('Run without -O.')
    selftest()
    roster = Roster(path, calendar)
    data = defaultdict(lambda: defaultdict(list))
    crossings = 0
    for c in roster.kept:
        for run in sequences(c.w, set()):
            for j in range(0, len(run)-1, 4):
                for group, flag, size, wide, rows, count in summarize(c, run[j:j+5]):
                    data[group, flag][c.day].append((size, wide, rows))
                    if group == 'A' and not flag:
                        crossings += count
    for name, count in (('A', 590), ('B', 481)):
        assert sum(r[0] for rows in data[name, False].values() for r in rows) == count
    print('W that can cross an O in the original orders', crossings)
    print('All dates')
    report(data, roster.days)
    print('Without the largest date')
    report(data, [d for d in roster.days if d != roster.largest])


if __name__ == '__main__':
    main(*sys.argv[1:])
