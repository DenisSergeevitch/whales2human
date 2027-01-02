"""T-4042. Compare the selected cost with the known generating parameters."""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import original
from fit import pass_margin, quality
from scenes import GRID, PANELS, T, observations, points


def extra(panel, v, image):
    d, lag = observations(panel, v)
    xyz = points(panel, v)
    vel = (xyz[2]-xyz[1])/10
    fields = vel[0] if image else vel.ravel()
    truth = np.r_[xyz[1].ravel(), fields, 0., 0., 100.]

    def errors(x):
        pred, delay, _ = original.forecast(x, T[:3], 280, image)
        p, speed = original.paths(x, image)
        return np.concatenate([((pred-d[:3])/original.chord).ravel(),
                               ((delay-lag[:3])/5).ravel(),
                               (speed/5).ravel(), (p/4000).ravel()])

    def objective(x):
        z = errors(x)
        return z @ z

    def late(x):
        pred, delay, _ = original.forecast(x, T[3:], 280, image)
        return original.loss(d[3:], lag[3:], pred, delay)

    # Feasibility concerns the unconstrained optimization. A virtual point
    # above the water surface fails the separate two-real-source screen.
    assert original.physical(truth, 280, image) == (image or panel == "side")
    assert late(truth) < 1e-8
    truth_cost = objective(truth)
    assert abs(truth_cost-((xyz[1]/4000)**2 + (vel/5)**2).sum()) < 1e-8
    base, cap, _ = original.fit(T[:3], d[:3], lag[:3], 280, image)
    fifth = least_squares(errors, truth, method="trf", x_scale="jac", max_nfev=100)
    base_cost = objective(base)
    choose = 2*fifth.cost < base_cost
    winner = fifth.x if choose else base
    capped = fifth.status == 0 if choose else cap
    return (late(base), base_cost-truth_cost, choose, late(winner),
            original.physical(winner, 280, image), capped)


def main(path):
    with open(path, newline="", encoding="utf-8-sig") as src:
        rows = {(r["panel"], tuple(float(r[k]) for k in "xyz")):
                {k: float(r[k]) for k in r if k != "panel"}
                for r in csv.DictReader(src) if float(r["length"]) == 280}
    for panel in PANELS[:2]:
        total = Counter()
        largest = 0
        for v in GRID:
            row = rows[panel, v]
            alt = row.copy()
            before = pass_margin(row)
            for name in ("image", "two"):
                base, difference, used, new, phys, cap = extra(panel, v, name == "image")
                largest = max(largest, abs(base-row[name]))
                assert abs(base-row[name]) <= 1e-6
                total[name+"_worse"] += int(difference > 1e-8)
                total[name+"_worse_win"] += int(difference > 1e-8 and before)
                total[name+"_fifth"] += int(used)
                alt[name] = new
                alt[name+"_physical"] = int(phys)
                alt[name+"_cap"] = int(cap)
            after = pass_margin(alt)
            total["baseline"] += int(before)
            total["baseline_quality"] += int(before and quality(row))
            total["fifth"] += int(after)
            total["fifth_quality"] += int(after and quality(alt))
            total["lost"] += int(before and not after)
            total["added"] += int(after and not before)
        print(panel, len(GRID), "maximum baseline change", largest, flush=True)
        for key in sorted(total):
            print(key, total[key], flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O for the checks.")
    main(sys.argv[1])
