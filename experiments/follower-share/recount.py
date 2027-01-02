"""The gate cells of the follower-share trial, counted again by other code.

By the supervisor of the run, after trial.txt was read. It does not import share.py. The rows,
the made-up speeds and the planted follower come from experiments/near-follower/near.py, as in
the trial, and the random numbers are drawn in the trial's order, so the counts should be the
trial's own. The estimate, the bootstrap over days and the verdicts are written here from
plan.md: day sums by a matrix product and redrawn days by a count matrix, where share.py sums
picked days.

It makes the cells of the gate table: companions nearer than 1.2 km, error 0.68 m/s at 2 km,
on 22, 44 and 88 days, with nobody following and with a fifth following. No real outcome is
read: the three outcome fields of a layout are deleted before anything is drawn.

    python3 -I -B experiments/follower-share/recount.py | diff experiments/follower-share/recount.txt -
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "near-follower"))
import near  # noqa: E402

STUDIES, REPS = 400, 4000
DRAWN = (0.68, 0.57, 0.81)
SHARES = (0.0, 0.1, 0.2, 0.4)


def limits(y, o, x, layout):
    """Point at 0.68 and the two percentile intervals. Undefined when a redraw has no positive gap."""
    rows, n_days = y.shape[1], layout["n_days"]
    to_day = np.zeros((rows, n_days))
    to_day[np.arange(rows), layout["g"]] = layout["w"]
    yx, xo, xx = (y * x) @ to_day, (o * x) @ to_day, (x * x) @ to_day
    v_day = (layout["cos"] ** 2 * layout["r2_comp"] / layout["n_comp"] ** 2) @ to_day
    picks = np.random.default_rng(0).integers(n_days, size=(REPS, n_days))
    times = np.zeros((REPS, n_days))
    np.add.at(times, (np.repeat(np.arange(REPS), n_days), picks.ravel()), 1.0)
    top = (yx - xo) @ times.T
    gap0 = (xx - xo) @ times.T
    v = times @ v_day
    point = (yx - xo).sum(1) / ((xx - xo).sum(1) - (0.68 / 2) ** 2 * v_day.sum())
    out = []
    for e in (0.57, 0.81):
        gap = gap0 - (e / 2) ** 2 * v[None, :]
        fine = (gap > 0).all(1)
        lo, hi = np.full(STUDIES, np.nan), np.full(STUDIES, np.nan)
        lo[fine], hi[fine] = np.percentile(top[fine] / gap[fine], [2.5, 97.5], axis=1)
        out.append((lo, hi))
    return point, out


def main():
    loaded = near.load_seasons()
    rng = np.random.default_rng(20270102)
    for copies in near.LAYOUTS:
        for cut in (1200.0, 1000.0):
            rows, catalogue = near.select(loaded, cut)
            layout = near.make_layout(rows, catalogue, copies)
            for key in ("y", "own", "another"):
                del layout[key]
            for wrong in DRAWN:
                for share in SHARES:
                    speed, err = near._fill_course(layout, wrong, rng, STUDIES)
                    if cut != 1200.0 or wrong != 0.68 or share not in (0.0, 0.2):
                        continue
                    y, o, x, _ = near._measured(layout, speed, err, share)
                    point, ((lo57, hi57), (lo81, hi81)) = limits(y, o, x, layout)
                    known = np.isfinite(hi57) & np.isfinite(hi81)
                    still = int(np.sum(known & (hi57 < 0.2) & (hi81 < 0.2)))
                    hidden = int(np.sum(known & (hi57 >= 0.2) & (hi81 >= 0.2)))
                    found = int(np.sum(known & (lo57 > 0) & (lo81 > 0)))
                    print(
                        f"days {layout['n_days']} world {share:.1f} no interval {int(np.sum(~known))}/{STUDIES} "
                        f"fifth still {still}/{STUDIES} cannot {STUDIES - still - hidden}/{STUDIES} hidden {hidden}/{STUDIES} "
                        f"found {found}/{STUDIES} mean {point.mean():+.4f} sd {point.std(ddof=1):.4f}"
                    )


if __name__ == "__main__":
    main()
