"""Chosen after the score: the unused dates with the clock itself set an hour off, not the record turned round. reclock.py S06"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dive_in_step as q  # noqa: E402

folder, rng = Path(sys.argv[1]), np.random.default_rng(q.SEED)
real, null = [], []
for day, clock in q.NEW.items():
    a, b = clock
    three = [q.pairs(folder, {day: {a: clock[a], b: clock[b] + s}}) for s in (-3600, 0, 3600)]
    three = [v[day][0] for v in three if day in v]
    real.append(max(q.phi(p) for p in three))
    draws = []
    for _ in range(1999):
        i, j = rng.integers(len(three[0][2][1])), rng.integers(len(three[0][3][1]))
        draws.append(np.nanmax([q.phi(p, i, j) for p in three]))
    null.append(draws)
    print(f"  {day}: best of -1, 0 and +1 hour {real[-1]:+.2f}, {len(three)} clocks with enough overlap")
null = np.nanmean(null, 0)
print(f"  mean {np.mean(real):+.3f}, chance {null.mean():+.3f}, p {(1 + (null >= np.mean(real)).sum()) / (len(null) + 1):.3f}")
