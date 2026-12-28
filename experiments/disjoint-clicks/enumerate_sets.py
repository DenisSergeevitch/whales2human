"""Independent count by enumerating cliques of mutually disjoint comparisons."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import setup


def increase(x, y):
    return min(y[0]-x[0], y[1]-x[1])


def report(v):
    pair = {}
    for a, b in product(v, repeat=2):
        if a == b:
            continue
        opts = [(i, j, increase(x, y)) for i, x in enumerate(v[a])
                for j, y in enumerate(v[b]) if increase(x, y) > 12]
        if all(len({r[h] for r in opts}) >= 3 for h in (0, 1)):
            pair[a, b] = opts
    forward, free = defaultdict(Counter), defaultdict(Counter)
    positions = Counter()
    for (a, b), (m, c) in product(pair, repeat=2):
        if a == c or b != m:
            continue
        joined = []
        for (i, j, d), (jj, k, g) in product(pair[a, b], pair[b, c]):
            if j == jj:
                spread = max(abs(x-y) for x, y in (v[a][i], v[b][j], v[c][k]))
                joined.append((i, j, k, spread, min(d, g)))
        if any(len({r[col] for r in joined}) < 3 for col in range(3)):
            continue
        # Link only disjoint choices. Every triangle represents one selection.
        later = [set() for _ in joined]
        for p, q in combinations(range(len(joined)), 2):
            if all(x != y for x, y in zip(joined[p][:3], joined[q][:3])):
                later[p].add(q)
        for p, neighbors in enumerate(later):
            for q in neighbors:
                for r in neighbors & later[q]:
                    t = (joined[p], joined[q], joined[r])
                    d, g = max(x[3] for x in t), min(x[4] for x in t)
                    free[a, b, c][d, g] += 1
                    if all(x < y < z for x, y, z in list(zip(*t))[:3]):
                        forward[a, b, c][d, g] += 1
                    if d < g:
                        idx = tuple(sorted((x[1]+1, x[2]+1) for x in t))
                        diffs = tuple(v[c][k-1][0]-v[b][j-1][0] for j, k in idx)
                        positions[b, c, idx, diffs, g] += 1
    for name, counter in [('ordered', forward), ('free', free)]:
        print(name, 'total selections', sum(z.total() for z in counter.values()))
        print('   series, choices, min D, best G-D, feasible choices')
        for abc, cnt in sorted(counter.items()):
            print('  ', abc, cnt.total(), min(d for d, g in cnt),
                  max(g-d for d, g in cnt), sum(n for (d, g), n in cnt.items() if d < g))
    print('   feasible middle/high pairs, positions (1-based in retained lists),',
          'gaps on a, G and count', sorted(positions.items()))


if __name__ == '__main__':
    for start, _, links, _ in setup(Path(sys.argv[1])):
        print('bout at', start)
        groups = {i: [(x, y) for _, _, x, y, dist in visits
                      if dist > 1 and None not in (x, y)] for i, visits in links.items()}
        report({i: g for i, g in groups.items() if len(g) >= 3})
