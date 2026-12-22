"""A finite set of null and alternative laws. See robustness.md."""
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import logit, expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from challenge import weights
from simulate import REGIMES, TARGET, experiment, panels, wilson, write

HOURS = [144, 192, 240, 288, 384, 480, 576]


def risks(p, r, h):
    w = weights(p, r, h)
    def mean(q):
        return w @ (2*p.diff*(q-p.mid))
    def shift(t):
        return expit(logit(p.mid)+t*p.diff)
    flat = (w @ (p.mid*p.diff))/(w @ p.diff)
    assert 0 <= flat <= 1
    y = (p.diff > 0)
    assert mean(y) >= TARGET
    q = shift(brentq(lambda t: mean(shift(t))-TARGET, 0, 1e6))
    mix = p.mid+(y-p.mid)*TARGET/mean(y)
    return {"mid": p.mid, "flat": np.full_like(q, flat), "tilt": q, "mixture": mix}


def main(root, out, regime, h, draws=40000, grid=HOURS, extend=False):
    p = panels(root)[0]
    critical = np.zeros((2, len(grid)))
    rows = []
    for stage in (8, 9):
        for coupled in (0, 1):
            r = replace(REGIMES[regime], coupled=bool(coupled))
            qs = risks(p, r, h)
            seed = [stage + 2*extend, regime, h, coupled]
            sim = experiment(p, r, h, grid, draws, seed, custom=qs)
            for key, data in sim.items():
                alternative = int(key in ("tilt", "mixture"))
                for j, hours in enumerate(grid):
                    ok, m, s = (data[k][:, j] for k in ("supported", "avg", "se"))
                    assert (s[ok] > 0).all()
                    if stage == 8:
                        z = (TARGET-m[ok])/s[ok] if alternative else abs(m[ok])/s[ok]
                        cut = np.quantile(z, .975 if alternative else .955, method="higher")
                        critical[alternative, j] = max(cut, critical[alternative, j])
                        continue
                    c0, c5 = critical[:, j]
                    error = ((m+c5*s < TARGET) if alternative else (abs(m) > c0*s))[ok]
                    decision = ok & ((m > c0*s) if alternative else (m+c5*s < TARGET))
                    upper, lower = wilson(error)[1], wilson(decision)[0]
                    row = dict(regime=regime, h=h, hours=hours, draws=draws, coupled=coupled,
                               law=key, support=ok.mean(), zero_crit=c0, target_crit=c5,
                               mean=m.mean(), error=error.mean(), upper=upper,
                               success=decision.mean(), lower=lower,
                               passes=lower >= .80 and upper <= (.035 if alternative else .06))
                    for name in ("groups", "visits", "pairs", "mixed"):
                        row[name] = np.median(data[name][:, j])
                    rows.append(row)
            del sim
    prefix = "extended" if extend else "robust"
    write(out/f"{prefix}-{regime}-{h}.csv", rows)
    print("all laws", regime, h, [x for x in grid if all(r["passes"] for r in rows if r["hours"] == x)])


if __name__ == "__main__":
    args = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    main(*args)
    if args[2:] == (1, 4):
        # Post hoc extension after no pass through 576 h. Keep the original grid.
        main(*args, grid=[672, 768, 960, 1152], extend=True)
