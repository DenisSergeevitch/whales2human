"""Post hoc checks of profile-dependent yield and a second, non-pointwise null."""
import csv
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simulate import REGIMES, TARGET, experiment, panels, wilson, write


def weights(p, r, h):
    w = p.weights()
    if r.coupled:
        # Conditioning on nonempty changes archetype frequency. Equal
        # visit weights within an active group preserve this marginal.
        freq = dict(zip(*np.unique(p.tag, return_counts=True)))
        scale = r.keep*r.rate*(h-r.settle)/p.counts.mean()
        w = w * np.array([-np.expm1(-scale*freq[k]) for k in p.tag])
        w /= w.sum()
    return w


def check(p, r, h, hours, critical, stream, draws):
    w = weights(p, r, h)
    constant = (w @ (p.mid*p.diff))/(w @ p.diff)
    assert 0 <= constant <= 1
    risks = dict(mid=p.mid, flat=np.full_like(p.mid, constant),
                 frozen_tilt=p.tilt(TARGET)[0], truth_a=p.a)
    data = experiment(p, r, h, [hours], draws, stream, custom=risks)
    for key, x in data.items():
        ok, m, s = (x[k][:, 0] for k in ("supported", "avg", "se"))
        c, d = critical
        rejection = (abs(m) > c*s)[ok]
        yield dict(law=key, risk=w@risks[key], delta=w@(2*p.diff*(risks[key]-p.mid)),
                   actual=m.mean(), support=ok.mean(), null_excluded=rejection.mean(),
                   upper=wilson(rejection)[1], positive=((m > c*s)&ok).mean(),
                   exclude=((m+d*s < TARGET)&ok).mean(), pairs=np.median(x["pairs"]))


def main(root, out, regime, h, draws=20000):
    p = panels(root)[0]
    with (out/f"cal-{regime}-{h}.csv").open() as f:
        rows = list(csv.DictReader(f))
    cross = next(x for x in rows if x["pass"] == "True")
    selected = {192, int(cross["hours"])}
    output = []
    for row in rows:
        hours = int(row["hours"])
        if hours in selected:
            critical = tuple(float(row[k]) for k in ("zero_crit", "target_crit"))
            for coupled in (0, 1):
                r = replace(REGIMES[regime], coupled=bool(coupled))
                seed = [7, regime, h, hours, coupled]
                for data in check(p, r, h, hours, critical, seed, draws):
                    output.append(dict(regime=regime, h=h, hours=hours, draws=draws,
                                       coupled=coupled, **data))
    write(out/f"challenge-{regime}-{h}.csv", output)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), *map(int, sys.argv[3:]))
