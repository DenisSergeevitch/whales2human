"""Independent scalar bounds by prefix recurrence, then synthetic tests of score.py."""
import sys
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
source = (HERE.parent / 'rise-clock/results.txt').read_bytes()
assert sha256(source).hexdigest() == 'ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808'
tags = defaultdict(dict)
for line in source.decode().split('weighted_B-C\n')[1].splitlines():
    kind, tag, t, flag, side, low, prior, *tail = line.split()
    assert kind == 'case' and int(t) not in tags[tag]
    b, c, old = map(Fraction, tail[:3])
    y = int(side) == 1
    gain = (b-y)**2 - (c-y)**2
    flip = int(c >= 0.5) - int(b >= 0.5)
    tags[tag][int(t)] = gain, flip, int(flag), y


def bound(table, gap, value):
    """Return capacity, number of ways to reach it, least and greatest sums."""
    ticks = sorted(table)
    dp = [(0, 1, 0, 0)]
    for t in ticks:
        n, count, lo, hi = dp[bisect_right(ticks, t-gap)]
        v = value(*table[t])
        take = n+1, count, lo+v, hi+v
        skip = dp[-1]
        if n+1 == skip[0]:
            dp.append((n+1, count+skip[1], min(skip[2], lo+v), max(skip[3], hi+v)))
        else:
            dp.append(max(take, skip))
    return dp[-1]


def recount(gap):
    by_day = defaultdict(list)
    sizes, ways = [], []
    for tag, table in tags.items():
        n, count, _, high = bound(table, gap, lambda gain, *_: gain)
        sizes.append(n)
        ways.append(count)
        by_day[tag[:8]].append(high/n)
    days = [mean(v) for v in by_day.values()]
    assert len(days) == 6 and len(sizes) == 9
    omitted = [mean(days[:i]+days[i+1:]) for i in range(len(days))]
    print(gap*10, sum(sizes), prod(ways), f'{float(mean(days)):+.9f}',
          f'{float(max(omitted)):+.9f}')
    return sum(sizes), prod(ways), mean(days)


def decisions():
    for label, target in [('hit', True), ('false_alarm', False)]:
        for mark in (None, 0, 1):
            def change(gain, flip, flag, y):
                return flip if y == target and mark in (None, flag) else 0
            bounds = [bound(table, 3, change) for table in tags.values()]
            print(label, 'all' if mark is None else mark,
                  sum(x[2] for x in bounds), sum(x[3] for x in bounds))


def synthetic():
    sys.path.insert(0, str(HERE))
    import score as s
    # One tag has two mutually exclusive winners. A second tag can break the tie.
    def case(tag, t, mark, b, c, old):
        return s.Case(tag, t, mark, 0, 0, tuple(p*10**6 for p in (b, c, old)))

    a = [case('xa', 1, 1, 8, 6, 2), case('xa', 2, 0, 2, 6, 8),
         case('xa', 5, 0, 3, 3, 3)]
    b = [case('xb', 2, 0, 9, 1, 9), case('xb', 5, 1, 4, 4, 4)]
    assert s.earliest(a, 3) == (a[0], a[2])
    assert s.earliest(a + [case('xa', 10, 0, 9, 0, 9)], 3)[:2] == (a[0], a[2])
    assert len(s.earliest(b, 4)) == 1
    for groups in ({'xa': a}, {'xb': b}, {'xa': a, 'xb': b}):
        for fixed in (False, True):
            expected, choices = [], {}
            for tag, rows in groups.items():
                pairs = [p for p in combinations(rows, 2) if p[1].tick-p[0].tick >= 3]
                if fixed:
                    pairs = [p for p in pairs if sum(r.marked for r in p) == 1]
                expected.append(pairs)
                choices[tag] = list(s.frontier(s.options(rows, 3, fixed)))
            got, path = s.optimize(groups, choices, dict.fromkeys(groups, 1))
            candidates = []
            for combo in product(*expected):
                chain = sum(combo, ())
                x, y, z = [sum(r.probs[k]**2 for r in chain) for k in range(3)]
                candidates.append(((min(x, z)-y, x-y, z-y), chain))
            assert (got[:3], path) == max(candidates, key=lambda v: v[0])
            if list(groups) == ['xa'] and not fixed:
                assert got[0] < 0 < min(got[3:])
            if 'xb' in groups:
                assert got[0] > 0
    print('Synthetic spacing, ties, agreement and competing gains passed')


if __name__ == '__main__':
    print('seconds capacity schedules best_B-C largest_omission_B-C')
    primary = recount(3)
    stress = recount(4)
    # Compare against the saved main run only after calculating both bounds.
    text = (HERE / 'results.txt').read_text()
    for gap, (size, ways, best) in [(3, primary), (4, stress)]:
        block = text.split(f'spacing {gap} fixed_marks False\n')[1].split('spacing ')[0]
        assert f'joint schedules {ways}\n' in block
        assert f'earliest {size} ' in block
        fields = block.split('\nall ')[1].splitlines()[0].split()
        assert fields[3] == f'{float(best):+.9f}'
        if gap == 3:
            assert best < 0 and fields[0] == fields[3] and float(fields[2]) > float(fields[0])
    print('C minus B decisions by mark, minimum and maximum')
    decisions()
    synthetic()
