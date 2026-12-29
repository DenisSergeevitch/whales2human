"""Post hoc sensitivity only. Release the first voice or anchor the last."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verification import rows, design, simulate

if __name__ == "__main__":
    sample = list(rows(Path(sys.argv[1]), Path(sys.argv[2]), Path.cwd()))
    d = design(sample, "primary")
    g = np.random.Generator(np.random.Philox(90913891))
    simulate(d, "all", 9999, g, anchors=False)
    # Order is the same insertion order as in verification.design.
    counts = {}
    for rec, k, *_ in sample:
        counts[rec, k] = counts.get((rec, k), 0) + 1
    kept = [rec for (rec, k), n in counts.items() if n >= 4]
    last = {rec: i for i, rec in enumerate(kept)}
    alternative = np.array([i == last[rec] for i, rec in enumerate(kept)])
    assert sum(d[5]) == sum(alternative)
    print("last-voice anchors")
    simulate(d[:5] + (alternative,) + d[6:], "all", 9999, g)
