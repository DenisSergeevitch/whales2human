"""Ends whose rhythm is known, planted into the place of a real end. The last 12 clicks of the buzz are cut out, and the same clicks are added at the times of another rhythm. They are added to what sounds there:
a click of a neighbour can hide them, as it can hide a real one.

Rhythms: the last 12 gaps of the long calls off Dominica (S01, 16 clicks or more, the opening of W01) and of the hunting buzzes off Dominica (S744C, 60 clicks or more, then 1 s of silence),
squeezed or stretched to the pace of the buzz they are planted into."""
import csv
import importlib.util
from collections import defaultdict
from pathlib import Path

import numpy as np

from clicks import A, B, SPLIT, Sound

# The calls and their pace as in T-2436. Loaded by path, because that folder has a score.py of its own.
spec = importlib.util.spec_from_file_location("rule", Path(__file__).resolve().parent.parent / "ending-without-listener" / "rule.py")
rule = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rule)

CUT, EACH = 12, 5                       # clicks moved; buzz ends taken from each Dominica whale


def calls(table):
    """(date, gaps, pace). The pace is the median of the first six gaps, or of the six after the larger of the first two if that one is at least 100 ms."""
    return [(str(day), np.asarray(g), rule.pace(g)) for day, c in rule.dominica(Path(table)).items() for g in c if len(g) >= 15 and rule.pace(g)]


def buzzes(folder):
    """(whale, gaps, pace). The pace is the median gap of the middle third."""
    events, t, out = {r["event_id"]: r for r in csv.DictReader(open(Path(folder) / "buzz_events.csv"))}, defaultdict(list), []
    for r in csv.DictReader(open(Path(folder) / "buzz_clicks.csv")):
        t[r["event_id"]].append(float(r["click_time_from_buzz_start_s"]))
    for event, x in t.items():
        pause = events[event]["post_buzz_pause_s"]
        if pause and float(pause) >= 1 and len(x) >= 60:
            g = np.diff(np.sort(x))
            out.append((events[event]["individual_id"], g, float(np.median(g[len(g) // 3:2 * len(g) // 3]))))
    return out


def rhythms(call, buzz, pace, deaf, rng):
    """All calls and up to five buzz ends of each whale, as gaps in seconds at the pace of this buzz. Left out: rhythms with a gap that the program could not hear (deaf time) or that would end the series."""
    def at_pace(items):
        q = [(who, g[-CUT:] * pace / own) for who, g, own in items]
        return [(who, g) for who, g in q if g.min() > 1.2 * deaf and g.max() < .97 * SPLIT]
    whales = defaultdict(list)
    for who, g in at_pace(buzz):
        whales[who].append((who, g))
    return at_pace(call), [w[i] for w in whales.values() for i in rng.choice(len(w), min(EACH, len(w)), replace=False)]


def plant(s, clicks, gaps, rng, way, end=None):
    """The sound with the last clicks at new times, every click as high as the one it replaces.
    mean: every click has the mean shape of the twelve. neighbours: the mean of itself and the clicks beside it, so the shape may change along the end as it does in the buzz.
    end: the last click of the series, if `clicks` stop before it (middles.py)."""
    rate, y = s.rate, s.y.copy()
    ms = rate // 1000
    at = np.array([k for k, _, _ in clicks])
    old, new = at[-CUT:], at[-CUT - 1] + np.round(np.cumsum(gaps) * rate).astype(int)
    ramp = np.linspace(0, 1, int(.3 * ms))
    # Holes: from 1 ms before a click to 8 ms after it, but not more than 0.8 of the gap, filled with sound from the 0.9 s after the end.
    end = at[-1] if end is None else end
    quiet = end + 20 * ms
    room = max(1, min(s.n - B, end + 900 * ms) - quiet - 12 * ms)
    for k, gap in zip(old, np.diff(np.r_[old, old[-1] + rate])):
        long = int(max(1.6 * ms, min(8 * ms, .8 * gap)))
        j = quiet + rng.integers(room) + ms
        w = np.ones(ms + long)
        w[:len(ramp)], w[-len(ramp):] = ramp, ramp[::-1]
        y[:, k - ms:k + long] = y[:, k - ms:k + long] * (1 - w) + s.y[:, j - ms:j + long] * w
    # The clicks: from 0.6 ms before to 4 ms after, but not more than half of the shortest new gap.
    long = int(min(.004, .5 * min(gaps)) * rate)
    edge = np.ones(A + long)
    edge[:len(ramp) // 2], edge[-len(ramp):] = np.linspace(0, 1, len(ramp) // 2), ramp[::-1]
    own = [s.y[:, k - A:k + long] / h for k, h, _ in clicks[-CUT:]]
    beside = {"mean": CUT, "neighbours": 1}[way]
    for i, ((_, h, _), j) in enumerate(zip(clicks[-CUT:], new)):
        w = np.mean(own[max(0, i - beside):i + beside + 1], 0)
        if j + long < s.n:
            y[:, j - A:j + long] += (w * h * edge).astype(np.float32)
    z = Sound(y, s.deaf, s.limit)
    return z, z.follow(clicks[:-CUT]), new
