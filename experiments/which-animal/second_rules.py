"""The second condition of three planned tests, without the days of other animals. which.py had asked for the interval only. No vote, no plan before it.

    python3 second_rules.py [TRACKS]     TRACKS: folder with ble705.pkl, sav679.pkl, wil532.pkl from ../adeon/scan.py, for side by side. With numpy

Course       fails also if whales on opposite sides of the recorder do not have a negative mean product
Pace         at most 2.5% of draws with whales of other days may score as high
Side by side fewer than 2.5% of random courses may score as low
Depth in one minute has range_out.py."""
import sys
from pathlib import Path

import numpy as np

import which

ADEON = which.HERE.parent / "adeon"
sys.path.insert(0, str(ADEON))
import formation  # noqa: E402
import heading  # noqa: E402
import heading_tables  # noqa: E402
import pace  # noqa: E402


def main(tracks=None):
    np.seterr(all="ignore")
    table = which.kinds()
    good = lambda day: np.array([which.kind(d, table) != "doubtful" for d in day])
    print("course, Blake Escarpment and others 2019-2020")
    heading_tables.WINDOWS = ADEON / "corrected" / "heading-windows.csv"
    day, z = heading.pair_windows(heading_tables.load())
    for rule, m in (("all days", np.ones(len(day), bool)), ("without doubtful days", good(day))):
        print(f" {rule}")
        heading_tables.course("all pairs", day, z, m)
        for side, k in (("same side", z[:, 0] > .5), ("opposite sides", z[:, 0] < -.5)):
            heading.line(f"product, {side}", day[m & k], (z[:, 2] * z[:, 1])[m & k], z[m & k, 2])
    print("pace, Savannah Deep and Wilmington")
    d = pace.read([str(ADEON / "pace-test-third.csv")])
    for rule, m in (("all days", np.ones(len(d["pace"]), bool)), ("without doubtful days", good(d["station_day"]))):
        e = {k: v[m] for k, v in d.items()}
        p = pace.pairs(e)
        x = pace.centred(e, p)
        s = pace.line(rule, e, x, p)[0]
        v = pace.strangers(e, x, p)
        print(f"  {'whales of other days':40s} {v.mean():+.2f}  95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")
    if tracks:
        print("side by side, Blake Escarpment and others 2019-2020")
        files = [f for name in ("ble705", "sav679", "wil532") for f in formation.read(Path(tracks) / f"{name}.pkl") if len(f["v"]) > 1]
        for rule, kept in (("all days", files), ("without doubtful days", [f for f in files if which.kind(f["day"], table) != "doubtful"])):
            rows = formation.pair_minutes(kept)
            n, w = formation.score(rows, np.array([formation.course(f["v"]) for f in kept]))
            s, ci, days, *_ = formation.boot(np.array([kept[int(i)]["day"] for i in rows[:, 0]]), n, w)
            rng, null = np.random.default_rng(0), []
            for _ in range(500):
                a, b = formation.score(rows, formation.random_courses(kept, rng))
                null.append(a.sum() / b.sum())
            print(f"  {rule:26s} {s:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}), {len(rows)} pair-minutes, {days} days. Random courses {np.mean(null):+.3f}, one in {501 / (1 + (np.array(null) <= s).sum()):.0f} as low")


if __name__ == "__main__":
    main(*sys.argv[1:2])
