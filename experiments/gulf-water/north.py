"""If the tide carries the whales at the entrance of the Gulf of Maine, where must north be at each of the three recorders? See plan-north.md.

    python3 north.py power      made-up whales that the tide carries, or that swim against it: how well is north found
    python3 north.py predict    the prediction, in the bearings of T-2986 (../whale-minutes), from whales and a model of the tide alone
    python3 north.py score 2022:NORTH:SENSE 2023:NORTH:SENSE 2024:NORTH:SENSE     the rule. NORTH: the bearing of T-2986 at which ships put true north.
                                SENSE: 1 if these bearings grow clockwise, -1 if anticlockwise
    --as-scored with any of them: the tide as in the plan, by mistake along the axes of the model's grid, 32 degrees off

The fit is that of ../tide/carried.py, the model on time: drift of a whale against its bearing and the hour. It gives the turn of the array in which the
whales' extra motion is the current. Whales that swim against the tide give the opposite one."""
import collections
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tide"))
import carried as T

TRACKS = sorted((HERE.parent / "aeon").glob("*tracks.csv.gz"))
AS_SCORED = "--as-scored" in sys.argv                          # the tide with the axes of the grid, as in the plan. See axes.py
MODELS = {"GoMOFS, 100 to 200 m": "tides.json" if AS_SCORED else "tides-true.json", "NECOFS, middle water": "tides-necofs.json", "NECOFS, near the floor": "tides-necofs-bottom.json"}
if not AS_SCORED:
    MODELS["GoMOFS, fields files, at the recorder itself"] = "tides-fields.json"
    MODELS["measured, buoy N01, 98 to 102 m"] = "tides-buoy-n01.json"      # fitted by @sergey-nechaev, comment on #3410, 27 December 2026
REPS = 2000


def turned(a):
    return (np.asarray(a) + 180) % 360 - 180


def fit(h, b, z, tides, sense, weight=None):
    """turn of the array, degrees, and size of the motion. Columns before the tide as in carried.py: constant, steady current, a recorder that turns with M2"""
    X = np.column_stack([T.columns(h, b)[:, :5], T.across(b, *T.flow(tides, list(T.HOURS), h, sense))])
    w = np.ones(len(h)) if weight is None else weight
    k = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ z)[5:]
    return np.degrees(np.arctan2(-k[1], k[0])), np.hypot(*k)


def drawn(h, rng):
    """weeks drawn with replacement, as weights of the whales"""
    w = np.unique(h // 168, return_inverse=True)[1]
    return np.bincount(rng.integers(w.max() + 1, size=w.max() + 1), minlength=w.max() + 1)[w].astype(float)


def spread(h, b, z, tides, sense, seed=0, reps=REPS):
    """turn, and how far 95% of the draws of weeks lie from it on either side"""
    rng, (a, size) = np.random.default_rng(seed), fit(h, b, z, tides, sense)
    d = turned([fit(h, b, z, tides, sense, drawn(h, rng))[0] - a for _ in range(reps)])
    return a, size, d


def frames():
    """our bearings to those of T-2986: theirs = sign * ours + turn, from recordings in which both have one whale"""
    ours = collections.defaultdict(list)
    for path in TRACKS:
        for (name, day), whales in T.F.read(path)[0].items():
            unit, s = name.split(".")
            if unit in T.SEASON and day.startswith("aeon1") and len(whales) == 1:
                ours[T.SEASON[unit], s].append(whales[0])
    out = {}
    for unit, season in T.SEASON.items():
        theirs = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in csv.DictReader(gzip.open(HERE.parent / "whale-minutes" / "minutes" / f"{season}.csv.gz", "rt")):
            theirs[r["recording"]][r["whale"]].append(float(r["bearing"]))
        P = [(np.angle(np.exp(1j * np.radians(ours[season, s][0][:, 1])).mean()), np.angle(np.exp(1j * np.radians(next(iter(v.values())))).mean()))
             for s, v in theirs.items() if len(v) == 1 and len(ours.get((season, s), [])) == 1]
        p = np.array(P)
        best = None
        for sign in (1, -1):
            d = np.exp(1j * (p[:, 1] - sign * p[:, 0]))
            m = np.angle(d.mean())
            for _ in range(20):                                  # the middle, some recordings have two different whales
                near = abs(np.angle(d * np.exp(-1j * m))) < np.radians(20)
                m = np.angle(d[near].mean()) if near.any() else m
            off = abs(np.degrees(np.angle(d * np.exp(-1j * m))))
            if best is None or np.median(off) < best[2]:
                best = (sign, float(np.degrees(m)), float(np.median(off)), len(p), float((off < 10).mean()))
        out[unit] = best
    return out


def north(turn, unit, sense, frame):
    """bearing of true north in T-2986. The fit works with sense * MIRROR * ours, anticlockwise from east after the turn"""
    # true angle, anticlockwise from east = m * ours + turn. North is 90. sense -1 mirrors the current instead of the bearing, so the true angle is minus that
    m = T.MIRROR[unit]
    ours = m * (90 - turn) if sense == 1 else m * (-90 - turn)
    sign, off, *_ = frame[unit]
    return float(turned(sign * ours + off))


def clockwise(unit, sense, frame):
    """do the bearings of T-2986 grow clockwise, as on a compass, under this sense?"""
    return -T.MIRROR[unit] * sense * frame[unit][0] > 0


LIMIT = {3: 0.797, 2: 0.923}         # mean cosine that norths drawn at random reach in 2.5%


def score(given):
    u, h, b, z = T.table(TRACKS)
    frame, unit_of = frames(), {v: k for k, v in T.SEASON.items()}
    for model, f in MODELS.items():
        tides, c = json.load(open(HERE.parent / "tide" / f)), []
        print(model + ("" if model == "GoMOFS, 100 to 200 m" else ", no vote"))
        for g in given:
            season, true, way = g.split(":")
            unit = unit_of[season]
            sense = next(s for s in (1, -1) if clockwise(unit, s, frame) == (int(way) == 1))
            m = u == unit
            n = north(fit(h[m], b[m], z[m], tides, sense)[0], unit, sense, frame)
            c.append(np.cos(np.radians(float(true) - n)))
            print(f"    {season}: whales carried by the tide say {n:+.0f}, ships {float(true):+.0f}, apart {turned(float(true) - n):+.0f}")
        t, k = np.mean(c), LIMIT.get(len(c), 9)
        print(f"    MEAN COSINE {t:+.2f}, limit {k}: " + ("CARRIED BY THE TIDE" if t >= k else "AGAINST THE TIDE" if t <= -k else "NEITHER" if len(c) > 1 else "TOO FEW RECORDERS"))


if __name__ == "__main__":
    if sys.argv[1] == "score":
        sys.exit(score([g for g in sys.argv[2:] if not g.startswith("--")]))
    u, h, b, z = T.table(TRACKS)
    if sys.argv[1] == "power":
        tides = json.load(open(HERE.parent / "tide" / MODELS["GoMOFS, 100 to 200 m"]))
        rng = np.random.default_rng(5)
        for share in (0.02, 0.01, 0.005):
            for way in (1, -1):
                miss = []
                for _ in range(200):
                    for unit in T.SEASON:
                        m = u == unit
                        a = rng.uniform(-180, 180)
                        f = T.across(b[m], *T.flow(tides, list(T.HOURS), h[m], 1)) @ [np.cos(np.radians(a)), -np.sin(np.radians(a))]
                        y = rng.permutation(z[m])
                        y = np.clip(y + way * f / f.std() * y.std() * np.sqrt(share / (1 - share)), -T.F.CUT, T.F.CUT)
                        miss.append(abs(turned(fit(h[m], b[m], y, tides, 1)[0] - a)))
                miss = np.array(miss)
                print(f"tide makes {share:.1%} of the spread, whales go {'with' if way == 1 else 'against'} it: found with it (45 degrees) {(miss < 45).mean():.0%}, against it (135) {(miss > 135).mean():.0%}, middle miss {np.median(np.minimum(miss, 180 - miss)):.0f} degrees")
        sys.exit()
    frame = frames()
    for unit, (sign, off, miss, n, good) in frame.items():
        print(f"{T.SEASON[unit]} {unit}: bearings of T-2986 = {sign:+d} * ours {off:+.1f}, middle miss {miss:.1f} degrees, {n} recordings with one whale in both, {good:.0%} within 10")
    for model, f in MODELS.items():
        tides = json.load(open(HERE.parent / "tide" / f))
        for sense in (1, -1):
            print(f"{model}, sense {'as in our fit' if sense == 1 else 'the other one'}")
            for unit in T.SEASON:
                m = u == unit
                a, size, d = spread(h[m], b[m], z[m], tides, sense)
                n = north(a, unit, sense, frame)
                print(f"    {T.SEASON[unit]} {unit}: NORTH AT {n:+.0f} if the tide carries the whales, {turned(n + 180):+.0f} if they go against it. 95% of draws of weeks within {np.percentile(abs(d), 95):.0f} degrees. "
                      f"Bearings of T-2986 grow {'clockwise' if clockwise(unit, sense, frame) else 'ANTICLOCKWISE'}. {m.sum()} whales", flush=True)
