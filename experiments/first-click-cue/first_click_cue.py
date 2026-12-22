"""When two companions resume hunting together, can the first click have told the second whale to leave?

first_click_cue.py clall.txt --plan   how many joint starts there are; no delays, no depths
first_click_cue.py clall.txt          the score

Pairs and clocks come from ../hunt-together. Prints no click times. Rules: plan.md
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hunt-together"))
import hunt_together as h  # noqa: E402

cs = h.cs
SILENT, WITHIN = 300, 600       # seconds: both lists silent before the first click, second whale's train begins within
TRAIN = 10                      # clicks in 60 s that make a train
FAST = 2.0                      # m/s, faster than a sperm whale usually descends
SOUND = 1500.0


def trains(t):
    """First click of every train that follows at least five silent minutes on the same list."""
    n = np.searchsorted(t, t + 60) - np.arange(len(t))
    return np.flatnonzero((n >= TRAIN) & (np.diff(t, prepend=-np.inf) > SILENT))


def joint(clicks, groups, date):
    """Joint starts: (first list, delay to the second list's first click, second tag's depth then, listed on both, second's own click)."""
    out = []
    for number, g in enumerate(groups):
        for a, b in combinations(g, 2):
            w = {}
            for t in (a, b):
                own, z = clicks[t]
                lo, hi = cs.SPAN.get((date, number, t), (0, np.inf))
                k = (own >= lo) & (own <= hi) & (own + g[t] >= cs.QUIET.get(date, -np.inf))
                w[t] = own[k] + g[t], z[k]
            s = max(v[0][0] for v in w.values())
            starts = sorted((w[t][0][i], t, i) for t in (a, b) for i in trains(w[t][0]))
            used = set()
            for (t0, x, i), (t1, y, j) in zip(starts, starts[1:]):
                if x == y or t1 - t0 > WITHIN or (x, i) in used or t0 - SILENT < s:
                    continue
                other = w[y][0]
                if ((other >= t0 - SILENT) & (other < t0 - 3)).any():
                    continue
                used |= {(x, i), (y, j)}
                shared = min(np.abs(cs.shared(w[y][0], w[x][0]) - t1), default=np.inf) < 60
                out.append((date, (a, b), t1 - t0, w[y][1][j], bool(shared)))
    return out


def gone_share(rows, speed=FAST):
    v = [r[3] / speed > r[2] for r in rows if np.isfinite(r[3])]
    return np.mean(v) if v else np.nan


def unrelated(clicks, rng):
    """The same count when the second and later tags of each group are moved by 20 to 90 minutes, so that starts meet by luck."""
    rows = []
    for d, groups in h.NEAR.items():
        moved = [{t: o + (rng.choice([-1, 1]) * rng.uniform(1200, 5400) if k else 0) for k, (t, o) in enumerate(g.items())} for g in groups]
        rows += joint(clicks, moved, d)
    return len(rows), gone_share(rows)


def verdict(share, low):
    return "the first click is not the cue" if share >= .8 and low >= .5 else "it may be" if share < .5 else "mixed"


def main():
    clicks = cs.read(Path(sys.argv[1]))
    rows = [r for d, g in h.NEAR.items() for r in joint(clicks, g, d)]
    dates = [r[0] for r in rows]
    if sys.argv[2:] == ["--plan"]:
        print(f"  {len(rows)} joint starts on {len(set(dates))} dates, {sum(r[4] for r in rows)} of them beside clicks on both lists")
        print("  " + ", ".join(f"{d} {dates.count(d)}" for d in h.NEAR))
        return
    delay, depth = np.array([r[2] for r in rows]), np.array([r[3] for r in rows])
    both = np.array([r[4] for r in rows])
    rng = np.random.default_rng(20261222)
    for name, use in (("all", np.ones(len(rows), bool)), ("on both lists", both), ("on one list only", ~both)):
        for speed in (FAST, 3.0):
            gone = depth / speed > delay
            use_ok = use & np.isfinite(depth)
            by = [gone[use_ok & (np.array(dates) == d)] for d in sorted(set(dates))]
            by = [v for v in by if len(v)]
            boot = [np.mean(np.concatenate([by[k] for k in rng.integers(len(by), size=len(by))])) for _ in range(4999)]
            share, low = gone[use_ok].mean(), np.quantile(boot, .05)
            line = f"  {name:17s} at {speed:.0f} m/s: already gone in {gone[use_ok].sum()} of {use_ok.sum()} ({share:.0%}, dates resampled at least {low:.0%})"
            print(line + ("  -> " + verdict(share, low) if name == "all" and speed == FAST else ""))
    luck = np.array([unrelated(clicks, rng) for _ in range(199)])
    print(f"  one whale's day moved by 20 to 90 min: {luck[:, 0].mean():.0f} joint starts instead of {len(rows)} "
          f"(as many in {(luck[:, 0] >= len(rows)).sum()} of 199), already gone in {np.nanmean(luck[:, 1]):.0%} "
          f"(as often in {(luck[:, 1] >= gone_share(rows)).sum()} of 199)")
    print(f"  second whale's depth at its first click: median {np.nanmedian(depth):.0f} m; delay: median {np.median(delay):.0f} s")
    slack = depth / FAST - delay
    late = ~(slack > 0) & np.isfinite(depth)
    after = -slack[late]        # counts only: single delays are not ours to publish
    print(f"  the {late.sum()} that could have heard it first left at the earliest within 1 min {(after < 60).sum()}, "
          f"1 to 3 min {((after >= 60) & (after < 180)).sum()}, later {(after >= 180).sum()}")


if __name__ == "__main__":
    main()
