"""Post-score synthetic stress test. Reconstruct the one filter from durations only."""
from csv import DictReader
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohort import UNIT, ticks, verify
from guard import solve
from witness import W


def run(path):
    verify(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig", newline="") as fp:
        gaps = [[D(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
                for i, r in enumerate(DictReader(fp), 2) if i in (444, 644)]
    d = [ticks(sum(x)) for x in gaps]
    p = [ticks(min(3, len(x)*x[0])) for x in gaps]
    m, w, _ = solve(*d, *p, 2)
    norm = sum(abs(x) for x in W.values())
    print("Single responding arm, width, unclipped, baseline .1 .25 .5 .75")
    print("First row per case: optimized coefficient gain. Second: integer witness gain.")
    for arm, center in enumerate(d):
        c = F(center, UNIT) + 3
        sign = 1 if arm == 0 else -1
        for width in (1, 2, 3):
            def pulse(k):
                return min(1, max(0, F(width+1, 2)-abs(F(k, 10)-c)))
            lp, exact = [], []
            for cap in (F(1), F(1, 10), F(1, 4), F(1, 2), F(3, 4)):
                v = [min(cap, pulse(k)) for k in range(15, 76)]
                lp.append(sign*(w @ np.asarray(v, float))/(2*m))
                exact.append(sign*sum(W.get(k, 0)*h for k, h in enumerate(v, 15))/norm)
            print(arm+1, width, *(f"{v:.8f}" for v in lp))
            print(arm+1, width, *exact)
            if arm == 1 and width == 3:
                assert lp[0] > 0 > lp[1] and exact[0] > 0 and exact[1] == -F(1, 480)


if __name__ == "__main__":
    run(Path(sys.argv[1]) / "S19A/retag.csv")
