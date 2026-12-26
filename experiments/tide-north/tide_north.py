"""Do the whales at the entrance to the Gulf of Maine go with the tide or against it? See plan.md.

  python3 tide_north.py plant                     made-up tides in shuffled whales: does the program find their direction, and how often does it say yes to nothing?
  python3 tide_north.py score 2022:NORTH:SENSE 2023:NORTH:SENSE 2024:NORTH:SENSE      once. NORTH and SENSE (1 clockwise, -1 the other way round) come from ships

The whales are those of ../whale-minutes/minutes, the current is that of ../tide/tides.json. Nothing here knows of ships but the numbers given."""

import collections
import csv
import gzip
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
M2 = 12.4206012  # hours
FEWEST, CUT, LEAST = 4, 3.0, 0.05  # minutes with a bearing; largest drift over its error, as in ../adeon/far.py; degrees of scatter
SEASONS = ("2022", "2023", "2024")


def turn(a):
    return (np.asarray(a) + 180) % 360 - 180


def whales(season):
    """For each whale the hour since 2020 began, its bearing in the middle, and how fast the bearing changes over the error of that"""
    tracks = collections.defaultdict(list)
    with gzip.open(HERE.parent / "whale-minutes" / "minutes" / f"{season}.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["bearing"]:
                tracks[r["recording"], r["whale"]].append((float(r["minute"]) + 0.5, float(r["bearing"])))
    out = []
    for (recording, _), rows in tracks.items():
        t, b = np.array(sorted(rows)).T
        if len(t) < FEWEST:
            continue
        b, t0 = np.degrees(np.unwrap(np.radians(b))), t.mean()
        t = t - t0
        slope = t @ b / (t @ t)
        rest = b - b.mean() - slope * t
        error = np.sqrt(max(rest @ rest / (len(t) - 2), LEAST**2) / (t @ t))
        begin = (
            np.datetime64(f"{recording[:4]}-{recording[4:6]}-{recording[6:8]}T{recording[9:11]}:{recording[11:13]}:{recording[13:15]}")
            - np.datetime64("2020-01-01")
        ) / np.timedelta64(1, "h")
        out.append((begin + t0 / 60, b.mean(), np.clip(slope / error, -CUT, CUT)))
    return np.array(out).T


def flow(tide, h):
    """East and north of the main lunar tide at these hours, m/s"""
    p = 2 * np.pi * h / M2
    return [tide[k]["M2"][0] * np.cos(p) + tide[k]["M2"][1] * np.sin(p) for k in "uv"]


def columns(tide, h, b):
    """What a whale's bearing would do: a constant, a steady current, a recorder that turns with the tide, and the tide, for a recorder whose zero looks north and one whose zero
    looks west (north at bearing 0 and at bearing 90)"""
    r, p, (u, v) = np.radians(b), 2 * np.pi * h / M2, flow(tide, h)
    return np.stack([np.ones(len(h)), np.cos(r), np.sin(r), np.cos(p), np.sin(p), u * np.cos(r) - v * np.sin(r), u * np.sin(r) + v * np.cos(r)], 1)


def fit(tide, h, b, z):
    """The bearing at which north would lie if the whales went with the current, and the share of the spread that the tide explains"""
    X = columns(tide, h, b)
    w = np.linalg.lstsq(X, z, rcond=None)[0]
    without = z - X[:, :5] @ np.linalg.lstsq(X[:, :5], z, rcond=None)[0]
    return np.degrees(np.arctan2(w[6], w[5])), 1 - ((z - X @ w) ** 2).sum() / (without @ without)


def sensed(b, z, sense):
    """Bearings that grow clockwise. In a mirrored array the two level arms are swapped"""
    return (b, z) if sense == 1 else (90 - b, -z)


def interval(tide, h, b, z, reps=2000, seed=0):
    """95% of the directions when whole weeks are drawn"""
    rng, week = np.random.default_rng(seed), np.unique(h // 168, return_inverse=True)[1]
    X = np.column_stack([columns(tide, h, b), z])
    parts = np.stack([X[week == k].T @ X[week == k] for k in range(week.max() + 1)])
    whole, out = fit(tide, h, b, z)[0], []
    for _ in range(reps):
        G = parts[rng.integers(len(parts), size=len(parts))].sum(0)
        w = np.linalg.solve(G[:7, :7], G[:7, 7])
        out.append(turn(np.degrees(np.arctan2(w[6], w[5])) - whole))
    return np.percentile(out, [2.5, 97.5])


def chance(total, n, draws=1_000_000, seed=0):
    """How often do n norths taken at random agree as well?"""
    return (np.cos(np.random.default_rng(seed).uniform(0, 2 * np.pi, (draws, n))).sum(1) >= total).mean()


def verdict(off):
    """off: degrees between the direction of the whales' swing and that of the current, one for each recorder"""
    total, n = np.cos(np.radians(off)).sum(), len(off)
    p, against = chance(total, n), chance(-total, n)
    if n < 2:
        return "TOO FEW RECORDERS WITH A NORTH", p, against
    if p <= 0.05 and max(abs(off)) < 90:
        return "WITH THE CURRENT", p, against
    if against <= 0.05 and min(abs(off)) > 90:
        return "AGAINST THE CURRENT", p, against
    return "CANNOT TELL", p, against


def plant():
    tide, rng = json.loads((HERE.parent / "tide" / "tides.json").read_text()), np.random.default_rng(1)
    data = {s: whales(s) for s in SEASONS}
    print("whales", {s: len(d[0]) for s, d in data.items()})
    for share in (0.0, 0.01, 0.02, 0.03):
        misses, says, widths = [], collections.Counter(), []
        for _ in range(200):
            off = []
            for h, b, z in data.values():
                z, north = rng.permutation(z), rng.uniform(-180, 180)
                X = columns(tide, h, b)
                swing = X[:, 5] * np.cos(np.radians(north)) + X[:, 6] * np.sin(np.radians(north))
                z = np.clip(z + swing / swing.std() * z.std() * np.sqrt(share / (1 - share)), -CUT, CUT)
                off.append(float(turn(fit(tide, h, b, z)[0] - north)))
            misses += off
            says[verdict(np.array(off))[0]] += 1
            if len(widths) < 6 and share:
                widths.append(np.ptp(interval(tide, h, b, z, 200)))
        print(
            f"tide explains {share:.0%}: half of the directions within {np.median(np.abs(misses)):.0f} degrees, 95% within {np.percentile(np.abs(misses), 95):.0f}",
            f"| the rule says {dict(says)} in 200 tries" + (f" | interval of one recorder {np.mean(widths):.0f} degrees wide" if widths else ""),
            flush=True,
        )


def score(given):
    tide, off = json.loads((HERE.parent / "tide" / "tides.json").read_text()), []
    for word in given:
        season, north, sense = word.split(":")
        h, b, z = whales(season)
        for name, s in (("as ships say", int(sense)), ("the other way round, no vote", -int(sense))):
            bearing, drift = sensed(b, z, s)
            at, share = fit(tide, h, bearing, drift)
            lo, hi = interval(tide, h, bearing, drift)
            miss = float(turn(at - float(north)))
            print(
                f"{season}, turning sense {name}: {len(h)} whales, the tide explains {share:.2%}, north by the whales {at:+.0f} ({at + lo:+.0f} to {at + hi:+.0f}), by ships {north}: apart {miss:+.0f} degrees",
                flush=True,
            )
            if s == int(sense):
                off.append(miss)
    says, p, against = verdict(np.array(off))
    print(f"norths at random agree as well with a whale that goes with the current in {p:.2%}, against it in {against:.2%}")
    print("BY THE RULE:", says)


if __name__ == "__main__":
    if sys.argv[1:] == ["plant"]:
        plant()
    elif sys.argv[1:2] == ["score"] and len(sys.argv) > 2:
        score(sys.argv[2:])
    else:
        sys.exit(__doc__)
