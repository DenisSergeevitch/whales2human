"""Independent dynamic-programming recount of late S09 matches."""

import importlib.util
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("s09_score", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)


def recount(queries, remote, tolerance, matched=None):
    targets = [t for t in remote if any(abs(t - q) <= tolerance for q, _ in queries)]
    height, width = len(queries), len(targets)
    table = [[0] * (width + 1) for _ in range(height + 1)]
    for i in range(height - 1, -1, -1):
        for j in range(width - 1, -1, -1):
            fit = abs(queries[i][0] - targets[j]) <= tolerance
            optimum = max(table[i + 1][j], table[i][j + 1])
            if fit:
                optimum = max(optimum, 1 + table[i + 1][j + 1])
            table[i][j] = optimum
    counts = Counter()
    i = j = 0
    while i < height and j < width:
        time, label = queries[i]
        target = targets[j]
        if abs(time - target) <= tolerance and table[i][j] == 1 + table[i + 1][j + 1]:
            counts[label] += 1
            if matched is not None:
                matched.add((time, label))
            i += 1
            j += 1
        elif target < time - tolerance or table[i][j] > table[i + 1][j]:
            j += 1
        else:
            i += 1
    assert sum(counts.values()) == table[0][0]
    return [counts[0], counts[1]]


def recalculate(late_a, late_b, partner, offset, halfwidth, misses=None):
    series = [[t + offset for t in times if t + offset - halfwidth >= 0
               and t + offset + halfwidth < 24_000_000] for times in (late_a, late_b)]
    slots = min(len(series[0]), len(series[1]))
    if slots < 5:
        return None
    a, b = [items[:slots] for items in series]
    conflicted = {x for y in b for x in a if abs(x - y) <= 2 * halfwidth}
    conflicted_b = {y for y in b for x in a if abs(x - y) <= 2 * halfwidth}
    queries = sorted([(t, 0) for t in a if t not in conflicted]
                     + [(t, 1) for t in b if t not in conflicted_b])
    matched = set()
    same, rival = recount(queries, partner, halfwidth, matched)
    if misses is not None:
        kept = set(queries)
        for label, times in enumerate((a, b)):
            for time in times:
                pair = (time, label)
                if pair not in matched:
                    reason = "collision" if pair not in kept else "no allocated partner mark"
                    misses.append((label, time - offset, reason))
    shifts = [
        recount(queries, sorted((t + delta) % 24_000_000 for t in partner), halfwidth)[0]
        for delta in (730_000, 1_370_000)
    ]
    return {"slots": slots, "anchor": same, "rival": rival, "shifted": shifts,
            "collisions": [len(conflicted), len(conflicted_b)],
            "edge_exclusions": [len(late_a) - len(series[0]), len(late_b) - len(series[1])]}


def mean(values):
    items = list(values)
    return sum(items, Fraction()) / len(items)


def synthetic():
    earlier = [100_000 + t for t in (0, 51_412, 112_300, 151_927, 230_341, 293_872)]
    remote = [t + 2400 for t in earlier]
    assert score.fit_offset(earlier, remote, 50_000, score.match)[0] == (2400, 6)
    alias = sorted(remote + [t + 24_000 for t in earlier])
    assert score.fit_offset(earlier, alias, 50_000, score.match) == (None, "ambiguous mode")
    late = [3_000_000 + t for t in earlier]
    other = [t + 10_000 for t in late]
    remote_late = [t + 2400 for t in late]
    continued = recalculate(late, other, remote_late, 2400, 800)
    assert continued["anchor"] == 6 and continued["rival"] == 0
    collision = recalculate(late, late, remote_late, 2400, 800)
    assert collision["anchor"] == collision["rival"] == 0 and collision["collisions"] == [6, 6]
    assert recalculate(late, [], remote_late, 2400, 800) is None
    assert recount([(2000, 0), (2001, 1)], [2001], 1) == [1, 0]


def verify():
    synthetic()
    inputs = score.read_inputs()
    meta, refs, partner, nav = inputs
    blocks = score.run(inputs)
    summaries = score.report(blocks)
    agreements = 0
    missed_slots = []
    rates_by_block = defaultdict(lambda: defaultdict(list))
    for block in blocks:
        day, start = block["date"], block["start_s"] * 100_000
        choice, reason, failures = score.early_choice(
            refs[day], partner[day], nav[day], meta[day], start, score.match
        )
        cutoff = start + 1_200_000
        clipped_ref = {label: [t for t in times if t < cutoff] for label, times in refs[day].items()}
        clipped_remote = {buoy: [t for t in times if t < cutoff] for buoy, times in partner[day].items()}
        for that_buoy in meta[day]["other_buoys"]:
            clipped_remote.setdefault(that_buoy, [])
            clipped_remote[that_buoy].extend([cutoff, cutoff + 29, cutoff + 900_000])
        replayed = score.early_choice(
            clipped_ref, clipped_remote, nav[day], meta[day], start, score.match
        )
        assert replayed == (choice, reason, failures), (day, start, "future cutoff")
        if "reads" not in block:
            continue
        a, b, offsets = choice
        late = [[t for t in refs[day][label] if start + 3_000_000 <= t < start + 4_000_000]
                for label in (a, b)]
        for scenario, (tolerance, shift) in score.SCENARIOS.items():
            rows = []
            for buoy, offset in offsets.items():
                misses = [] if scenario == "primary" else None
                recounted = recalculate(*late, partner[day][buoy], offset + shift, tolerance, misses)
                for label, sample, reason in misses or ():
                    missed_slots.append((day, block["start_s"], buoy, (a, b)[label], sample, reason))
                assert recounted == block["reads"][scenario][buoy], (day, start, buoy, scenario)
                agreements += 1
                if recounted is not None:
                    n = recounted["slots"]
                    rows.append((Fraction(recounted["anchor"], n), Fraction(recounted["rival"], n),
                                 Fraction(sum(recounted["shifted"]), 2 * n)))
            if len(rows) >= 2:
                rates_by_block[scenario][day].append(tuple(map(mean, zip(*rows))))
    for scenario in score.SCENARIOS:
        date_rates = [tuple(map(mean, zip(*rows))) for rows in rates_by_block[scenario].values()]
        expected = summaries["scenarios"][scenario]
        assert len(date_rates) == expected["dates"]
        assert sum(map(len, rates_by_block[scenario].values())) == expected["blocks"]
        for observed, published in zip(map(mean, zip(*date_rates)), expected.get("rates", [])):
            assert math.isclose(observed, published, abs_tol=1e-12), scenario
        if len(date_rates) >= 2:
            for control, bounds in enumerate(expected["omit_date_ranges"], 1):
                differences = [a[0] - a[control] for a in date_rates]
                omissions = [(sum(differences) - v) / (len(differences) - 1) for v in differences]
                assert math.isclose(min(omissions), bounds[0], abs_tol=1e-12)
                assert math.isclose(max(omissions), bounds[1], abs_tol=1e-12)
    assert len(blocks) == 114
    print(f"{agreements} independent late-buoy recounts agreed across five scenarios.")
    print("Date-weighted scores and leave-one-date-out ranges agreed.")
    print(f"Future-cutoff checks passed in {len(blocks)} blocks. Synthetic checks passed.")
    if sys.argv[1:] == ["--misses"]:
        print("Primary misses: date, block start (s), partner buoy, reference label, reference sample, reason")
        for row in missed_slots:
            print(json.dumps(row))
    elif sys.argv[1:]:
        raise ValueError("Usage: check.py [--misses]")


if __name__ == "__main__":
    verify()
