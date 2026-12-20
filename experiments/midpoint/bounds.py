"""Check the absolute-error inequalities without audio or third-party packages.

No argument reads scores.csv. With a results directory, rebuild it from the
original sample numbers, check every value and repeat the calculations.
"""

import argparse
import csv
import itertools
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median
from typing import NamedTuple

SETS = {
    "H": ("test-array", 500),
    "B": ("test-buoy-40", 100),
    "C": ("test-second-40", 100),
    "X": ("extension-buoy-40", 100),
}
HEADER = ["set", "day", "status", "return_minus_P", "last_minus_P", "twenty_d"]


class Trial(NamedTuple):
    """All three distances in twentieths of a sample. No timestamps or source labels."""

    e: int | None  # return minus median, or unknown
    last: int  # last gap minus median
    d: int  # original shift


def extract(folder):
    for key, (name, rate) in SETS.items():
        batch = []
        with (folder / (name + "-cases.csv")).open() as f:
            for r in csv.DictReader(f):
                status = r["status"]
                if status == "before_cut":
                    continue
                b = list(map(int, r["b"].split()))
                a = int(r["a"].split()[-1]) - b[-1]
                p = median([y - x for x, y in itertools.pairwise(b)])
                end = (60 if key == "H" else 180) * 1000 * rate
                if 4 * b[-1] + 3 * p + 200 * rate > 4 * end:
                    assert status == "edge"
                    continue
                assert abs(float(r["issue_s"]) * 1000 * rate - (b[-1] + 0.75 * p + 50 * rate)) < 1e-6
                d = 2 * a - p
                last = b[-1] - b[-2]
                for field, val in (
                    ("median", p),
                    ("adjusted", p + d / 20),
                    ("last", last),
                    ("opposite", p - d / 20),
                    ("last_plus", last + d / 20),
                ):
                    assert abs(float(r[field + "_ms"]) * rate - val) < 1e-6
                e = int(r["next"]) - b[-1] - p if status == "scored" else ""
                batch.append([key, r["day"], status, str(e), str(last - p), str(d)])
        yield from sorted(batch)


def grouped(rows, key, include_buffer=False):
    days = defaultdict(list)
    for sample, day, status, e, last, d in rows:
        if sample != key or (status == "in_buffer" and not include_buffer):
            continue
        assert (status == "scored") == bool(e)
        days[day].append(Trial(20 * int(e) if e else None, 20 * int(last), int(d)))
    return dict(days)


def weighted(days, scale):
    for group in days.values():
        weight = Fraction(1, 20 * scale * len(days) * len(group))
        for trial in group:
            yield trial, weight


def observed(days):
    """Dates without scored decisions do not enter the observed-only estimand."""
    return {k: g for k, v in days.items() if (g := [r for r in v if r.e is not None])}


def measured(days, scale):
    scored = observed(days)
    base = alt = latest = Fraction()
    wins = n = 0
    for (e, last, d), w in weighted(scored, scale):
        base += w * abs(e)
        alt += w * abs(e - d)
        latest += w * abs(e - last)
        wins += abs(e - d) < abs(e)
        n += 1
    print(
        f"  {wins}/{n} wins, {len(scored)} dates. Median, corrected, latest MAE ms",
        *(f"{float(x):.6f}" for x in (base, alt, latest)),
    )


def worst(parts, scale):
    """Largest possible saving over latest, t >= 0. Integrate the exact slope."""
    changes = defaultdict(Fraction)
    slope = value = Fraction()
    for (offset, delta, constant, side), w in weighted(parts, scale):
        # constant + side*abs(offset - t*delta), with side +1 for unresolved.
        value += w * (constant + side * abs(offset))
        s = abs(delta) if offset == 0 else (-delta if offset > 0 else delta)
        slope += w * side * s
        if offset * delta > 0:
            changes[Fraction(offset, delta)] += 2 * w * side * abs(delta)
    upper, previous = value, 0
    for knot, change in sorted(changes.items()):
        value += slope * (knot - previous)
        upper = max(upper, value)
        slope += change
        previous = knot
    return float("inf") if slope > 0 else upper


def pieces(days, sign=1, from_last=False):
    result = defaultdict(list)
    for day, group in days.items():
        for e, last, d in group:
            base = last if from_last else 0
            if e is None:
                result[day].append((last - base, sign * d, 0, 1))
            else:
                result[day].append((e - base, sign * d, abs(e - last), -1))
    return dict(result)


def limits(days, scale, sign=1, from_last=False):
    # Concave observed gain relative to the forecast at t=0. Include ties in the derivatives.
    g = h = k = mae = recent = Fraction()
    for (e, last, d), w in weighted(observed(days), scale):
        recent += w * abs(e - last)
        if from_last:
            e -= last
        d *= sign
        mae += w * abs(e)
        g += w * (abs(e) - abs(e - d))
        h += w * (-abs(d) if not e else (d if e > 0 else -d))
        k += w * (abs(d) if e == d else (d if e > d else -d))
    assert h >= g >= k
    upper = 0 if h <= 0 else (h * (g - k) / (h - k) if k <= 0 else mae)
    upper = min(upper, mae)
    # With missing outcomes compare against repeating the last gap, even at t=0.
    parts = pieces(days, sign, from_last)
    lo = hi = Fraction()
    support = [Fraction() for _ in range(6)]
    for (e, d, c, side), w in weighted(parts, scale):
        hi += w * (c + side * abs(e - d))
        lo += w * (c - abs(e - d))
        # Three global supporting lines (intercept, slope) also give a loose cross-check.
        if side == 1:
            lines = (abs(e), abs(d)) * 3
        else:
            s0 = -abs(d) if not e else (d if e > 0 else -d)
            s1 = abs(d) if e == d else (d if e > d else -d)
            asymptote = c + (e if d > 0 else -e) if d else c - abs(e)
            lines = (c - abs(e), s0, c - abs(e - d) - s1, s1, asymptote, -abs(d))
        for i, v in enumerate(lines):
            support[i] += w * v
    lines = list(zip(support[::2], support[1::2]))
    constants = [a for a, b in lines if b <= 0]
    constants += [(b * f - j * a) / (b - j) for a, b in lines for f, j in lines if b > 0 > j]
    cap = min(constants, default=float("inf"))
    exact = worst(parts, scale)
    assert lo <= hi <= exact <= cap
    print(
        "last" if from_last else "median",
        sign,
        len(days),
        *(f"{float(v):+.6f}" for v in (g, h, k, upper, mae - upper, recent, lo, hi)),
    )
    print(
        "  lines",
        [(round(float(a), 6), round(float(b), 6)) for a, b in lines],
        "vs last, unresolved included: cap and exact supremum",
        f"{float(cap):+.6f}",
        f"{float(exact):+.9f}",
    )
    return hi


def fragility(days, scale):
    """Fixed original rule. Favorable missing outcomes, then replace the most influential targets."""
    changes = []
    current = Fraction()
    for (e, last, d), w in weighted(days, scale):
        best = w * abs(last - d)
        if e is None:
            current += best
        else:
            actual = w * (abs(e - last) - abs(e - d))
            current += actual
            changes.append(best - actual)
    assert min(changes) >= 0
    before = current
    for i, increment in enumerate(sorted(changes, reverse=True)):
        if current >= 0:
            return before, i
        current += increment
    assert current >= 0
    return before, len(changes)


def stress(days, scale):
    fixed, n = fragility(days, scale)
    upper = worst(pieces(days), scale)
    print(
        f"  n={sum(map(len, days.values()))} upper at 1 {float(fixed):+.6f} ms,"
        f" any nonnegative {float(upper):+.6f} ms, target replacements to reach zero at 1: {n}"
    )


def retime(days, scale, control, forecast):
    """Exact thresholds for target error. Keep both forecasts fixed, in twentieths of a sample."""
    reference = Fraction()
    changes = {side: defaultdict(Fraction) for side in (-1, 1)}
    radius = 3 * 20 * scale
    direct = {-1: Fraction(), 1: Fraction()}
    for trial, w in weighted(days, scale):
        c, f, y = control(trial), forecast(trial), trial.e
        width = abs(f - c)
        reference += w * (width if y is None else abs(y - c) - abs(y - f))
        for side, sweep in changes.items():
            if y is None:
                direct[side] += w * width
                continue
            direct[side] += w * (max if side > 0 else min)(
                abs(y + j - c) - abs(y + j - f) for j in (-radius, radius)
            )
            # Orient the line from control to forecast. Gain is flat outside [0,width].
            x = (y - c) * (1 if f > c else -1)
            enter, leave = (-x, width - x) if side > 0 else (x - width, x)
            sweep[max(0, enter)] += 2 * side * w
            sweep[max(0, leave)] -= 2 * side * w
    hits = {goal: (0 if reference == goal else None) for goal in (0, Fraction(1, 2))}
    for side, sweep in changes.items():
        value = reference
        previous = slope = 0
        sweep[radius] += 0
        for knot, delta in sorted(sweep.items()):
            end = value + (knot - previous) * slope
            if knot == radius:
                assert end == direct[side]
            for goal, found in hits.items():
                if found is None and side * (goal - value) > 0 >= side * (goal - end):
                    hits[goal] = (previous + (goal - value) / slope) / (20 * scale)
            previous, value = knot, end
            slope += delta
            assert side * slope >= 0
        assert slope == 0
    return reference, direct[-1], direct[1], *hits.values()


def target_check(days, scale):
    scored = observed(days)
    print("Timing: nominal gain, low/high at 3 ms, minimum radius for 0 and 0.5 ms (all ms)")
    for label, data, c, f in (
        ("P+d over P", scored, lambda r: 0, lambda r: r.d),
        ("P+d over L", scored, lambda r: r.last, lambda r: r.d),
        ("L+d over L", scored, lambda r: r.last, lambda r: r.last + r.d),
        ("P+d over L, favorable unknowns", days, lambda r: r.last, lambda r: r.d),
    ):
        result = retime(data, scale, c, f)
        print(" ", label, *("unreachable" if v is None else f"{float(v):+.9f}" for v in result))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", nargs="?", type=Path)
    p.add_argument("--emit", action="store_true", help="write derived residuals to stdout and exit")
    p.add_argument("--timing", action="store_true", help="also vary the recorded target times")
    args = p.parse_args()
    if args.emit:
        if not args.folder:
            p.error("Provide a directory containing the four case tables")
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(extract(args.folder))
        return
    with Path(__file__).with_name("scores.csv").open() as f:
        read = csv.reader(f)
        assert next(read) == HEADER
        rows = list(read)
    if args.folder:
        if list(extract(args.folder)) != rows:
            raise ValueError("Case tables differ from scores.csv")
        print("All residuals match the sample locators.")
    for key, (name, scale) in SETS.items():
        days = grouped(rows, key)
        print(name, "base, sign, issued days, gain, slopes 0/1, gain cap, MAE floor, last MAE, bounds vs last")
        measured(days, scale)
        hi = limits(days, scale)
        assert fragility(days, scale)[0] == hi
        limits(days, scale, -1)
        limits(days, scale, 1, True)
        for label, group in days.items():
            print("date", label, "issued", len(group))
            measured({label: group}, scale)
        print("All dates")
        stress(days, scale)
        if args.timing:
            target_check(days, scale)
        print("At cutoff including processing misses")
        stress(grouped(rows, key, True), scale)
        print("Equal decisions")
        stress({"all": [trial for group in days.values() for trial in group]}, scale)
        if len(days) > 1:
            for day in days:
                print("Drop", day, end="")
                stress({k: v for k, v in days.items() if k != day}, scale)


if __name__ == "__main__":
    main()
