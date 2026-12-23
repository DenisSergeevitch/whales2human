"""T-1689. Does a regular opening help predict another tag's pitch waveform?"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from math import ceil
from pathlib import Path
import random
import sys

import numpy as np

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from even_pitch import crowded, prepare, regular
from paired_swing import PAIRS, markers, same


DATES = {"14_119a": "2014-04-29", "15_078a": "2015-03-19",
         "15_090a": "2015-03-31", "15_091a": "2015-04-01"}
HISTORY = np.arange(-120, 0) / 10
FUTURE = np.arange(50) / 10


class Unscorable(ValueError):
    """A window lacks coverage or a defined correlation."""


def detrend(y):
    t = np.arange(len(y)) - (len(y) - 1) / 2
    return y - y.mean() - t * ((y @ t) / (t @ t))


def unit(y):
    length = np.linalg.norm(y)
    if length < 1e-10:
        raise Unscorable("flat")
    return y / length


@dataclass(frozen=True)
class Wave:
    hz: float
    sine: float
    cosine: float
    quality: float

    def forecast(self, offset):
        angle = 2 * np.pi * self.hz * (FUTURE + offset)
        return unit(detrend(self.sine * np.sin(angle) + self.cosine * np.cos(angle)))

    @property
    def clear(self):
        return np.hypot(self.sine, self.cosine) >= .5 and self.quality >= .4


def fit(y):
    """Fit 12 seconds of pitch in degrees. Project only the oscillating part."""
    energy = np.linalg.norm(detrend(y)) ** 2
    if energy < 1e-20:
        raise Unscorable("flat")
    best = np.inf
    for step in range(15, 46):
        hz = step / 100
        phase = 2 * np.pi * hz * HISTORY
        design = np.column_stack((np.ones(120), HISTORY, np.sin(phase), np.cos(phase)))
        beta = np.linalg.lstsq(design, y, rcond=None)[0]
        error = y - design @ beta
        loss = error @ error
        if loss < best:
            best = loss
            wave = Wave(hz, beta[2], beta[3], 1 - loss / energy)
    return wave


def trace(tag, start, stop):
    if start < 0 or stop > len(tag) or not np.isfinite(tag[start:stop, :2]).all():
        raise Unscorable("coverage")
    return np.rad2deg(tag[start:stop, 1].astype(float))


def histories(x, y, i, j):
    return fit(trace(x, i - 120, i)), fit(trace(y, j - 120, j))


def mix(own, partner):
    return unit(.8 * own + .2 * partner)


def earlier(x, y, i, j, offset, flag):
    """Earlier pseudo-issue. Keep the actual, later cue label as a placebo."""
    try:
        a, b = histories(x, y, i - 200, j - 200)
        target = unit(detrend(trace(y, j - 200, j - 150)))
        own = b.forecast(0)
        partner = a.forecast(offset)
        return tuple(float((mix(own, sign * partner) - own) @ target) if flag else 0.
                     for sign in (1, -1))
    except Unscorable:
        return np.nan, np.nan


@dataclass
class Case:
    date: str
    tag: str
    row: int
    flag: int
    clash: bool
    clear: bool
    a: np.ndarray
    b: np.ndarray
    target: np.ndarray
    scores: tuple


def collect(data, details):
    cases = []
    clicks = agreements = 0
    largest = 0.
    for day, date in DATES.items():
        last = defaultdict(lambda: -np.inf)
        counts = Counter()
        tags = Counter()
        for a, b, x, y, residual, clash in sorted(data[day], key=lambda link: link[1].start):
            flag = regular(b)
            tag = b.rec[:6]
            if sum(b.gaps[:2]) > 1:
                counts["late", flag] += 1
                continue
            if b.start - last[tag] < 5:
                counts["close", flag] += 1
                continue
            # The first excluded sample is at or after the respective cutoff.
            i, j = ceil(10 * a.start), ceil(10 * b.start) + 10
            offset = (j - i) / 10 - (b.start - a.start)
            try:
                wa, wb = histories(x, y, i, j)
                if (wa, wb) != histories(x[:i], y[:j], i, j):
                    raise RuntimeError("Future samples changed the fit")
                partner, own = wa.forecast(offset), wb.forecast(0)
            except Unscorable as exc:
                counts["history_" + str(exc), flag] += 1
                continue
            last[tag] = b.start
            try:
                target = unit(detrend(trace(y, j, j + 50)))
            except Unscorable as exc:
                counts["target_" + str(exc), flag] += 1
                continue
            counts["kept", flag] += 1
            tags[tag] += 1
            clicks += len(b.gaps) + 1
            agreements += regular(a) == flag
            largest = max(largest, residual)
            base = own @ target
            always = mix(own, partner) @ target

            def gain(adjustment):
                return (mix(own, adjustment) @ target - base) if flag else 0.

            early, early_opposite = earlier(x, y, i, j, offset, flag)
            scores = (base, always if flag else base, (always - base) if flag else 0.,
                      always - base, gain(-partner), early, gain(wa.forecast(offset - .5)),
                      gain(wa.forecast(offset + .5)), early_opposite)
            clear = wa.clear and wb.clear
            cases.append(Case(date, tag, b.line, flag, clash, clear, partner, own, target, scores))
            if details:
                print("case", date, tag, a.line, b.line, flag, int(clash), int(clear),
                      f"{residual:.6f}", wa.hz, wb.hz, *(f"{v:+.9f}" for v in scores))
        print("selection", date, dict(counts), "B tags", dict(tags))
    print("clicks", clicks, "opening agreements", agreements, "max residual s", f"{largest:.7f}")
    return cases


def weights(cases):
    counts = Counter(c.date for c in cases)
    first, second, left, right = DATES.values()
    mass = {first: 1/3, second: 1/3, left: 1/6, right: 1/6}
    return np.array([mass[c.date] / counts[c.date] for c in cases])


def rotations(cases, move, opposite=False):
    """Displace a caller curve or an opening label within date and direction."""
    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.date, c.tag].append(i)
    order = [groups[k] for k in sorted(groups)]
    flags = np.array([c.flag for c in cases])
    a = np.stack([c.a for c in cases])
    b = np.stack([c.b for c in cases])
    target = np.stack([c.target for c in cases])
    w = weights(cases)
    if opposite:
        a = -a
    ref = np.array([c.scores[4 if opposite else 2] for c in cases]) @ w
    movable = sum(len(g) for g in order if len(g) > 1 and
                  (move == "wave" or np.ptp(flags[g]) > 0))
    rng = random.Random(1361)
    gains = []
    for _ in range(999):
        index = np.empty(len(cases), int)
        for g in order:
            index[g] = np.roll(g, rng.randrange(len(g)))
        donor = a[index] if move == "wave" else a
        cue = flags[index] if move == "flag" else flags
        mixed = .8 * b + .2 * donor
        mixed /= np.linalg.norm(mixed, axis=1, keepdims=True)
        gains.append(w @ (cue * np.sum((mixed - b) * target, axis=1)))
    tail = sum(g >= ref - 1e-12 for g in gains)
    print("rotate_opposite" if opposite else "rotate", move, "movable", movable,
          "mean", f"{np.mean(gains):+.8f}",
          "as_good", tail, "add_one", f"{1 + tail}/1000")


def report(cases, name):
    counts = Counter(c.date for c in cases)
    print(name, "support", dict(counts))
    if len(counts) != 4:
        print(name, "incomplete")
        return
    scores = np.array([c.scores for c in cases])
    flags = np.array([c.flag for c in cases])
    print("columns: n regular wins own cue gain always_gain opposite_gain earlier_gain",
          "minus_gain plus_gain earlier_opposite_gain")
    dates = []
    for date in DATES.values():
        idx = [i for i, c in enumerate(cases) if c.date == date]
        values = scores[idx]
        dates.append(values.mean(axis=0))
        print(name, date, len(idx), flags[idx].sum(), sum(values[:, 2] > 0),
              *(f"{v:+.8f}" for v in values.mean(axis=0)))
    w = weights(cases)
    print(name, "grouped", len(cases), flags.sum(), sum(scores[:, 2] > 0),
          *(f"{v:+.8f}" for v in w @ scores))
    if name == "main":
        print("opposite wins", sum(scores[:, 4] > 0), "out of", flags.sum())
        for drop in (list(DATES.values())[:1], list(DATES.values())[1:2], list(DATES.values())[2:]):
            keep = [i for i, c in enumerate(cases) if c.date not in drop]
            print("omit", *drop, f"{np.average(scores[keep, 2], weights=w[keep]):+.8f}")
        rotations(cases, "wave")
        rotations(cases, "flag")
        # Post hoc. See wearer_code in galapagos-ocean/extensions/dominica/deployments.csv.
        # Each deletion leaves one date in each of two remaining groups.
        for code, retain in [(2, [0, 3]), (6, [1, 2])]:
            gain = np.mean(np.array(dates)[retain], axis=0)
            print("omit_wearer_code", code, "cue opposite", f"{gain[2]:+.8f} {gain[4]:+.8f}")
        rotations(cases, "wave", opposite=True)
        rotations(cases, "flag", opposite=True)


def audit_scope(root, data, cases):
    """Post hoc counts only. Narrow the two competition screens separately."""
    tags = markers(root)
    stats = Counter()
    for left, right, offset in PAIRS:
        xs, ys = tags[left[3:]], tags[right[3:]]
        links = [(x, y) for x in xs for y in ys if same(x, y) and min(x.gaps + y.gaps) > 0
                 and max(abs(y.start - x.start - offset), abs(y.end - x.end - offset)) <= .5]
        # With one clock peer per mark and opposing roles, no clock peer can
        # be a competing wearer credit. Keep all other attribution requirements.
        degree = Counter(m for link in links for m in link)
        if not all(any(m.role == "A" for m in group) for group in (xs, ys)):
            continue
        candidates = [y if x.role == "A" else x for x, y in links
                      if degree[x] == degree[y] == 1 and {x.role, y.role} == {"A", "B"}]
        stats["links"] += len(candidates)
        last = defaultdict(lambda: -np.inf)
        for b in sorted(candidates, key=lambda mark: mark.start):
            if sum(b.gaps[:2]) <= 1 and b.start - last[b.rec[:6]] >= 5:
                stats["after_spacing"] += 1
                stats["regular"] += regular(b)
                last[b.rec[:6]] = b.start
    print("clock_only_credit_screen", dict(stats))
    events = defaultdict(list)
    for marks in tags.values():
        for m in marks:
            events[m.rec].extend((t, m.line) for t in accumulate(m.gaps, initial=m.start))
    by_row = {b.line: (a, b) for links in data.values() for a, b, *_ in links}
    print("uncrowded_same_REC", sum(not any(crowded(m, events[m.rec]) for m in by_row[c.row])
                                    for c in cases))


def main(root, details):
    data = prepare(root)
    if {d: len(v) for d, v in data.items()} != dict(zip(DATES, (24, 8, 78, 48))):
        raise ValueError("Check pairing against #436")
    cases = collect(data, details)
    report(cases, "main")
    report([c for c in cases if not c.clash], "uncrowded")
    report([c for c in cases if c.clear], "clear_waves")
    audit_scope(root, data, cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", action="store_true", help="include source rows and individual scores")
    args = parser.parse_args()
    main(args.directory, args.details)
