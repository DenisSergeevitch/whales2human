"""Independent recount of primary windows from private replay locators."""
import argparse
from collections import defaultdict
from cmath import rect
import csv
from datetime import datetime, timezone
import hashlib
import json
from math import isclose, tau
from pathlib import Path
from statistics import mean, median

HASH = "4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9"


def ends_and_times(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASH:
        raise ValueError("Bad source hash")
    calls = defaultdict(list)
    previous = None
    first_oid = None
    for row in csv.DictReader(raw.decode("utf-8").splitlines()):
        clock = datetime.fromisoformat(row["time_utc"]).replace(tzinfo=timezone.utc)
        oid = int(row["oid"])
        if previous is None or (clock - previous).total_seconds() not in range(2401):
            first_oid = oid
        calls[first_oid].append((oid, clock.timestamp()))
        previous = clock
    if len(calls) != 2162 or sum(map(len, calls.values())) != 223727:
        raise AssertionError("Unexpected reconstructed catalogue dimensions")
    return calls


def recount(catalogue, locator):
    rows = catalogue[locator["track_oid"]]
    history = [row for row in rows if row[1] < locator["decision"]]
    if len(history) < 5 or history[-1][0] != locator["last_oid"]:
        raise AssertionError("Wrong history locator")
    recent = [time for _, time in history[-5:]]
    period = median(recent[i + 1] - recent[i] for i in range(4))
    beat = recent[-1] + period
    if (period, beat) != (locator["period"], locator["beat"]):
        raise AssertionError("Different strictly past beat")
    relative = [time - beat for _, time in rows]
    lag = locator["arrival"] - beat
    early = sum(10 + lag <= time < 30 + lag for time in relative)
    cycles = [[t - k * period for t in relative if (k - 0.5) * period <= t < (k + 0.5) * period]
              for k in (1, 2)]
    projected = [sum((rect(1, tau * d / period) for d in cycle), 0j) for cycle in cycles]
    phase0, phase1 = [p.imag * period / tau for p in projected]
    return [early, phase0, phase1, phase1 - phase0, *map(len, cycles),
            *(p.real for p in projected)]


def run(table, locators):
    tracks = ends_and_times(table)
    groups = json.loads(Path(locators).read_text(encoding="utf-8"))
    totals = [[0.0] * 8, [0.0] * 8]
    day_averages = [[], []]
    pair_count = 0
    for expected_id, group in enumerate(groups, 1):
        if group["group"] != expected_id or not group["pairs"]:
            raise AssertionError("Invalid group series")
        pair_count += len(group["pairs"])
        for arm, label in enumerate(("exposed", "control")):
            scores = [recount(tracks, pair[arm]) for pair in group["pairs"]]
            total = [sum(column) for column in zip(*scores)]
            by_opportunity = [value / len(scores) for value in total]
            if not all(isclose(a, b, rel_tol=1e-8, abs_tol=1e-8)
                       for a, b in zip(by_opportunity, group[label])):
                raise AssertionError(f"Different window measures for anonymous group {expected_id} ({label})")
            totals[arm] = [a + b for a, b in zip(totals[arm], total)]
            day_averages[arm].append(by_opportunity)
    contrasts = [mean(a - b for a, b in zip(left, right))
                 for left, right in zip(zip(*day_averages[0]), zip(*day_averages[1]))]
    return {"groups_verified": len(groups), "pairs_verified": pair_count,
            "exposed": totals[0], "control": totals[1], "equal_group_contrasts": contrasts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table")
    parser.add_argument("locators")
    options = parser.parse_args()
    print(json.dumps(run(options.table, options.locators), indent=2))
