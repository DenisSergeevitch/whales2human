"""One erasure: exact protection against simultaneous coordinate loss."""
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
f = runpy.run_path(str(HERE.parent/'caller-checks/families.py'))


def panel(ends, patterns):
    edges = f['edges'](ends)[2]
    degree = Counter(i for j in ends for i in range(j-2, j+1))
    damage = dict.fromkeys(degree, 0)
    outcomes = {p: f['outcome'](p, ends, edges) for p in patterns}
    # Two patterns can both explain all answers after losing c exactly
    # when c belongs to every edge on which they differ.
    for p, q in combinations(patterns, 2):
        bits = p ^ q
        possible = set(edges[(bits & -bits).bit_length()-1])
        while possible and bits:
            possible.intersection_update(edges[(bits & -bits).bit_length()-1])
            bits &= bits-1
        if possible:
            n = sum(x != y for x, y in zip(outcomes[p], outcomes[q]))
            for c in possible:
                damage[c] = max(damage[c], n)
    for c, count in degree.items():
        assert damage[c] <= count
        yield count, damage[c]


def main(root):
    blocks = f['blocks'](root, HERE.parent/'turn-consensus/windows.py')
    days = sorted({d for d, *_ in blocks})
    rows = []
    for e in range(3):
        data = []
        for day, _, a, b, ends in blocks:
            if ends:
                _, options = f['costs'](a, b, ends, e)
                for group, patterns in f['panels'](ends, options, e):
                    data.extend((day, k, v) for k, v in panel(group, patterns))
        assert sum(k for _, k, _ in data) == 3*116 and len(data) == 207
        for cap in range(3):
            for scope in ['all', *days, *('omit_'+d for d in days)]:
                subset = [(k, v) for d, k, v in data if scope in ('all', d)
                          or (scope.startswith('omit_') and scope != 'omit_'+d)]
                exact = sum(v > cap for k, v in subset)
                cheap = sum(k > cap for k, v in subset)
                worst = max((v for k, v in subset if k <= cap), default=0)
                assert worst <= cap and exact <= cheap
                rows.append([e, cap, scope, len(subset), exact, cheap, cheap-exact, worst])
    with (HERE/'protect.csv').open('w', newline='') as h:
        out = csv.writer(h, lineterminator='\n')
        out.writerow('E cap scope codas minimum by_degree excess remaining_max_by_degree'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
