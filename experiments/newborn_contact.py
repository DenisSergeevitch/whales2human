"""One filmed birth. Score predicted group contact under explicit acoustic clocks."""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import pymupdf

from .closing import HASHES

PAPER = "8362ef3aa5ee34d59798df95f318f57b873a36b1113f38ebe309c3f3eccd8df0"
# Seconds relative to delivery. The readings are approximate, see plan.
STARTS = dict(zip((277, 278, 279, 280, 281, 282, 283, 285, 292),
                  (-3070, -1758, -320, 485, 818, 1185, 1618, 2332, 9800)))
CENTERS = dict(zip(STARTS, (232, 371, 520, 601, 637, 675, 719, 794, 1569)))
# Foreground PDF paths, reference minute, x at tick (pt). Do not use covered ink.
PANELS = [(8637, 9802, 4, 434.076), (9822, 10508, 24, 480.562),
          (10521, 10810, 176, 534.237)]
NS = 10**9


def audio(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES["birth"]:
        raise ValueError("Unexpected Haifa CSV")
    times, marks = defaultdict(list), defaultdict(list)
    with path.open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            k = int(row["Recording"].split("-")[1])
            if k not in STARTS:
                continue
            t = round(NS * Decimal(row["TfS"]))
            times[k].append(t)
            gaps = [round(NS * Decimal(row[f"ICI{j}"])) for j in range(1, 5)]
            if min(gaps) > 0:
                marks[k].append((t + sum(gaps), i, sum(gaps) < NS // 2))
    return {k: (min(v), max(v), sorted(marks[k])) for k, v in times.items()}


def video(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PAPER:
        raise ValueError("Unexpected accepted manuscript")
    with pymupdf.open(path) as doc:
        ink = doc[29].get_drawings()
    for lo, hi, minute, x0 in PANELS:
        dots, vertices = [], []
        for shape in ink[lo:hi]:
            items = shape["items"]
            if shape["type"] == "s" and len(items) > 8:
                vertices.extend(p for line in items for p in line[1:])
            if not shape["fill"] or len(items) != 3:
                continue
            # One filled dot per measurement. Its path starts at the lower pole.
            size = round(shape["rect"].width / .68)
            if size not in (1, 2) or abs(shape["rect"].width - .68 * size) > .02:
                continue
            x, y = items[0][1]
            y -= .163 * size
            count = (236.422 - y) / 8.3595
            if abs(count * 6 - round(count * 6)) > .002 or (count < -.5) != (size == 2):
                raise ValueError("Check dots and unavailable markers")
            dots.append((x, y, round(count * 6)))
        visible = [(x, y) for x, y, n in dots if n >= 0]
        errors = [min(max(abs(x - p.x), abs(y - p.y)) for x, y in visible)
                  for p in vertices]
        print("panel", minute, "visible", len(visible), "unknown", len(dots) - len(visible),
              "line endpoints", len(errors), "max discrepancy pt", round(max(errors), 5))
        if max(errors) > .015:
            raise ValueError("Check visible contact paths")
        # Consecutive ticks are 14.378 pt per 4 min or 10.783 pt per 3 min.
        yield minute, sorted((60 * (minute + (x - x0) / (10.783 / 3)), n)
                             for x, _, n in dots)


class Grid(NamedTuple):
    time: int
    panel: int
    early: int  # Smoothed count in sixths
    late: int
    target: int


def grid(panels):
    for panel, dots in panels:
        def read(t):
            j = bisect_right(dots, (t, 100))
            x, val = min(dots[max(0, j - 1):j + 1], key=lambda v: abs(v[0] - t))
            return val if abs(x - t) <= 1 else -6
        missing = Counter()
        for t in range(int(dots[0][0] // 5) * 5, int(dots[-1][0]) + 1, 5):
            values = [read(t + dt) for dt in (-14, -4, 15)]
            if min(values) < 0:
                missing["first missing at " + str((-14, -4, 15)[values.index(-6)])] += 1
            else:
                missing["complete"] += 1
                yield Grid(t, panel, *values)
        print("grid", panel, dict(missing))


class Case(NamedTuple):
    obs: Grid
    file: int
    row: int
    fast: bool

    def losses(self, cue=None):
        _, _, early, late, target = self.obs
        history = early + 3 * late
        fast = self.fast if cue is None else cue
        # Absolute errors in 1/24 of a contact.
        return tuple(abs(q - 4 * target) for q in
                     (4 * late, history, history + 6 * fast, history + 6))

    def saved(self):
        _, base, new, _ = self.losses()
        return base - new


def join(obs, rec, origins, delay=0, verbose=False):
    audit = Counter()
    result = []
    for z in obs:
        valid = []
        for k, (start, end, marks) in rec.items():
            right = round((z.time - delay - 5 - origins[k]) * NS)
            left = right - 20 * NS
            if start <= left and right <= end:
                valid.append((left, right, marks, k))
        if len(valid) != 1:
            audit["ambiguous" if valid else "outside"] += 1
            continue
        left, right, marks, k = valid[0]
        j = bisect_right(marks, (right, 10**6))
        if not j or marks[j-1][0] <= left:
            audit["no cue"] += 1
            continue
        _, row, fast = marks[j-1]
        result.append(Case(z, k, row, fast))
    if verbose:
        print("join", dict(audit))
    return result


def summarize(cases, label):
    if not cases:
        print(label, "no cases")
        return
    print(label, "n, unique, fast, fast unique", len(cases), len({c.row for c in cases}),
          sum(c.fast for c in cases), len({c.row for c in cases if c.fast}),
          "MAE Last History Fast All", *(round(mean(x) / 24, 6)
                                        for x in zip(*(c.losses() for c in cases))),
          "fast wins/ties/losses", *(sum(c.fast and (c.saved() * sign > 0 if sign else
                                                     c.saved() == 0) for c in cases)
                                    for sign in (1, 0, -1)))


def parts(cases):
    groups = defaultdict(list)
    for c in cases:
        groups[c.file].append(c)
    return groups


def rotations(cases):
    errors = []
    for i in range(100):
        loss = 0
        for group in parts(cases).values():
            n = len(group)
            loss += sum(c.losses(group[(j + i*n//100) % n].fast)[2] for j, c in enumerate(group))
        errors.append(loss)
    print("rotations tying or beating Fast", sum(v <= errors[0] for v in errors[1:]), "/ 99")


def clocks(obs, rec, curve):
    totals = []
    # With one origin per file, the worst total saving can be computed exactly.
    # A doubly covered window must be removed from both files, even if one
    # lacks a fifth click. Only neighboring files can compete.
    variants = []
    for k, (start, end, marks) in sorted(rec.items()):
        shifts = {}
        for delta in range(-60, 61):
            o = STARTS[k] + delta
            covered = {z.time for z in obs if start <= (z.time - 25 - o)*NS
                       and (z.time - 5 - o)*NS <= end}
            gains = {c.obs.time: c.saved() for c in join(obs, {k: rec[k]}, {k: o})}
            shifts[delta] = covered, gains
        variants.append(shifts)
    possible = [set.union(*(v[0] for v in group.values())) for group in variants]
    if any(a & b for i, a in enumerate(possible) for b in possible[i+2:]):
        raise ValueError("Nonadjacent overlap")
    prev, scores = {0: (set(), {})}, {0: (0, [])}
    for group in variants:
        new = {}
        for d, (cover, gains) in group.items():
            def add(i):
                past, points = prev[i]
                drop = sum(points.get(t, 0) + gains.get(t, 0) for t in past & cover)
                return scores[i][0] - drop, scores[i][1] + [d]
            best, path = min(map(add, prev))
            new[d] = best + sum(gains.values()), path
        prev, scores = group, new
    worst, shifts = min(scores.values())
    offsets = {k: STARTS[k] + v for k, v in zip(sorted(rec), shifts)}
    bad = join(obs, rec, offsets)
    assert sum(c.saved() for c in bad) == worst
    print("minimum total, independent shifts", worst / 24, shifts)
    summarize(bad, "adverse clocks")
    print("fast by file", Counter(c.file for c in bad if c.fast))
    for delta in range(-60, 61):
        sample = join(obs, rec, {k: v + delta for k, v in STARTS.items()})
        gain = mean(c.saved() for c in sample) / 24
        totals.append(gain)
        if curve:
            print("shift", delta, len(sample), sum(c.fast for c in sample), round(gain, 6))
    print("common shifts gaining", sum(v > 0 for v in totals), "/121", min(totals), max(totals))


def main(args):
    obs = list(grid(video(args.pdf)))
    rec = audio(args.csv)
    for k, (first, last, marks) in rec.items():
        print(k, "fifths", len(marks), "fast", sum(m[2] for m in marks))
    cases = join(obs, rec, STARTS, verbose=True)
    summarize(cases, "nominal")
    for k, group in parts(cases).items():
        summarize(group, k)
    for value in (4, 24, 176):
        summarize([c for c in cases if c.obs.panel == value], "panel " + str(value))
    for rise in (False, True):
        summarize([c for c in cases if (c.obs.late > c.obs.early) == rise], "rising " + str(rise))
    for fast in (False, True):
        sub = [c.obs for c in cases if c.fast == fast]
        print("fast", fast, "increase >1", sum(z.target > z.late + 6 for z in sub), "/", len(sub))
    if args.details:
        for c in cases:
            print(c, c.saved())
    rotations(cases)
    alternate = {k: 60 * ((x - 552) / 6.22 - .5) for k, x in CENTERS.items()}
    summarize(join(obs, rec, alternate), "bar centers")
    summarize(join(obs, rec, STARTS, 60), "extra minute")
    clocks(obs, rec, args.curve)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--curve", action="store_true")
    parser.add_argument("--details", action="store_true")
    main(parser.parse_args())
