"""Usage: python3 -I experiments/far_groups.py DATA_DIR [--gate | --audio | --plant N | --test] [--procs N]

Do groups of whales kilometres apart answer each other's codas? Implements far-groups-plan.md
on far-groups-codas.csv (written by array_codas.py) and far-groups-ship.csv. DATA_DIR/S19A holds the tag table that
gives the comparison, checked by SHA-256.

--gate prints where the groups were and how much the test can see. It never counts pairs of calls closer than 20 s.
--audio prints spectra and pulse intervals and --plant N hides N codas per minute and counts what comes back; both read
the audio that array_codas.py keeps. No flag prints the gate and then scores. --test runs the self-tests. Needs numpy,
and scipy and flac for the audio. Nothing is written.
"""

import argparse
import csv
import functools
import hashlib
import math
import multiprocessing
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
TAGS = (
    "S19A/dswp-2014-2016-retagged-maor-2025.csv",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
)
ARM, SOUND = 36.56, 1.538  # m between hydrophones 4 and 3 (NOAA's workbook); m per ms
CABLE = (350.31, 386.87)  # m from the ship's GPS antenna back to hydrophones 3 and 4
CLEAN, END = 8, 0.4  # stray clicks at most; ms from the largest delay, straight ahead or astern
TURN = 6.0  # degrees per minute; the array counts as straight below this
NEAR, LOCAL, BROAD = (0.15, 1.0), (3.0, 10.0), (20.0, 60.0)  # s between two starts
APART = 15.0  # degrees between two callers that count as far apart
CLASSES = ((1.5, 4.0), (4.0, 8.0), (8.0, 15.0), (APART, 180.0))
BLOCK, SEED = 120.0, 20261222
KEPT = (0.938, 0.024)  # --plant 14: how often the table keeps NEAR pairs, relative to LOCAL pairs, and the error
REPORTED = 1.9  # #548: whales start this much more often within 1 s after another whale's coda began

# Minutes after 19 July 2017, 00:00 UTC, the side of the array, and the true bearings that each group held there.
LEGS = {"1": (37.6, 44.2, -1), "2": (46, 51, -1), "3": (52, 56, -1), "4": (59, 68, 1), "5a": (86, 96, -1),
        "5b": (96, 106, -1), "5c": (106, 117, -1)}  # fmt: skip
GROUPS = {
    "A": {"1": (239, 256), "2": (235, 247), "3": (238, 248), "4": (227, 234), "5a": (223, 231), "5b": (217, 228), "5c": (206, 211)},
    "C": {"1": (207, 210), "2": (204, 208), "3": (201, 203), "4": (199, 203), "5a": (199, 206), "5b": (195, 200)},
    "D": {"1": (264, 270), "2": (259, 264), "4": (252, 259), "5a": (241, 245), "5c": (232, 235)},
}  # fmt: skip


# ---------------------------------------------------------------- the ship, the array and the calls


class Array:
    """The towed array in the frame of the water: it follows the ship's path through the water, CABLE m behind."""

    def __init__(self, ship):
        self.minute, speed, course, heading = ship
        course, self.heading = np.radians(course), np.radians(heading)
        self.ground = speed[:, None] * np.column_stack([np.sin(course), np.cos(course)])
        self.current = self.drift(0, 125)
        self.T = np.arange(self.minute[0], self.minute[-1], 1 / 30)
        water = [np.interp(self.T, self.minute + 0.5, self.ground[:, k]) - self.current[k] for k in (0, 1)]
        self.P = np.cumsum(np.column_stack(water) * 2, axis=0)
        self.arc = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(self.P, axis=0).T))])

    def drift(self, a, b):
        """The current (m/s east, north): what moves the ship sideways of its heading on straight legs."""
        turning = np.abs(np.gradient(np.unwrap(self.heading))) > np.radians(4)
        use = (self.minute >= a) & (self.minute < b) & ~turning
        side = np.column_stack([np.cos(self.heading), -np.sin(self.heading)])[use]
        across, w = (self.ground[use] * side).sum(1), np.ones(use.sum())
        for _ in range(20):
            c = np.linalg.lstsq(side * w[:, None], across * w, rcond=None)[0]
            w = 1 / np.sqrt(1 + ((across - side @ c) / 0.15) ** 2)
        return c

    def at(self, minute):
        """Centre (m) and heading (degrees) of the array."""
        s = np.interp(minute, self.T, self.arc)
        front, rear = ([np.interp(s - back, self.arc, self.P[:, k]) for k in (0, 1)] for back in CABLE)
        front, rear = np.column_stack(front), np.column_stack(rear)
        return (front + rear) / 2, np.degrees(np.arctan2(*(front - rear).T)) % 360

    def turning(self, minute):
        """Degrees per minute."""
        return np.abs(wrap(self.at(minute + 0.4)[1] - self.at(minute - 0.4)[1])) / 0.8


def wrap(degrees):
    return (np.asarray(degrees) + 180) % 360 - 180


def read_calls(path, array):
    """Codas of three or more clicks in time order, with the angle from straight ahead and the array's heading."""
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    reach = max(abs(float(r["delay_ms"])) for r in rows)
    keep = [r for r in rows if r["kind"] in ("coda", "three") and int(r["stray"]) <= CLEAN]
    keep = [r for r in keep if abs(float(r["delay_ms"])) < reach - END]
    c = SimpleNamespace(**{k: np.array([float(r[n]) for r in keep]) for k, n in
                           (("t", "start"), ("delay", "delay_ms"), ("level", "level_db"))})  # fmt: skip
    c.gaps = [np.array(r["gaps_ms"].split(), float) / 1000 for r in keep]
    return place(c, array)


def place(c, array):
    c.angle = np.degrees(np.arccos(np.clip(-c.delay * SOUND / ARM, -1, 1)))
    c.heading = array.at(c.t / 60)[1]
    c.steady = array.turning(c.t / 60) < TURN
    return c


def members(c, group, leg):
    """Which calls belong to a group on a leg."""
    lo, hi, side = LEGS[leg]
    if leg not in GROUPS[group]:
        return np.zeros(len(c.t), bool)
    a, b = GROUPS[group][leg]
    bearing = (c.heading + side * c.angle) % 360
    return (c.t >= 60 * lo) & (c.t < 60 * hi) & (bearing >= a) & (bearing <= b)


# ---------------------------------------------------------------- where the groups were


def positions(c, array, heading_error=3.0, swimming=0.7, steps=160000, chains=2):
    """Samples of each group's place (m from the array at minute 50) at minute 78 and its velocity (m/s), from the median
    bearing on every leg. Heading errors are shared by all groups of a leg; places are flat in range up to 80 km."""
    names = list(GROUPS)
    seen = [(g, leg, m) for g in GROUPS for leg in LEGS if (m := members(c, g, leg)).any()]
    who = np.array([names.index(g) for g, _, _ in seen])
    minute = np.array([c.t[m].mean() / 60 for _, _, m in seen])
    bearing = np.array([np.median((c.heading + LEGS[leg][2] * c.angle)[m] % 360) for _, leg, m in seen])
    leg = np.array([leg[0] for _, leg, _ in seen])
    here = array.at(minute)[0] - array.at(np.array([50.0]))[0]
    own = np.where(who == 0, 3.0, 1.5)  # group A holds several whales spread over several degrees
    inverse = np.linalg.inv(np.diag(own**2) + heading_error**2 * (leg[:, None] == leg[None]))

    def fit(p):
        xy, v = p[:6].reshape(3, 2), p[6:].reshape(3, 2)
        reach = np.hypot(*xy.T)
        if (reach > 80e3).any():
            return -np.inf
        to = xy[who] + v[who] * (minute - 78)[:, None] * 60 - here
        off = wrap(np.degrees(np.arctan2(*to.T)) - bearing)
        return -0.5 * off @ inverse @ off - 0.5 * (v**2).sum() / swimming**2 - np.log(reach).sum()

    out = []
    for k in range(chains):
        rng, step = np.random.default_rng(SEED + k), np.array([1500.0] * 6 + [0.25] * 6)
        p = np.array([-13e3, -7e3, -12e3, -27e3, -18e3, -3e3] + [0.0] * 6)
        now = fit(p)
        for i in range(steps):
            q = p + step * rng.normal(size=12) * rng.choice([0.15, 0.5, 1.2]) * (rng.random(12) < 0.4)
            new = fit(q)
            if math.log(rng.random()) < new - now:
                p, now = q, new
            if i > steps // 5 and i % 20 == 0:
                out.append(p.copy())
    return np.array(out)


def travel(samples, array, minute, seen_from=None):
    """Ranges of the groups at a minute from the array (or from where the array was at minute seen_from), distances
    between groups (km), and for every ordered pair the earliest lag (s) at which an answer of the second group to a coda
    of the first could arrive there."""
    xy, v = samples[:, :6].reshape(-1, 3, 2), samples[:, 6:].reshape(-1, 3, 2)
    here = (
        array.at(np.array([float(minute if seen_from is None else seen_from)]))[0][0] - array.at(np.array([50.0]))[0][0]
    )
    now = xy + v * (minute - 78) * 60
    reach = np.hypot(*np.moveaxis(now - here, -1, 0)) / 1000
    apart = {(a, b): np.hypot(*(now[:, a] - now[:, b]).T) / 1000 for a in range(3) for b in range(3) if a != b}
    names = list(GROUPS)
    lags = {(names[a], names[b]): (x + reach[:, b] - reach[:, a]) / SOUND for (a, b), x in apart.items()}
    return (
        {g: reach[:, k] for k, g in enumerate(names)},
        {(names[a], names[b]): x for (a, b), x in apart.items() if a < b},
        lags,
    )


# ---------------------------------------------------------------- pairs of calls


def far_pairs(c):
    """Pairs of calls on one straight leg up to BROAD[1] s apart: lag, angle between them, block of the first."""
    k = np.flatnonzero(c.steady)
    i, j = (k[x] for x in np.triu_indices(len(k), 1))
    lag = c.t[j] - c.t[i]
    use = (lag <= BROAD[1]) & (np.abs(wrap(c.heading[i] - c.heading[j])) < 10)
    return lag[use], np.abs(c.angle[i] - c.angle[j])[use], (c.t[i][use] // BLOCK).astype(int)


def tag_pairs(data):
    """Pairs of the tag wearer's and another whale's coda on one tag of 2014-2016: lag, None, recording date."""
    path = data / TAGS[0]
    if hashlib.sha256(path.read_bytes()).hexdigest() != TAGS[1]:
        raise SystemExit(f"SHA-256 mismatch for {TAGS[0]}")
    voices = {}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["Focal"] in ("0.0", "1.0"):
                voices.setdefault((r["Tag"], r["Date"]), ([], []))[int(float(r["Focal"]))].append(float(r["TsTo"]))
    lag, block = [], []
    for (_, date), (others, wearer) in voices.items():
        gap = np.abs(np.subtract.outer(np.array(wearer), np.array(others))).ravel()
        lag.append(gap[gap <= BROAD[1]])
        block += [date] * len(lag[-1])
    return np.concatenate(lag), None, np.unique(block, return_inverse=True)[1]


def rate(lag, window):
    return ((lag >= window[0]) & (lag < window[1])).sum() / (window[1] - window[0])


def ratio(lag, block, over=NEAR, under=LOCAL):
    """Pairs per second of lag in one window over those in another, and the jackknife error of its logarithm."""
    whole = rate(lag, over) / rate(lag, under)
    without = [rate(lag[block != b], over) / rate(lag[block != b], under) for b in np.unique(block)]
    logs = np.log(np.maximum(without, 1e-9))
    return whole, math.sqrt((len(logs) - 1) / len(logs) * ((logs - logs.mean()) ** 2).sum())


def corrected(r, se):
    """The ratio of far pairs, allowing for the close pairs that the instrument loses."""
    return r / KEPT[0], math.hypot(se, KEPT[1] / KEPT[0])


def interval(r, se):
    return r * math.exp(-1.96 * se), r * math.exp(1.96 * se)


def reading(far, tag):
    """The plan's words, from (ratio, error of its logarithm) between far groups and on the tags."""
    difference = math.log(tag[0] / far[0]) - 1.96 * math.hypot(far[1], tag[1])
    excess, weaker = interval(*far)[0] > 1, difference > 0
    if excess:
        return "partly shared timing" if weaker else "joining appears where no reaction is possible"
    return "joining needs whales near enough to react" if weaker else "undetermined"


# ---------------------------------------------------------------- answers at any lag

LAGS = np.concatenate([[NEAR[0]], np.arange(2.0, 41.0, 2.0)])  # edges of the lag bins, s
PERIODS = (("1", "2", "3", "4"), ("5a", "5b", "5c"))
ORDER = [(a, b) for a in GROUPS for b in GROUPS if a != b]  # the second group after the first
SHIFT = (20.0, 60.0)  # s, either way


def reference(c, array, group):
    """What to add to a time (s) at the array to get the time at a fixed point, where the array was at minute 50, for
    sound from this group: the array's way towards the group, summed along the group's bearing."""
    seen = [(leg, m) for leg in LEGS if (m := members(c, group, leg)).any()]
    minute = np.array([c.t[m].mean() / 60 for _, m in seen])
    bearing = np.radians([np.median((c.heading + LEGS[leg][2] * c.angle)[m] % 360) for leg, m in seen])
    T = np.arange(30.0, 125.0, 1 / 30)
    towards = np.interp(T, minute, bearing)
    way = np.gradient(array.at(T)[0], axis=0)
    gained = np.cumsum(way[:, 0] * np.sin(towards) + way[:, 1] * np.cos(towards)) / 1000 / SOUND
    return lambda t: np.interp(t / 60, T, gained) - np.interp(50.0, T, gained)


def trains(c, array):
    """For every leg: its period and the start times of each group in it, as heard at the fixed point."""
    out = []
    late = {g: reference(c, array, g) for g in GROUPS}
    for leg in LEGS:
        t = {g: c.t[m] + late[g](c.t[m]) for g in GROUPS if (m := members(c, g, leg)).any()}
        out.append((0 if leg in PERIODS[0] else 1, t))
    return out


def answers(legs):
    """Counts of the second group's starts by lag after each start of the first: period, ordered pair, lag bin."""
    out = np.zeros((2, len(ORDER), len(LAGS) - 1))
    for period, t in legs:
        for k, (a, b) in enumerate(ORDER):
            if a in t and b in t:
                out[period, k] += np.histogram(np.subtract.outer(t[b], t[a]).ravel(), LAGS)[0]
    return out


def shifted(legs, rng):
    """Every group's calls on a leg moved together by its own SHIFT."""
    return [(n, {g: x + rng.uniform(*SHIFT) * rng.choice([-1, 1]) for g, x in t.items()}) for n, t in legs]


def scan(legs, rng, n):
    """Counts under n shifts: their mean and spread, and the largest standardised count of each shift."""
    null = np.array([answers(shifted(legs, rng)) for _ in range(n)])
    mean, sd = null.mean(0), np.maximum(null.std(0), 0.5)
    return mean, sd, ((null - mean) / sd).max((1, 2, 3))


def answering(legs, rng, share):
    """Shifted trains in which each start becomes, with probability share, an answer to a random start of one other
    group. The lag is 3, 8, 13 ... s for the six ordered pairs, give or take a second."""
    out = []
    for period, t in shifted(legs, rng):
        new = {}
        for b, x in t.items():
            x = x.copy()
            for i in np.flatnonzero(rng.random(len(x)) < share):
                if heard := [a for a in t if a != b]:
                    a = heard[rng.integers(len(heard))]
                    x[i] = t[a][rng.integers(len(t[a]))] + 3 + 5 * ORDER.index((a, b)) + rng.uniform(-1, 1)
            new[b] = x
        out.append((period, new))
    return out


def second_reading(p, lag, earliest):
    """The plan's words for the scan. lag: upper edge of the bin; earliest: 2.5% limit of the earliest possible answer."""
    if p > 0.05:
        return "no answers found"
    return "answers found" if lag > earliest else "locked at a lag too short for an answer"


# ---------------------------------------------------------------- output


def show(name, r, se):
    lo, hi = interval(r, se)
    return f"{name} {r:.4f} ({lo:.4f} to {hi:.4f})"


def gate(c, array):
    print(f"== The day: {len(c.t)} codas of three or more clicks, {c.steady.sum()} of them on straight legs")
    print(f"  current {array.current[0]:+.2f} m/s east, {array.current[1]:+.2f} m/s north")
    print("  group, leg: calls, median bearing, median level over the noise")
    for g in GROUPS:
        shown = []
        for leg, (_, _, side) in LEGS.items():
            if (m := members(c, g, leg)).any():
                bearing = np.median((c.heading + side * c.angle)[m] % 360)
                shown.append(f"leg {leg}: {m.sum()}, {bearing:.0f} deg, {np.median(c.level[m]):.0f} dB")
        print(f"  {g}  " + "; ".join(shown))
    earliest = {}

    def spread(x):
        return "{:.1f} ({:.1f} to {:.1f})".format(*np.percentile(x, (50, 2.5, 97.5)))

    for heading_error, swimming in ((3.0, 0.7), (5.0, 1.2)):
        s = positions(c, array, heading_error, swimming)
        print(
            f"== Where they were, for heading errors of {heading_error:.0f} deg and swimming at {swimming} m/s per axis: median (95%)"
        )
        for minute in (48, 63, 100):
            reach, between, _ = travel(s, array, minute)
            print(f"  minute {minute}, km from the array: " + ", ".join(f"{g} {spread(x)}" for g, x in reach.items())
                  + "; between groups: " + ", ".join(f"{a}-{b} {spread(x)}" for (a, b), x in between.items()))  # fmt: skip
        for k, minute in enumerate((50, 100)):
            lags = travel(s, array, minute, seen_from=50)[2]
            print(f"  whales as at minute {minute}, earliest lag of an answer at the fixed point, s: "
                  + ", ".join(f"{b} after {a} {spread(x)}" for (a, b), x in lags.items()))  # fmt: skip
            for pair, x in lags.items():
                earliest[k, pair] = min(earliest.get((k, pair), np.inf), np.percentile(x, 2.5))
    lag, apart, _ = far_pairs(c)
    print(
        f"== Pairs {BROAD[0]:.0f} to {BROAD[1]:.0f} s apart, and how many to expect {NEAR[0]} to {NEAR[1]:.0f} s apart if nothing links them"
    )
    for lo, hi in CLASSES:
        q = lag[(apart >= lo) & (apart < hi)]
        print(f"  {lo} to {hi} deg between the callers: {round(rate(q, BROAD) * 40)}, {rate(q, BROAD) * 0.85:.0f}")
    legs, rng = trains(c, array), np.random.default_rng(SEED)
    for g in GROUPS:
        moved = reference(c, array, g)(60 * np.array([40.0, 63, 92, 110]))
        print(
            f"  the ship's way changes arrivals from {g} by "
            + ", ".join(f"{x:+.1f}" for x in moved)
            + " s at minutes 40, 63, 92, 110"
        )
    mean, sd, top = scan(legs, rng, 2000)
    limit = np.quantile(top, 0.95)
    print(f"== Question 1, answers at any lag up to {LAGS[-1]:.0f} s: {mean.size} counts, by chance {mean.mean():.1f} each; the largest of "
          f"a day without answers exceeds z {limit:.2f} once in 20")  # fmt: skip
    for share in (0.1, 0.2, 0.3):
        hit = [((answers(answering(legs, rng, share)) - mean) / sd).max() > limit for _ in range(300)]
        print(f"  if {share:.0%} of all codas answered another group, the scan would notice in {np.mean(hit):.2f}")
    logs = []
    for _ in range(400):
        moved = shifted(legs, rng)
        lags = [
            np.subtract.outer(t[a], t[b]).ravel() for _, t in moved for a, b in ORDER if a < b and a in t and b in t
        ]
        lags = np.abs(np.concatenate(lags))
        logs.append(math.log(rate(lags, NEAR) / rate(lags, LOCAL)))
    error = np.std(logs)
    print(f"== Question 2, the control: groups shifted against each other 400 times give a ratio of {math.exp(np.mean(logs)):.3f}, "
          f"spread of its logarithm {error:.3f}")  # fmt: skip
    for true in (1.45, REPORTED):
        power = 0.5 * math.erfc((1.96 - math.log(true) / error) / math.sqrt(2))
        print(f"  a true ratio of {true} would lie above 1 in {power:.2f} of such days")
    return earliest


def score(c, array, data, earliest):
    legs, rng = trains(c, array), np.random.default_rng(SEED + 1)
    seen = answers(legs)
    mean, sd, top = scan(legs, rng, 10000)
    z = (seen - mean) / sd
    print("== Question 1: does a group start codas at some fixed lag after another group's?")
    for at in np.argsort(-z.ravel())[:5]:
        period, k, b = np.unravel_index(at, z.shape)
        first, second = ORDER[k]
        print(f"  legs {PERIODS[period][0]}-{PERIODS[period][-1]}, {second} after {first}, {LAGS[b]:g}-{LAGS[b + 1]:g} s: {seen[period, k, b]:.0f} "
              f"against {mean[period, k, b]:.1f} by chance, z {z[period, k, b]:+.2f}")  # fmt: skip
    period, k, b = np.unravel_index(z.argmax(), z.shape)
    p = (1 + (top >= z.max() - 1e-9).sum()) / (1 + len(top))
    print(
        f"  p of the largest among all {z.size} counts: {p:.4f}; earliest possible lag there {earliest[period, ORDER[k]]:.1f} s"
    )
    print(f"READING 1: {second_reading(p, LAGS[b + 1], earliest[period, ORDER[k]])}")

    lag, apart, block = far_pairs(c)
    q = apart >= APART
    print(f"== Question 2, the control: calls at least {APART:.0f} degrees apart, as heard at the array")
    raw = ratio(lag[q], block[q])
    far = corrected(*raw)
    count = [((lag[q] >= a) & (lag[q] < b)).sum() for a, b in (NEAR, LOCAL)]
    print(f"  pairs {NEAR[0]} to {NEAR[1]:.0f} s apart {count[0]}, {LOCAL[0]:.0f} to {LOCAL[1]:.0f} s apart {count[1]}")
    print("  " + show("ratio as counted", *raw) + "; " + show("J, allowing for lost close pairs", *far))
    tag_lag, _, date = tag_pairs(data)
    tag = ratio(tag_lag, date)
    count = [((tag_lag >= a) & (tag_lag < b)).sum() for a, b in (NEAR, LOCAL)]
    print(
        f"  the same on the tags of 2014-2016, wearer and another whale: {count[0]}, {count[1]}: " + show("ratio", *tag)
    )
    print("  " + show("tags over far groups", tag[0] / far[0], math.hypot(tag[1], far[1])))
    print(f"READING 2: {reading(far, tag)}")

    print("== Reported, never in a reading")
    for lo, hi in CLASSES[:-1]:
        q1 = (apart >= lo) & (apart < hi)
        print(f"  {lo} to {hi} deg between the callers: " + show("J", *corrected(*ratio(lag[q1], block[q1]))))
    q30 = apart >= 30
    print("  at least 30 deg: " + show("J", *corrected(*ratio(lag[q30], block[q30]))))
    first = block < 80 * 60 / BLOCK
    for name, part in (("before minute 80", q & first), ("after minute 80", q & ~first)):
        print(f"  {name}: " + show("J", *corrected(*ratio(lag[part], block[part]))))
    print("  bouts, 3-10 s over 20-60 s: " + show("far groups", *ratio(lag[q], block[q], LOCAL, BROAD)) + "; "
          + show("tags", *ratio(tag_lag, date, LOCAL, BROAD)))  # fmt: skip
    windows = ((0, 0.15), NEAR, (1, 2), (2, 3), (3, 5), (5, 10), (10, 20), (20, 40))
    for name, x in (("far groups", lag[q]), ("tags", tag_lag)):
        shown = [f"{a:g}-{b:g} s {rate(x, (a, b)) / rate(x, LOCAL):.2f}" for a, b in windows]
        print(f"  {name}, pairs by lag over the 3-10 s level: " + ", ".join(shown))


# ---------------------------------------------------------------- the audio: spectra, pulse intervals, planted codas

BANDS = ((2000, 3000), (3000, 4500), (4500, 6500), (6500, 9000), (9000, 12000), (12000, 16000))  # Hz


@functools.cache
def instrument():
    sys.path.insert(0, str(HERE))
    import array_codas

    return array_codas


def absorption(khz, celsius=26.5, salinity=35.0, ph=8.1, metres=20.0):
    """dB per km, Francois and Garrison (1982)."""
    c = 1412 + 3.21 * celsius + 1.19 * salinity + 0.0167 * metres
    f1 = 2.8 * math.sqrt(salinity / 35) * 10 ** (4 - 1245 / (celsius + 273))
    f2 = 8.17 * 10 ** (8 - 1990 / (celsius + 273)) / (1 + 0.0018 * (salinity - 35))
    boric = 8.86 / c * 10 ** (0.78 * ph - 5) * f1 * khz**2 / (khz**2 + f1**2)
    salts = 21.44 * salinity / c * (1 + 0.025 * celsius) * (1 - 1.37e-4 * metres) * f2 * khz**2 / (khz**2 + f2**2)
    return boric + salts + (3.964e-4 - 1.146e-5 * celsius + 1.45e-7 * celsius**2 - 6.5e-10 * celsius**3) * khz**2


def click_shape(data, calls, wire, loudest=60):
    """Clicks of the loudest calls: their number, mean energy per band (dB relative to the second band, nan where it is
    less than a fifth of the noise) and mean autocorrelation. calls: (level, file stem, start in the file, gaps)."""
    ac = instrument()
    f, window = np.fft.rfftfreq(256, 1 / ac.FS), np.hanning(256)
    band = [(f >= a) & (f < b) for a, b in BANDS]
    signal, noise, repeats, n = np.zeros(len(BANDS)), np.zeros(len(BANDS)), 0.0, 0
    for _, stem, start, gaps in sorted(calls, key=lambda q: -q[0])[:loudest]:
        x = ac.samples(data / "S08C" / f"{stem}.flac")[wire[0][0]].astype(np.float32)
        at = ((start + np.concatenate([[0.0], np.cumsum(gaps)])) * ac.FS).astype(int)
        at = at[(at > 60000) & (at < len(x) - 60000)]
        if not len(at):
            continue
        around = np.arange(at[0] - 50000, at[-1] + 50000, 700)
        around = around[np.abs(around[:, None] - at).min(1) > 1500]
        quiet = np.abs(np.fft.rfft(np.stack([x[i : i + 256] for i in around]) * window)) ** 2
        floor = np.median(quiet, 0) / math.log(2)  # the median of a chi-square with two degrees of freedom, as a mean
        for i in at:
            power = np.abs(np.fft.rfft(x[i - 128 : i + 128] * window)) ** 2
            signal += [(power - floor)[q].mean() for q in band]
            noise += [floor[q].mean() for q in band]
            w = ac.bandpass(np.stack([x[i - 600 : i + 1000]] * 2))[0]
            e = np.abs(np.fft.irfft(np.abs(np.fft.rfft(w, 4096)) ** 2)[:600])
            repeats, n = repeats + e / e[0], n + 1
    level = np.where(signal > 0.2 * noise, 10 * np.log10(np.maximum(signal, 1e-9)), np.nan)
    return n, level - level[1], np.convolve(repeats / n, np.ones(7) / 7, "same")


def pulse_interval(repeats):
    """The lag between 2 and 7 ms where the autocorrelation peaks together with its double, and how far it stands out."""
    lag = np.arange(len(repeats)) / instrument().FS * 1000
    both = repeats + 0.5 * np.interp(2 * lag, lag, repeats)
    q = np.flatnonzero((lag > 2) & (lag < 7))
    k = q[both[q].argmax()]
    return lag[k], (both[k] - np.median(both[q])) / (1.48 * np.median(np.abs(both[q] - np.median(both[q]))))


def audio(c, data):
    ac = instrument()
    stems = {ac.when(s): s for s, (_, rec, _) in ac.manifest().items() if rec == ac.DAY}

    def located(m):
        for k in np.flatnonzero(m):
            at = ac.MIDNIGHT + timedelta(seconds=float(c.t[k]))
            begun = max(b for b in stems if b <= at)
            yield c.level[k], stems[begun], (at - begun).total_seconds(), c.gaps[k]

    print("== Pulse interval of the clicks (ms; how far it stands out), by group and leg")
    for g in GROUPS:
        shown = []
        for leg in LEGS:
            if (m := members(c, g, leg)).sum() >= 4:
                _, _, repeats = click_shape(data, list(located(m)), ac.WIRING[ac.DAY])
                shown.append("leg {}: {:.2f} ({:.1f})".format(leg, *pulse_interval(repeats)))
        print(f"  {g}  " + "; ".join(shown))
    print(
        "== Mean click spectrum, dB relative to 3-4.5 kHz, in kHz bands "
        + ", ".join(f"{a / 1000:g}-{b / 1000:g}" for a, b in BANDS)
    )
    shapes = {}
    for g in GROUPS:
        n, shapes[g], _ = click_shape(
            data, list(located(np.any([members(c, g, leg) for leg in LEGS], 0))), ac.WIRING[ac.DAY]
        )
        print(f"  19 July, group {g}: {n} clicks, " + ", ".join(f"{x:.1f}" for x in shapes[g]))
    others = []
    for rec in [r for r in ac.WIRING if r != ac.DAY]:
        calls = []
        for stem in (s for s, (_, r, _) in ac.manifest().items() if r == rec):
            for q in ac.table(ac.one_minute((data, stem, None, None))[0]):
                if q[5] in ("coda", "three") and q[6] <= CLEAN and q[4] >= 15:
                    calls.append((q[4], stem, q[0], q[7]))
        n, shape, _ = click_shape(data, calls, ac.WIRING[rec])
        others.append(shape)
        print(f"  {rec}: {n} clicks, " + ", ".join(f"{x:.1f}" for x in shape))
    middle = [math.sqrt(a * b) / 1000 for a, b in BANDS]
    print("  absorption in dB per km: " + ", ".join(f"{k:.1f} kHz {absorption(k):.2f}" for k in middle))
    for g in GROUPS:
        lost = np.nanmean(others, 0) - shapes[g]
        water = [lost[k] / (absorption(middle[k]) - absorption(middle[1])) for k in (3, 4, 5)]
        print(
            f"  group {g}: km more water than the other recordings, from 6.5-9, 9-12 and 12-16 kHz: "
            + ", ".join(f"{x:.0f}" for x in water)
        )


def plant_minute(job):
    """Hide n codas, one at a time, and return the pairs they form with real calls: (window, before, after)."""
    data, stem, before, after, n, wave, seed = job
    ac = instrument()
    rng, x, wire, out = np.random.default_rng(seed), ac.audio(data, stem, before, after), ac.wiring(stem), []

    def calls(y):
        rows = ac.table(ac.clicks(y, wire)[0])
        return [(r[0], r[3]) for r in rows if r[5] in ("coda", "three") and r[6] <= CLEAN]

    real = calls(x.copy())
    for _ in range(n):
        t = (
            real[rng.integers(len(real))][0] + rng.uniform(-1.2, 1.2)
            if real and rng.random() < 0.5
            else rng.uniform(8, 52)
        )
        if not 3 < t < 57:
            continue
        copy = x.copy()
        (begun, _, _, delay, _) = ac.plant(copy, wire, wave, rng, [t])[0]
        found = calls(copy)
        angle = [np.degrees(np.arccos(np.clip(-d * SOUND / ARM, -1, 1))) for d in (delay, *(d for _, d in real))]
        mine = [t1 for t1, d in found if abs(d - delay) < 0.3 and abs(t1 - begun) < 1]
        for (t0, d0), a in zip(real, angle[1:], strict=True):
            if abs(a - angle[0]) >= APART:
                still = [t1 for t1, d in found if abs(d - d0) < 0.3 and abs(t1 - t0) < 0.5]
                lag = abs(mine[0] - still[0]) if mine and still else math.inf
                out += [(k, stem, NEAR_OR_LOCAL[k][0] <= abs(begun - t0) < NEAR_OR_LOCAL[k][1],
                         NEAR_OR_LOCAL[k][0] <= lag < NEAR_OR_LOCAL[k][1]) for k in (0, 1)]  # fmt: skip
    return out


NEAR_OR_LOCAL = (NEAR, LOCAL)


def planted(c, data, n, procs):
    """Does the instrument lose pairs that are close in time? Share of planted pairs found, near over local."""
    ac = instrument()
    day = [s for s, (_, rec, _) in ac.manifest().items() if rec == ac.DAY]
    busy = Counter(int(t // 60) for t in c.t[c.steady])
    around = {s: (b, a) for s, b, a in ac.neighbours(day)}
    stems = [s for s in day if busy[int((ac.when(s) - ac.MIDNIGHT).total_seconds() // 60)] >= 4]
    wave = next(w for s in stems if (w := ac.template(data, s)) is not None)
    jobs = [(data, s, *around[s], n, wave, k) for k, s in enumerate(stems)]
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        rows = [x for some in pool.map(plant_minute, jobs, chunksize=1) for x in some]

    def factor(rows):
        true, found = (np.array([[r[i] for r in rows if r[0] == k] for k in (0, 1)]).sum(1) for i in (2, 3))
        return found / true, true

    share, true = factor(rows)
    without = np.array([(f := factor([r for r in rows if r[1] != s])[0])[0] / f[1] for s in stems])
    error = math.sqrt((len(stems) - 1) / len(stems) * ((without - without.mean()) ** 2).sum())
    print(
        f"== Codas hidden in {len(stems)} minutes: of the pairs with a real call at least {APART:.0f} degrees away, the table keeps"
    )
    print(
        f"  {share[0]:.3f} of {true[0]} within {NEAR} s and {share[1]:.3f} of {true[1]} within {LOCAL} s; near over local {share[0] / share[1]:.3f} (error {error:.3f})"
    )


# ---------------------------------------------------------------- self-tests


def self_test():
    minute = np.arange(-20.0, 140.0)
    ship = Array((minute, np.full(160, 5.0), np.full(160, 90.0), np.full(160, 90.0)))  # due east, no current
    centre, heading = ship.at(np.array([30.0, 40.0]))
    assert (
        np.allclose(heading, 90)
        and np.allclose(centre[1] - centre[0], (3000, 0), atol=1)
        and np.allclose(ship.current, 0, atol=1e-6)
    )
    course = np.where(minute < 40, 0.0, 120.0)
    speed = 4 * np.column_stack([np.sin(np.radians(course)), np.cos(np.radians(course))]) + (0.5, -0.2)
    crab = Array((minute, np.hypot(*speed.T), np.degrees(np.arctan2(*speed.T)), course))
    assert np.allclose(crab.current, (0.5, -0.2), atol=0.01)

    # a whale 12 km south-west of a turning ship: its delay gives back its bearing
    t = np.arange(20, 130, 0.5)
    centre, heading = crab.at(t)
    to = np.array([-9000.0, -8000.0]) - centre
    bearing = np.degrees(np.arctan2(*to.T))
    c = SimpleNamespace(t=60 * t, delay=-ARM / SOUND * np.cos(np.radians(bearing - heading)))
    place(c, crab)
    assert np.allclose(np.abs(wrap(bearing - c.heading)), c.angle, atol=0.01)
    assert not c.steady[t == 41.5].any() and c.steady[t < 40].all()  # the array turns 1.5 minutes after the ship

    reach = np.hypot(*to.T)
    fixed = np.hypot(*(np.array([-9000.0, -8000.0]) - crab.at(np.array([50.0]))[0][0]))
    legs = [leg for leg, (lo, hi, _) in LEGS.items()]
    c.heading, c.angle = np.zeros(len(t)), np.abs(bearing)  # stand-ins, so that members() finds every call
    keep = dict(GROUPS["A"]), dict(LEGS)
    try:
        for leg in legs:
            GROUPS["A"][leg], LEGS[leg] = (0, 360), (*LEGS[leg][:2], -1)
        late = reference(c, crab, "A")(60 * t)
    finally:
        GROUPS["A"], _ = keep[0], LEGS.update(keep[1])
    use = (t > 38) & (t < 110)
    assert np.abs(late - (fixed - reach) / 1000 / SOUND)[use].max() < 0.25  # bearings are only known once per leg

    lag = np.concatenate([np.full(17, 0.5), np.full(140, 5.0), np.full(400, 30.0)])
    block = np.arange(len(lag)) % 10
    assert math.isclose(ratio(lag, block)[0], 1.0) and math.isclose(ratio(lag, block, LOCAL, BROAD)[0], 2.0)
    assert reading((1.0, 0.1), (2.0, 0.1)) == "joining needs whales near enough to react"
    assert reading((1.9, 0.1), (2.0, 0.1)) == "joining appears where no reaction is possible"
    assert reading((1.4, 0.1), (2.4, 0.1)) == "partly shared timing"
    assert reading((1.1, 0.3), (1.6, 0.3)) == "undetermined"

    rng = np.random.default_rng(0)
    legs = [(period, {g: rng.uniform(0, 600, 60) for g in GROUPS}) for period in (0, 0, 1, 1)]
    mean, sd, top = scan(legs, rng, 300)
    assert abs(((answers(legs) - mean) / sd).mean()) < 0.3
    assert second_reading(0.2, 8, 3) == "no answers found" and second_reading(0.01, 8, 3) == "answers found"
    assert second_reading(0.01, 2, 3) == "locked at a lag too short for an answer"
    hits = [((answers(answering(legs, rng, 0.6)) - mean) / sd).max() > np.quantile(top, 0.95) for _ in range(20)]
    assert np.mean(hits) > 0.9
    assert 0.6 < absorption(10) < 1.0 and 0.2 < absorption(4) < 0.3
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--procs", type=int, default=1)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--audio", action="store_true")
    mode.add_argument("--plant", type=int, metavar="N")
    mode.add_argument("--test", action="store_true")
    args = ap.parse_args()
    if args.test:
        return self_test()
    array = Array(np.loadtxt(HERE / "far-groups-ship.csv", delimiter=",", skiprows=1).T)
    c = read_calls(HERE / "far-groups-codas.csv", array)
    if args.audio:
        return audio(c, args.data)
    if args.plant:
        return planted(c, args.data, args.plant, args.procs)
    earliest = gate(c, array)
    if not args.gate:
        score(c, array, args.data, earliest)


if __name__ == "__main__":
    main()
