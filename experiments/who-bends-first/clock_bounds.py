"""Bound the two T-1428 decisions over shared relative clock shifts."""
from collections import namedtuple
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
OUTPUT_HASH = "e2c77b3888bdf25e66ee9c7ba9156d596c493d774b7e6861b28f8cdb3c97e5fd"
ROW = re.compile(
    r"  (\d{2}_\d{3})([a-c])/([a-c]): +([\d.]+) +levels [+-]\d+ and [+-]\d+, "
    r"bend to gone ([\d.]+) and ([\d.]+)(, second bent before the first was gone)?"
)
Event = namedtuple("Event", "gap a b published_before")
INF = float("inf")
ZERO = (0, 0)
LIMIT = 300


def parse():
    raw = (HERE / "output.txt").read_bytes()
    if sha256(raw).hexdigest() != OUTPUT_HASH:
        raise ValueError("Parent output checksum mismatch")
    corrected = raw.decode("utf-8").split("$ corrected.py S06\n", 1)[1]
    groups = {}
    for line in corrected.splitlines()[1:]:
        if line.startswith("median"):
            break
        name, a, b, gap, u, v, before = ROW.fullmatch(line).groups()
        groups.setdefault((name, a, b), []).append(
            Event(*(int(Fraction(value) * 100) for value in (gap, u, v)), bool(before))
        )
    counts = dict(re.findall(r"(\d{2}_\d{3}[a-c]) (\d+)", corrected.split("first to bend: ")[1].splitlines()[0]))
    if sum(map(len, groups.values())) != 10 or len(groups) != 4:
        raise ValueError("Unexpected number of parent departures")
    return [(name, tuple(events), int(counts.get(name + a, 0))) for (name, a, b), events in groups.items()]


def intersect(left, right):
    lo, hi = max(left[0], right[0]), min(left[1], right[1])
    closed_lo = all(lo != p[0] or p[2] for p in (left, right))
    closed_hi = all(hi != p[1] or p[3] for p in (left, right))
    if lo < hi or (lo == hi and closed_lo and closed_hi):
        return lo, hi, closed_lo, closed_hi
    return None


def inside_outside(lo, hi, closed):
    return {
        1: [(lo, hi, closed, closed)],
        0: [(-INF, lo, False, not closed), (hi, INF, not closed, False)],
    }


def gap_states(event, rounding):
    within = inside_outside(-LIMIT, LIMIT, True)
    before = {
        1: [(-event.b - rounding, event.a + rounding, False, False)],
        0: inside_outside(-event.b + rounding, event.a - rounding, False)[0],
    }
    return {
        (w, b): [x for p, q in product(within[w], before[b]) if (x := intersect(p, q)) is not None]
        for w, b in product((0, 1), repeat=2)
    }


def add(left, right):
    return left[0] + right[0], left[1] + right[1]


def envelope(events, a_first, rounding, limits=(-100, 100), known_order=None):
    regions = [gap_states(event, rounding) for event in events]
    totals = {}
    row_states = [set() for _ in events]
    for orientation in product((-1, 1), repeat=len(events)):
        if orientation.count(1) != a_first or (known_order is not None and orientation != known_order):
            continue
        centers = [sign * event.gap for sign, event in zip(orientation, events)]
        points = set(limits)
        for center, states in zip(centers, regions):
            for segments in states.values():
                for segment in segments:
                    for bound in segment[:2]:
                        for end in (-rounding, rounding):
                            point = bound - center + end
                            if limits[0] < point < limits[1]:
                                points.add(point)
        points = sorted(points)
        probes = sorted(points + [Fraction(a + b, 2) for a, b in zip(points, points[1:])])
        for shift in probes:
            states_here = []
            for center, state_intervals, seen in zip(centers, regions, row_states):
                gap = (center + shift - rounding, center + shift + rounding, True, True)
                local = {state for state, spans in state_intervals.items() if any(intersect(gap, span) for span in spans)}
                seen.update(local)
                states_here.append(local)
            for states in product(*states_here):
                total = tuple(map(sum, zip(*states)))
                totals.setdefault(total, (shift, orientation))
    return totals, row_states


def combine(groups):
    totals = {ZERO: ()}
    for group in groups:
        totals = {add(a, b): x + (y,) for (a, x), (b, y) in product(totals.items(), group.items())}
    return totals


def describe(pairs):
    return " ".join(f"{w}/{b}" for w, b in sorted(pairs))


def verdict(pair):
    within, before = pair
    if within >= 5:
        return "within"
    if before >= 5:
        return "before"
    return "residual"


def main():
    groups = parse()
    for shift in (0, -200, -100, 100, 200):
        collections = [envelope(events, count, 0, (shift, shift))[0] for _, events, count in groups]
        print(f"shared {shift / 100:+.0f} s: {describe(combine(collections))}")
    expected = [event.published_before for _, events, _ in groups for event in events]
    for _, events, first in groups:
        for directions in product((-1, 1), repeat=len(events)):
            if directions.count(1) != first:
                continue
            assert [(-e.b < d * e.gap < e.a) for e, d in zip(events, directions)] == [e.published_before for e in events]
    assert sum(expected) == 3
    for rounding in (0, 5):
        print(f"rounding ±{rounding / 100:.2f} s:")
        collections = []
        for name, events, count in groups:
            totals, rows = envelope(events, count, rounding)
            collections.append(totals)
            print(f"  {name}: {describe(totals)}; by row: {' | '.join(describe(row) for row in rows)}")
        totals = combine(collections)
        print(f"  all: {describe(totals)}")
        print(f"  verdicts: {', '.join(sorted({verdict(pair) for pair in totals}))}")
        for j, (name, _, _) in enumerate(groups):
            others = combine(collections[:j] + collections[j + 1:])
            print(f"  omit {name}: within {min(w for w, _ in others)}-{max(w for w, _ in others)}; "
                  f"before {min(b for _, b in others)}-{max(b for _, b in others)}")
        if not rounding:
            examples = {verdict(pair): pair for pair in sorted(totals)}
            examples["largest before count"] = max(totals, key=lambda pair: pair[1])
            for label, pair in examples.items():
                witness = " ".join(f"{float(shift) / 100:+.3f}:{''.join('A' if s == 1 else 'B' for s in signs)}"
                                   for shift, signs in totals[pair])
                print(f"  {label} {describe([pair])}: {witness}")


if __name__ == "__main__":
    main()
