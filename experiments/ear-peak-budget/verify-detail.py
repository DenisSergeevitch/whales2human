"""Recount the rotation results and contested allocation from derived tables."""
from collections import defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import re
from statistics import mean
import subprocess

HERE = Path(__file__).resolve().parent
RECEIVERS = "ABCEF"
PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
PEAKS = "experiments/echo-ears/arrivals_several.csv"


def table(name):
    with (HERE / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def score(row, receiver, unique):
    original, matched, original_shifts, matched_shifts = map(int, row[receiver].split("/"))
    n = int(row["emissions"])
    assert 0 <= matched <= original <= n and 0 <= matched_shifts <= original_shifts <= 4*n
    return Fraction(4*matched - matched_shifts if unique else 4*original - original_shifts, 4*n)


def position(row):
    return int(row["track"]), int(row["minute"])


def retain(rows, ranking):
    return sorted(rows, key=lambda row: (-ranking(row), position(row)))[:len(rows)//2]


def difference(left, right, receiver, unique):
    return mean(score(row, receiver, unique) for row in left) - mean(
        score(row, receiver, unique) for row in right)


def maximum(graph):
    """Independent augmenting-path cardinality on the recorded candidate edges."""
    owners = {}

    def augment(emission, seen):
        for peak in graph[emission] - seen:
            seen.add(peak)
            if peak not in owners or augment(owners[peak], seen):
                owners[peak] = emission
                return True
        return False

    return sum(augment(emission, set()) for emission in graph)


def rotations():
    archive = (HERE / "supplement-output.txt").read_text(encoding="utf-8")
    published = {word[0]: word[1:] for line in archive.splitlines() if
                 re.match(r"^[ABCEF]{3}/[ABCEF]{2} ", line) and (word := line.split())}
    groups = defaultdict(list)
    for row in table("segment-hits.csv"):
        groups[row["fit"]].append(row)
    assert len(groups) == 10 and sum(map(len, groups.values())) == 297
    checked, swaps = set(), {}
    for fit, rows in groups.items():
        assert len(set(map(position, rows))) == len(rows)
        assert all(int(row["emissions"]) >= 10 for row in rows)
        count = retain(rows, lambda row: int(row["emissions"]))
        original_fit, unique_fit = [
            retain(rows, lambda row: mean(score(row, m, unique) for m in fit))
            for unique in (False, True)
        ]
        missing = [m for m in RECEIVERS if m not in fit]
        for selector, judge in (missing, missing[::-1]):
            key = f"{fit}/{selector}{judge}"
            original, unique = [retain(rows, lambda row: score(row, selector, capacity))
                                for capacity in (False, True)]
            original_set, unique_set = [set(map(position, choice)) for choice in (original, unique)]
            values = [len(rows), len(count), len(original_set & unique_set),
                      len(set(map(position, original_fit)) & set(map(position, unique_fit)))]
            gains = [
                difference(original, count, judge, False), difference(original, count, judge, True),
                difference(unique, count, judge, True), difference(unique, unique_fit, judge, True),
            ]
            assert list(map(str, values)) + [f"{float(gain * 100):+.5f}" for gain in gains] == published[key], key
            checked.add(key)
            if original_set != unique_set:
                switches = original_set ^ unique_set
                swaps[key] = ([(r, "out" if position(r) in original_set else "in")
                               for r in rows if position(r) in switches])
    assert checked == published.keys() and len(checked) == 20
    assert swaps.keys() == {"BCE/FA"} and len(swaps["BCE/FA"]) == 2
    return swaps["BCE/FA"]


def check_contested(swaps):
    raw = subprocess.check_output(["git", "show", f"{PIN}:{PEAKS}"], text=True)
    public_rows = dict(enumerate(csv.DictReader(raw.splitlines()), 2))
    swapped = {position(row): row for row, _ in swaps}
    graphs = defaultdict(lambda: defaultdict(set))
    selected = defaultdict(list)
    for edge in table("bce-contested.csv"):
        slot = position(edge)
        shift, emission, peak = map(int, (edge["shift_s"], edge["emission"], edge["peak_csv_line"]))
        assert edge["fit"] == "BCE" and edge["receiver"] == public_rows[peak]["microphone"] == "F"
        assert int(edge["assigned"]) in (0, 1) and shift in (0, -2, -1, 1, 2)
        assert 1 <= emission <= int(swapped[slot]["emissions"])
        key = slot, shift
        assert peak not in graphs[key][emission]
        graphs[key][emission].add(peak)
        if edge["assigned"] == "1":
            selected[key].append((emission, peak))
    losses = defaultdict(int)
    for (slot, shift), graph in graphs.items():
        pairs = selected[slot, shift]
        assert len({p for _, p in pairs}) == len({e for e, _ in pairs}) == len(pairs)
        assert all(p in graph[e] for e, p in pairs)
        assert len(pairs) == maximum(graph)
        losses[slot, bool(shift)] += len(graph) - len(pairs)
    for row, action in swaps:
        original, unique, original_shifted, unique_shifted = map(int, row["F"].split("/"))
        slot = position(row)
        assert losses[slot, False] == original - unique
        assert losses[slot, True] == original_shifted - unique_shifted
        print(f"BCE/FA {action}: track {slot[0]}, minute {slot[1]}, "
              f"F={row['F']} A={row['A']} n={row['emissions']}")
    print("All 20 rotation rows and the BCE/FA allocation independently verified")


if __name__ == "__main__":
    check_contested(rotations())
