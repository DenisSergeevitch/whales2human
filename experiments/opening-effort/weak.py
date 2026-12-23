"""Post-screen precision diagnostic for gains too small to count as useful."""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.special import ndtri

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simulate import GRID, REGIMES, experiment, panels, summarize, write


def project(rows, law):
    point = next(x for x in rows if x["law"] == law and float(x["hours"]) == GRID[-1])
    z = ndtri(.975)+ndtri(.8)
    return GRID[-1]*(z*float(point["mean_se"])/float(point["delta"]))**2


def run(root, out, regime, h, draws=5000):
    with (out/f"screen-{regime}-{h}.csv").open() as f:
        screen = list(csv.DictReader(f))
    p = panels(root)[0]
    r = REGIMES[regime]
    output = []
    for j, key in enumerate(["0.001", "truth_a"]):
        target = project(screen, key)
        near = 24*round(target/24)
        upper = int(GRID[0]*2**np.ceil(np.log2(target/GRID[0])))
        grid = sorted({upper//2, near, upper})
        # Limit peak memory at the largest visits grid. Use fresh studies.
        batch = max(1, min(32, 80000//max(grid)))
        sim = experiment(p, r, h, grid, draws, [6, regime, h, j], True,
                         batch=batch, keys=["neutral", key])
        for row in summarize(p, r, h, grid, sim, True):
            output.append(dict(regime=regime, projected=target, check=key, **row))
        print("weak", regime, h, key, round(target), grid, flush=True)
    # Post hoc extra doubling after two checks failed the Wilson criteria.
    if (regime, h) in ((0, 1), (1, 4)):
        extra = [3072 if regime == 0 else 12288]
        sim = experiment(p, r, h, extra, 12000, [13, regime, h], True,
                         batch=6, keys=["neutral", "0.001"])
        for row in summarize(p, r, h, extra, sim, True):
            output.append(dict(regime=regime, projected=project(screen, "0.001"),
                               check="0.001", **row))
    write(out/f"weak-{regime}-{h}.csv", output)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), *map(int, sys.argv[3:]))
