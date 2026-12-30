"""Replay Lake Zurich depth and direction comparisons using only the standard library."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from itertools import combinations
from math import acos, degrees, hypot, sqrt
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent
ASSIGNED = {"09": "B", "12": "A", "15": "C", "20": "B"}
UNITS = [(n, r) for n in ASSIGNED for r in "ABC"]
SETTINGS = (2, 4)
WINDOWS = ("MM", "HH", "RR", "MH", "HM")
METHODS = ("strongest", "high", "low")
FS = 50_000
SPEED = 1425.45
OFFSET = 0.001388


@dataclass
class Link:
    side: float
    receiver: float
    dx: float
    dy: float
    rel_y: float
    peaks: dict
    pairs: dict


@dataclass
class Front:
    radius: float
    b: list
    ratio: float
    side: float


@dataclass
class Result:
    early: Front = None
    late: Front = None
    depth: float = None
    accepted: bool = False
    angle: float = None
    gap: float = None


def read(root):
    def table(stem):
        with (root / (stem + ".tsv")).open(encoding="utf8") as fh:
            r = csv.reader(fh, delimiter="\t")
            next(r)
            yield from r

    data = {}
    for n, z, buoy, *fields in table("geometry"):
        data[n, buoy, int(z)] = Link(*map(float, fields), {}, {})
    for stem in ("peaks", "pairs"):
        for n, z, buoy, window, *cells in table(stem):
            link = data[n, buoy, int(z)]
            row = [[float(a.split(",")[0]) for a in c.split() if a != "-"] for c in cells]
            if stem == "peaks":
                link.peaks[window] = row  # in descending amplitude
            else:
                link.pairs[window] = row
    if set(data) != {(n, r, z) for n, r in UNITS for z in SETTINGS}:
        raise ValueError("Incorrect link list")
    for v in data.values():
        if not (tuple(v.peaks) == WINDOWS and tuple(v.pairs) == METHODS[1:] and
                all(len(t) == 4 for t in v.peaks.values()) and
                all(len(t) == 6 for t in v.pairs.values())):
            raise ValueError("Missing observations")
    return data


def center(x):
    mu = mean(x)
    return [v - mu for v in x]


def angle(x, y):
    scale = hypot(*x) * hypot(*y)
    if not scale:
        return None
    cos = sum(i*j for i, j in zip(x, y)) / scale
    return degrees(acos(min(1, max(-1, cos))))


def front(lengths, side):
    q = [x*x for x in lengths]
    b = center(q)
    radius2 = mean(q) - 3 * side**2 / 8
    if radius2 <= 0:
        return None
    mag = hypot(*b)
    # Solve the regular tetrahedron identity for the smaller feasible spacing.
    disc = mean(q)**2 - 0.75 * mag**2
    implied = mag / sqrt(mean(q) + sqrt(disc)) if disc >= 0 else None
    return Front(sqrt(radius2), b, mag / (side * sqrt(2 * radius2)), implied)


def passes(f, tol=0.2):
    return f is not None and 1 - tol <= f.ratio <= 1 + tol


def estimate(link, w, *, c=SPEED, offset=OFFSET, multiplier=1, tol=0.2,
             mode="main", shift=0):
    obs = link.peaks[w]
    result = Result()
    if not all(obs):
        return result
    a = link.side * multiplier
    peaks = [sorted((t / FS - offset) * c for t in p) for p in obs]
    d = [v[0] for v in peaks]
    if min(d) <= 0:
        return result
    first = result.early = front(d, a)
    if mode == "direct":
        if passes(first):
            errors = {z: abs(hypot(link.dx, link.dy, link.receiver - z) - first.radius)
                      for z in SETTINGS}
            if errors[2] != errors[4]:
                result.depth = min(errors, key=errors.get)
                result.accepted = True
        return result
    if min(map(len, peaks)) < 2:
        return result
    s = [p[-1 if mode == "last" else 1] for p in peaks]
    result.gap = mean(s) - mean(d)
    if mode == "repeat":
        s = [v + result.gap for v in d]
    s = s[shift:] + s[:shift]
    second = result.late = front(s, a)
    if first and second:
        result.angle = angle(first.b, second.b)
    q = [(y*y - x*x) / 4 for x, y in zip(d, s)]
    result.depth = (mean(q) / link.receiver if mode == "mean" else
                    sqrt(2) * hypot(*center(q)) / a)
    result.accepted = tol is None or (passes(first, tol) and passes(second, tol))
    return result


def compare(data, windows=WINDOWS[:2], **options):
    """Withhold assigned depth when estimating each link."""
    readings = {key: [estimate(link, w, **options) for w in windows]
                for key, link in data.items()}
    wins = set()
    for n, buoy in UNITS:
        lo, hi = (readings[n, buoy, z] for z in SETTINGS)
        if all(a.accepted and b.accepted and abs(a.depth-2) <= 0.75 and
               abs(b.depth-4) <= 0.75 and b.depth - a.depth >= 1 for a, b in zip(lo, hi)):
            wins.add((n, buoy))
    return readings, wins


def pressure(link, band):
    cells = link.pairs[band]
    if not all(cells):
        return None
    t = [0.0] * 4
    rows = list(zip(combinations(range(4), 2), (cell[0] for cell in cells)))
    # Complete graph normal matrix is 4 I on the sum-zero subspace.
    for (i, j), lag in rows:
        t[i] -= lag / 4
        t[j] += lag / 4
    residual = max(abs(t[j] - t[i] - lag) for (i, j), lag in rows)
    scale = sqrt(2) * SPEED * hypot(*t) / (FS * link.side)
    if residual <= 1 and 0.8 <= scale <= 1.2:
        return t
    return None


def strongest(link):
    if all(link.peaks["RR"]):
        lengths = [(row[0] / FS - OFFSET) * SPEED for row in link.peaks["RR"]]
        f = front(lengths, link.side)
        if min(lengths) > 0 and passes(f):
            return f.b
    return None


def directions(link, primary, stop_ok, z):
    holdout = estimate(link, "RR")
    ready = stop_ok and holdout.accepted and abs(holdout.depth - z) <= 0.75
    resolved = ready and all(v.angle is not None and v.angle >= 5 for v in primary + [holdout])
    for method in METHODS:
        vector = strongest(link) if method == "strongest" else pressure(link, method)
        early = late = None
        if vector and holdout.accepted:
            early = angle(vector, holdout.early.b)
            late = angle(vector, holdout.late.b)
        if not ready:
            decision = "ineligible"
        elif not resolved:
            decision = "unresolved"
        elif early is None or late is None:
            decision = "missing"
        elif late <= 5 and early - late >= 5:
            decision = "late"
        elif early <= 5 and late - early >= 5:
            decision = "early"
        else:
            decision = "ambiguous"
        yield method, holdout, early, late, decision


def alternatives():
    yield "primary", {}
    for i in (1, 2, 3):
        yield f"shift_{i}", dict(shift=i)
    for k in ("direct", "repeat", "mean", "last"):
        yield k, dict(mode=k)
    yield "cross_reference", dict(windows=("MH", "HM"))
    for m in (0.8, 1.2):
        yield f"side_x{m}", dict(multiplier=m)
    for c in (1420, 1430):
        yield f"speed_{c}", dict(c=c)
    yield "zero_delay", dict(offset=0)
    yield "ten_percent", dict(tol=0.1)
    yield "no_check", dict(tol=None)


def fmt(x, decimals=4):
    if x is None:
        return "-"
    return f"{x:.{decimals}f}"


def unit(n, r):
    return n + r


def summary(data):
    assigned = set(ASSIGNED.items())
    main, wins = compare(data)
    print("Stop counts. Unit = both settings at the same buoy in both windows.")
    print("variant            assigned    other     assigned wins      other wins")
    for name, options in alternatives():
        _, passed = compare(data, **options)
        chosen, others = passed & assigned, passed - assigned
        a = ",".join(unit(*u) for u in sorted(chosen)) or "-"
        b = ",".join(unit(*u) for u in sorted(others)) or "-"
        print(f"{name:19s} {len(chosen)}/4       {len(others)}/8      {a:17s}  {b}")
        if name in ("primary", "shift_1"):
            print("  assigned successes out of 3 after omitting",
                  "  ".join(f"{n}={len(chosen-{(n, r)})}" for n, r in sorted(assigned)))
    print("\nAssigned links. ! = front failed. - = no observation.")
    print("unit z   range_m  middle_m   high_m  reserve_m    angles(M,H,R) deg")
    tallies = {name: Counter() for name in METHODS}
    late_stops = {name: set() for name in METHODS}
    changed = Counter()
    for key, link in data.items():
        n, buoy, z = key
        group = "assigned" if (n, buoy) in assigned else "other"
        if group == "assigned":
            v = main[key] + [estimate(link, "RR")]
            deps = " ".join(f"{fmt(t.depth,3):>8s}{'!' if t.depth is not None and not t.accepted else ' '}"
                            for t in v)
            print(f"{n+buoy:4s} {z}  {hypot(link.dx,link.dy):7.2f} {deps}  ",
                  " ".join(f"{fmt(t.angle, 2):>6s}" for t in v))
            for method, _, _, _, decision in directions(link, main[key], (n, buoy) in wins, z):
                tallies[method][decision] += 1
                if decision == "late":
                    late_stops[method].add(n)
        for w in WINDOWS[:2]:
            if all(len(p) >= 2 for p in link.peaks[w]) and any(len(p) == 3 for p in link.peaks[w]):
                changed[group] += 1
    print(f"\nLast vs second changes a proposed front in {changed['assigned']}/16 assigned"
          f" and {changed['other']}/32 other windows.")
    for method in METHODS:
        print(method, dict(tallies[method]), f"late on {len(late_stops[method])}/4 stops")
    for n in ASSIGNED:
        diffs = [data[n, "C", z].rel_y - data[n, "B", z].rel_y for z in SETTINGS]
        print(f"{n} C minus B northing (m): {diffs[0]:.3f}, {diffs[1]:.3f}")


def details(data, output):
    output.mkdir(parents=True, exist_ok=True)
    main, wins = compare(data)
    with (output / "fronts.tsv").open("x", newline="", encoding="utf8") as ff:
        writers = csv.writer(ff, delimiter="\t", lineterminator="\n")
        writers.writerow("stop setting buoy window range_m gap_m ratio_D ratio_S "
                         "implied_side_D_m implied_side_S_m depth_m split_deg accepted".split())
        for (n, b, z), link in data.items():
            for w in WINDOWS:
                v = estimate(link, w)
                fronts = [v.early, v.late]
                diagnostics = [getattr(f, col) if f else None
                               for col in ("ratio", "side") for f in fronts]
                values = [hypot(link.dx, link.dy), v.gap, *diagnostics, v.depth, v.angle]
                writers.writerow([n, z, b, w, *map(fmt, values), int(v.accepted)])
    with (output / "directions.tsv").open("x", newline="", encoding="utf8") as ff:
        writers = csv.writer(ff, delimiter="\t", lineterminator="\n")
        writers.writerow("stop setting buoy method split_deg from_early_deg from_late_deg decision".split())
        for (n, b, z), link in data.items():
            for m, v, e, l, dec in directions(link, main[n, b, z], (n, b) in wins, z):
                writers.writerow([n, z, b, m, fmt(v.angle), fmt(e), fmt(l), dec])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", type=Path, default=HERE)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    data = read(args.tables)
    summary(data)
    if args.details:
        details(data, args.details)


if __name__ == "__main__":
    main()
