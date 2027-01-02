"""Post-review candidate coverage for the frozen S06 arrival pairs."""
from collections import defaultdict
import os
from pathlib import Path
from runpy import run_path
import sys


def neighbors(events):
    """Find arrivals with another eligible rest, without allocating swaps."""
    available = set()
    for arrival, (duration, workload) in events.items():
        if any(
            other != arrival
            and abs(other - arrival) <= 108000
            and abs(other_duration - duration) <= 6000
            and max(workload, other_workload) <= 1.5 * min(workload, other_workload)
            for other, (other_duration, other_workload) in events.items()
        ):
            available.add(arrival)
    return available


def count(folder):
    for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[variable] = "1"
    checker = run_path(str(Path(__file__).with_name("surface_recovery_clock_check.py")))
    manifest = checker["MANIFEST"]
    pins = {Path(file).name: digest for digest, file in (
        line.split() for line in manifest.read_text(encoding="utf-8").splitlines()
    )}
    totals = []
    for date, *deployments in checker["GROUPS"]:
        stream = []
        candidates = {}
        allocated = {}
        for tag, offset, limit in deployments:
            events = checker["locate"](tag, limit, folder, pins)
            candidates[tag] = neighbors(events)
            allocated[tag] = checker["swappable"](events)
            stream.extend(
                (index * 10 + offset + (1123 if tag == "091a" and index > 64320 else 0), tag, index)
                for index in events
            )
        unpaired = defaultdict(list)
        paired = available = matched = 0
        for time, tag, index in sorted(stream):
            other_tag = next(row[0] for row in deployments if row[0] != tag)
            opposite = unpaired[other_tag]
            if not opposite or time - opposite[-1][0] > 72000:
                unpaired[tag].append((time, index))
                continue
            _, partner = opposite.pop()
            paired += 1
            available += index in candidates[tag] and partner in candidates[other_tag]
            matched += index in allocated[tag] and partner in allocated[other_tag]
        row = paired, available, matched
        totals.append(row)
        print(f"{date}: {paired} arrival pairs, {available} with candidates on both tags, {matched} with disjoint swaps")
    assert totals == [(4, 4, 4), (2, 2, 1), (5, 2, 1), (4, 4, 3)], totals
    print("Total: 15 arrival pairs, 12 with candidates on both tags, 9 with disjoint swaps. No departure labels read.")


if __name__ == "__main__":
    count(Path(sys.argv[1]))
