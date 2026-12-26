"""Recount from a schedule table, without click files, NumPy or decision code."""
import csv
import json
from math import isclose, sqrt
from pathlib import Path
import statistics
import sys


ARMS = 'uncut case20 track20 case10 track10'.split()
DROPS = 'none 1706-41 1706-285 1705-264'.split()
N = 200


def limits(x):
    c = statistics.fmean(x)
    band = 1.96 * statistics.stdev(x) / sqrt(len(x))
    return [c, c - band, c + band]


def verify(x, y):
    assert len(x) == len(y)
    assert all(isclose(u, v, abs_tol=1.e-10) for u, v in zip(x, y)), (x, y)


def check_wilson(n, obs):
    # Invert the score statistic by searching outwards from the observed share.
    def edge(end):
        inside, outside = n / N, float(end)
        for _ in range(60):
            guess = (inside + outside) / 2
            if (n - N * guess)**2 <= (1.96**2) * N * guess * (1 - guess):
                inside = guess
            else:
                outside = guess
        return inside
    verify([n, edge(0), edge(1)], obs)


def gather(path):
    with path.open(encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    assert len(rows) == N * len(ARMS) * len(DROPS)
    by = {}
    for row in rows:
        key = int(row['k']), row['omit'], row['arm']
        assert key not in by
        x = float(row['x'])
        expected = x > float(row['half']) and float(row['p']) <= .05
        assert int(row['both']) == expected
        passed = expected and not any(int(row[f]) for f in ('no_support','before','ordinary','burst'))
        assert int(row['passed']) == passed
        assert int(row['lower']) == (x <= float(row['observed']))
        assert int(row['upper']) == (x >= float(row['observed']))
        by[key] = row
    return by


def check(group, values, report):
    section = report[group]
    for arm in ARMS:
        rows = [values[k, group, arm] for k in range(N)]
        ref = section['arms'][arm]
        for f in ('passed','both','lower','upper','no_support','before','ordinary','burst'):
            check_wilson(sum(int(r[f]) for r in rows), ref[f])
        for label, total in ref['totals'].items():
            assert sum(int(r[label]) for r in rows) == total
        verify(limits([float(r['x']) for r in rows]), ref['excess'])
        if arm == 'uncut':
            z = [.8**int(r['groups']) for r in rows]
            verify(limits(z), section['none_assigned'])
            verify(limits([u * int(r['lower']) for u, r in zip(z, rows)]), section['cluster_lower'])
    for size in ('20','10'):
        pairs = [(values[k, group, 'case'+size], values[k, group, 'track'+size]) for k in range(N)]
        swaps = [int(b['passed']) - int(a['passed']) for a, b in pairs]
        changes = [float(b['x']) - float(a['x']) for a, b in pairs]
        ref = section['comparisons'][size]
        assert [swaps.count(n) for n in (1,-1)] == [ref['gain'],ref['lost']]
        verify(limits(swaps), ref['difference'])
        verify(limits(changes), ref['difference_x'])
    print(group, *(section['arms'][a]['passed'][0] for a in ARMS))


if __name__ == '__main__':
    assert __debug__
    report = json.loads(Path(__file__).with_name('results.json').read_text())
    by = gather(Path(sys.argv[1]))
    for group in DROPS:
        check(group, by, report)
    print('Checked 4,000 rows and the reported intervals.')
