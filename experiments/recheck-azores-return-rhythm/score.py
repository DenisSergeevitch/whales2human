"""Reconstruct native tag-clock returns and compare three pulse streams."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import file_digest, sha256
from itertools import islice
import json
from math import ceil
import os
from pathlib import Path
from statistics import mean

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from openpyxl import load_workbook
from scipy.io import loadmat
from scipy.spatial import cKDTree

TICKS = 10_000_000
PATHS = ("surface", "bottom")


def archive(root):
    for row in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        expected, name = row.split()
        with (root / name).open("rb") as handle:
            if file_digest(handle, "sha256").hexdigest() != expected:
                raise ValueError(f"Input hash differs for {name}")
    return [
        loadmat(root / f"sw17_196a_{suffix}.mat", squeeze_me=False, variable_names=[key])[key].ravel()
        for suffix, key in (("data", "whale"), ("dive", "diving"), ("echo", "echo"))
    ]


def group_knots(field, times, counts, reject):
    if not field.size or (field.dtype.kind != "O" and np.isnan(field).all()):
        counts["no_path_dive"] += 1
        return
    if field.dtype.kind != "O":
        raise ValueError("Expected native echo cells")
    credits = defaultdict(dict)
    for track, cell in enumerate(field.ravel(order="F"), 1):
        if not cell.size or np.isnan(cell).all():
            continue
        if cell.ndim != 2 or cell.shape[1] != 3:
            raise ValueError("Expected three native knot columns")
        for row, (emission, delay) in enumerate(cell[:, :2], 1):
            counts["knots"] += 1
            locator = (track, row)
            if not (np.isfinite(emission) and np.isfinite(delay) and delay > 0):
                reject(*locator, "invalid_knot")
                continue
            distance = np.nextafter(.001, np.inf)
            lo = np.searchsorted(times, np.nextafter(emission - distance, -np.inf))
            hi = np.searchsorted(times, np.nextafter(emission + distance, np.inf), side="right")
            indices = [k for k in range(lo, hi) if abs(times[k] - emission) <= .001]
            if len(indices) != 1:
                reject(*locator, "unlinked_knot")
                continue
            entries = credits[indices[0]]
            if (emission, delay) in entries:
                reject(*locator, "identical_knot")
                continue
            entries[emission, delay] = locator
    for index, entries in credits.items():
        if len(entries) != 1:
            for locator in entries.values():
                reject(*locator, "conflicting_credit")
            continue
        (emission, delay), locator = next(iter(entries.items()))
        yield index, emission + delay, locator


def gaps(points):
    return tuple(b - a for a, b in zip(points, points[1:]))


def eligible(intervals):
    return all(200_000 <= value <= 20_000_000 for value in intervals)


def prepare(root):
    all_counts = {path: Counter() for path in PATHS}
    exclusions = []
    stems = {path: [] for path in PATHS}
    arrays = archive(root)
    if any(len(array) != 27 for array in arrays):
        raise ValueError('Expected 27 dive records in all three arrays')
    for dive_id, (whale, dive, echo) in enumerate(zip(*arrays, strict=True), 1):
        start, end = (dive[key].item() for key in ("dive_start", "dive_end"))
        if (whale["dive_no"].item(), echo["dive_no"].item(), dive["name"].item(), dive["depth_fs"].item()) != (
            dive_id, dive_id, "sw17_196a", 25
        ) or not np.array_equal(whale["dive_oldno"], echo["dive_oldno"]):
            raise ValueError(f"Unexpected linkage for dive {dive_id}")
        length = dive["depth_data"].size
        if length != dive["pitch_data"].size or abs(length - (round(25 * (end - start)) + 1)) > 1:
            exclusions.append({"dive": dive_id, "reason": "sensor_length"})
            continue
        first, second = (record["CLclean"].ravel() for record in (whale, echo))
        times, other = (vector[np.isfinite(vector)] for vector in (first, second))
        if not np.array_equal(times, other) or np.any(np.diff(times) <= 0):
            raise ValueError(f"Clean views disagree in dive {dive_id}")
        regular = set(whale["CLreg"].ravel())
        starts, ends = (whale[key].ravel() for key in ("buzz_start", "buzz_end"))
        if np.isinf(starts).any() or np.isinf(ends).any():
            raise ValueError("Infinite buzz boundary")
        starts, ends = (value[np.isfinite(value)] for value in (starts, ends))
        buzz = list(zip(starts, ends, strict=True))
        if any(lo > hi for lo, hi in buzz):
            raise ValueError("Reversed buzz bounds")
        for path in PATHS:
            counts = all_counts[path]

            def reject(track, row, reason):
                counts[reason] += 1
                exclusions.append({"path": path, "dive": dive_id, "track": track, "row": row, "reason": reason})

            brackets = defaultdict(list)
            for credit, arrival, (track, row) in group_knots(echo[path], times, counts, reject):
                left = int(np.searchsorted(times, arrival, side="left")) - 1
                first_index = left - 2
                if first_index < 0 or first_index + 4 >= len(times) or not times[left] < arrival < times[left + 1]:
                    reject(track, row, "bracket")
                    continue
                direct = times[first_index:first_index + 5]
                if min(times[credit], arrival, direct[0]) < start + 30 or max(
                    times[credit], arrival, direct[-1]
                ) >= end - 30:
                    reject(track, row, "trim")
                    continue
                if any(time not in regular for time in direct) or any(
                    hi >= direct[0] and lo <= direct[-1] for lo, hi in buzz
                ):
                    reject(track, row, "nonregular_or_buzz")
                    continue
                point_ticks = tuple(round(float(time) * TICKS) for time in direct)
                arrival_tick = round(float(arrival) * TICKS)
                brackets[first_index].append((dive_id, first_index, track, row, point_ticks, arrival_tick))
            for first_index, bracket in brackets.items():
                for event in bracket:
                    _, _, track, row, points, arrival_tick = event
                    if len(bracket) > 1:
                        reject(track, row, "conflicting_bracket")
                    elif not eligible(gaps(points)) or not eligible(gaps((*points[:3], arrival_tick, points[3]))):
                        reject(track, row, "gap_screen")
                    else:
                        counts["real_eligible"] += 1
                        stems[path].append(event)
    return stems, all_counts, exclusions


def rotate(stems, counts, exclusions):
    groups = defaultdict(list)
    shared = []
    for row in sorted(stems):
        dive, _, _, _, points, _ = row
        groups[dive, (points[3] - points[2]) // 1_000_000].append(row)
    for rows in groups.values():
        for row, donor in zip(rows, rows[1:] + rows[:1]):
            dive, first, track, knot, points, real = row
            _, donor_first, _, _, donor_points, donor_arrival = donor
            phase = Fraction(donor_arrival - donor_points[2], donor_points[3] - donor_points[2])
            decoy = points[2] + round((points[3] - points[2]) * phase)
            if len(rows) == 1:
                reason = "singleton_phase"
            elif not eligible(gaps((*points[:3], decoy, points[3]))):
                reason = "decoy_gap_screen"
            else:
                counts["equal_phase"] += phase == Fraction(real - points[2], points[3] - points[2])
                counts["shared"] += 1
                shared.append((dive, first, track, knot, points, real, decoy, donor_first))
                continue
            counts[reason] += 1
            exclusions.append({"dive": dive, "track": track, "row": knot, "reason": reason})
    return sorted(shared)


def bank(root):
    workbook = load_workbook(root / "Results.xlsx", read_only=True, data_only=True)
    with_rows = workbook["allcodas"].values
    header = next(with_rows)
    data = []
    for row in islice(with_rows, 4930):
        item = dict(zip(header, row))
        if item["Unit"] in ("K", "P"):
            continue
        intervals = [item[f"ICI{i}"] for i in range(1, item["nClicks"])]
        if len(intervals) < 4 or any(value is None or not np.isfinite(value) or value <= 0 for value in intervals):
            continue
        data.append((intervals[:4], item["ELKI2name"].split()[-1].upper() == "1+1+3", item["Unit"],
                     item["Date"].date().isoformat()))
    workbook.close()
    return tuple(np.array(column) for column in zip(*data, strict=True))


class Observer:
    def __init__(self, root):
        self.features, self.target, self.unit, self.date = bank(root)
        self.all = np.arange(len(self.target))
        self.tree = cKDTree(self.features)
        votes, distances = self.held_date(self.all)
        self.guard = self.calibrate(votes, distances, self.all)
        accepted = np.zeros(len(self.target), dtype=bool)
        for day in np.unique(self.date):
            today = self.date == day
            outer_train = np.flatnonzero(~today)
            inner_votes, inner_distances = self.held_date(outer_train)
            outer_guard = self.calibrate(inner_votes, inner_distances, outer_train)
            accepted[today] = votes[today] & (distances[today] <= outer_guard)
        self.reference = [int(sum(accepted & self.target)), int(sum(self.target)),
                          int(sum(accepted & ~self.target)), int(sum(~self.target))]
        if self.reference != [1207, 1490, 16, 2094]:
            raise ValueError(f"Historical comparison differs: {self.reference}")

    def held_date(self, allowed):
        votes = np.zeros(len(allowed), dtype=bool)
        distances = np.empty(len(allowed))
        for day in np.unique(self.date[allowed]):
            today = self.date[allowed] == day
            outside = allowed[~today]
            votes[today], distances[today] = self.nearest(self.features[allowed[today]], outside)
        return votes, distances

    def calibrate(self, votes, distances, indices):
        passed = votes & self.target[indices]
        if len(set(self.date[indices[passed]])) < 10:
            raise ValueError("Fewer than ten successful calibration dates")
        return sorted(distances[passed])[ceil(.95 * sum(passed)) - 1]

    def nearest(self, samples, indices):
        features = self.features[indices]
        tree = self.tree if len(indices) == len(self.all) else cKDTree(features)
        distances, neighbours = tree.query(samples, k=8, workers=1)
        near = neighbours[:, :7].copy()
        for row in np.flatnonzero(np.isclose(distances[:, 6], distances[:, 7], rtol=1e-12, atol=1e-14)):
            square = ((features - samples[row]) ** 2).sum(axis=1)
            near[row] = np.argsort(square, kind="stable")[:7]
        nearest = indices[near]
        positive = self.target[nearest].all(axis=1) & np.any(
            self.unit[nearest] != self.unit[nearest[:, :1]], axis=1
        )
        return positive, np.sqrt(((self.features[nearest] - samples[:, None]) ** 2).sum(axis=2).max(axis=1))

    def evaluate(self, rows):
        if not rows:
            return []
        votes, distances = self.nearest(np.array(rows) / TICKS, self.all)
        return (votes & (distances <= self.guard)).astype(int).tolist()


def broad(row):
    first, second, third, fourth = row
    return int(min(first, second) > max(third, fourth) and 5 * (first + second) >= 7 * (third + fourth))


def collect(events, observer):
    cases = []
    for dive, first, track, row, points, real, decoy, donor in events:
        intervals = [gaps(points)]
        for arrival in (real, decoy, real - 10_000, decoy - 10_000, real + 10_000, decoy + 10_000):
            candidate = gaps((*points[:3], arrival, points[3]))
            intervals.append(candidate if eligible(candidate) else None)
        cases.append({"locators": [dive, first + 1, track, row, donor + 1], "gaps": intervals})
    samples = [row for case in cases for row in case["gaps"] if row is not None]
    strict = iter(observer.evaluate(samples))
    for case in cases:
        case["strict"] = [next(strict) if row is not None else None for row in case["gaps"]]
        case["broad"] = [broad(row) if row is not None else None for row in case["gaps"]]
    return cases


def summary(cases, rule):
    dives = defaultdict(Counter)
    disjoint = defaultdict(Counter)
    patterns = Counter()
    selected_until = defaultdict(int)
    for case in cases:
        dive, first, *_ = case["locators"]
        clean, real, decoy, *shift = case[rule]
        targets = [dives[dive]]
        if first > selected_until[dive]:
            selected_until[dive] = first + 4
            targets.append(disjoint[dive])
        patterns[f"{clean}{real}{decoy}"] += 1
        for counts in targets:
            counts.update({"n": 1, "clean": clean, "real": real, "decoy": decoy, "negative": 1 - clean,
                           "new_real": (1 - clean) * real, "new_decoy": (1 - clean) * decoy})
            for name, pair in (("early", shift[:2]), ("late", shift[2:])):
                if None in pair:
                    counts[f"{name}_excluded"] += 1
                elif not clean:
                    counts.update({f"{name}_negative": 1, f"{name}_new_real": pair[0], f"{name}_new_decoy": pair[1]})

    total = Counter()
    for count in dives.values():
        total.update(count)
    contrast = {dive: (count["new_real"] - count["new_decoy"]) / count["negative"]
                for dive, count in dives.items() if count["negative"]}
    leave = {dive: mean(value for key, value in contrast.items() if key != dive)
             for dive in contrast} if len(contrast) > 1 else {}
    equal = mean(contrast.values()) if contrast else None
    support = total["negative"] >= 100 and len(contrast) >= 3
    return {"dives": dives, "total": total, "disjoint": disjoint, "patterns": patterns,
            "equal_dive": equal, "leave_dive_out": leave, "supported": support,
            "phase_advantage": bool(equal and equal > 0 and min(leave.values(), default=0) > 0) if support else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    stems, counts, exclusions = prepare(args.inputs)
    observer = Observer(args.inputs)
    result = {"reference": observer.reference, "guard_ms": 1000 * float(observer.guard)}
    with args.cases.open("w", encoding="utf-8") as handle:
        for row in exclusions:
            print(json.dumps({"exclusion": row}), file=handle)
        for path in PATHS:
            rotation_exclusions = []
            cases = collect(rotate(stems[path], counts[path], rotation_exclusions), observer)
            digest = sha256()
            for row in rotation_exclusions:
                print(json.dumps({"exclusion": {"path": path, **row}}), file=handle)
            for case in cases:
                print(json.dumps({"path": path, **case}), file=handle)
                record = [case["locators"], case["strict"], case["broad"]]
                digest.update(json.dumps(record, separators=(",", ":")).encode())
            result[path] = {"coverage": counts[path], "digest": digest.hexdigest(),
                            **{rule: summary(cases, rule) for rule in ("strict", "broad")}}
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
