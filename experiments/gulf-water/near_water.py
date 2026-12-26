"""Could water alone make the shared course inside the Gulf, with distances that were measured there? See plan-near-water.md

    python3 near_water.py count                     whales, ranges and pairs, nothing about likeness
    python3 near_water.py score currents.csv.gz     the planned score, once
    python3 near_water.py nearer currents.csv.gz    after the score: the same if every whale were nearer than late.py says

As carry.py, but nothing is assumed about how fast a whale swims. A stranger brings its own drift and its own range. A whale of the pair whose range is
unknown gets the range of a whale of the same place that drifts about as fast.

Strangers near a bearing come from the same recorder. As first scored they came from any recorder of the place, though bearings of two recorders cannot be compared.
With --as-scored at the end it does that again. With --distances the ranges are those of @lemonleks (measured/ranges.csv) without Wilkinson Basin."""
import csv
import gzip
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "adeon"))
sys.path.insert(0, str(HERE.parent / "aeon"))
import far as F                                                                       # noqa: E402
from again import AWAY, NEAR, when                                                    # noqa: E402
from carry import AS_SCORED, DEG, FAST, PLACE, SEASON, Pairs, ear, model, rate, z      # noqa: E402

TRACKS, RANGES = HERE.parent / "aeon" / "built-inside.csv.gz", HERE / "ranges.csv"
THEIRS = "--distances" in sys.argv
if THEIRS:
    sys.argv.remove("--distances")
    RANGES = HERE / "measured" / "ranges.csv"
ALIKE, FEW, TRIES, LIMIT = 10, 5, 4000, 0.05                                          # whales with the nearest drift; strangers wanted near the bearing; tries; the rule


def ranges():
    """recording and whale -> range. @lemonleks asks not to use theirs in Wilkinson Basin"""
    return {(r["recording"], int(r["whale"])): float(r["range_m"]) for r in csv.DictReader(open(RANGES)) if not (THEIRS and r["station_day"].startswith("aeon5"))}


def whales():
    """recording and day -> list of (whale, track)"""
    out = defaultdict(lambda: defaultdict(list))
    with gzip.open(TRACKS, "rt") as f:
        for r in csv.DictReader(f):
            out[r["recording"], r["station_day"]][int(r["whale"])].append((float(r["second"]), float(r["bearing"])))
    return {k: [(i, np.array(w)) for i, w in sorted(v.items())] for k, v in out.items()}


class Measured:
    def __init__(self):
        far = ranges()
        files, pool, self.rows, own, self.any = whales(), [], [], [], [0, 0]
        for (name, day), v in files.items():
            pool += [(PLACE[day[:5]], when(day), w[:, 1].mean(), *rate(w), far[name, i]) for i, w in v if (name, i) in far and len(w) >= 4]
            own += [ear(name, day)] * (len(pool) - len(own))
        self.total = sum(map(len, files.values()))
        place, own = np.array([p[0] for p in pool]), np.array(own)
        self.pool = np.array([p[1:] for p in pool])                                   # day, bearing, drift, its error, range
        for (name, day), v in files.items():
            for a, (i, one) in enumerate(v):
                for j, two in v[:a]:
                    lo, hi = max(one[0, 0], two[0, 0]), min(one[-1, 0], two[-1, 0])
                    p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (one, two))
                    if hi - lo < F.OVERLAP or min(len(p), len(q)) < 4:
                        continue
                    gap = float(F.turn(p[:, 1].mean() - q[:, 1].mean()))
                    if abs(gap) < F.APART:
                        continue
                    away, side = abs(self.pool[:, 0] - when(day)) >= AWAY, []
                    here = np.flatnonzero((place == PLACE[day[:5]]) & away)
                    alone = len(here) < FEW
                    if alone:
                        here = np.flatnonzero(abs(self.pool[:, 0] - when(day)) >= AWAY)      # a place without ranges takes those of the others
                    mine = here if AS_SCORED else np.flatnonzero((own == ear(name, day)) & away)      # bearings of two recorders cannot be compared, drifts and ranges can
                    for k, x in ((i, p), (j, q)):
                        b, (d, e) = x[:, 1].mean(), rate(x)
                        off = abs(F.turn(self.pool[mine, 1] - b))
                        near = mine[off < NEAR] if (off < NEAR).sum() >= FEW else mine[np.argsort(off)[:FEW]]
                        if len(near) < FEW:
                            near = here                                                   # a recorder without enough ranges takes any whale of its place
                            self.any[alone] += 1
                        same = here[np.argsort(abs(abs(self.pool[here, 2]) - abs(d)))[:ALIKE]]
                        side.append((b, d, e, far.get((name, k)), near, self.pool[same, 4]))
                    self.rows.append((day, np.cos(np.radians(gap)), side))
        self.day = np.array([when(r[0]) for r in self.rows])
        u = np.unique(self.day)
        self.unit = np.searchsorted(u[np.r_[True, np.diff(u) > 1]], self.day, side="right") - 1    # runs of dates
        self.real = np.array([c * z(a[1] / a[2]) * z(b[1] / b[2]) for _, c, (a, b) in self.rows])
        self.season = np.array([date.fromordinal(int(d)).timetuple().tm_yday for d in self.day])

    def tries(self, water, factor, n, seed):
        """products of made-up pairs, tries by pairs"""
        rng, out = np.random.default_rng(seed), np.zeros((n, len(self.rows)))
        when_ = [np.flatnonzero(abs((water[PLACE[r[0][:5]]][:, 0] - s + 182) % 365 - 182) <= SEASON) for r, s in zip(self.rows, self.season)]
        for t in range(n):
            turn, moment = {}, {}
            for k, ((day, c, side), m) in enumerate(zip(self.rows, when_)):
                f, w = turn.setdefault(day[:-8], rng.uniform(0, 2 * np.pi)), water[PLACE[day[:5]]]
                if day not in moment:
                    moment[day] = w[m[rng.integers(len(m))], 1:] * factor             # one moment of the model for all pairs of a day
                e, swap, x = moment[day], rng.integers(2), c
                for s, (b, d, err, r, near, same) in enumerate(side):
                    if s == swap:
                        _, _, d, err, r = self.pool[near[rng.integers(len(near))]]
                    elif r is None:
                        r = same[rng.integers(len(same))]
                    q = np.radians(b) + f
                    x *= z((d + DEG * (e[1] * np.cos(q) - e[0] * np.sin(q)) / r) / err)
                out[t, k] = x
        return out

    def reach(self, made, seed=9, leave=None):
        """how often are the made-up pairs as much alike as the real ones, with the same runs of dates drawn for both?"""
        rng, keep = np.random.default_rng(seed), self.unit != leave
        units, n = np.unique(self.unit[keep]), 0
        lots = [np.flatnonzero(self.unit == u) for u in units]
        for x in made:
            k = np.concatenate([lots[i] for i in rng.integers(len(units), size=len(units))])
            n += x[k].sum() / abs(x[k]).sum() >= self.real[k].sum() / abs(self.real[k]).sum()
        return n / len(made)


def nearer(path):
    W = model(path)
    for by in (1, 1.25, 1.5, 2):
        P = Measured()
        P.pool[:, 4] /= by
        P.rows = [(day, c, [(b, d, e, r and r / by, near, same / by) for b, d, e, r, near, same in side]) for day, c, side in P.rows]
        top = int(np.bincount(P.unit, abs(P.real)).argmax())
        for name, k in (("mean of 100 to 200 m", "mean"), ("strongest level below 50 m", "top")):
            made = P.tries(W[k], 1, TRIES, 3)
            print(f"distances divided by {by}, {name}: as much alike as the whales in {P.reach(made):.1%}, without the heaviest run {P.reach(made, leave=top):.1%}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "nearer":
        sys.exit(nearer(sys.argv[2]))
    P = Measured()
    known = np.array([sum(s[3] is not None for s in r[2]) for r in P.rows])
    print(f"inside the Gulf: {P.total} whales, {len(P.pool)} with a range; {len(P.rows)} pairs in {P.unit.max() + 1} runs of dates, both ranges known {(known == 2).sum()}, one {(known == 1).sum()}")
    if sys.argv[1] == "count":
        off = [max(abs(F.turn(P.pool[s[4], 1] - s[0]))) for r in P.rows for s in r[2]]
        print(f"{len(off)} sides of pairs, {sum(P.any)} without five whales at the recorder, of them {P.any[0]} with strangers from anywhere in the place and {P.any[1]} from the other places, {sum(o > NEAR for o in off)} with a stranger farther off than {NEAR} degrees", file=sys.stderr)
        sys.exit()
    W, load = model(sys.argv[2]), np.bincount(P.unit, abs(P.real))
    top = int(load.argmax())
    first = P.day[P.unit == top]
    print(f"likeness of the whales {P.real.sum() / abs(P.real).sum():+.3f}; heaviest run of dates {load.max() / load.sum():.0%} of the weight, {date.fromordinal(int(first.min()))} to {date.fromordinal(int(first.max()))}")
    good = []
    for name, k, f in [("still water", "mean", 0)] + [(f"{n}, times {f}", k, f) for k, n in (("mean", "mean of 100 to 200 m"), ("top", "strongest level below 50 m")) for f in (1, FAST)]:
        made = P.tries(W[k], f, TRIES, 3)
        s, a, b = made.sum(1) / abs(made).sum(1), P.reach(made), P.reach(made, leave=top)
        print(f"  {name:44s} {s.mean():+.3f} ({np.percentile(s, 2.5):+.2f} to {np.percentile(s, 97.5):+.2f}), as much alike as the whales in {a:.1%}, without the heaviest run {b:.1%}", flush=True)
        if f:
            good.append((a < LIMIT, b < LIMIT))
    good = np.array(good)
    print("BY THE RULE:", "WATER ALONE DOES NOT MAKE IT" if good.all() else "WATER ALONE STAYS POSSIBLE", f"({good[:, 0].sum()} of 4 cases below 5%, {good[:, 1].sum()} of 4 without the heaviest run)")
