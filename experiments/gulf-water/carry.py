"""Could water that carries all whales alike make the shared course inside the Gulf of Maine (T-2233)? See plan.md

    python3 carry.py trial                  made-up currents of one speed, no model: how fast must the water be
    python3 carry.py score currents.csv.gz  the planned score, once

One whale of each pair is replaced by a whale of another day, heard within 20 degrees of its bearing. Then both are carried by the same water, that of the
model at this recorder at a random moment of the same season. Distances are not known. A whale that swims SPEED in a random direction and drifts by so much
must be so far away, and the water moves its bearing accordingly.

Strangers come from the same recorder. As first scored they came from the same station, which had more than one. With --as-scored at the end it does that again."""
import collections
import csv
import datetime as dt
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
sys.path.insert(0, str(HERE.parent / "aeon"))
import far as F                                                                       # noqa: E402
from again import AWAY, NEAR, when                                                    # noqa: E402

INSIDE = ["inner-tracks", "course-tracks", "again-tracks", "third-tracks"]             # all recorders inside the Gulf with two whales at once
ENTRANCE = ["tracks", "last-tracks", "sides-tracks"]                                   # the Northeast Channel, no vote
PLACE = {"aeon1": "entrance", "aeon2": "second", "aeon3": "georges", "aeon4": "jordan", "aeon5": "wilkinson"}
SPEED, FAST, SEASON, RANGE, TRIES = 1.0, 1.5, 45, (300.0, 10000.0), 2000
AS_SCORED = "--as-scored" in sys.argv                                               # strangers of the same place, as first scored, and not of the same recorder
if AS_SCORED:
    sys.argv.remove("--as-scored")
DEG = np.degrees(1) * 60                                                               # radians a second to degrees a minute


def rate(w):
    """drift in degrees a minute and its error, as far.drift has it"""
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = (t @ w[:, 1]) / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return b, float(np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t)))


def ear(name, station_day):
    """what counts as one recorder: a place can have had several, each with its own zero for bearings, some of them the other way round"""
    return station_day[:-8] if AS_SCORED else station_day[:-8] + " " + name.split("/")[-1].split(".")[0]


class Pairs:
    def __init__(self, names):
        files = {}
        for p in names:
            files.update({k: v for k, v in F.read(HERE.parent / "aeon" / f"{p}.csv.gz")[0].items() if k[1][:5] in PLACE and (k[1][:5] == "aeon1") == (names is ENTRANCE)})
        pool = [(ear(n, d), when(d), w[:, 1].mean(), *rate(w)) for (n, d), v in files.items() for w in v if len(w) >= 4]
        ps, pd, pb, pr, pe = (np.array([p[k] for p in pool]) for k in range(5))
        self.pool, self.rows = np.column_stack([pb, pr, pe]), []
        for (name, d), whales in files.items():
            for i, a in enumerate(whales):
                for b in whales[:i]:
                    lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                    p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                    if hi - lo < F.OVERLAP or min(len(p), len(q)) < 4:
                        continue
                    gap = float(F.turn(p[:, 1].mean() - q[:, 1].mean()))
                    if abs(gap) >= F.APART:
                        near = [np.flatnonzero((ps == ear(name, d)) & (abs(pd - when(d)) >= AWAY) & (abs(F.turn(pb - x[:, 1].mean())) < NEAR)) for x in (p, q)]
                        self.rows.append(((name, d), np.cos(np.radians(gap)), (p[:, 1].mean(), *rate(p)), (q[:, 1].mean(), *rate(q)), near))
        self.season = np.array([dt.date.fromordinal(when(r[0][1])).timetuple().tm_yday for r in self.rows])
        y = np.array([c * z(a[1] / a[2]) * z(b[1] / b[2]) for _, c, a, b, _ in self.rows])
        self.likeness = y.sum() / abs(y).sum()

    def tries(self, water, factor, speed, n, seed):
        """likeness of strangers in common water. water: place to (day of the year, east, north)"""
        rng = np.random.default_rng(seed)
        use = [(r, water[PLACE[r[0][1][:5]]], s) for r, s in zip(self.rows, self.season) if len(r[4][0]) or len(r[4][1])]
        when_ = [np.flatnonzero(abs((w[:, 0] - s + 182) % 365 - 182) <= SEASON) for _, w, s in use]
        out = np.zeros(n)
        for t in range(n):
            turn, moment, top, low = {}, {}, 0.0, 0.0
            for (key, c, a, b, near), w, m in zip((u[0] for u in use), (u[1] for u in use), when_):
                o = [(keep, k) for keep, k in ((b, near[0]), (a, near[1])) if len(k)]
                keep, k = o[rng.integers(len(o))]
                other = self.pool[k[rng.integers(len(k))]]
                site = key[1][:-8]
                f = turn.setdefault(site, rng.uniform(0, 2 * np.pi))
                e = moment.setdefault(key, w[m[rng.integers(len(m))], 1:]) * factor
                x = c
                for g, d, err in (keep, other):
                    q = np.radians(g) + f
                    r = np.clip(speed * abs(np.sin(rng.uniform(0, np.pi))) * DEG / max(abs(d), 1e-6), *RANGE)
                    x *= z((d + DEG * (e[1] * np.cos(q) - e[0] * np.sin(q)) / r) / err)
                top += x
                low += abs(x)
            out[t] = top / low
        return out


def z(x):
    return np.clip(x, -F.CUT, F.CUT)


def show(name, x, s):
    print(f"    {name:62s} {x.mean():+.3f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), as high as the whales in {(x >= s).mean():.1%}", flush=True)
    return (x >= s).mean()


def even(v):
    """water of one speed, from all sides"""
    a = np.linspace(0, 2 * np.pi, 361)[:-1]
    w = np.column_stack([np.tile(np.arange(1, 366), 360), np.repeat(v * np.cos(a), 365), np.repeat(v * np.sin(a), 365)])
    return dict.fromkeys(PLACE.values(), w)


def model(path):
    out = {"mean": collections.defaultdict(list), "top": collections.defaultdict(list)}
    for r in csv.DictReader(gzip.open(path, "rt")):
        d = dt.date.fromisoformat(r["time"][:10]).timetuple().tm_yday
        for k in out:
            out[k][r["place"]].append((d, float(r[f"{k}_east"]), float(r[f"{k}_north"])))
    return {k: {p: np.array(v) for p, v in x.items()} for k, x in out.items()}


if __name__ == "__main__":
    P = Pairs(INSIDE)
    print(f"inside the Gulf: {len(P.rows)} pairs, likeness {P.likeness:+.3f}")
    if sys.argv[1] == "trial":
        show("no water", P.tries(even(0.0), 1, SPEED, TRIES, 1), P.likeness)
        for speed in (1.2, 1.0, 0.8):
            print(f"  whales swim {speed} m/s")
            for v in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.3):
                show(f"water of {v} m/s, from all sides", P.tries(even(v), 1, speed, 500, 2), P.likeness)
        sys.exit()
    W = model(sys.argv[2])
    for k, name in (("mean", "mean of 100 to 200 m"), ("top", "strongest level below 50 m")):
        print(f"  model, {name}, m/s: " + ", ".join(f"{p} {np.hypot(*v[:, 1:].T).mean():.2f} (fastest of {len(v)}: {np.hypot(*v[:, 1:].T).max():.2f})" for p, v in sorted(W[k].items())))
    print("WATER OF THE MODEL AT A RANDOM MOMENT OF THE SEASON")
    ok = [show(f"{name}, times {f}", P.tries(W[k], f, SPEED, TRIES, 3), P.likeness) < 0.05
          for k, name in (("mean", "mean of 100 to 200 m"), ("top", "strongest level below 50 m")) for f in (1, FAST)]
    print("  BY THE RULE:", "WATER ALONE DOES NOT MAKE IT" if all(ok) else "WATER ALONE STAYS POSSIBLE")
    print("no vote: how much stronger must it be")
    for k in ("mean", "top"):
        for f in (2, 3, 4, 6):
            show(f"{k}, times {f}", P.tries(W[k], f, SPEED, 500, 4), P.likeness)
    for speed in (0.8, 1.2):
        show(f"strongest level, times {FAST}, whales swim {speed} m/s", P.tries(W["top"], FAST, speed, 1000, 5), P.likeness)
    E = Pairs(ENTRANCE)
    print(f"no vote, the entrance, where the tide is known to show: {len(E.rows)} pairs, likeness {E.likeness:+.3f}")
    show("no water", E.tries(W["mean"], 0, SPEED, 300, 6), E.likeness)
    show("mean of 100 to 200 m", E.tries(W["mean"], 1, SPEED, 300, 6), E.likeness)
