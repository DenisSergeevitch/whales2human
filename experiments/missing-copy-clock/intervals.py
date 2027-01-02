"""Half-open time support on a common clock, distinct from click evidence."""
import csv
import hashlib
from collections import Counter
from decimal import Decimal as D
from itertools import pairwise
from pathlib import Path


def observed(audio, sensors, wear, faults):
    """Intersect unions on the same clock, subtracting any fault. Empty means unknown."""
    changes = {}
    for kind, stream in enumerate((audio, sensors, wear, faults)):
        for start, stop in stream:
            if stop <= start:
                raise ValueError("Invalid recording interval")
            changes.setdefault(start, Counter())[kind] += 1
            changes.setdefault(stop, Counter())[kind] -= 1
    counts, result = Counter(), []
    for left, right in pairwise(sorted(changes)):
        counts.update(changes[left])
        if counts[0] and counts[1] and counts[2] and not counts[3]:
            if result and result[-1][1] == left:
                left = result.pop()[0]
            result.append((left, right))
    return result


def replay():
    source = Path("experiments/recipient/wham.csv")
    if hashlib.sha256(source.read_bytes()).hexdigest() != "174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0":
        raise ValueError("Unexpected placement index")
    with source.open(newline="") as f:
        audio = [(D(r["start_s"]), D(r["end_s"])) for r in csv.DictReader(f) if r["tag"] == "061b"]
    assert len(audio) == 47
    wear, faults = [(0, 26738)], [(0, D("2.2"))]
    for job, limits, target in [
        ("W0270", "499.8 541.8", "7.0090667"),
        ("W0124", "7263.7 7270.7 7271.7 7277.7 7278.7 7291.7 7292.7 7299.7 7301.7 7307.7", "17.8844834"),
    ]:
        times = list(map(D, limits.split()))
        sensors = list(zip(times[::2], times[1::2]))
        kept = observed(audio, sensors, wear, faults)
        seconds = sum(b-a for a,b in kept)
        # Recount each disjoint matched segment, clipping files before uniting overlaps.
        check = D(0)
        for start, stop in sensors:
            assert D("2.2") < start < stop < 26738
            cursor = start
            for a,b in sorted(audio):
                check += max(0, min(stop,b)-max(cursor,a))
                cursor = max(cursor,b)
        assert check == seconds and abs(seconds-D(target)) <= D("0.000001")
        print(job, seconds, "seconds")
    assert not observed([], sensors, wear, faults)
    assert observed([(0,8),(2,9)], [(0,4),(5,9)], [(1,8)], [(2,3)]) == [(1,2),(3,4),(5,8)]


if __name__ == "__main__":
    replay()
