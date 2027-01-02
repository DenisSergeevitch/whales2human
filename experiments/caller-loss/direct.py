"""One erased coda with direct-only and full verification."""
from collections import defaultdict
import csv
from itertools import combinations
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
f = runpy.run_path(str(HERE.parent/'caller-checks/families.py'))


def audit(ends, patterns):
    direct, _, edges = f['edges'](ends)
    codas = sorted({v for pair in edges for v in pair})
    outcomes = {p: f['outcome'](p, ends, edges) for p in patterns}
    answer = []
    for questions in (edges, direct):
        visible = sum(1 << i for i, pair in enumerate(edges) if pair in questions)
        changed = 0
        maximum = vulnerable = 0
        for c in codas:
            keep = sum(1 << i for i, pair in enumerate(edges) if c not in pair) & visible
            groups = defaultdict(set)
            for p, d in outcomes.items():
                groups[p & keep].add(d)
            vulnerable += any(len(v) > 1 for v in groups.values())
            for values in groups.values():
                for x, y in combinations(values, 2):
                    mask = sum(1 << i for i, (a, b) in enumerate(zip(x, y)) if a != b)
                    maximum = max(maximum, mask.bit_count())
                    changed |= mask
        answer.append([len(ends), len(codas), len(questions), vulnerable,
                       maximum, changed.bit_count()])
    assert all(x <= y for x, y in zip(answer[0][3:], answer[1][3:]))
    return answer


def main(root):
    blocks = f['blocks'](root, HERE.parent/'turn-consensus/windows.py')
    rows = []
    for e in range(3):
        data = defaultdict(list)
        for day, _, a, b, ends in blocks:
            if ends:
                _, options = f['costs'](a, b, ends, e)
                for dates, patterns in f['panels'](ends, options, e):
                    data[day].append(audit(dates, patterns))
        data['all'] = [r for parts in data.values() for r in parts]
        for day, parts in sorted(data.items()):
            for j, name in enumerate(('full', 'direct')):
                stats = [max(col) if i == 4 else sum(col)
                         for i, col in enumerate(zip(*(r[j] for r in parts)))]
                if day == 'all':
                    assert stats[0] == 116
                rows.append([e, day, name, *stats])
    with (HERE/'direct.csv').open('w', newline='') as h:
        out = csv.writer(h, lineterminator='\n')
        out.writerow('E date graph triples codas questions vulnerable maximum union'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
