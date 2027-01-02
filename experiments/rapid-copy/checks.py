"""Small deterministic tests without recordings."""
from pathlib import Path
from random import Random
import runpy

api = runpy.run_path(str(Path(__file__).with_name('arrival.py')))
match, fixed, first = (api[k] for k in ('match', 'fixed', 'first'))
p = [10_000 * i for i in range(16)]
assert first(p, 0, 100_000) == p
assert first([2_000 * i for i in range(16)], 0, 100_000) is None
assert match(p, [x + 3_001_000 for x in p], 16) == 0
assert match(p, [x - 3_001_001 for x in p], 16) is None
assert match(p, sorted(x + y for x in p[:11] for y in (0, 1))) is None
assert match(p, p, 16) == 2_000
assert match(p, p + [x + 1000000 for x in p], 16) == 1_002_000
assert api['union']([(0, 2), (2, 4), (1, 3)]) == [(0, 4)]

# Enumerate every integer lag for small dense cases, including exact edges.
rng = Random(5753)
for _ in range(100):
    x = sorted(rng.sample(range(20), 5))
    points = [2001 * v for v in x]
    marks = sorted({q + rng.randint(-2000, 2000) for q in points for _ in range(2)})
    feasible = [d for d in range(-1000, 1001) if fixed(points, marks, d) >= 4]
    expected = feasible[-1] - feasible[0] if feasible else None
    assert match(points, marks, 4, .001) == expected
print('checks passed')
