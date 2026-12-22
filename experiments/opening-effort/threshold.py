"""Re-read primary simulations to distinguish the observed hurdle from positive direction."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.special import stdtrit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simulate import REGIMES, TARGET, experiment, panels, write


def main(root, out):
    p = panels(root)[0]
    summary = []
    for regime, r in enumerate(REGIMES):
        for h in (1, 2, 4):
            with (out/f"verify-{regime}-{h}.csv").open() as f:
                verified = list(csv.DictReader(f))
            grid = sorted({int(x["hours"]) for x in verified})
            studies = experiment(p, r, h, grid, 40000, [2, regime, h],
                                 keys=["neutral", "truth_a", "0.005", "0.0075"])
            for law, data in studies.items():
                for j, hours in enumerate(grid):
                    k, ok, m, s = (data[key][:, j] for key in ("groups", "supported", "avg", "se"))
                    lo = m - stdtrit(np.maximum(1, k-1), .975)*s
                    x = next(i for i in verified if i["law"] == law and int(i["hours"]) == hours)
                    assert ((lo > 0) & ok).mean() == float(x["above_zero"])
                    passed = (m >= TARGET) & ok
                    summary.append(dict(regime=regime, length=h, hours=hours, law=law,
                                        detect=x["above_zero"], point_at_target=passed.mean(),
                                        point_and_detect=(passed & (lo > 0)).mean(),
                                        lower_above_target=x["exceed_useful"]))
    write(out/"threshold.csv", summary)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
