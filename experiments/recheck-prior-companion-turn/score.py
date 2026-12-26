"""Frozen signed-turn comparison. Run from the repository root."""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import subprocess
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import s06

PIN = "cc40391037d70d749363df322d04c7b249490ee9"
DAYS = {
    "2015-03-02": {"061a": 0, "061b": 4986, "061c": 8818},
    "2015-03-31": {"090c": 0, "090a": -4789, "090b": -3340},
}
DIGESTS = {
    "061a": "bab1873b7679ae30a1693cae9baa18fa00ce1b7078c7308b2c9b7c402bc7741d",
    "061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "090c": "a28ceb5e6a74977a6224539609979a07b6601ec4ddf6204dbc74b00ec0311da0",
}
CLOCKS = tuple(itertools.product((-5, 0, 5), repeat=2))
NOMINAL = (0, 0)
BLOCKS = {
    "old_target": (-240, -120), "new_target": (-120, 0),
    "old_donor": (-250, -130), "new_donor": (-130, -10),
    "outcome": (0, 120), "old_mirror": (130, 250), "new_mirror": (250, 370),
}
PRIOR = ("old_target", "new_target", "old_donor", "new_donor")
MIRROR = ("old_mirror", "new_mirror")
FRAME_COLUMNS = [f"{axis}_{coordinate}" for axis in ("forward", "right", "up")
                 for coordinate in "xyz"]


@dataclass
class Tag:
    depth: np.ndarray
    angles: dict
    edges: tuple


@dataclass
class Run:
    cases: dict
    coverage: dict
    status: dict


def stay_table():
    content = subprocess.check_output(
        ["git", "show", f"{PIN}:experiments/nose-axis/stays.csv"], cwd=ROOT, text=True
    )
    table = {tag: [] for tag in DIGESTS}
    for row in csv.DictReader(content.splitlines()):
        tag = row["tag"].removeprefix("sw15_")
        if tag in table and (row["drifts"] == "1" or float(row["off"]) >= 20):
            rotation = np.array([float(row[column]) for column in FRAME_COLUMNS]).reshape(3, 3)
            table[tag].append((int(row["from_s"]), int(row["to_s"]), rotation))
    return table


def corrected_angles(accel, magnetic):
    """T-1613 inclination and compass formula used by the T-2647 frame repair."""
    pitch = np.arcsin(np.clip(accel[:, 0] / np.linalg.norm(accel, axis=1), -1, 1))
    roll = np.arctan2(accel[:, 1], accel[:, 2])
    horizontal_side = magnetic[:, 1] * np.cos(roll) - magnetic[:, 2] * np.sin(roll)
    horizontal_forward = (
        magnetic[:, 0] * np.cos(pitch)
        - (magnetic[:, 1] * np.sin(roll) + magnetic[:, 2] * np.cos(roll)) * np.sin(pitch)
    )
    return pitch, np.arctan2(-horizontal_side, horizontal_forward)


def load_records(folder):
    stays = stay_table()
    records = {}
    for tag, expected in DIGESTS.items():
        path = folder / f"sw15_{tag}prh10.mat"
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"{path.name}: SHA-256 mismatch")
        data = s06.loadmat(str(path), repair=("faults", "end"),
                           variable_names=("p", "head", "pitch", "A", "M", "fs"))
        rate = float(data["fs"].item())
        depth, pitch, head = [np.asarray(data[name], dtype=float).ravel()
                              for name in ("p", "pitch", "head")]
        if (rate != 10 or len(pitch) != len(depth) or len(head) != len(depth)
                or data["A"].shape != (len(depth), 3) or data["M"].shape != (len(depth), 3)):
            raise ValueError(f"{path.name}: unexpected sample rate or shape")
        fixed_pitch, fixed_head = pitch.copy(), head.copy()
        for begin, end, rotation in stays[tag]:
            section = slice(10 * begin, 10 * end)
            fixed_pitch[section], fixed_head[section] = corrected_angles(
                data["A"][section] @ rotation.T, data["M"][section] @ rotation.T
            )
        edges = tuple(sorted({edge for start, end, _ in stays[tag] for edge in (start, end)}))
        records[tag] = Tag(depth, {"raw": (pitch, head), "repaired": (fixed_pitch, fixed_head)}, edges)
    return records


def wrap(degrees):
    return (degrees + 180) % 360 - 180


def qual(record, clock, t, first, last, mode):
    begin, end = t + first - clock, t + last - clock
    if begin < 0 or 10 * end > len(record.depth):
        return "record_edge"
    if any(begin < edge < end for edge in record.edges):
        return "frame_edge"
    s = slice(10 * begin, 10 * end)
    p, h = record.angles[mode]
    if not all(np.isfinite(v[s]).all() for v in (record.depth, p, h)):
        return "nonfinite"
    if (record.depth[s] <= 100).any():
        return "shallow"
    return "ok"


def headings(record, clock, t, names, mode):
    p, h = record.angles[mode]
    out = {}
    for name in names:
        first, last = BLOCKS[name]
        s = slice(10 * (t + first - clock), 10 * (t + last - clock))
        vector = np.mean(np.cos(p[s]) * np.exp(1j * h[s]))
        if abs(vector) < 0.20:
            return None
        out[name] = float(np.angle(vector, deg=True))
    return out


def predictions(donor, target, third):
    prior = wrap(target["new_target"] - target["old_target"])
    older_pair = wrap(donor["old_donor"] - target["old_target"])
    past = wrap(donor["new_donor"] - donor["old_donor"])
    response = wrap(target["outcome"] - target["new_target"])
    baseline = 0.5 * prior + 0.25 * older_pair
    forecasts = {"zero": 0.0, "own": 0.5 * prior, "baseline": baseline,
                 "past": baseline + 0.5 * past}
    mirror = None
    if "new_mirror" in donor:
        mirror = wrap(donor["new_mirror"] - donor["old_mirror"])
        forecasts["mirror"] = baseline + 0.5 * mirror
    if third is not None:
        common = wrap(third["new_donor"] - third["old_donor"])
        common_baseline = baseline + 0.5 * common
        forecasts.update(common=common_baseline,
                         common_past=common_baseline + 0.5 * wrap(past - common))
        if mirror is not None:
            forecasts["common_mirror"] = common_baseline + 0.5 * wrap(mirror - common)
    errors = {method: abs(wrap(wrap(estimate) - response)) for method, estimate in forecasts.items()}
    return {"past_turn": past, "own_turn": prior, "response": response, "errors": errors}


def assess(records, start, t, pair, third, mode):
    coverage = {"outcome": False, "matched": False, "trio": False}
    prior = {}
    for tag in pair:
        signal = records[tag]
        reason = qual(signal, start[tag], t, -250, 0, mode)
        if reason != "ok":
            return f"issue_{reason}", coverage, prior
        prior[tag] = headings(signal, start[tag], t, PRIOR, mode)
        if prior[tag] is None:
            return "issue_resultant", coverage, prior
    for tag in pair:
        signal = records[tag]
        reason = qual(signal, start[tag], t, -250, 120, mode)
        if reason != "ok":
            return f"outcome_{reason}", coverage, prior
        sample = headings(signal, start[tag], t, ["outcome"], mode)
        if sample is None:
            return "outcome_resultant", coverage, prior
        prior[tag].update(sample)
    coverage["outcome"] = True
    mirrors = {}
    for tag in pair:
        signal = records[tag]
        reason = qual(signal, start[tag], t, -250, 370, mode)
        if reason != "ok":
            return f"mirror_{reason}", coverage, prior
        mirrors[tag] = headings(signal, start[tag], t, MIRROR, mode)
        if mirrors[tag] is None:
            return "mirror_resultant", coverage, prior
    for tag in pair:
        prior[tag].update(mirrors[tag])
    coverage["matched"] = True
    signal = records[third]
    reason = qual(signal, start[third], t, -250, 0, mode)
    if reason != "ok":
        return f"third_{reason}", coverage, prior
    prior[third] = headings(signal, start[third], t, ("old_donor", "new_donor"), mode)
    if prior[third] is None:
        return "third_resultant", coverage, prior
    coverage["trio"] = True
    return "trio_eligible", coverage, prior


def run(records, mode="raw", clock=NOMINAL):
    cases, status = {}, {}
    coverage_by_pair = {}
    for day, offsets in DAYS.items():
        focal, first, second = offsets
        start = {focal: 0, first: offsets[first] + clock[0], second: offsets[second] + clock[1]}
        for neighbour, third in ((first, second), (second, first)):
            pair = (focal, neighbour)
            counted = Counter()
            coverage_by_pair[(day, neighbour)] = counted
            for t in range(250, (len(records[focal].depth) + 9) // 10, 620):
                reason, eligible, values = assess(records, start, t, pair, third, mode)
                counted[reason] += 1
                status[(day, t, neighbour)] = reason
                if not eligible["outcome"]:
                    continue
                for a, b in (pair, pair[::-1]):
                    cases[(day, t, a, b)] = predictions(
                        values[a], values[b], values[third] if eligible["trio"] else None
                    )
    return Run(cases, coverage_by_pair, status)


def average(numbers):
    return math.fsum(numbers) / len(numbers)


def contrasts(errors, group):
    if not errors:
        return {"count": 0, "gain_over_baseline": None, "gain_over_mirror": None}
    methods = ("common", "common_past", "common_mirror") if group == "trio" else (
        "baseline", "past", "mirror"
    )
    baseline, prior, mirror = methods
    means = {method: average([r[method] for r in errors]) for method in errors[0]}
    return {"count": len(errors), "losses_deg": means,
            "gain_over_baseline": means[baseline] - means[prior],
            "gain_over_mirror": means[mirror] - means[prior] if mirror in means else None}


def eligible_keys(result, group):
    method = {"matched": "mirror", "trio": "common_mirror", "outcome": "past"}[group]
    return {key for key, row in result.cases.items() if method in row["errors"]}


def summarize(result, group="matched", subset=None):
    keys = eligible_keys(result, group)
    if subset is not None:
        keys &= subset
    by_day = {}
    for day, offsets in DAYS.items():
        focal, first, second = offsets
        directions = ((focal, first), (first, focal), (focal, second), (second, focal))
        table = {}
        for a, b in directions:
            observations = [result.cases[key]["errors"] for key in sorted(keys)
                            if key[0] == day and key[2:] == (a, b)]
            if group != "trio":
                methods = ("zero", "own", "baseline", "past", "mirror")
                if group == "outcome":
                    methods = methods[:-1]
                observations = [{m: row[m] for m in methods} for row in observations]
            table[f"{a}->{b}"] = contrasts(observations, group)
        have_all = all(row["count"] for row in table.values())
        combined = {}
        if have_all:
            for key in ("gain_over_baseline", "gain_over_mirror"):
                combined[key] = (None if group == "outcome" and key == "gain_over_mirror"
                                 else average([row[key] for row in table.values()]))
            combined["losses_deg"] = {
                method: average([row["losses_deg"][method] for row in table.values()])
                for method in next(iter(table.values()))["losses_deg"]
            }
        by_day[day] = {"directed": table, "count": sum(row["count"] for row in table.values()),
                       "equal_direction": combined or None,
                       "supported": all(row["count"] >= 2 for row in table.values())}
    supported = all(day["supported"] for day in by_day.values())
    combined = None
    if all(day["equal_direction"] is not None for day in by_day.values()):
        rows = [day["equal_direction"] for day in by_day.values()]
        combined = {
            key: average([row[key] for row in rows]) if rows[0][key] is not None else None
            for key in ("gain_over_baseline", "gain_over_mirror")
        }
        combined["losses_deg"] = {
            method: average([row["losses_deg"][method] for row in rows])
            for method in rows[0]["losses_deg"]
        }
    return {"dates": by_day, "equal_date": combined, "supported": supported}


def runs_above(depth):
    active = np.isfinite(depth) & (depth > 100)
    transitions = np.flatnonzero(np.diff(np.r_[False, active, False]))
    return [(int(first), int(last)) for first, last in transitions.reshape(-1, 2)]


def removed_061_minutes(records):
    a, b = records["061a"], records["061b"]
    origin = 4986
    count = min(len(a.depth) - 10 * origin, len(b.depth)) // 600
    s = slice(10 * origin, 10 * origin + 600 * count)
    pitch, head = a.angles["raw"]
    means = a.depth[s].reshape(count, 60, 10).mean(axis=2)
    heading = (np.cos(pitch[s]) * np.exp(1j * head[s])).reshape(count, 600).mean(axis=1)
    deep = np.isfinite(heading) & (means.min(axis=1) > 100)
    parts = np.flatnonzero(np.diff(np.r_[False, deep, False])).reshape(-1, 2)
    return [(origin + 60 * int(i), origin + 60 * int(j)) for i, j in parts[1:3]]


def exclude_time(keys, day, windows):
    return {key for key in keys if key[0] != day or all(
        key[1] + 370 <= first or last <= key[1] - 250 for first, last in windows
    )}


def directional(day):
    row = day["equal_direction"]
    if not day["supported"]:
        return "unsupported"
    return "positive" if min(row["gain_over_baseline"], row["gain_over_mirror"]) > 0 else "fails"


def public_result(records, raw, repaired, clock_runs):
    keys = eligible_keys(raw, "matched")
    complete = keys & eligible_keys(repaired, "matched")
    clock_common = set.intersection(*(eligible_keys(r, "matched") for r in clock_runs.values()))
    main = summarize(raw)
    trio = summarize(raw, "trio")
    reduced = summarize(raw, subset=exclude_time(keys, "2015-03-02", removed_061_minutes(records)))
    bouts = {}
    for day, offsets in DAYS.items():
        focal = next(iter(offsets))
        impacted = {
            (first, last) for first, last in runs_above(records[focal].depth)
            if any(d == day and 10 * (t - 250) >= first and 10 * (t + 370) <= last
                   for d, t, _, _ in keys)
        }
        bouts[day] = [summarize(raw, subset=exclude_time(keys, day, [(first / 10, last / 10)]))
                      ["dates"][day] for first, last in sorted(impacted)]
    clock = {str(shift): summarize(run_result, subset=clock_common)
             for shift, run_result in clock_runs.items()}
    frame_raw = summarize(raw, subset=complete)
    frame_repaired = summarize(repaired, subset=complete)
    gates = {name: {day: directional(entry) for day, entry in table["dates"].items()}
             for name, table in {
                 "primary": main, "trio": trio, "frame_raw": frame_raw,
                 "frame_repaired": frame_repaired, **{f"clock_{k}": v for k, v in clock.items()},
             }.items()}
    gates["remove_061_dives"] = {"2015-03-02": directional(reduced["dates"]["2015-03-02"])}
    gates["leave_out_bout"] = {
        f"{day}_{number}": directional(entry)
        for day, entries in bouts.items() for number, entry in enumerate(entries, 1)
    }
    verdict = ("directional_signature" if all(
        state == "positive" for panel, dates in gates.items() for state in dates.values()
        if (panel != "leave_out_bout" or state != "unsupported")
    ) else "directional_signature_not_established")
    return {"primary": main, "outcome_covered": summarize(raw, "outcome"), "trio": trio,
            "coverage": {f"{day}/{partner}": dict(values)
                         for (day, partner), values in raw.coverage.items()},
            "clock_common": clock, "frame_raw": frame_raw, "frame_repaired": frame_repaired,
            "remove_061_dives": reduced, "leave_out_bout": bouts, "gates": gates,
            "verdict": verdict}


def misses(result):
    for (day, t, a, b), row in sorted(result.cases.items()):
        errors = row["errors"]
        lost = [key for key in ("baseline", "mirror") if key in errors and errors["past"] >= errors[key]]
        if lost:
            yield {"date": day, "common_t": t, "donor": a, "target": b,
                   "lost_or_tied": lost, **row}



def stored_summary(report):
    """Keep full direction tables for the three principal panels only."""
    def compact_date(row):
        return {k: v for k, v in row.items() if k != "directed"}

    def compact_panel(panel):
        return {**panel, "dates": {d: compact_date(r) for d, r in panel["dates"].items()}}

    small = dict(report)
    for name in ("frame_raw", "frame_repaired", "remove_061_dives"):
        small[name] = compact_panel(report[name])
    small["clock_common"] = {shift: compact_panel(panel)
                             for shift, panel in report["clock_common"].items()}
    small["leave_out_bout"] = {day: [compact_date(row) for row in rows]
                              for day, rows in report["leave_out_bout"].items()}
    return small

def write_json(path, obj):
    encoded = json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if path is None:
        print(encoded, end="")
    else:
        path.write_text(encoded, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--misses", type=Path, help="optional private counterexample and coverage locators")
    args = parser.parse_args()
    records = load_records(args.input)
    raw, repaired = run(records), run(records, "repaired")
    clock = {shift: raw if shift == NOMINAL else run(records, clock=shift) for shift in CLOCKS}
    write_json(args.output, stored_summary(public_result(records, raw, repaired, clock)))
    if args.misses is not None:
        if args.misses.resolve().is_relative_to(ROOT):
            raise ValueError("write record-time locators outside the worktree")
        write_json(args.misses, {"misses": list(misses(raw)),
                                 "coverage": [{"date": day, "t": t, "partner": tag, "status": reason}
                                              for (day, t, tag), reason in sorted(raw.status.items())]})


if __name__ == "__main__":
    main()
