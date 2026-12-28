"""T-3790. Exact within-series and cross-series pulse constraints.
The binary phase is a property of the linked series, not of a click.
"""
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import csv
import sys

S = 10**18
FOCUS = {(1354, 1481), (2034, 2319), (2267, 2562), (2678, 2748), (3508, 3603)}


def ticks(x):
    value = Decimal(x) * S
    assert value == int(value)
    return int(value)


def read(path):
    s, p = path/'s.csv', path/'pairs.csv'
    assert sha256(s.read_bytes()).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    assert sha256(p.read_bytes()).hexdigest() == '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
    with s.open(encoding='utf-8-sig', newline='') as f:
        table = dict(enumerate(csv.DictReader(f), 2))
    with p.open(encoding='utf-8-sig', newline='') as f:
        links = [(int(r['line']), int(r['other_line'])) for r in csv.DictReader(f)
                 if r['table'] == 'S19A']

    def record(i):
        return tuple(table[i][k] for k in ('Tag', 'REC', 'Bout'))

    info = {i: record(i) for pair in links for i in pair}

    def tags(pair):
        return tuple(sorted(info[i][0] for i in pair))

    count = Counter((tags(pair), i) for pair in links for i in pair)
    sets = defaultdict(list)
    for pair in links:
        if max(count[tags(pair), i] for i in pair) > 1:
            continue
        a, b = pair
        sets[info[a]+info[b]].append(pair)

    def clicks(i):
        row = table[i]
        out = [ticks(row['TsTo'])]
        for j in range(1, int(row['nClicks'])):
            x = row.get('ICI'+str(j))
            if not x or not Decimal(x).is_finite() or Decimal(x) <= 0:
                return []
            out.append(out[-1] + ticks(x))
        return out

    def key(pair):
        return sum(ticks(table[i]['TsTo']) for i in pair), pair

    for group in sorted(sets):
        yield [(pair, key(pair)[0], *map(clicks, pair)) for pair in sorted(sets[group], key=key)]


def align(a, b):
    """Exhaust ordered sequences, pruning by remaining length and current spread."""
    candidates = [(i, j, x+y, 1000*(y-x)) for i, x in enumerate(a) for j, y in enumerate(b)]
    best, out = 3, []

    def visit(prev, lo, hi, start):
        nonlocal best, out
        n = len(prev)
        if n >= best:
            if n > best:
                best, out = n, []
            out.append([(t, d) for _, _, t, d in prev])
        for k in range(start, len(candidates)):
            i, j, t, d = candidates[k]
            if prev and (i <= prev[-1][0] or j <= prev[-1][1]):
                continue
            if n + min(len(a)-i, len(b)-j) < best:
                continue
            left = min(lo, d) if prev else d
            right = max(hi, d) if prev else d
            if right-left <= 5*S:
                visit(prev+[candidates[k]], left, right, k+1)

    visit([], 0, 0, 0)
    return out


def propagate(points, budget):
    """At fixed 2E*S, propagate possible twice-delays between individual pulses."""
    time = None
    for t, d in sorted(points):
        low, high = 2*d-budget, 2*d+budget
        if time is not None:
            drift = 6*(t-time)
            low, high = max(low, left-drift), min(high, right+drift)
        if low > high:
            return False
        time, left, right = t, low, high
    return True


def required(points):
    """Return the integer 2E*S. Times are twice midpoint seconds times S."""
    bound = max((abs(x-y)-3*abs(t-u) for (t, x), (u, y) in combinations(points, 2)), default=0)
    budget = max(0, bound)
    assert propagate(points, budget)
    assert budget == 0 or not propagate(points, budget-1)
    return budget


def alternating(choice):
    return max(required([pulse for row in part for pulse in row])
               for part in (choice[::2], choice[1::2]))


def report(root):
    row_costs = []
    blocks = []
    for k, group in enumerate(read(root), 1):
        options = []
        for pair, t, a, b in group:
            paths = align(a, b)
            if paths:
                costs = list(map(required, paths))
                row_costs.append((k, pair in FOCUS, min(costs), max(costs)))
            options.append(paths or [[]])
        single, strict, first, moved = [], [], [], []
        for choice in product(*options):
            single.append(required([pulse for path in choice for pulse in path]))
            strict.append(alternating(choice))
            first.append(alternating([[(row[1], path[0][1])] if path else []
                                      for row, path in zip(group, choice)]))
            ordered = sorted((path[0][0] if path else row[1], row[0], path[:1])
                             for path, row in zip(choice, group))
            moved.append(alternating([part for _, _, part in ordered]))
        blocks.append((min(single), max(single), min(strict), max(strict), max(first), max(moved)))

    assert len(row_costs) == 454 and len(blocks) == 45 and sum(r[1] for r in row_costs) == 5
    print('scored links', len(row_costs), 'blocks', len(blocks))
    print('fits for every first-match choice, original or moved midpoint',
          *(sum(row[j] <= 2*S for row in blocks) for j in (4, 5)))
    for limit in (2*S, 5*S):
        bad = [r for r in row_costs if r[2] > limit]
        print('E ms', limit/(2*S))
        print('links failing all choices', len(bad), 'of five', sum(r[1] for r in bad),
              'blocks', sorted({r[0] for r in bad}))
        print('links failing at least one choice', sum(r[3] > limit for r in row_costs))
        print('one any/all, strict any/all',
              *(sum(row[j] <= limit for row in blocks) for j in range(4)))
        print('strict impossible blocks', [i for i, r in enumerate(blocks, 1) if r[2] > limit])
    for j, name in ((2, 'best'), (3, 'worst')):
        peak = max(r[j] for r in blocks)
        own = max(r[j] for r in row_costs)
        print(name, 'largest within-link E ms', Decimal(own)/(2*S),
              'blocks', sorted({r[0] for r in row_costs if r[j] == own}))
        print(name, 'strict E ms', Decimal(peak)/(2*S),
              'blocks', [i for i, r in enumerate(blocks, 1) if r[j] == peak])


if __name__ == '__main__':
    report(Path(sys.argv[1]))
