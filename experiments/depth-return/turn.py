"""Post hoc check after failed extrapolation, see turn-note.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from returns import choose, load, report, score


def run(z, t, y, pairs, days):
    d, g, *observed = report("Observed", score(z, y, t, pairs), days)
    # Shifting a sample forward follows the *next* measured change,
    # even if the previous edge was descending and this one rises.
    # Keep depth fixed for the last endpoint through the end of the shift.
    assert np.unique(pairs).size == pairs.size
    change = np.zeros_like(z)
    idx = pairs[:, :3].ravel()
    change[idx] = z[idx+1] - z[idx]

    def trial(h, drift=0):
        target = z + change*h/60
        print(f"offset {h:+.7f} s, drift {drift:+.9f}, minimum {target[pairs].min():.4f} m")
        return report("Trial", score(z, -.001*target + drift*t, t, pairs), days)
    for h in (0, 15, 30):
        s, v = trial(h)[:2]
    if s == 0 or not 0 <= d/s <= 2:
        print("Outside one minute or no slope")
        return
    offset = 30*d/s
    assert np.min((z + change*offset/60)[pairs]) > 0
    matched = trial(offset, g-v*d/s)
    assert max(abs(matched[2:]-observed)) < 1e-10
    print("Both order means reconstructed at summary level")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    _, _, _, (t, z, y, _), edges, owners = load()
    dates = np.array([k[1][:8] for k in owners])
    main = choose(z, edges, owners, t)
    run(z, t, y, edges[main], dates[main])
    peak = np.array([abs(np.diff(z[a:d+1])).max() for a, b, c, d in edges])
    print("Max step on original spans", peak[main].max())
    for cap in (150, 300):
        print("Cap", cap)
        kept = main[peak[main] <= cap]
        run(z, t, y, edges[kept], dates[kept])
        subset = np.flatnonzero(peak <= cap)
        new = subset[choose(z, edges[subset], [owners[k] for k in subset], t)]
        report("Reselected", score(z, y, t, edges[new]), dates[new])
