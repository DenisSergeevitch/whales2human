"""Can the two positions be too far apart for one whale? See plan.md."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from math import asin, cos, hypot, isfinite, pi, radians, sin
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
TEST = "ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532".split()
HEAVY = {"ble50820180910", "ble50820180911"}


class Track(NamedTuple):
    row: int
    dep: str
    file: str
    z: float
    r: float
    angle: float
    first: float
    last: float

    @property
    def day(self):
        return self.dep+self.file[:8]

    @property
    def xy(self):
        a = radians(self.angle)
        return self.r*cos(a), self.r*sin(a)


def load(name):
    tracks, skipped = [], 0
    with (HERE.parent / name).open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 1):
            if r["deployment"] not in TEST:
                continue
            try:
                t = datetime.fromisoformat(r["file"]).replace(tzinfo=timezone.utc).timestamp()
                values = [float(r[k]) for k in ("depth", "range", "bearing", "first", "last")]
                z, radius, a, first, last = values
                if not all(map(isfinite, values)) or radius < 0 or first > last:
                    raise ValueError
            except (TypeError, ValueError):
                skipped += 1
                continue
            tracks.append(Track(i, r["deployment"], r["file"], z, radius, a, t+first, t+last))
    return tracks, skipped


def inputs():
    tables = []
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((HERE.parent / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected version: {name}")
        rows, skipped = load(name)
        tables.append((name, rows, skipped))
    return tables


def separation(a, b):
    x, y = a.xy
    u, v = b.xy
    return hypot(x-u, y-v)


def original(rows):
    """Rows are distinct even for two tracks with the same timestamp."""
    for site in TEST:
        ix = sorted((i for i, a in enumerate(rows) if a.dep == site), key=lambda i: rows[i].first)
        for offset, i in enumerate(ix):
            for j in ix[offset+1:]:
                gap = rows[j].first-rows[i].last
                if gap >= 2700:
                    break
                if gap >= 60 and separation(rows[i], rows[j]) > 2.5*gap+300:
                    yield i, j


def movement(track, u, universal=False):
    length = u*(track.last-track.first+1)
    bound = 2*length
    if not universal and track.r-.5 > length:
        bound = length/cos(asin(length/(track.r-.5))/2)
    printing = .5 + 2*track.r*sin(radians(.025))
    return bound+printing


def margin(a, b, speed=2.5, spare=300, universal=False, sound=True):
    """Positive only if the pair passes this sufficient condition."""
    u = speed/(1-speed/1500) if sound else speed
    threshold = u*(b.first-a.last+1) + movement(a, u, universal) + movement(b, u, universal) + spare
    return separation(a, b) - threshold


def radial(a, b):
    return abs(b.r-a.r) - 2.5/(1-2.5/1500)*(b.last-a.first+1) - 301


def example():
    # Each track is 230 s long. The same whale moves steadily on one ray.
    a, b = [Track(i, "mock", "", 500, 800+2.2*(start+115), 0, start, start+230)
            for i, start in enumerate((0, 290))]
    gap = b.first-a.last
    assert separation(a, b) > 5*gap+300 and margin(a, b) < 0
    print(f"Single animal example: {separation(a,b):.0f} m, gap {gap} s, "
          f"original {2.5*gap+300:.0f} m, doubled speed {5*gap+300:.0f} m, "
          f"primary threshold {separation(a,b)-margin(a,b):.1f} m")


def residual(values, columns):
    X = np.column_stack(columns)
    return values-X@np.linalg.lstsq(X, values, rcond=None)[0]


def depth(rows):
    """Corrected reference: fit and choose strangers within deployment."""
    base = np.empty(len(rows))
    adjusted = np.full(len(rows), np.nan)
    for dep in TEST:
        ix = [i for i, a in enumerate(rows) if a.dep == dep]
        if not ix:
            continue
        a = [rows[i] for i in ix]
        z, r, angle = np.array([[t.z, t.r/1000, radians(t.angle)] for t in a]).T
        one = np.ones(len(a))
        plain = residual(z, [one, r, r*r, np.cos(angle), np.sin(angle)])
        base[ix] = plain/plain.std()
        h = np.array([t.first % 86400 for t in a])*pi/43200
        timed = residual(base[ix], [one, np.cos(h), np.sin(h), np.cos(2*h), np.sin(2*h)])
        x, y = np.array([t.xy for t in a]).T
        day = np.array([datetime.fromisoformat(t.file).toordinal() for t in a])
        for k, i in enumerate(ix):
            near = (abs(day-day[k]) >= 3) & (np.hypot(x-x[k], y-y[k]) < 700)
            if near.sum() >= 3:
                adjusted[i] = timed[near].mean()
        # The corrected score subtracts the neighbours' baseline from this
        # track's time-adjusted value. Keep NaN when fewer than three exist.
        adjusted[ix] = timed-adjusted[ix]
    return base, adjusted


def linked(pairs, value):
    return [(i, j) for i, j in pairs if np.isfinite(value[i]) and np.isfinite(value[j])]


def score(label, rows, edges, value, names, weights, details=False):
    pairs = linked(edges, value)
    count = Counter(j for i, j in pairs)
    mass = Counter(rows[j].day for j in count)
    print(f"  {label}: {len(pairs)} pairs, {len(count)} later, {len(mass)} days")
    if not pairs:
        return None
    index = {d: i for i, d in enumerate(names)}
    cv = np.zeros((len(names), 2))
    for i, j in pairs:
        a, b = value[i], value[j]
        k = index[rows[j].day]
        cv[k, 0] += a*b/count[j]
        cv[k, 1] += (a*a+b*b)/(2*count[j])
    c, v = cv.sum(0)
    C, V = (weights @ cv).T
    result = C[V > 0]/V[V > 0]
    lo, hi = np.percentile(result, [2.5, 97.5]) if len(result) else (np.nan, np.nan)
    print(f"    score {c/v:+.6f} ({lo:+.6f}, {hi:+.6f}), {len(C)-len(result)} undefined")
    if details:
        d, n = mass.most_common(1)[0]
        values = [(c-x)/(v-y) for x, y in cv if y > 0 and v-y > 0]
        print(f"    heaviest {d}, {n}/{len(count)} later tracks")
        if values:
            print(f"    omit one contributing day, {min(values):+.6f} to {max(values):+.6f}")
    return lo > 0 if len(result) >= .99*len(C) else None


def report(rows, pairs):
    names = sorted({rows[j].day for i, j in pairs})
    draws = np.random.default_rng(0).integers(0, len(names), size=(4000, len(names)))
    weights = np.array([np.bincount(row, minlength=len(names)) for row in draws])
    plain, adjusted = depth(rows)
    for label, rule in [("Original", lambda a, b: 1), ("Duration", margin),
                        ("Universal", lambda a, b: margin(a, b, universal=True)),
                        ("Radial", radial), ("5 m/s", lambda a, b: margin(a, b, speed=5)),
                        ("No spare", lambda a, b: margin(a, b, spare=0)),
                        ("1,000 m spare", lambda a, b: margin(a, b, spare=1000)),
                        ("No sound delay", lambda a, b: margin(a, b, sound=False))]:
        kept = [(i, j) for i, j in pairs if rule(rows[i], rows[j]) > 0]
        restricted = [(i, j) for i, j in kept if rows[j].day not in HEAVY]
        print(f"{label}, {len(pairs)-len(kept)} excluded")
        tests = [score("all", rows, kept, plain, names, weights, True),
                 score("without two dates", rows, restricted, plain, names, weights),
                 score("less hour and place", rows, kept, adjusted, names, weights)]
        print("  three lower limits positive:", "undecided" if None in tests else all(tests))
        if label not in {"Duration", "Original"}:
            continue
        same = lambda a, b: a.file == b.file
        short = lambda a, b: b.first-a.last < 720
        for title, fn, choice in [("same file", same, True), ("different files", same, False),
                                  ("under 12 min", short, True), ("12 min or more", short, False)]:
            subset = [(i, j) for i, j in kept if fn(rows[i], rows[j]) == choice]
            score(title, rows, subset, plain, names, weights)
        if label == "Duration":
            for i, j in pairs:
                a, b = rows[i], rows[j]
                if margin(a, b) <= 0:
                    print(f"  example rows {a.row}, {b.row}, {a.dep}, {a.file}, {b.file}, "
                          f"gap {b.first-a.last:.0f} s, lengths {a.last-a.first:.0f} and {b.last-b.first:.0f} s, "
                          f"distance {separation(a,b):.1f} m, threshold {separation(a,b)-margin(a,b):.1f} m")
                    break


def main():
    if sys.argv[1:] not in ([], ["--pairs"]):
        raise SystemExit("usage: check.py [--pairs]")
    first, second = inputs()
    equal = Counter(t[1:] for t in first[1]) == Counter(t[1:] for t in second[1])
    if len(sys.argv) == 1:
        example()
        print(f"Same test rows in both tables: {equal}")
    for name, rows, skipped in ([first] if equal else [first, second]):
        edges = list(original(rows))
        if name == first[0] and (len(edges), len({j for _, j in edges})) != (3081, 634):
            raise ValueError("Published test roster not recovered")
        if len(sys.argv) == 1:
            print(name, len(rows), "complete test rows,", skipped, "incomplete")
            report(rows, edges)
        else:
            out = csv.writer(sys.stdout, lineterminator="\n")
            out.writerow(["table", "earlier_row", "later_row", "gap_s", "distance_m",
                          "duration_margin_m", "radial_margin_m", "duration_pass"])
            for i, j in edges:
                a, b = rows[i], rows[j]
                out.writerow([name, a.row, b.row, int(b.first-a.last), f"{separation(a,b):.6f}",
                              f"{margin(a,b):.6f}", f"{radial(a,b):.6f}", int(margin(a,b)>0)])


if __name__ == "__main__":
    main()
