"""Boundary checks for both #420 replays."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from return_competition import MS, Series, cases
from return_competition_check import boundary_tests

boundary_tests()


def trial(gap, lag, tied=False):
    def row(i, role, t, first):
        return Series(i, role, t, first, t+first+200*MS)
    calls = [row(1, 1, -30000*MS, 200*MS), row(2, 2, -7000*MS, 200*MS),
             row(3, 1, 0, gap), row(4, 2, lag, 100*MS)]
    if tied:
        calls.append(row(5, 3, lag, 150*MS))
    matches = [r for r in cases('test', calls, Counter()) if r.ids[0] == 3]
    return matches[0].group if matches else None


checks = [(0, 1000*MS, None), (1, 1000*MS, 'W'), (500*MS+1, 1000*MS, None),
          (500*MS, 600*MS-1, None), (500*MS, 600*MS, 'S'),
          (500*MS, 800*MS-1, 'S'), (500*MS, 800*MS, 'R'),
          (500*MS, 1000*MS-1, 'R'), (500*MS, 1000*MS, 'W'),
          (500*MS, 8000*MS, 'W'), (500*MS, 8000*MS+1, None)]
for gap, lag, result in checks:
    if trial(gap, lag) != result:
        raise ValueError('Unexpected window', gap, lag)
if trial(200*MS, 400*MS, tied=True) is not None:
    raise ValueError('Tied target accepted')
print('11 timing boundaries passed in both replays. Tied target excluded.')
