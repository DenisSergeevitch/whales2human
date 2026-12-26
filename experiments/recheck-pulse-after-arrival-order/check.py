"""Independently reconstruct choices and solve ordered matches by an edge sweep."""
import subprocess
import sys
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

# Isolated Python excludes the script directory. Only expose our checked-in parser.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as primary


def choices_for_panel(trains):
    by_minute = defaultdict(list)
    for line, train in trains.items():
        if train.middle and not train.echo:
            by_minute[train.minute].append(line)
    choices = []
    for group in by_minute.values():
        overlapping = defaultdict(dict)
        for i in group:
            for j in group:
                if trains[i].site != trains[j].site:
                    overlapping[i][j] = len(trains[i].middle.intersection(trains[j].middle))
        for query, neighbors in overlapping.items():
            likely = [line for line, count in neighbors.items() if count >= 3]
            if len(likely) != 1:
                continue
            target = likely[0]
            count = neighbors[target]
            ref = trains[target]
            if count < 8 or count * 2 < len(ref.middle) or count * 2 < len(trains[query].middle):
                continue
            if sum(shared >= 3 for shared in overlapping[target].values()) != 1 or ref.pulse is None:
                continue
            rivals = []
            for rival in group:
                alt = trains[rival]
                if alt.site != ref.site or alt.pulse is None or rival == target:
                    continue
                angle = min((ref.bearing - alt.bearing) % 360, (alt.bearing - ref.bearing) % 360,
                            abs(ref.bearing - alt.bearing))
                # Decimal remainders retain their sign; use only the absolute difference.
                raw_angle = abs(ref.bearing - alt.bearing)
                angle = 360 - raw_angle if raw_angle > 180 else raw_angle
                if angle >= 3 and abs(ref.pulse - alt.pulse) >= Fraction(1, 10):
                    if len(ref.middle & alt.middle) <= 2:
                        rivals.append((angle, rival))
            if rivals:
                rival = sorted(rivals)[0][1]
                choices.append((query, tuple(sorted((target, rival))), target))
    return sorted(choices)


def longest_ordered(active):
    # Equal query indices must not extend one another. Reverse reference order within each query.
    ends = []
    for _, ref in sorted(active, key=lambda pair: (pair[0], -pair[1])):
        place = bisect_left(ends, ref)
        if place == len(ends):
            ends.append(ref)
        else:
            ends[place] = ref
    return len(ends)


def sweep(query, reference, tolerance):
    bound = 30000
    events = defaultdict(list)
    events[-bound]
    for i, q in enumerate(query):
        for j, r in enumerate(reference):
            lo = max(-bound, q - r - tolerance)
            hi = min(bound, q - r + tolerance)
            if lo <= hi:
                events[lo].append((True, (i, j)))
                events[hi + 1].append((False, (i, j)))
    active = set()
    maximum, best_lag = -1, -bound
    for lag in sorted(events):
        if lag > bound:
            break
        for enter, edge in events[lag]:
            if enter:
                active.add(edge)
            else:
                active.remove(edge)
        matched = longest_ordered(active)
        if matched > maximum:
            maximum, best_lag = matched, lag
    return maximum, max(len(query), len(reference)), best_lag


def winner(options, larger=False):
    if None in options:
        return None
    best = max(options) if larger else min(options)
    return options.index(best) if options.count(best) == 1 else None


def replay_choice(trains, query, candidates, tolerance):
    q = trains[query]
    refs = [trains[line] for line in candidates]
    query_times = sorted(q.arrivals.get(q.site + "1", ()))
    reference_times = [sorted(item.arrivals.get(item.site + "1", ())) for item in refs]
    support = [sweep(query_times, ticks, tolerance) for ticks in reference_times
               if query_times and ticks]
    if len(support) != 2:
        support = []

    def distances(field):
        readings = [getattr(item, field) for item in (q, *refs)]
        if None in readings:
            return (None, None)
        return tuple(abs(readings[0] - value) for value in readings[1:])

    timing = winner(tuple(Fraction(count, size) for count, size, _ in support), larger=True) if support else None
    spacing = winner(distances("pulse"))
    gap = winner(distances("gap"))
    combined = spacing if support and timing is None else timing
    fallback = spacing if q.pulse is not None else gap
    return [None if slot is None else candidates[slot]
            for slot in (timing, combined, spacing, gap, fallback)], support


def verify():
    replay = primary.score()
    totals = {}
    for name, trains in primary.load().items():
        independently_labeled = choices_for_panel(trains)
        expected = {"2942": (80, 55, 68, 75), "2956": (8, 6, 8, 8)}[name]
        source = replay[name]["reports"]["40"]["all"]
        prior_counts = (source["choices"], *(source["wins"][method]
                         for method in ("spacing", "gap", "spacing+gap")))
        primary.require(prior_counts == expected, f"{name} did not reproduce published counts")
        for tolerance in (200, 400, 800):
            actual = replay[name]["cases"][str(tolerance // 10)]
            reconstructed = [(r["query"], tuple(r["candidates"]), r["target"]) for r in actual]
            primary.require(independently_labeled == reconstructed, f"{name} label disagreement")
            for (query, candidates, target), row in zip(independently_labeled, actual, strict=True):
                answers, support = replay_choice(trains, query, candidates, tolerance)
                primary.require(answers == row["answers"] and support == row["support"],
                                f"{name} mismatch at tolerance {tolerance}, choice {query}/{candidates}")
                expected_codes = ["-" if a is None else "W" if a == target else "L" for a in answers]
                primary.require(expected_codes == row["codes"], f"{name} grading mismatch")
        totals[name] = len(independently_labeled)
    fixture_tests()
    print(f"Independent labels, per-case decisions, lag support and grades agree at 20, 40 and 80 ms for {totals} choices.")


def fixture_tests():
    fixtures = (
        ([-30000, 50000, 100000], [0, 50000, 100000], 400, (2, 3, -400)),
        ([0, 1000, 1001], [0, 1000], 1, (2, 3, -1)),
        ([0, 200], [100, 300], 0, (2, 2, -100)),
        ([0], [40000], 300, (0, 1, -30000)),
    )
    for q, r, tolerance, expected in fixtures:
        primary.require(sweep(q, r, tolerance) == expected, "Sweep fixture failed")
        best, lag = primary.best(q, r, tolerance)
        primary.require((best, max(len(q), len(r)), lag) == expected, "Greedy fixture failed")


if __name__ == "__main__":
    verify()
