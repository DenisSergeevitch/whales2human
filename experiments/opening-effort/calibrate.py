"""Extra, model-dependent error checks. Run only after the original screen."""
import sys
from pathlib import Path

import numpy as np
from scipy.special import stdtrit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simulate import REGIMES, TARGET, experiment, panels, wilson, write

GRID = list(range(96, 385, 24)) + [768]
BOUNDARY = ["0.005", "mixture"]


def scores(sim, key, j):
    x = sim[key]
    return (x[name][:, j] for name in ("avg", "se", "supported"))


def quantiles(sim, j):
    def tail(key, boundary):
        m, s, ok = scores(sim, key, j)
        assert (s[ok] > 0).all()
        z = (m[ok]-boundary)/s[ok]
        return np.quantile(-z if boundary else abs(z), .975 if boundary else .955, method="higher")
    return tail("neutral", 0.), max(tail(key, TARGET) for key in BOUNDARY)


def evaluate(sim, j, c0, c5):
    m, s, ok = scores(sim, "neutral", j)
    t = stdtrit(np.maximum(sim["neutral"]["groups"][:, j]-1, 1), .975)
    row = dict(hours=GRID[j], support=ok.mean(), zero_crit=c0, target_crit=c5)
    row["nominal_null"] = (abs(m) > t*s)[ok].mean()
    row["nominal_upper"] = wilson((abs(m) > t*s)[ok])[1]
    row["nominal_exclude"] = ((m+t*s < TARGET) & ok).mean()
    row["null"] = (abs(m) > c0*s)[ok].mean()
    row["null_upper"] = wilson((abs(m) > c0*s)[ok])[1]
    row["false_positive_all"] = ((m > c0*s) & ok).mean()
    row["exclude"] = ((m+c5*s < TARGET) & ok).mean()
    row["exclude_lower"] = wilson((m+c5*s < TARGET) & ok)[0]
    for key in BOUNDARY + ["truth_b", "truth_a", "0.001"]:
        m, s, supported = scores(sim, key, j)
        assert np.array_equal(ok, supported)
        row[key+"_positive"] = ((m > c0*s) & ok).mean()
        if key not in BOUNDARY:
            continue
        row[key+"_lower"] = wilson((m > c0*s) & ok)[0]
        row[key+"_nominal_positive"] = ((m > t*s) & ok).mean()
        row[key+"_nominal_error"] = (m+t*s < TARGET)[ok].mean()
        row[key+"_error"] = (m+c5*s < TARGET)[ok].mean()
        row[key+"_upper"] = wilson((m+c5*s < TARGET)[ok])[1]
    for key in ("groups", "visits", "pairs", "quick", "mixed"):
        x = sim["neutral"][key][:, j]
        for tail in (10, 50, 90):
            row[key+str(tail)] = np.percentile(x, tail)
    row["pass"] = (row["null_upper"] <= .06 and row["exclude_lower"] >= .8 and
                   row["0.005_lower"] >= .8 and max(row[k+"_upper"] for k in BOUNDARY) <= .035)
    return row


def main(root, out, regime, h, draws=50000):
    p = panels(root)[0]
    r = REGIMES[regime]
    train = experiment(p, r, h, GRID, draws, [4, regime, h], True, keys=["neutral"]+BOUNDARY)
    critical = [quantiles(train, j) for j in range(len(GRID))]
    del train
    test = experiment(p, r, h, GRID, draws, [5, regime, h], True)
    rows = [dict(regime=regime, h=h, draws=draws, **evaluate(test, j, *cs))
            for j, cs in enumerate(critical)]
    write(out/f"cal-{regime}-{h}.csv", rows)
    print("calibrated", regime, h, [x["hours"] for x in rows if x["pass"]])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), *map(int, sys.argv[3:]))
