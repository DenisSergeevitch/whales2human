"""Check each guard result by enumerating overlaps of consecutive click intervals."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from itertools import pairwise, product
import json
from pathlib import Path
import subprocess
import sys


COMMIT = "cc40391037d70d749363df322d04c7b249490ee9"
EXPECTED = {
    "files": "b2cd695ec4c2268902806f50fbfb821817bd98e8",
    "margins": "4bdc7e184d367c92c1205876591bafa91eba0df8",
    "crossings": "27bcfafcde8e241d9673ac4db04b50917d968b15",
}


def table(name):
    raw = subprocess.check_output(["git", "show", f"{COMMIT}:experiments/motion-memory/{name}.csv"])
    actual = subprocess.check_output(["git", "hash-object", "--stdin"], input=raw).decode().strip()
    assert actual == EXPECTED[name], (name, actual)
    return list(csv.DictReader(raw.decode().splitlines()))


def midpoint(values):
    values = sorted(values)
    return (values[(len(values) - 1) // 2] + values[len(values) // 2]) / 2


def select(series, centre, end, sensitivity, *, include_rounded_decision=False):
    half = Q(1, 2000000)
    limit = centre + min(24, end + half) if include_rounded_decision else centre + end
    early, late = [], []
    for points in series:
        left, right = [], []
        for time, delay in points:
            if centre - 24 <= time < centre - 1:
                if not sensitivity or min(time - (centre - 24), centre - 1 - time) > Q(1, 2000000):
                    left.append((time, delay))
            if centre + 1 < time <= limit:
                if not sensitivity or all(abs(time - (centre + edge)) > half for edge in (1, end, 24)):
                    right.append((time, delay))
        early.append(left)
        late.append(right)
    return early, late


def guard(windows):
    gaps = []
    qualifies = True
    for before_or_after in windows:
        first, second = before_or_after
        gaps.append(midpoint([d for t, d in first]) - midpoint([d for t, d in second]) if first and second else None)
        for branch in before_or_after:
            times = [t for t, d in branch]
            if len(times) < 4 or max(times) - min(times) < 3:
                qualifies = False
    if qualifies:
        qualifies = min(map(abs, gaps)) >= Q("1.5") and gaps[0] * gaps[1] > 0
    return gaps, qualifies


def geometry(branches, orientation):
    if orientation == 0:
        return None
    pairs = []
    for branch in branches:
        unique = sorted(set(branch))
        if len(set(t for t, d in unique)) != len(unique):
            return None
        pairs.append(list(pairwise(unique)))
    overlaps = []
    for ((t0, a), (t1, b)), ((u0, c), (u1, d)) in product(*pairs):
        start, end = max(t0, u0), min(t1, u1)
        if start >= end:
            continue
        errors = [orientation * (a + (b - a) * (time - t0) / (t1 - t0)
                                 - c - (d - c) * (time - u0) / (u1 - u0)) for time in (start, end)]
        extreme = [orientation * (first - second) for first, second in product((a, b), (c, d))]
        overlaps.append((start, end, min(errors), min(extreme), max(extreme), max(t1 - t0, u1 - u0)))
    if not overlaps:
        return None
    return (min(r[2] for r in overlaps), min(r[3] for r in overlaps),
            max(r[5] for r in overlaps), sum(r[1] - r[0] for r in overlaps),
            sum(r[4] < 0 for r in overlaps))


def label(results):
    covered = [r for r in results if r is not None]
    if any(r[0] < 0 for r in covered):
        return "opposite knot"
    if len(covered) != 2:
        return "uncovered"
    return "range certified" if min(r[1] for r in covered) > 0 else "covered unresolved"


def as_fraction(value):
    return Q(value) if value is not None else None


def main():
    scorer = Path(__file__).with_name("score.py")
    report = json.loads(subprocess.check_output([sys.executable, "-I", str(scorer)]))
    inventory = table("margins")
    files = table("files")
    assert report["inventory"] == dict(files=len(files), rows=len(inventory),
                                      pairs=len({r["pair"] for r in inventory}),
                                      updated=sum(r["updated"] == "1" for r in inventory),
                                      dates=Counter(r["date"] for r in inventory))
    samples = defaultdict(list)
    for item in table("crossings"):
        if item["phase"] == "track":
            axis = "0" if item["axis"] == "1" else "1"
            k = (item["pair"], item["axis"], item["branch"])
            samples[k].append((Q(item["offset_s"]), Q(item[f"d{axis}_ms"])))
    expected = {(r["pair"], str(r["axis"])): r for r in report["rows"]}
    fitted = [item for item in inventory if int(item["fitted"])]
    assert len(expected) == len(fitted) == len(report["rows"])
    verified_sides = 0
    for item in fitted:
        k = item["pair"], item["axis"]
        result = expected.pop(k)
        series = [samples[(*k, "0")], samples[(*k, "1")]]
        centre, cutoff = Q(item["mid_s"]), min(24, Q(item["decision_s"]))
        for sensitivity in (False, True):
            full = select(series, centre, 24, sensitivity)
            full_gap, original_gate = guard(full)
            orientation = (1 if full_gap[0] > 0 else -1) if original_gate else 0
            short = select(series, centre, cutoff, sensitivity, include_rounded_decision=True)
            short_gap, short_gate = guard(short)
            if not sensitivity:
                assert result["original_guard"] == original_gate, k
                assert result["short_guard"] == short_gate, k
                assert list(map(as_fraction, result["full_gaps"])) == full_gap, k
                assert list(map(as_fraction, result["short_gaps"])) == short_gap, k
                assert result["short_wrong"] == (Q(item["short"]) < 0), k
                assert result["learned_wrong"] == (Q(item["acoustic"]) < 0), k
            labels = []
            for name, window in (("short", short), ("full", full)):
                calculated = [geometry(branches, orientation) for branches in window]
                labels.append(label(calculated))
                if sensitivity:
                    continue
                assert labels[-1] == result[name]["label"], (k, name)
                for guess, confirmed, side in zip(result[name]["sides"], calculated, window):
                    assert guess["counts"] == list(map(len, side)), (k, name)
                    assert (guess["issue"] is None) == (confirmed is not None), (k, name)
                    if confirmed is not None:
                        values = tuple(Q(guess[field]) for field in ("linear", "lower", "max_bracket", "duration"))
                        assert (*values, len(guess["opposite_intervals"])) == confirmed, (k, name)
                        verified_sides += 1
            if sensitivity:
                assert labels == result["sensitivity_labels"], k
                assert short_gate == result["sensitivity_short_guard"], k
    assert not expected, expected
    print(f"OK: {len(inventory)} inventory rows, {len(fitted)} fitted keys, "
          f"{verified_sides} covered sides, both windows and boundary sensitivity.")


if __name__ == "__main__":
    main()
