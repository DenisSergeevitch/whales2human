"""Independently reconstruct landmark cases and key contrasts from the pinned S-GOC files."""
import argparse
import bisect
import calendar
import csv
import hashlib
import io
import itertools
import json
import math
import os
import random
from array import array
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

DEPLOYMENTS = {
    "march": "4400837 4405841 4405843 4405963".split(),
    "april": "4400829 4405883 4405910 4405922".split(),
    "2008-4700837": ["4700837"],
    "2008-4810843": ["4810843"],
}
TAGS = {tag for group in DEPLOYMENTS.values() for tag in group}
CLOCKS = [-120, -60, 0, 60, 120]
FIVE_MINUTES = 300_000
SIX_HOURS = 21_600_000


def timestamp(value):
    dt = datetime.fromisoformat(value)
    return calendar.timegm(dt.utctimetuple()) * 1000 + dt.microsecond // 1000


def numeric(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def inputs(folder):
    pins = (
        ("accessory.csv.zip", "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"),
        ("gps.csv", "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"),
    )
    for filename, expected in pins:
        with (folder / filename).open("rb") as stream:
            digest = hashlib.sha256()
            for part in iter(lambda: stream.read(1 << 20), b""):
                digest.update(part)
        if digest.hexdigest() != expected:
            raise RuntimeError(f"Wrong release for {filename}")
    pressure = {tag: (array("q"), array("d"), set()) for tag in TAGS}
    filename = folder / pins[0][0]
    with ZipFile(filename) as archive:
        member, = [item for item in archive.infolist()
                   if not item.filename.startswith("__MACOSX/")
                   and item.filename.endswith("-accessory.csv")]
        with io.TextIOWrapper(archive.open(member), encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            fields = {name: index for index, name in enumerate(next(reader))}
            animal = fields["individual-local-identifier"]
            device = fields["tag-local-identifier"]
            clock = fields["timestamp"]
            depth = fields["bar:barometric-depth"]
            for row in reader:
                times, levels, devices = pressure[row[animal]]
                times.append(timestamp(row[clock]))
                levels.append(-numeric(row[depth]))
                devices.add(row[device])
    traces, device_by_tag, diagnostics = {}, {}, {}
    for tag, (times, levels, devices) in pressure.items():
        unique, first, multiplicity = np.unique(times, return_index=True, return_counts=True)
        depth = np.asarray(levels)[first]
        usable = (multiplicity == 1) & np.isfinite(depth)
        traces[tag] = (unique[usable], depth[usable])
        if len(devices) == 1 and "" not in devices:
            device_by_tag[tag] = next(iter(devices))
        diagnostics[tag] = {
            "duplicate_rows": int(sum(multiplicity[multiplicity > 1])),
            "nonfinite_rows": int(np.count_nonzero(~np.isfinite(levels))),
            "identity_ambiguous": tag not in device_by_tag,
        }
    fixes = defaultdict(list)
    reject = Counter()
    with (folder / "gps.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["individual-local-identifier"]
            satellites = numeric(row["gps:satellite-count"])
            position = numeric(row["location-lat"]), numeric(row["location-long"])
            if tag not in TAGS:
                reject["nonpressure_tag"] += 1
            elif device_by_tag.get(tag) != row["tag-local-identifier"]:
                reject["identity"] += 1
            elif row["visible"].lower() != "true":
                reject["invisible"] += 1
            elif row["manually-marked-outlier"].lower() == "true":
                reject["outlier"] += 1
            elif not math.isfinite(satellites) or satellites < 5:
                reject["satellites"] += 1
            elif not all(map(math.isfinite, position)):
                reject["coordinate_validity"] += 1
            else:
                fixes[tag].append(timestamp(row["timestamp"]))
    for tag in TAGS:
        observed = sorted(set(fixes[tag]))
        reject["duplicate_timestamp"] += len(fixes[tag]) - len(observed)
        fixes[tag] = observed
    return traces, fixes, device_by_tag, diagnostics, reject


def at_landmark(times, depths, fixes, t, discontinuities, transitions, has_id):
    """Recheck a landmark by explicit sample neighborhoods and two prior crossings."""
    i = bisect.bisect_left(times, t)
    if i < 29 or i + 330 >= len(times) or times[i] != t:
        return ["coverage"]
    if times[i - 29] != t - 29_000 or times[i + 330] != t + 330_000:
        return ["coverage"]
    if not np.all(np.diff(times[i - 29:i + 331]) == 1000):
        return ["coverage"]
    if np.any(depths[i - 29:i + 1] >= 10):
        return ["shallow"]
    boundary = bisect.bisect_right(transitions, i)
    if boundary < 2:
        return ["history"]
    ascent = transitions[boundary - 1]
    previous_departure = transitions[boundary - 2]
    if bisect.bisect_right(discontinuities, i) != bisect.bisect_left(
            discontinuities, previous_departure):
        return ["history"]
    if not np.any(depths[previous_departure:ascent] >= 200):
        return ["history"]
    if not has_id:
        return ["identity"]
    begin = int(times[ascent])
    k = bisect.bisect_left(fixes, t)
    fix = k > 0 and fixes[k - 1] >= max(begin, t - FIVE_MINUTES)
    dips = [j for j in transitions[boundary:bisect.bisect_right(transitions, i + 300)]
            if depths[j] >= 10]
    sustained = any(np.all(depths[j:j + 30] >= 10) for j in dips)
    return ["ok", int(t - begin >= FIVE_MINUTES), int(fix), int(sustained),
            int(bool(dips) and not sustained)]


def reconstruct(traces, fixes, devices):
    singles = {}
    pair_panels = {str(clock): {} for clock in CLOCKS}
    for group, members in DEPLOYMENTS.items():
        cutoff = max(int(traces[tag][0][0]) for tag in members) + 10_800_000
        lookup = {}
        for tag in members:
            times, depths = traces[tag]
            gaps = np.flatnonzero(np.diff(times) != 1000) + 1
            shallow = depths < 10
            transitions = np.flatnonzero(shallow[1:] != shallow[:-1]) + 1
            for clock in CLOCKS if len(members) > 1 else [0]:
                offset = clock * 1000
                earliest = max(cutoff, int(times[0]) + offset)
                grid = range(-(-earliest // FIVE_MINUTES) * FIVE_MINUTES,
                             int(times[-1]) + offset + 1, FIVE_MINUTES)
                lookup[tag, clock] = {
                    t: at_landmark(times, depths, fixes[tag], t - offset, gaps, transitions, tag in devices)
                    for t in grid
                }
            singles[tag] = [[t, *result] for t, result in lookup[tag, 0].items()]
        for a, b in itertools.combinations(members, 2):
            for clock in CLOCKS:
                left, right = lookup[a, 0], lookup[b, clock]
                pair_panels[str(clock)][f"{group}/{a}/{b}"] = [
                    [t, left[t], right[t]] for t in left if t in right
                ]
    return {"singles": singles, "pairs": pair_panels}


def audited_panels(cases):
    base = cases["pairs"]["0"]
    stable = {}
    changes = {str(shift): Counter(lost=0, new=0, age=0, gps=0, exit=0)
               for shift in CLOCKS if shift}
    for dyad in base:
        valid = {}
        for shift in CLOCKS:
            valid[shift] = {t: (a, b) for t, a, b in cases["pairs"][str(shift)][dyad]
                            if a[0] == "ok" and b[0] == "ok"}
        for shift in CLOCKS:
            if shift == 0:
                continue
            tally = changes[str(shift)]
            tally["lost"] += len(valid[0].keys() - valid[shift].keys())
            tally["new"] += len(valid[shift].keys() - valid[0].keys())
            for t in valid[0].keys() & valid[shift].keys():
                for attribute, name in enumerate(("age", "gps", "exit"), 1):
                    tally[name] += any(valid[0][t][i][attribute] != valid[shift][t][i][attribute]
                                       for i in (0, 1))
        stable[dyad] = [
            [t, a, b] for t, (a, b) in valid[0].items()
            if all(other.get(t) is not None and tuple(r[:4] for r in other[t]) == (a[:4], b[:4])
                   for other in valid.values())
        ]
    return {**cases["pairs"], "stable": stable}, changes


def pair_rows(panel):
    for key, cases in panel.items():
        group = key.split("/")[0]
        for t, a, b in cases:
            if a[0] == b[0] == "ok":
                yield (group, key, t // SIX_HOURS, a[1], b[1]), a[2] + b[2], a[3] * b[3]


def single_rows(single):
    for group, tags in DEPLOYMENTS.items():
        for tag in tags:
            for t, status, *state in single[tag]:
                if status == "ok":
                    yield (group, tag, t // SIX_HOURS, state[0]), state[1], state[2]


def recount(rows, exposed_level):
    exposure_counts, outcomes = Counter(), Counter()
    raw = defaultdict(lambda: [0, 0])
    for stratum, level, event in rows:
        raw[str(level)][0] += 1
        raw[str(level)][1] += event
        side = level == exposed_level
        exposure_counts[stratum, side] += 1
        outcomes[stratum, side] += event
    block = defaultdict(lambda: [0, 0, Fraction(0), Fraction(0)])
    by_unit = Counter()
    for stratum, side in sorted(exposure_counts):
        if not side:
            continue
        n1, n0 = exposure_counts[stratum, True], exposure_counts[stratum, False]
        if min(n0, n1) < 2:
            continue
        data = block[stratum[0], stratum[2]]
        data[0] += n0
        data[1] += n1
        data[2] += Fraction(n1 * outcomes[stratum, False], n0)
        data[3] += outcomes[stratum, True]
        by_unit[stratum[1]] += n1
    total0 = sum(totals[0] for totals in block.values())
    total1 = sum(totals[1] for totals in block.values())
    standardized = [float(sum(totals[i] for totals in block.values()) / total1)
                    if total1 else None for i in (2, 3)]
    return dict(raw=dict(raw), supported=[total0, total1, len(block)], standardized=standardized,
                blocks=block, supported_by_unit=by_unit)


def bootstrap(blocks):
    if not blocks:
        return None
    rng = random.Random(981226)
    groups = defaultdict(list)
    for (group, _), (_, n1, expected, observed) in sorted(blocks.items()):
        groups[group].append((n1, float(observed - expected)))
    estimates = []
    for _ in range(10_000):
        chosen = []
        for cluster in groups.values():
            chosen.extend(rng.choice(cluster) for _ in range(len(cluster)))
        estimates.append(sum(x[1] for x in chosen) / sum(x[0] for x in chosen))
    return np.quantile(estimates, [.025, .975]).tolist()


def compare(summary, attested, name):
    for key in ("raw", "supported", "supported_by_unit"):
        if summary[key] != attested[key]:
            raise AssertionError(f"{name}: mismatch in {key}")
    rates = summary["standardized"]
    expected_rates = attested["standardized"]
    for value, expected in zip(rates, expected_rates):
        if not (value == expected or value is not None and expected is not None
                and math.isclose(value, expected, abs_tol=1e-12)):
            raise AssertionError(f"{name}: mismatching standardized rates")
    if "interval" in attested:
        ci = bootstrap(summary["blocks"])
        expected_ci = attested["interval"]
        if ci is None and expected_ci is None:
            return
        if ci is None or expected_ci is None or not np.allclose(ci, expected_ci, rtol=0, atol=1e-12):
            raise AssertionError(f"{name}: mismatching bootstrap interval")


def confirmation(cases, expected):
    reports = expected["report"]
    for family in ("pairs", "singles"):
        if cases[family] != expected["cases"][family]:
            raise AssertionError(f"Independent raw reconstruction disagrees for {family}.")
    panels, clock_changes = audited_panels(cases)
    if reports["clock_changes"] != clock_changes:
        raise AssertionError("Clock-sensitive classification counts disagree.")
    for name, panel in panels.items():
        compare(recount(pair_rows(panel), 2), reports["paired"][name], name)
    rows = list(pair_rows(panels["0"]))
    for key, dyad in panels["0"].items():
        if recount(pair_rows({key: dyad}), 2)["raw"] != reports["dyads"][key]["score"]:
            raise AssertionError(f"Dyad coverage mismatch: {key}")
    compare(recount((r for r in rows if not r[0][1].endswith("/4405841/4405963")), 2),
            reports["paired"]["omit_suspect"], "omit_suspect")
    if "omit_largest_block" in reports["paired"]:
        blocks = recount(rows, 2)["blocks"]
        largest = min(blocks, key=lambda key: (-blocks[key][1], key[1], key[0]))
        compare(recount((r for r in rows if (r[0][0], r[0][2]) != largest), 2),
                reports["paired"]["omit_largest_block"], "omit_largest_block")
    for group in ("march", "april"):
        compare(recount((r for r in rows if r[0][0] == group), 2), reports["paired"][group], group)
    calibration = list(single_rows(cases["singles"]))
    summary = recount(calibration, 1)
    compare(summary, reports["calibration"]["all"], "calibration")
    for group, tags in DEPLOYMENTS.items():
        compare(recount((r for r in calibration if r[0][0] == group), 1),
                reports["calibration"][group], group)
        for tag in tags:
            compare(recount((r for r in calibration if r[0][1] == tag), 1),
                    reports["calibration"][tag], tag)
    if summary["supported_by_unit"]:
        weights = summary["supported_by_unit"]
        dominant = min(weights, key=lambda tag: (-weights[tag], int(tag)))
        compare(recount((r for r in calibration if r[0][1] != dominant), 1),
                reports["calibration"]["omit_largest_tag"], "omit_largest_tag")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("ledger", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.ledger and args.cases:
        parser.error("Choose either the positional ledger or --cases.")
    case_file = args.cases or args.ledger
    if not case_file:
        parser.error("Supply the score.py private ledger.")
    expected = json.loads(case_file.read_text(encoding="utf-8"))
    traces, fixes, devices, diagnostics, reject = inputs(args.input_dir)
    if expected["report"]["pressure_checks"] != diagnostics or expected["report"]["gps_checks"] != reject:
        raise AssertionError("Input screening counts disagree.")
    cases = reconstruct(traces, fixes, devices)
    confirmation(cases, expected)
    print(json.dumps({"verified": True,
                      "single_landmarks": sum(map(len, cases["singles"].values())),
                      "pair_landmarks_by_clock": {clock: sum(map(len, dyads.values()))
                                                  for clock, dyads in cases["pairs"].items()}}))


if __name__ == "__main__":
    main()
