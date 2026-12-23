"""At what depth do warm-water whales start and stop their usual clicks? calibrate.py clall.txt (S429C). Prints percentiles only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

first, last = [], []
for tag, (t, z) in cs.read(sys.argv[1]).items():
    if tag.startswith(cs.NORWAY):
        continue
    w, gap = cs.Whale(t, z), np.r_[9, np.diff(t), 9]
    z = z[(gap[:-1] > .2) & (gap[1:] > .2)]
    for a, b in zip(w.start[w.whole], w.end[w.whole]):
        d = z[(w.t >= a) & (w.t <= b)]
        if b - a < 4200 and len(d) > 50 and np.isfinite(d).all():
            first.append(d[:5].mean())
            last.append(np.median(d[-5:]) / d.max())
print(len(first), "hunts; 10, 25, 50, 75, 90%")
print("  depth of the first clicks, m           ", *np.percentile(first, [10, 25, 50, 75, 90]).round())
print("  depth of the last clicks / the deepest ", *np.percentile(last, [10, 25, 50, 75, 90]).round(2))
