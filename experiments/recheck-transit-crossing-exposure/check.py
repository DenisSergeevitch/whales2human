"""Independently reconstruct T-3015 from S429C with the Python standard library."""

import argparse
from array import array
from collections import defaultdict
from hashlib import sha256
from itertools import pairwise
import json
from math import fsum, inf, isclose, isfinite, nan
from pathlib import Path
from statistics import mean


INPUTS = {
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
}
OPTIONS = {"P1": (-inf, 200, 20, 60), "G2": (200, 350, 15, 40)}
EXPECTED_ENDPOINT = {"P1": (105, 501, .0756), "G2": (105, 545, .0480)}


def load(directory):
    for filename, expected in INPUTS.items():
        digest = sha256()
        with (directory / filename).open("rb") as stream:
            for block in iter(lambda: stream.read(1048576), b""):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError(f"unexpected release of {filename}")
    with (directory / "ListOfTagsUsed.txt").open(encoding="utf-8-sig") as stream:
        next(stream)
        listed = {row.split()[1].strip('"') for row in stream if len(row.split()) >= 5}
    columns = defaultdict(lambda: (array("d"), array("d")))
    with (directory / "clall.txt").open(encoding="utf-8-sig") as stream:
        next(stream)
        for row in stream:
            fields = row.split(maxsplit=4)
            if len(fields) < 4:
                continue
            tag = fields[2].strip('"')
            if tag not in listed:
                continue
            try:
                t = float(fields[1])
            except ValueError:
                continue
            if not isfinite(t):
                continue
            try:
                z = float(fields[3])
            except ValueError:
                z = nan
            columns[tag][0].append(t)
            columns[tag][1].append(z)
    return columns


def dives(times, depths):
    last = None
    current = []
    order = sorted(range(len(times)), key=times.__getitem__)
    for position, index in enumerate(order):
        if not isfinite(depths[index]):
            continue
        time = times[index]
        if last is not None and time - last > 600:
            yield current
            current = []
        current.append((time, depths[index], position))
        last = time
    if current:
        yield current


def inside_duration(t0, t1, z0, z1, low, high):
    # Split at intersections in time. Classify each piece by its depth midpoint.
    cuts = [0., 1.]
    if z0 != z1:
        for boundary in (low, high):
            fraction = (boundary - z0) / (z1 - z0)
            if 0 < fraction < 1:
                cuts.append(fraction)
    return fsum(
        (end - start) * (t1 - t0)
        for start, end in pairwise(sorted(cuts))
        if low <= z0 + (end + start) * (z1 - z0) * .5 <= high
    )


def measure(points, low, high, marks, seconds, guard=False):
    contains = [low <= depth <= high for _, depth, _ in points]
    if sum(contains) < marks:
        return None
    fixed = [0., 0.]
    added = [0., 0.]
    free = [0., 0.]
    for endpoints, in_band in zip(pairwise(points), pairwise(contains)):
        (t0, z0, row0), (t1, z1, row1) = endpoints
        dt = t1 - t0
        if dt == 0 or (guard and row1 - row0 > 1):
            continue
        index = int(dt > 2.50)
        if all(in_band):
            fixed[index] += dt
        elif min(z0, z1) < high and max(z0, z1) > low:
            clipped = inside_duration(t0, t1, z0, z1, low, high)
            if clipped > 0:
                added[index] += clipped
                free[index] += dt
    total = sum(fixed)
    if total < seconds or total == 0:
        return None
    return (fixed[1] / total, (fixed[1] + added[1]) / (total + sum(added)),
            fixed[1] / (total + free[0]), (fixed[1] + free[1]) / (total + free[1]))


def trial(data):
    output = {band: {} for band in OPTIONS}
    for tag, columns in sorted(data.items()):
        for ordinal, dive in enumerate(dives(*columns), 1):
            deepest = max(range(len(dive)), key=lambda index: dive[index][1])
            maximum = dive[deepest][1]
            for band, (low, minimum, marks, seconds) in OPTIONS.items():
                if maximum < minimum:
                    continue
                high = .75 * maximum
                descent = measure(dive[:deepest + 1], low, high, marks, seconds)
                ascent = measure(dive[deepest:], low, high, marks, seconds)
                if descent is not None and ascent is not None:
                    output[band][(tag, ordinal)] = (descent, ascent)
    return output


def verify(observed, reference):
    max_error = 0.
    for band, cases in observed.items():
        if reference is not None:
            expected = {(tag, ordinal): phases for tag, ordinal, phases in reference[band]["accepted"]}
            if cases.keys() != expected.keys():
                raise ValueError(f"{band} cohort discrepancy: {cases.keys() ^ expected.keys()}")
            for key, phases in cases.items():
                for phase, wanted in zip(phases, expected[key]):
                    max_error = max(max_error, *(abs(a - b) for a, b in zip(phase, wanted)))
        per_tag = defaultdict(list)
        for (tag, _), (descent, ascent) in cases.items():
            per_tag[tag].append((ascent[0] - descent[0], ascent[1] - descent[1],
                                 ascent[2] - descent[3], ascent[3] - descent[2]))
        estimates = [mean(mean(case[col] for case in group) for group in per_tag.values())
                     for col in range(4)]
        parent = (len(per_tag), len(cases), round(estimates[0], 4))
        if parent != EXPECTED_ENDPOINT[band]:
            raise ValueError(f"{band} endpoint discrepancy: {parent}")
        print(f"{band} {len(per_tag)} tags, {len(cases)} dives, endpoint {estimates[0]:.10f}, "
              f"clipped {estimates[1]:.10f}, bounds [{estimates[2]:.10f}, {estimates[3]:.10f}]")
    if reference is not None and max_error >= 1e-9:
        raise ValueError(f"phase estimates disagree by {max_error}")
    message = f"per-dive phase max abs diff {max_error:.3g}" if reference is not None else "parent and aggregates"
    print(f"INDEPENDENT CHECK PASS ({message})")


def self_test():
    assert inside_duration(0, 4, 0, 20, 5, 10) == 1.
    assert inside_duration(0, 4, 20, 0, 5, 10) == 1.
    assert inside_duration(0, 5, 15, 10, 5, 10) == 0.
    points = [(0, 5, 0), (1, 7, 1), (3, 13, 2), (4, 7, 3), (5, 9, 4), (9, 14, 6)]
    assert all(isclose(a, b) for a, b in zip(measure(points, 5, 10, 4, 2), (0., .8 / 4.3, 0., 4 / 6)))
    assert measure(points, 5, 10, 4, 2, guard=True) == (0., 0., 0., 0.)
    assert list(dives([1, 1, 4, 0], [5, nan, 7, 8])) == [[(0, 8, 0), (1, 5, 1), (4, 7, 3)]]
    print("INDEPENDENT SELF TEST PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--cases", type=Path, help="Optional private output of score.py --private-cases")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.data_dir is None:
        parser.error("--data-dir is required")
    else:
        reference = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else None
        verify(trial(load(args.data_dir)), reference)
