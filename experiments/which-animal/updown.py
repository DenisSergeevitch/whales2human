"""Going down or up together, without the days of other animals: the whole published test once more, and the season in which we had found it.

    python3 updown.py count TRACKS      days, pairs and weight by the kind of day. No score
    python3 updown.py score TRACKS      see "Second step" in plan.md
    python3 updown.py score TRACKS 1    the planned seasons only

TRACKS holds NAME.pkl of ../adeon/scan.py. The published program does the work (../moves-together/moves.py), here it only gets fewer days."""
import sys
from pathlib import Path

import numpy as np

import which

sys.path.insert(0, str(which.HERE.parent / "moves-together"))
import moves  # noqa: E402

SEASONS = {"2017-2018 and 2019-2020": "ble705 sav679 wil532 ble501 ble508 sav505 sav510 wil379 wil511", "2018-2019": "ble384 sav509 wil504"}


def by_day(rows):
    seen, boot = [], moves.boot
    moves.boot = lambda day, num, den: seen.append((day, num, den)) or boot(day, num, den)
    moves.score(rows, "vertical", "near")
    moves.boot = boot
    day, num, den = seen[0]
    u, i = np.unique(day, return_inverse=True)
    return u, np.bincount(i, den), np.bincount(i, num)


def main(what, tracks, first=len(SEASONS)):
    table = which.kinds()
    for season, names in list(SEASONS.items())[:int(first)]:
        files = [f for f in moves.vertical.load([str(Path(tracks) / f"{n}.pkl") for n in names.split()]) if len(f["whales"])]
        moves.usual(files)
        day, w, n = by_day(moves.pairs(files))
        k = np.array([which.kind(d, table) for d in day])
        print(f"{season}: " + ", ".join(f"{q} {(k == q).sum()} days, {w[k == q].sum() / w.sum():.0%} of the weight" for q in ("sure", "open", "doubtful")), flush=True)
        if what == "count":
            continue
        keep = k != "doubtful"
        r = np.array([n[m].sum() / w[m].sum() for m in which.random_sets(w, w[~keep].sum(), np.random.default_rng(1))])
        for name, m in (("all days", keep | True), ("without doubtful days", keep), ("doubtful days alone", ~keep)):
            a, lo, hi = which.drawn(w[m], n[m])
            f = which.factor(w[m])
            print(f"  {name:24s} {a:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {a - f * (a - lo):+.3f} to {a + f * (hi - a):+.3f}, {m.sum()} days" + (f", as low after random days {(r <= a).mean():.3f}" if name.startswith("without") else ""))
        files = [f for f in files if which.kind(f["day"], table) != "doubtful"]
        moves.usual(files)                                                         # what is usual at a depth, now without those days too
        e, lo, hi, days, pairs, _ = moves.score(moves.pairs(files), "vertical", "near")
        print(f"  the published program on the kept days alone: {e:+.3f} ({lo:+.3f} to {hi:+.3f}), {pairs} pairs on {days} days")
        for name, away in (("three days away or more", (72, 1e9)), ("0.2 to 1.5 hours away", (.2, 1.5))):
            z = np.array([moves.score(moves.pairs(files, 0, s, away), "vertical", "near")[:3] for s in range(100)])
            print(f"  second whale {name}: {z[:, 0].mean():+.3f}, 95% of draws below {np.percentile(z[:, 0], 95):+.3f}, interval on average {z[:, 1].mean():+.3f} to {z[:, 2].mean():+.3f}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
