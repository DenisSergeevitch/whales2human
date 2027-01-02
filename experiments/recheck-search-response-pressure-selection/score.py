"""Score how excluding future acoustic windows changes fixed pressure forecasts."""
import argparse
from collections import Counter, defaultdict
from copy import copy
import csv
import json
import os
from pathlib import Path
from runpy import run_path

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"
import numpy as np


REFERENCE = Path(__file__).resolve().parents[1]
NS = 1_000_000_000
EXPECTED_PRESSURE = (394, 418, 520, 571)


class ReferenceArrays:
    """Supply 64-bit default integer arrays to the historical T-472 replay."""
    def __getattr__(self, attribute):
        return getattr(np, attribute)

    def array(self, values):
        result = np.array(values)
        if result.dtype.kind == "i" and result.dtype.itemsize < 8:
            return result.astype(np.int64)
        return result


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bounds(points, low, high):
    start, stop = points[:, 0].searchsorted([low, high])
    return points[start:stop]


def eligible(points, survive):
    gaps = np.diff(points[:, 0])
    supported = (gaps >= .25) & (gaps <= 2.50)
    return bool(survive.sum() >= 8 and np.isfinite(points[survive, 1]).all()
                and (supported & survive[:-1] & survive[1:]).sum() >= 6)


def all_marks(points):
    return np.ones(len(points), dtype=bool)


def separated(stamps, opponents):
    limit = 150_000_000
    index = opponents.searchsorted(stamps)
    ends = np.r_[-2**62, opponents, 2**62]
    return (stamps - ends[index] > limit) & (ends[index + 1] - stamps > limit)


def flags(a, b, start, length):
    # Use integer nanoseconds for the inclusive coincidence test and rotations.
    at, bt = [np.rint((points[:, 0] - start) * NS).astype(np.int64)
              for points in (a, b)]
    duration = round(length * NS)
    raw_b = eligible(b, all_marks(b))
    raw_a = eligible(a, all_marks(a))
    masked_a = eligible(a, separated(at, bt))
    masked_b = eligible(b, separated(bt, at))
    rotated_b = [eligible(b, separated(bt, np.sort((at + k * duration // 4) % duration)))
                 for k in (1, 2, 3)]
    return [raw_b, masked_b, raw_a, masked_a, *rotated_b]


def status(entry):
    raw_b, masked_b, raw_a, masked_a, *rotated = entry["flags"]
    a_gate = raw_a and masked_a
    return [True, raw_b, raw_b and masked_b, raw_b and masked_b and a_gate,
            raw_b and a_gate, *(raw_b and x for x in rotated),
            *(raw_b and a_gate and x for x in rotated)]


def support(points):
    gaps = np.diff(points[:, 0])
    return [len(points), int(((gaps >= .25) & (gaps <= 2.50)).sum())]


def control_check():
    time = 2 + np.arange(12) * .7
    points = np.column_stack((time, np.full(len(time), 300.)))
    result = flags(points, points, 0., 20.)
    require(result[0] and not result[1] and result[5], "Planted phase control failed")


def check_pressure_prefix(source, instruments, release, rows):
    modified = []
    for instrument in instruments:
        clone = copy(instrument)
        n = instrument.time.searchsorted(release * NS)
        clone.time = np.r_[instrument.time[:n], release * NS]
        clone.row = np.r_[instrument.row[:n], -1]
        gaps = np.diff(clone.time)
        regular = (gaps >= NS // 5) & (gaps <= 3 * NS // 2)
        clone.ends = clone.time[1:][regular]
        clone.gaps = gaps[regular]
        modified.append(clone)
    veto = source["shared"](*(item.time for item in modified))
    revised = [r for r in source["trials"](rows[0][0], modified, veto, report=False)
               if r[2] == release]
    require(len(revised) == len(rows), "Replacing the future changed pressure release eligibility")
    for a, b in zip(rows, revised, strict=True):
        require(a[:5] == b[:5] and a[6] == b[6] and np.array_equal(a[5], b[5]),
                "Replacing the future changed a pressure forecast input")


def pressure_cases(root, reference):
    t472 = run_path(str(reference / "search_braking.py"))
    t472["trials"].__globals__["np"] = ReferenceArrays()
    pairs = t472["DEV"]
    samples = t472["read"](root, pairs)
    fault_windows = defaultdict(list)
    with (reference / "pressure-faults/faults.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            fault_windows[row["tag"]].append((float(row["start_s"]), float(row["end_s"])))
    with (reference / "behaviour-labels/deployments.csv").open(newline="") as file:
        attachments = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
                       for r in csv.DictReader(file) if r["on_whale_s"] and r["off_whale_s"]}
    rows, manifest = [], []
    for index, (pair, shift) in enumerate(pairs.items()):
        instruments = [t472["Tag"](tag, samples[tag], offset, root)
                       for tag, offset in zip(t472["tags"](pair), (0, shift * 10**7))]
        x, y = instruments
        veto = t472["shared"](x.time, y.time)
        cases = t472["trials"](pair, instruments, veto)
        require(len(cases) == EXPECTED_PRESSURE[index], f"Published count differs for {pair}")
        release = cases[0][2]
        check_pressure_prefix(t472, instruments, release, [r for r in cases if r[2] == release])
        tracks = [np.column_stack((tag.time / NS, tag.z)) for tag in instruments]
        for _, listener, t, a_line, b_line, _, _ in cases:
            b = int(listener == y.name[-1])
            a = 1 - b
            future = [bounds(track, t, t + 20) for track in tracks]
            history_a = instruments[a].time
            count_a = int(history_a.searchsorted((t - 5) * NS, side="right")
                          - history_a.searchsorted((t - 25) * NS, side="right"))
            fault, wear = False, True
            for i, tag in enumerate(instruments):
                offset = tag.offset / NS
                low = t - 45.4 - offset
                high = t + (20 if i == b else -5) - offset
                fault |= any(low <= end and start <= high
                             for start, end in fault_windows[tag.name])
                if tag.name in attachments:
                    on, off = attachments[tag.name]
                    wear &= on <= low and high < off
            manifest.append({
                "group": pair, "series": f"{pair}:{listener}",
                "locator": [pair, listener, t, int(a_line), int(b_line)],
                "flags": flags(future[a], future[b], t, 20),
                "activity": count_a, "support": support(future[b]),
                "before_078c_break": pair != "15_078ac" or t + 20 - shift / 100 < 16346.25,
                "pressure_fault": fault, "within_documented_attachment": wear,
            })
        rows.extend(cases)
    x, outcomes, groups = t472["arrays"](rows)
    predictions = t472["forecast"](x, outcomes, groups)[:, -2:]
    error = (predictions - outcomes[:, None])**2
    expected = [35.546832, 35.580636]
    published = t472["weights"](groups) @ error
    np.testing.assert_allclose(published, expected, atol=1e-6, rtol=0)
    for entry, scores in zip(manifest, error, strict=True):
        entry["errors"] = scores.tolist()
    return manifest


def acoustic_cases(root, reference):
    grid = run_path(str(reference / "recheck-next-rhythm-availability/score.py"))
    records = grid["source"](root / "clall.txt")
    manifest = []
    for group, prefix, pair, shift in grid["PAIRS"]:
        left, right = (records[prefix + role] for role in pair)
        if prefix == "sw15_078":
            if pair == "ac":
                right = right[right[:, 0] < 16346.25]
            if pair == "cd":
                left = left[left[:, 0] > 16346.25]
        tracks = [left, right + [shift, 0]]
        clocks = [series[:, 0] for series in tracks]
        origin = max(clock[grid["has_space"](clock, other)][0]
                     for clock, other in (clocks, clocks[::-1]))
        for entry in grid["pair_rows"](*tracks, group, prefix + pair):
            _, key, reason, _, _, history, _, _, _ = entry
            k = int(key.split(" k=")[1])
            b = int(key.split(" k=")[0][-1] == pair[-1])
            a = 1 - b
            start = origin + 30 * (k + 1) + .15
            stop = origin + 30 * (k + 2)
            future = [bounds(track, start, stop) for track in tracks]
            labels = flags(future[a], future[b], start, 29.85)
            require(labels[0] == (reason == 0), "Availability differs from #3033")
            manifest.append({
                "group": group, "series": f"{prefix}{pair}:{pair[b]}",
                "locator": [prefix + pair, pair[b], k], "flags": labels,
                "activity": int(history[10]), "support": support(future[b]),
                "original_reason": reason,
            })
    require(len(manifest) == 7990, "Expected 7,990 acoustic releases")
    require(sum(r["flags"][0] for r in manifest) == 7802, "Expected 7,802 known acoustic targets")
    return manifest


def grouped(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[row[key]].append(row)
    return dict(result)


def counts(rows):
    return list(map(int, np.sum([status(r) for r in rows], axis=0)))


def pressure_scores(rows):
    """Column means across dates, keeping each date equally weighted."""
    by_group = []
    for cohort in grouped(rows, "group").values():
        membership = np.array([status(row) for row in cohort])
        errors = np.array([row["errors"] for row in cohort])
        by_group.append([errors[keep].mean(axis=0) if keep.any() else [np.nan, np.nan]
                         for keep in membership.T])
    mse = np.mean(by_group, axis=0)
    contrast = (mse[:, 0] - mse[:, 1]) * 100 / mse[0, 0]
    return {"counts": counts(rows), "errors": mse.tolist(),
            "inflation_pp": (contrast - contrast[0]).tolist()}


def activity_bins(rows):
    living = [row for row in rows if row["flags"][0]]
    table = defaultdict(Counter)
    for row in living:
        marks, gaps = row["support"]
        band = (int(marks >= 16) + int(marks >= 32), int(gaps >= 12) + int(gaps >= 24))
        group = table[(row["group"], *band, row["activity_quartile"])]
        group.update(total=1, masked=int(not row["flags"][1]))
    return [[*key, value["total"], value["masked"]] for key, value in sorted(table.items())]


def summarize(pressure, acoustic):
    for rows in (pressure, acoustic):
        for series in grouped(rows, "series").values():
            order = sorted(series, key=lambda r: (r["activity"], r["locator"][2]))
            for rank, row in enumerate(order):
                row["activity_quartile"] = 4 * rank // len(order)
    pressure_dates = grouped(pressure, "group")
    acoustic_dates = grouped(acoustic, "group")
    return {
        "columns": ["all", "raw_B", "screen_B", "both", "raw_B_and_A_gate",
                    "rot1_B", "rot2_B", "rot3_B", "rot1_with_A", "rot2_with_A", "rot3_with_A"],
        "pressure": pressure_scores(pressure),
        "pressure_dates": {d: pressure_scores(rows) for d, rows in pressure_dates.items()},
        "pressure_omissions": {d: pressure_scores([r for r in pressure if r["group"] != d])
                               for d in pressure_dates},
        "pressure_before_break": pressure_scores([r for r in pressure if r["before_078c_break"]]),
        "pressure_without_faults": pressure_scores([r for r in pressure if not r["pressure_fault"]]),
        "pressure_within_attachment": pressure_scores(
            [r for r in pressure if r["within_documented_attachment"]]),
        "pressure_exclusions": {
            "fault": sum(r["pressure_fault"] for r in pressure),
            "attachment": sum(not r["within_documented_attachment"] for r in pressure),
        },
        "pressure_activity": activity_bins(pressure),
        "acoustic": counts(acoustic),
        "acoustic_dates": {d: counts(rows) for d, rows in acoustic_dates.items()},
        "acoustic_omissions": {d: counts([r for r in acoustic if r["group"] != d])
                               for d in acoustic_dates},
        "acoustic_original_reasons": Counter(r["original_reason"] for r in acoustic),
        "acoustic_activity": activity_bins(acoustic),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--references", type=Path, default=REFERENCE)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    control_check()
    pressure = pressure_cases(args.inputs, args.references)
    acoustic = acoustic_cases(args.inputs, args.references)
    summary = summarize(pressure, acoustic)
    if args.cases:
        args.cases.write_text(json.dumps({"pressure": pressure, "acoustic": acoustic,
                                         "summary": summary}, allow_nan=False),
                              encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if not k.endswith("_activity")},
                     allow_nan=False))


if __name__ == "__main__":
    main()
