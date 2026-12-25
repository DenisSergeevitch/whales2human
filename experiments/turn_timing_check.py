"""T-551 independent arithmetic check. Supply the directory and a --details transcript."""
import csv
import hashlib
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import accumulate, product
from math import acos, cos, degrees, sin
from statistics import geometric_mean, median
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

# Integer nanoseconds for annotations. Each source time rounds independently.
S = 10**9
TICK = S // 10
TOL = S // 500
DAYS = {"106a": ("2014-04-16", 30655), "114b": ("2014-04-24", 23390),
        "119a": ("2014-04-29", 33470), "061b": ("2015-03-02", 26830),
        "078a": ("2015-03-19", 35600), "085a": ("2015-03-26", 34260),
        "090a": ("2015-03-31", None)}


class Row(NamedTuple):
    start: int
    number: int
    rec: str
    own: bool
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps)


def table(path):
    groups = defaultdict(list)
    with path.open(newline="") as stream:
        for n, c in enumerate(csv.DictReader(stream), 2):
            rec = c["REC"]
            if rec[2:5] not in {t[:3] for t in DAYS}:
                continue
            own = c["Whale"] == "1"
            if "IDN" in c:
                assert own == bool(int(c["IDN"])) == bool(float(c["Focal"]))
            # The longest development S01 wearer coda has 20 clicks.
            gaps = tuple(round(Fraction(c[f"ICI{i}"])*S)
                         for i in range(1, min(int(c["nClicks"]), 41)))
            groups[rec[2:6]].append(Row(round(Fraction(c["TsTo"])*S), n, rec, own, gaps))
    return groups


def matrix(h, p, r):
    z = [[cos(h), -sin(h), 0], [sin(h), cos(h), 0], [0, 0, 1]]
    y = [[cos(p), 0, -sin(p)], [0, 1, 0], [sin(p), 0, cos(p)]]
    x = [[1, 0, 0], [0, cos(r), -sin(r)], [0, sin(r), cos(r)]]
    return np.array(z) @ y @ x


def rebuild(tag, source, revised, data, join_tag):
    day, release = DAYS[tag]
    calls = sorted(source[tag])
    marks = [(t, c.number) for c in calls for t in accumulate(c.gaps, initial=c.start)]
    rivals = [c.gaps for table in (source, revised) for k, group in table.items()
              if k[:3] == tag[:3] and k != tag for c in group if c.own]
    depth = data["p"][:(release-30)*10] if release else data["p"]
    assert data["fs"] == 10

    def verified(c):
        match = [v for v in revised[tag] if c.start == v.start and (join_tag or c.rec == v.rec)]
        if len(match) != 1 or match[0].own != c.own:
            return False
        g = match[0].gaps
        if c.own:
            if len(g) != len(c.gaps) or len(g) < 2:
                return False
            if any(len(u) == len(g) and max(abs(a-b) for a, b in zip(u, v)) < TOL
                   for u in rivals for v in (g, c.gaps)):
                return False
            if any(abs(t-s) <= TOL for s in accumulate(c.gaps, initial=c.start)
                   for t, n in marks if n != c.number):
                return False
        elif len(g) < 4:
            return False
        return all(abs(a-b) <= TOL for a, b in zip(c.gaps if c.own else c.gaps[:4], g))

    def turn(i, compass=True):
        a, b = [matrix(data["head"][j] if compass else 0, data["pitch"][j], data["roll"][j])
                for j in (i, i+20)]
        return degrees(acos(np.clip((np.trace(a.T @ b)-1)/2, -1, 1))) / 2

    # Build all incoming prefixes first. Apply the 10 s lockout only for pairs.
    fifth = {}
    for i, b in enumerate(calls):
        if b.own or len(b.gaps) < 4 or min(b.gaps[:4]) < 15_000_000:
            continue
        t = b.start + sum(b.gaps[:4])
        if not any(n != b.number and b.start-TICK <= u <= t for u, n in marks):
            fifth[i] = t
    chosen, stop = set(), 0
    for i in sorted(fifth, key=fifth.get):
        if (fifth[i] >= max(stop, 21*S) and calls[i].start >= 109*TICK
                and fifth[i]//TICK+100 < len(depth)):
            chosen.add(i)
            stop = fifth[i]+10*S

    pairs, grid = [], []
    for i, a in enumerate(calls, 1):
        if not a.own or not verified(a):
            continue
        b = calls[i] if i in fifth else None
        if b and (a.rec != b.rec or not 2*S <= b.start-a.end <= 8*S or
                  max(v.end for v in calls[:i]) > b.start or not verified(b)):
            b = None
        if b and i in chosen:
            pairs.append((a, b))
        for lag in range(4, 11):
            time = a.end + lag*S
            j = time // TICK
            if j < 200 or j+20 >= len(depth):
                continue
            cue = bool(b and fifth[i] <= time and 15*TICK <= time-b.start < 25*TICK)
            active = [c.own for c in calls if 0 <= time-c.start <= 20*S]
            key = day, a.number, lag, b.number if cue else 0
            grid.append((key, [lag, depth[j], data["pitch"][j], (depth[j]-depth[j-50])/5,
                               turn(j-20), turn(j-40), sum(active), active.count(False), cue],
                         turn(j)))
    return pairs, turn, grid, len(chosen)


def check_grid(rows, expected):
    keys, x, y = zip(*rows)
    x, y = np.asarray(x), np.asarray(y)
    assert set(keys) == set(expected) and len(keys) == len(expected)
    days = np.array([k[0] for k in keys])
    for day in sorted(set(days)):
        test = days == day
        answers = []
        for features in (x[:, :-1], x):
            # Fit on the original scale with corresponding penalties on the slopes.
            std = features[~test].std(axis=0)
            design = np.column_stack([np.ones(len(x)), features])
            penalty = np.diag(np.r_[0, std*np.sqrt(10)])
            fit = np.vstack([design[~test], penalty])
            coef = np.linalg.lstsq(fit, np.r_[y[~test], np.zeros(len(penalty))], rcond=None)[0]
            answers.append(np.clip(design[test] @ coef, 0, 90))
        for i, a, b in zip(np.flatnonzero(test), *answers):
            actual = [y[i], a, b, abs(y[i]-a), abs(y[i]-b)]
            np.testing.assert_allclose(actual, expected[keys[i]], atol=5.01e-7, rtol=0)


def check_controls(lines, name, groups):
    # Explicit Cartesian enumeration, including zero offsets.
    values = [sum(v)/len(v) for v in product(*groups)]
    moved = [sum(v)/len(v) for v in product(*(g[1:] for g in groups))]
    metrics = [values[0], sum(moved)/len(moved), sum(values[1:])/(len(values)-1),
               sum(values)/len(values)]
    line = next(s for s in lines if s.startswith(name + " real /"))
    np.testing.assert_allclose(list(map(float, line.split()[-4:])), list(map(float, metrics)),
                               atol=5.01e-7, rtol=0)
    print(name, "rotation tail", sum(v >= values[0] for v in values), "of", len(values))


def main(root, report):
    hashes = {name: h for h, name in map(str.split, Path(__file__).with_name(
        "inputs.sha256").read_text().splitlines())}

    def get(name):
        f = root / name
        assert hashlib.sha256(f.read_bytes()).hexdigest() == hashes[name]
        return f

    lines = report.read_text().splitlines()
    join_tag = "post hoc" in lines[0]
    pairs, trials, timing = {}, {}, {}
    for row in lines:
        parts = row.split()
        if len(parts) < 2 or parts[1] == "date":
            continue
        if parts[0] == "pair":
            pairs[parts[1], int(parts[2]), int(parts[3])] = list(map(float, parts[4:]))
        if parts[0] == "trial":
            trials[(parts[1], *map(int, parts[2:5]))] = list(map(float, parts[5:]))
        if parts[0] == "timing":
            timing[parts[1]] = list(map(float, parts[2:10]))

    source = table(get("S01/sperm-whale-dialogues.csv"))
    revised = table(get("retag.csv"))
    rows, rotations, flips, longer, ratios = [], [], [], [], []
    chosen = total = wins = 0
    for tag, (day, _) in DAYS.items():
        data = loadmat(get(f"S06/sw{day[2:4]}_{tag}prh10.mat"), squeeze_me=True,
                       variable_names=["p", "head", "pitch", "roll", "fs"])
        group, turn, grid, n = rebuild(tag, source, revised, data, join_tag)
        chosen += n
        rows.extend(grid)
        success = lead = tilt = long = long_wins = 0
        for a, b in group:
            own = turn(a.end//TICK+20)
            later = turn(b.start//TICK+20)
            ratios.append(later/own)
            before = turn(b.start//TICK-40)
            result = [(b.start-a.end)/S, own, later, before, float(later < own)]
            np.testing.assert_allclose(result, pairs.pop((day, a.number, b.number)),
                                       atol=5.01e-7, rtol=0)
            total += 1
            wins += int(later < own)
            success += later < own
            lead += later < before
            tilt += turn(b.start//TICK+20, False) < turn(a.end//TICK+20, False)
            if b.start-a.end >= 4*S:
                long += 1
                long_wins += later < own
        size = len(group)
        if size:
            flips.append([Fraction(success, size), Fraction(size-success, size)])
            metrics = [size, success, 0, success/size, lead/size, tilt/size, long, long_wins]
            np.testing.assert_allclose(metrics, timing.pop(day), atol=5.01e-7, rtol=0)
        for sample, target in [(group, rotations),
                               ([(a, b) for a, b in group if b.start-a.end >= 4*S], longer)]:
            if len(sample) < 2:
                continue
            delays = [b.start-a.end for a, b in sample]
            scores = []
            for offset in range(len(sample)):
                shifted = delays[offset:] + delays[:offset]
                count = sum(turn((a.end+d)//TICK+20) < turn(a.end//TICK+20)
                            for (a, _), d in zip(sample, shifted))
                scores.append(Fraction(int(count), len(sample)))
            target.append(scores)

    assert not pairs and not timing and chosen == 310
    check_grid(rows, trials)
    print("Verified", wins, "wins in", total, "pairs and", len(rows), "forecasts")
    actual = sum(v[0] for v in flips)
    print("Date flip tail", sum(sum(z) >= actual for z in product(*flips)), "of", 2**len(flips))
    check_controls(lines, "multi-pair", rotations)
    check_controls(lines, "post-hoc long", longer)
    scores = [v[0] for v in flips]
    draws = sorted(sum(v)/len(scores) for v in product(scores, repeat=len(scores)))
    k = len(draws)//40
    print("Date bootstrap %.6f %.6f" % (draws[k], draws[-1-k]))
    print("Rate ratios %.6f %.6f" % (geometric_mean(ratios), median(ratios)))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
