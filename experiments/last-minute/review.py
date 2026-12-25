"""After review of #1405 by @abarsegov: the same length of time after each whale's own departure. review.py S06 retag.csv. Counts only."""
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import last_minute as m  # noqa: E402

depth, codas = m.load(sys.argv[1], sys.argv[2])
left = {t: np.array([x[1] for x in m.stays(t, *depth[t])]) for t in depth}
rows = []
for d, tags, begin, end, both, first in m.shared(depth):
    other = tags[1] if first == tags[0] else tags[0]
    k = [x[1] for x in m.stays(other, *depth[other]) if x[1] >= end and max(x[0], begin) <= end]
    second = min(k)
    own = {t: codas[t][:, 0] if t in codas else np.array([]) for t in tags}
    any_ = m.heard(codas, tags)
    hit = lambda w, a: bool(((w > a) & (w <= a + 120)).any())  # noqa: E731
    rows.append((d, both, hit(any_, end), hit(own[first], end), hit(own[other], second), hit(any_, second)))
for name, both in (("together", True), ("apart", False)):
    r = [x for x in rows if x[1] == both]
    print(f"{name}, {len(r)} stays: a coda on either tag in the 2 min after the first departure {sum(x[2] for x in r)}; on a tag in the 2 min after its own departure {sum(x[3] or x[4] for x in r)}"
          f" (first whale's tag {sum(x[3] for x in r)}, second whale's tag {sum(x[4] for x in r)}); on either tag in the 2 min after the second departure {sum(x[5] for x in r)}")
rng = np.random.default_rng(20261222)
both, hit, day = np.array([x[1] for x in rows]), np.array([x[3] or x[4] for x in rows]), np.array([x[0] for x in rows])
real, n = (hit & both).sum(), 0
for _ in range(19999):
    q = hit.copy()
    for d in sorted(set(day)):
        q[day == d] = rng.permutation(q[day == d])
    n += (q & both).sum() >= real
print(f"own departures, together against apart, codas dealt out again within each date: p {(1 + n) / 20000:.4f}")
