"""Brute-force recount of T-124 audit eligibility on the parent schedules."""
import argparse
from collections import Counter
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def brute_force(bout):
    result = Counter()
    for target in (row for row in bout if row["spk"] == "W"):
        result["targets"] += 1
        result["A"] += 0
        result["R"] += 0
        t = target["s"]
        if sum(mark["s"] == t for mark in bout) != 1:
            result["tied target"] += 1
            continue
        previous = [mark for mark in bout if mark["s"] < t]
        eligible = [
            mark for mark in previous
            if mark["spk"] == "O" and 0.25 <= t - (mark["s"] + mark["d"]) <= 2.0
        ]
        if not eligible:
            result["no eligible cue"] += 1
            continue
        result["R"] += 1
        adjacent_start = max(mark["s"] for mark in previous)
        adjacent = [mark for mark in previous if mark["s"] == adjacent_start]
        if len(adjacent) == 1 and adjacent[0] in eligible:
            result["A"] += 1
            result["strict"] += 1
            continue
        cue_end = max(mark["s"] + mark["d"] for mark in eligible)
        cue_start = max(mark["s"] for mark in eligible if mark["s"] + mark["d"] == cue_end)
        if sum(mark["s"] == cue_start for mark in previous) > 1:
            result["ambiguous"] += 1
            continue
        between = [mark for mark in previous if mark["s"] > cue_start]
        first_time = min(mark["s"] for mark in between)
        first = [mark for mark in between if mark["s"] == first_time]
        if len(first) > 1:
            result["ambiguous"] += 1
        else:
            position = "by end" if first_time <= cue_end else "after end"
            result[f"{position}, {first[0]['spk']}"] += 1
    return result


def synthetic():
    def marks(*rows):
        return [dict(s=start, d=duration, spk=role) for start, duration, role in rows]

    for gap in (0.25, 2.0):
        bout = marks((0, 1, "O"), (1 + gap, 0.25, "W"))
        assert brute_force(bout)["A"] == score.count(bout)["A"] == 1
    for gap in (0.249, 2.001):
        bout = marks((0, 1, "O"), (1 + gap, 0.25, "W"))
        assert brute_force(bout)["R"] == score.count(bout)["R"] == 0
    tied = marks((0, 1, "O"), (2, 0.25, "O"), (2, 0.25, "W"))
    assert brute_force(tied)["tied target"] == score.count(tied)["tied target"] == 1
    before = marks((0, 1.75, "O"), (1, 0.25, "W"), (2, 0.25, "W"))
    assert brute_force(before)["by end, W"] == score.count(before)["by end, W"] == 1
    ongoing = marks((0, 1, "O"), (1.25, 1, "O"), (2, 0.25, "W"))
    assert brute_force(ongoing)["after end, O"] == score.count(ongoing)["after end, O"] == 1
    after = marks((0, 1, "O"), (1.25, 0.25, "W"), (2, 0.25, "W"))
    assert brute_force(after)["after end, W"] == score.count(after)["after end, W"] == 1
    # Mutate future starts, durations and roles while leaving the past fixed.
    for extended in (after + marks((2.5, 10, "O")), after + marks((8.0, 0.1, "W"))):
        prefix = [edge for edge in score.edges(extended) if edge[0]["s"] <= 2]
        assert prefix == list(score.edges(after))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    args = parser.parse_args()
    synthetic()
    checked_bouts = 0

    def compare(bout):
        nonlocal checked_bouts
        checked_bouts += 1
        actual = brute_force(bout)
        if actual != score.count(bout):
            raise AssertionError(f"Different counts at schedule/bout {checked_bouts}")
        return actual

    parent = score.import_parent()
    tags, _, _ = score.prepare(parent, args.retag)
    paired, dates, old_obs, old_exp = score.calculate(parent, tags, compare)
    eligible = [row for row in paired.values() if row[0] in dates]
    observed, expected = score.combine(eligible)
    if observed["R"] and expected["A"]:
        q_a, q_r, _, _ = score.metrics(observed, expected)
        retention_ratio = (observed["A"] / observed["R"]) / (expected["A"] / expected["R"])
        assert abs(q_a / q_r - retention_ratio) <= 1e-12
    print(f"Verified {checked_bouts} observed and shuffled bouts against brute force.")
    score.report(paired, dates, old_obs, old_exp)


if __name__ == "__main__":
    main()
