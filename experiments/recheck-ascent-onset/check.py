
"""Verify the frozen audit via a scalar dive walk and direct positive-tick lookup."""
import argparse
import json
import math
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import FILES, OVERLAP, depth_inputs, read_listings


def walk(samples):
    start = None
    ordinal = 0
    for second, depth in enumerate(samples):
        if depth >= 10:
            if start is None:
                start = second
            continue
        if start is not None and start > 60:
            deepest = max(samples[start:second])
            if deepest >= 200:
                ordinal += 1
                band = .8 * deepest
                exit_at = second - 1
                while samples[exit_at] < band or math.isnan(samples[exit_at]):
                    exit_at -= 1
                yield ordinal, start, second, exit_at
        start = None


def count_tag(tag, record, rate, bound_on, bound_off, faults, listings, keep_nan_ticks=False):
    def raw(second):
        return float(record[round(second * rate)])

    samples = [raw(s) for s in range(math.floor((len(record) - 1) / rate))]
    counts = {k: 0 for k in ("raw_ticks", "raw_positives", "covered", "ties", "untied",
                             "underway_3", "underway_5", "listed_start", "listed_end",
                             "underway_listed_start", "underway_listed_end")}
    leads = Counter()
    misses, excluded = [], []
    for ordinal, a, b, e in walk(samples):
        if e <= a + 300:
            continue
        first = a + 300
        last = min(e, a + 5400)
        for t in range(first, last + 1, 10):
            if keep_nan_ticks or not (math.isnan(samples[t]) or math.isnan(samples[t - 30])):
                counts["raw_ticks"] += 1
        issue = a + 10 * ((e - a) // 10)
        bad_pressure = any(math.isnan(samples[s]) for s in (issue, issue - 30))
        if issue > last or (bad_pressure and not keep_nan_ticks):
            continue
        counts["raw_positives"] += 1
        start, finish = a - 1, max(b, issue + 10)
        lo, hi = math.floor(start * rate), math.ceil(finish * rate)
        failed = []
        if not bound_on <= start <= finish < bound_off:
            failed.append("attachment")
        if lo < 0 or hi >= len(record) or any(not math.isfinite(x) for x in record[lo:hi + 1]):
            failed.append("native coverage")
        for left, right in faults:
            if max(start, left - 1) <= min(finish, right + 1):
                failed.append("pressure fault")
                break
        if failed:
            excluded.append([ordinal, failed])
            continue
        counts["covered"] += 1
        started = ended = False
        for onset, end in listings:
            if 0 <= issue - onset <= 60:
                started = True
                if end <= issue:
                    ended = True
        counts["listed_start"] += started
        counts["listed_end"] += ended
        delay = e - issue
        if delay == 0:
            counts["ties"] += 1
            misses.append([ordinal, "tie"])
            continue
        leads[delay] += 1
        counts["untied"] += 1
        depths = [raw(s) for s in (issue - 20, issue - 10, issue)]
        climbs = [u - v for u, v in zip(depths, depths[1:])]
        if all(change >= 3 for change in climbs):
            counts["underway_3"] += 1
            counts["underway_listed_start"] += started
            counts["underway_listed_end"] += ended
        else:
            misses.append([ordinal, "no qualifying prior climb"])
        counts["underway_5"] += all(change >= 5 for change in climbs)
    return {"date": FILES[tag], "parent_overlap": tag in OVERLAP, "counts": counts,
            "leads": [[delay, leads[delay]] for delay in sorted(leads)],
            "excluded": excluded, "misses": misses}


def verify_control():
    def curve(points):
        path = []
        for (left, z0), (right, z1) in zip(points, points[1:]):
            path.extend(z0 + Fraction((z1 - z0) * (t - left), right - left)
                        for t in range(left, right))
        return path + [points[-1][1]]

    prefix = [(0, 0), (69, 0), (70, 10), (260, 200), (360, 181),
              (370, 171), (380, 161), (381, 159), (390, 150)]
    paths = [curve(prefix + tail + [(610, 0)])
             for tail in ([(480, 0)], [(480, 170), (600, 0)])]
    if paths[0][:391] != paths[1][:391]:
        raise AssertionError("Control trajectories differ through second 390")
    labels = []
    for path in paths:
        [(_, a, _, end)] = list(walk(path))
        if not (a + 300 <= 380 <= min(end, a + 5400) and (380 - a) % 10 == 0):
            raise AssertionError("Control must retain the issue second")
        labels.append(int(end - 380 < 10))
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s06", required=True, type=Path)
    parser.add_argument("--retag", required=True, type=Path)
    args = parser.parse_args()
    listings = read_listings(args.retag)
    tags = {}
    for record in depth_inputs(args.s06):
        tag = record[0]
        count = count_tag(*record, listings[tag])
        # The parent replaces missing pressure-derived features with zeros.
        parent_count = count_tag(*record, listings[tag], keep_nan_ticks=True)
        if count != parent_count:
            raise AssertionError(f"{tag}: the frozen and parent NaN rules differ on this input")
        tags[tag] = count
    expected = {"control_labels": verify_control(), "tags": tags}
    path = Path(__file__).with_name("audit.py")
    actual = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(path), "--s06", str(args.s06), "--retag", str(args.retag)]
    ))
    if actual != expected:
        for tag, results in expected["tags"].items():
            if actual["tags"][tag] != results:
                print(f"{tag}: scalar={results!r}; audit={actual['tags'][tag]!r}", file=sys.stderr)
        raise AssertionError("Audit and scalar recount differ")
    print(f"Verified {len(expected['tags'])} tags, all row and event tallies, "
          "case locators and control labels.")


if __name__ == "__main__":
    main()
