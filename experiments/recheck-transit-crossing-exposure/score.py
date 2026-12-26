"""Recheck the S429C transit-band occupancy contrast on the corrected T-2960 cohort."""

import argparse
from array import array
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import string

import numpy as np


DIGESTS = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}
# Band name, lower edge, minimum maximum depth, minimum marks, minimum exposure.
BANDS = [("P1", -math.inf, 200, 20, 60), ("G2", 200, 350, 15, 40)]
# Parent equal-tag figures at their displayed precision.
REFERENCE = {"P1": (105, 501, .1363, .2119, .0756), "G2": (105, 545, .1021, .1501, .0480)}
METRICS = ("endpoint", "clipped", "lower", "upper")
PHASES = ("descent", "ascent")


def verified_inputs(folder):
    for name, expected in DIGESTS.items():
        with (folder / name).open("rb") as source:
            actual = hashlib.file_digest(source, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {name}: {actual}")


def records(folder):
    metadata = {}
    with (folder / "ListOfTagsUsed.txt").open(encoding="utf-8-sig") as stream:
        next(stream)
        for row in stream:
            fields = row.split()
            if len(fields) >= 5:
                tag, region, year = (field.strip('"') for field in fields[1:4])
                metadata[tag] = (region, year)
    raw = defaultdict(lambda: (array("d"), array("d")))
    with (folder / "clall.txt").open(encoding="utf-8-sig") as stream:
        next(stream)
        for row in stream:
            fields = row.split(maxsplit=4)
            if len(fields) < 4:
                continue
            tag = fields[2].strip('"')
            if tag not in metadata:
                continue
            try:
                time = float(fields[1])
            except ValueError:
                continue
            if not math.isfinite(time):
                continue
            try:
                depth = float(fields[3])
            except ValueError:
                depth = math.nan
            raw[tag][0].append(time)
            raw[tag][1].append(depth)
    return metadata, raw


def segments(times, depths):
    order = np.argsort(times, kind="stable")
    ordered_depths = np.asarray(depths)[order]
    valid = np.flatnonzero(np.isfinite(ordered_depths))
    t = np.asarray(times)[order[valid]]
    z = ordered_depths[valid]
    # A skipped position in stable timestamp order is a timestamped mark without depth.
    bridged = np.diff(valid) > 1
    starts = [0, *list(np.flatnonzero(np.diff(t) > 600) + 1)]
    dives = [(t[a:b], z[a:b], bridged[a:b - 1])
             for a, b in zip(starts, starts[1:] + [len(t)]) if b > a]
    return dives, len(order) - len(valid)


@dataclass
class Leg:
    marks: int
    endpoint: np.ndarray
    added: np.ndarray
    optional: np.ndarray
    counts: np.ndarray
    bridged: int

    def fractions(self):
        short, long = self.endpoint
        added_short, added_long = self.added
        possible_short, possible_long = self.optional
        span = short + long
        return np.array([
            long / span,
            (long + added_long) / (span + added_short + added_long),
            long / (span + possible_short),
            (long + possible_long) / (span + possible_long),
        ])


def leg_exposure(t, z, bridged, low, high, omit_bridged=False):
    span = np.diff(t)
    keep = span > 0
    if omit_bridged:
        keep &= ~bridged
    in_band = (low <= z) & (z <= high)
    both = in_band[:-1] & in_band[1:]
    shallow = np.minimum(z[:-1], z[1:])
    deep = np.maximum(z[:-1], z[1:])
    overlap = np.minimum(deep, high) - np.maximum(shallow, low)
    crossing = keep & ~both & (overlap > 0)
    clipped = np.zeros(len(span))
    clipped[crossing] = span[crossing] * overlap[crossing] / (deep - shallow)[crossing]

    def by_length(values, mask):
        return np.bincount((span[mask] > 2.5).astype(int), weights=values[mask], minlength=2)

    return Leg(int(in_band.sum()), by_length(span, keep & both),
               by_length(clipped, crossing), by_length(span, crossing),
               by_length(np.ones(len(span)), crossing).astype(int),
               int(np.count_nonzero(bridged & keep & (both | crossing))))


def contrast(phases):
    descent, ascent = phases
    return np.array([ascent[0] - descent[0], ascent[1] - descent[1],
                     ascent[2] - descent[3], ascent[3] - descent[2]])


def mean_tags(rows):
    by_tag = defaultdict(list)
    for tag, value in rows:
        by_tag[tag].append(value)
    return {tag: np.mean(values, axis=0) for tag, values in by_tag.items()}


def named(values):
    return dict(zip(METRICS, map(float, values)))


def aggregate(rows, metadata):
    tag_means = mean_tags(rows)
    by_region = defaultdict(list)
    by_cluster = defaultdict(list)
    for tag, value in sorted(tag_means.items()):
        region, year = metadata[tag]
        # Known same-deployment and same-date groups in the project ledger
        # (e.g. sw02_254 and sw03_253) have common stems in S429C.
        by_cluster[(region, year, tag.rstrip(string.ascii_letters))].append(contrast(value))
        by_region[region].append(contrast(value))
    region_means = {key: np.mean(values, axis=0) for key, values in by_region.items()}
    cluster_means = [np.mean(values, axis=0) for values in by_cluster.values()]
    phase_mean = np.mean(list(tag_means.values()), axis=0)

    def leave_one_span(values):
        values = list(values)
        grand_sum = np.sum(values, axis=0)
        deleted = [(grand_sum - value) / (len(values) - 1) for value in values]
        return {"min": named(np.min(deleted, axis=0)), "max": named(np.max(deleted, axis=0))}

    return {
        "tags": len(tag_means), "dives": len(rows),
        "phases": {phase: named(value) for phase, value in zip(PHASES, phase_mean)},
        "equal_tag": named(contrast(phase_mean)),
        "equal_region": named(np.mean(list(region_means.values()), axis=0)),
        "regions": {key: {"tags": len(by_region[key]), **named(value)}
                    for key, value in sorted(region_means.items())},
        "clusters": len(cluster_means),
        "equal_cluster": named(np.mean(cluster_means, axis=0)),
        "leave_one_cluster": leave_one_span(cluster_means),
        "leave_one_region": leave_one_span(region_means.values()),
    }


def evaluate(metadata, raw):
    data = {name: {"pairs": [], "guard": [], "accepted": [], "rule_misses": [],
                   "reversals": [], "excluded": defaultdict(int),
                   "bridged_legs_without_exposure": 0,
                   "extra": np.zeros((2, 4, 2))} for name, *_ in BANDS}
    missing = 0
    for tag, (times, depths) in sorted(raw.items()):
        dives, tag_missing = segments(times, depths)
        missing += tag_missing
        for dive_number, (t, z, bridged) in enumerate(dives, 1):
            deepest = int(np.argmax(z))
            maximum = z[deepest]
            legs = [(t[:deepest + 1], z[:deepest + 1], bridged[:deepest]),
                    (t[deepest:], z[deepest:], bridged[deepest:])]
            for name, low, min_depth, min_marks, min_span in BANDS:
                group = data[name]
                if maximum < min_depth:
                    group["excluded"]["max_depth"] += 1
                    continue
                high = .75 * maximum
                exposures = [leg_exposure(*phase, low, high) for phase in legs]
                if min(exposure.marks for exposure in exposures) < min_marks:
                    group["excluded"]["marks"] += 1
                    continue
                if min(exposure.endpoint.sum() for exposure in exposures) < min_span:
                    group["excluded"]["endpoint_exposure"] += 1
                    continue
                phases = np.array([exposure.fractions() for exposure in exposures])
                group["pairs"].append((tag, phases))
                observed = named(contrast(phases))
                dive_record = [tag, dive_number, observed]
                group["accepted"].append([tag, dive_number, phases.tolist()])
                if observed["clipped"] < .02:
                    group["rule_misses"].append(dive_record)
                if observed["endpoint"] > 0 >= observed["clipped"]:
                    group["reversals"].append(dive_record)
                for index, exposure in enumerate(exposures):
                    group["extra"][index] += [
                        exposure.counts, exposure.added, exposure.optional, [exposure.bridged, 0]
                    ]
                cleaned = [leg_exposure(*phase, low, high, omit_bridged=True) for phase in legs]
                empty = sum(int(exposure.endpoint.sum() == 0) for exposure in cleaned)
                group["bridged_legs_without_exposure"] += empty
                if empty == 0:
                    group["guard"].append((tag, np.array([leg.fractions() for leg in cleaned])))

    outcome = {"listed_tags": len(metadata), "tags_with_timestamp": len(raw),
               "timestamped_missing_depth": missing}
    for name, group in data.items():
        summary = aggregate(group["pairs"], metadata)
        phase_info = {}
        for phase, (counts, added, optional, flagged) in zip(PHASES, group["extra"]):
            phase_info[phase] = {
                "crossing_counts_short_long": counts.astype(int).tolist(),
                "clipped_seconds_short_long": added.tolist(),
                "optional_seconds_short_long": optional.tolist(),
                "bridged_scored_intervals": int(flagged[0]),
            }
        phase_values = summary["phases"]
        check = (summary["tags"], summary["dives"],
                 round(phase_values["descent"]["endpoint"], 4),
                 round(phase_values["ascent"]["endpoint"], 4),
                 round(summary["equal_tag"]["endpoint"], 4))
        if check != REFERENCE[name]:
            raise ValueError(f"{name} does not replay T-2960: {check} != {REFERENCE[name]}")
        outcome[name] = {
            **summary, "crossing_exposure": phase_info,
            "paired_change": summary["equal_tag"]["clipped"] - summary["equal_tag"]["endpoint"],
            "reversal_count": len(group["reversals"]), "excluded": dict(group["excluded"]),
            "bridge_guard": aggregate(group["guard"], metadata),
            "bridged_legs_without_exposure": group["bridged_legs_without_exposure"],
        }
    return outcome, {name: {key: group[key] for key in ("accepted", "rule_misses", "reversals")}
                     for name, group in data.items()}


def self_test():
    # Short in-band pairs bracket a recorded out-of-band detour.
    t = np.array([0, 1, 2, 3, 4, 5, 6, 10])
    z = np.array([6, 7, 9, 11, 9, 8, 7, 15])
    exposure = leg_exposure(t, z, np.zeros(7, dtype=bool), 0, 10)
    assert exposure.endpoint.tolist() == [4, 0]
    assert exposure.counts.tolist() == [2, 1]
    assert exposure.added.tolist() == [1, 1.5]
    assert np.allclose(exposure.fractions(), [0, 1.5 / 6.5, 0, .5])
    # Opposite-side endpoints contribute exactly the band traversal.
    across = leg_exposure(np.array([0, 4, 4, 5]), np.array([0, 20, 10, 10]),
                          np.zeros(3, dtype=bool), 5, 10)
    assert across.endpoint.tolist() == [1, 0]
    assert across.added.tolist() == [0, 1]
    # Preserve ties by source order, and flag a span over a missing-depth mark.
    dives, missing = segments([6, 1, 1, 2, 0], [4, 1, 2, math.nan, 0])
    assert missing == 1
    t, z, bridged = dives[0]
    assert list(z) == [0, 1, 2, 4] and list(bridged) == [False, False, True]
    clean = leg_exposure(t, z, bridged, 0, 10, omit_bridged=True)
    assert clean.endpoint.tolist() == [1, 0]
    print("SELF TEST PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--private-cases", type=Path, help="Optional local case audit JSON")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.data_dir is None:
        parser.error("--data-dir is required")
    verified_inputs(args.data_dir)
    metadata, raw = records(args.data_dir)
    outcome, cases = evaluate(metadata, raw)
    if args.private_cases:
        included = {band: {tag for tag, _, _ in cases[band]["accepted"]} for band, *_ in BANDS}
        cases["local_manifest"] = {
            "source": "S429C, f35af43d1978877a95bf832dc5c2b2725512b377",
            "sha256": DIGESTS,
            "split": "spent exploratory overlap with T-2960 and T-2943",
            "views": [
                {"tag": tag, "region": region, "year": year,
                 "approximate_group": tag.rstrip(string.ascii_letters),
                 "first_detection": min(raw[tag][0]), "last_detection": max(raw[tag][0]),
                 "timestamped_rows": len(raw[tag][0]),
                 "missing_depth": int(np.count_nonzero(~np.isfinite(raw[tag][1]))),
                 "included_bands": [band for band, tags in included.items() if tag in tags]}
                for tag, (region, year) in sorted(metadata.items()) if tag in raw
            ],
        }
        args.private_cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(outcome, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
