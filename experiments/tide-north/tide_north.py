"""Do the bearings of whales at the entrance to the Gulf of Maine swing the way the tide flows, or the opposite way? See plan.md.

  python3 tide_north.py plant                     made-up causes in shuffled whales: how often does the rule give which answer?
  python3 tide_north.py score 2022:NORTH:ERROR:SENSE 2023:... 2024:...      once. NORTH, its ERROR and SENSE (1 clockwise, -1 the other way round) come from ships

The whales are those of ../whale-minutes/minutes, the current is that of ../tide/tides.json. Nothing here knows of ships but the numbers given. For a mirrored recorder NORTH is that of the
bearings 90 - b, as `gulf.py north` of #3158 gives it."""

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
NEAR, HALF = 45, 90  # degrees
GRID = 31.99  # degrees. The table of the tide counts along the axes of the model's grid. At this station they lie turned by so much, says "angle" in the model's own files


def turn(a):
    return (np.asarray(a) + 180) % 360 - 180


def middle(a):
    """The mean direction, along the last axis"""
    return np.degrees(np.angle(np.exp(1j * np.radians(a)).mean(-1)))


def whales(season):
    """For each track the hour since 2020 began, its bearing in the middle, how fast the bearing changes over the error of that, and this error (degrees a minute)"""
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
        out.append((begin + t0 / 60, b.mean(), np.clip(slope / error, -CUT, CUT), error))
    return np.array(out).T


def model():
    """The main lunar tide of ../tide/tides.json, with the axes turned to true east and north. Until 26 December, 15:42 UTC, the axes of the grid passed for these (@abarsegov found it)"""
    tide, a = json.loads((HERE.parent / "tide" / "tides.json").read_text()), np.radians(GRID)
    u, v = (np.array(tide[k]["M2"]) for k in "uv")
    return {"u": {"M2": u * np.cos(a) - v * np.sin(a)}, "v": {"M2": u * np.sin(a) + v * np.cos(a)}}


def flow(tide, h):
    """East and north of the main lunar tide at these hours, m/s"""
    p = 2 * np.pi * h / M2
    return [tide[k]["M2"][0] * np.cos(p) + tide[k]["M2"][1] * np.sin(p) for k in "uv"]


def columns(tide, h, b, more=()):
    """What moves a bearing: a constant, a steady current, a turn in step with the tide, and last the tide itself, for a recorder with north at bearing 0 and for one with north at 90"""
    r, p, (u, v) = np.radians(b), 2 * np.pi * h / M2, flow(tide, h)
    return np.stack([np.ones(len(h)), np.cos(r), np.sin(r), np.cos(p), np.sin(p), *more, u * np.cos(r) - v * np.sin(r), u * np.sin(r) + v * np.cos(r)], 1)


class Recorder:
    """The sums for each week, so that weeks can be drawn or left out quickly"""

    def __init__(self, tide, h, b, more=()):
        self.X, week = columns(tide, h, b, more), np.unique(h // 168, return_inverse=True)[1]
        self.weeks = [np.flatnonzero(week == k) for k in range(week.max() + 1)]
        self.busiest = max(range(len(self.weeks)), key=lambda k: len(self.weeks[k]))

    def sums(self, z):
        Z = np.column_stack([self.X, z])
        return np.stack([Z[k].T @ Z[k] for k in self.weeks])

    @staticmethod
    def north(G):
        """The bearing at which north would lie if the bearings swung with the current"""
        w = np.linalg.solve(G[..., :-1, :-1], G[..., :-1, -1:])[..., 0]
        return np.degrees(np.arctan2(w[..., -1], w[..., -2]))

    def draws(self, parts, reps, rng):
        return self.north(parts[rng.integers(len(parts), size=(reps, len(parts)))].sum(1))


def answer(recorders, drifts, norths, errors, reps, rng):
    """How far each recorder is off, the mean of them, its 95% interval (weeks drawn anew, north of the ships within its error), the mean without the busiest week of each recorder,
    and what the rule says"""
    parts = [r.sums(z) for r, z in zip(recorders, drifts, strict=True)]
    off = np.array([turn(Recorder.north(p.sum(0)) - n) for p, n in zip(parts, norths, strict=True)])
    mean = float(middle(off))
    drawn = middle(np.stack([r.draws(p, reps, rng) - rng.normal(n, e, reps) for r, p, n, e in zip(recorders, parts, norths, errors, strict=True)], -1))
    low, high = np.percentile(turn(drawn - mean), [2.5, 97.5])
    without = float(middle(np.array([Recorder.north(np.delete(p, r.busiest, 0).sum(0)) - n for r, p, n in zip(recorders, parts, norths, strict=True)])))
    says = "CANNOT TELL" if len(off) > 1 else "TOO FEW RECORDERS WITH A NORTH"
    for name, to in (("THE SAME WAY AS THE CURRENT", 0), ("THE OPPOSITE WAY", 180)):
        a = turn(mean - to)
        if len(off) > 1 and abs(a) <= NEAR and a + low > -HALF and a + high < HALF and max(abs(turn(off - to))) < HALF and abs(turn(without - to)) < HALF:
            says = name
    return off, mean, low, high, without, says


def plant():
    tide, rng = model(), np.random.default_rng(3356)
    data = [whales(s) for s in SEASONS]
    recorders = [Recorder(tide, h, b) for h, b, *_ in data]
    along = np.linalg.svd(np.array([tide[k]["M2"] for k in "uv"]))[0][:, 0]  # the long axis of the tide, which is that of the channel
    print("tracks", {s: len(d[0]) for s, d in zip(SEASONS, data, strict=True)}, "| 1,000 tries for each line")
    for name, share, kind, *few in (
        ("nothing", 0, "tide"),
        ("nothing, two recorders", 0, "tide", 2),
        ("the tide, 1%", 0.01, "tide"),
        ("the tide, 2%", 0.02, "tide"),
        ("the tide, 3%", 0.03, "tide"),
        ("the tide turned by one unknown angle, the same in all years, 2%", 0.02, "turned"),
        ("whales that swim up and down the channel at an hour of their own, 2%", 0.02, "axis"),
        ("the tide in the busiest week of each recorder only, 2% of this week", 0.02, "week"),
    ):
        says, means = collections.Counter(), []
        for _ in range(1000):
            drifts, norths, angle = [], rng.uniform(-180, 180, 3), rng.uniform(0, 2 * np.pi)
            for (h, b, z, _), r, north in zip(data, recorders, norths, strict=True):
                n, a = np.radians(north), np.radians(b - north)
                f = r.X[:, -2] * np.cos(n + angle * (kind == "turned")) + r.X[:, -1] * np.sin(n + angle * (kind == "turned"))
                if kind == "axis":
                    f = np.cos(2 * np.pi * h / M2 + angle) * (along[0] * np.cos(a) - along[1] * np.sin(a))
                f = f / f.std() * z.std() * np.sqrt(share / (1 - share))
                if kind == "week":
                    f = np.where(np.isin(np.arange(len(h)), r.weeks[r.busiest]), f, 0)
                drifts.append(np.clip(rng.permutation(z) + f, -CUT, CUT))
            k = (few or [3])[0]
            _, mean, *_, word = answer(recorders[:k], drifts[:k], norths[:k], (2, 2, 2)[:k], 200, rng)
            says[word] += 1
            means.append(abs(mean))
        print(
            f"{name}: same way {says['THE SAME WAY AS THE CURRENT'] / 10:.1f}%, opposite way {says['THE OPPOSITE WAY'] / 10:.1f}%, cannot tell {says['CANNOT TELL'] / 10:.1f}% | mean direction off by {np.median(means):.0f} degrees or less in half of the tries",
            flush=True,
        )


def score(given):
    tide, words = model(), sorted(w.split(":") for w in given)
    seasons, senses = [w[0] for w in words], [int(w[3]) for w in words]
    if len(set(seasons)) < len(seasons) or not set(seasons) <= set(SEASONS) or not set(senses) <= {1, -1}:
        sys.exit("each season once, and a sense of 1 or -1")
    norths, errors = (np.array([float(w[k]) for w in words]) for k in (1, 2))

    def look(name, more):
        recorders, drifts, tracks = [], [], []
        for season, sense in zip(seasons, senses, strict=True):
            h, b, z, e = whales(season)
            if sense == -1:  # the level arms are swapped
                b, z = 90 - b, -z
            recorders.append(Recorder(tide, h, b, more(h, e)))
            drifts.append(z)
            tracks.append(len(h))
        off, mean, low, high, without, says = answer(recorders, drifts, norths, errors, 4000, np.random.default_rng(0))
        each = ", ".join(f"{s} {o:+.0f}" for s, o in zip(seasons, off, strict=True))
        print(
            f"{name}: {tracks} tracks, off by {each}. Mean {mean:+.0f} degrees ({mean + low:+.0f} to {mean + high:+.0f}), without the busiest weeks {without:+.0f}: {says}",
            flush=True,
        )
        return recorders, drifts

    recorders, drifts = look("BY THE RULE", lambda h, e: ())
    p = lambda h: 2 * np.pi * h / M2
    look("no vote, a recorder that turns with the tide by degrees and not by errors", lambda h, e: (np.cos(p(h)) / e, np.sin(p(h)) / e))
    for season, r, z in zip(seasons, recorders, drifts, strict=True):
        X, base = r.X, r.X[:, :-2]
        left = lambda M, z=z: ((z - M @ np.linalg.lstsq(M, z, rcond=None)[0]) ** 2).sum()
        lo, hi = np.percentile(turn(r.draws(r.sums(z), 4000, np.random.default_rng(0)) - Recorder.north(r.sums(z).sum(0))), [2.5, 97.5])
        print(
            f"no vote, {season}: the tide explains {1 - left(X) / left(base):.2%} of what is left, interval of its own direction {lo:+.0f} to {hi:+.0f} degrees"
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["plant"]:
        plant()
    elif sys.argv[1:2] == ["score"] and len(sys.argv) > 2:
        score(sys.argv[2:])
    else:
        sys.exit(__doc__)
