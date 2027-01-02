"""Recount eligibility and independently calculate each endpoint comparison."""

from collections import Counter
import csv
from fractions import Fraction
import hashlib
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import settings as cfg
import score
import s06


def read_inputs(csv_path, folder):
    with csv_path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != cfg.S19A:
            raise ValueError("S19A digest mismatch")
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        columns = {name: i for i, name in enumerate(next(reader))}
        supplied = list(enumerate(reader, 2))

    records = {}
    for tag, digest in cfg.DIGESTS.items():
        path = folder / f"{tag}prh10.mat"
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"S06 digest mismatch for {tag}")
        raw = loadmat(str(path), variable_names=["p", "fs"])
        fixed = s06.fix(raw, tag, repair=("faults", "end", "compass"), blame="acc")
        depth = fixed["p"].reshape(-1)
        rate = fixed["fs"].item()
        # A prefix count permits constant-time coverage checks without window slicing.
        invalid_prefix = np.concatenate(([0], np.cumsum(~np.isfinite(depth))))
        records[tag] = depth, rate, invalid_prefix
    return supplied, columns, records


def float_or_nan(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return math.nan


def candidate_rows(supplied, columns):
    out = []
    masked = 0
    for loc, row in supplied:
        tag = cfg.csv_tag.get(row[columns["Tag"]])
        if not tag:
            continue
        masked += loc in cfg.FLAGS
        if float_or_nan(row[columns["Focal"]]) != 1.0:
            continue
        click_count = float_or_nan(row[columns["nClicks"]])
        if click_count not in range(2, 42):
            continue
        gaps = tuple(float_or_nan(row[columns[f"ICI{i}"]]) for i in range(1, int(click_count)))
        if any(not math.isfinite(gap) or gap <= 0 for gap in gaps):
            continue
        start = float_or_nan(row[columns["TsTo"]])
        duration = float_or_nan(row[columns["Duration"]])
        if not (duration > 0 and math.isfinite(duration)):
            duration = sum(gaps)
        end = start + duration
        if math.isfinite(start) and math.isfinite(end) and start < end:
            out.append((tag, loc, start, end, gaps))
    return out, masked


def track_window(rec, tag, decision):
    trace, rate, invalid_prefix = rec
    earliest, latest = decision - 90, decision + 60
    on, off = cfg.WEAR[tag]
    if not (max(0, on) <= earliest and latest < off and latest * rate <= len(trace) - 1):
        return None
    lo, hi = np.rint(np.array([earliest, latest]) * rate).astype(int)
    if invalid_prefix[hi + 1] != invalid_prefix[lo]:
        return None
    indices = np.rint((decision + np.array([-60, 0, 60])) * rate).astype(int)
    return trace[indices]


def clips_to_none(candidates, records, masked, timing):
    eligible = {}
    gates = {}
    contour_matches = 0
    for day, a, b, central, width in cfg.PAIRS:
        shift = central + timing * width
        dates_gates = gates[day] = Counter()
        a_rows = [row for row in candidates if row[0] == a]
        b_rows = [row for row in candidates if row[0] == b]
        conflicts = set()
        for (_, a_id, a_start, _, a_gaps) in a_rows:
            for (_, b_id, b_start, _, b_gaps) in b_rows:
                if len(a_gaps) != len(b_gaps):
                    continue
                if max(abs(Fraction(str(x)) - Fraction(str(y)))
                       for x, y in zip(a_gaps, b_gaps)) <= Fraction(1, 500):
                    contour_matches += 1
                    start_difference = Fraction(str(a_start)) - Fraction(str(b_start))
                    if abs(start_difference - Fraction(str(shift))) <= 2:
                        conflicts.update((a_id, b_id))
        for caller, row, start, end, _ in a_rows + b_rows:
            dates_gates["listed"] += 1
            if masked and row in cfg.FLAGS:
                continue
            dates_gates["unmasked"] += 1
            if row in conflicts:
                continue
            dates_gates["no_conflict"] += 1
            other = b if caller == a else a
            delta = -shift if caller == a else shift
            mapped_start, mapped_end = start + delta, end + delta
            trace, rate, _ = records[other]
            if mapped_start < 0 or mapped_end * rate > len(trace) - 1:
                continue
            dates_gates["mapped"] += 1
            c = track_window(records[caller], caller, end)
            r = track_window(records[other], other, mapped_end)
            if c is None or r is None:
                continue
            dates_gates["window"] += 1
            if c[1] < 5 or r[1] < 5:
                continue
            dates_gates["deep"] += 1
            if abs(c[1] - r[1]) < 10:
                continue
            dates_gates["gap"] += 1
            eligible[(day, row)] = np.stack((c, r))
    return gates, eligible, contour_matches


def gap_table(depths, clip):
    previous, current, endpoint = depths.T
    continuation = current + (current - previous)
    if clip:
        continuation = np.maximum(continuation, 0)
    endpoints = np.stack((continuation, endpoint), axis=1)
    old_gap = abs(current[0] - current[1])
    distances = np.abs(endpoints[0, :, None] - endpoints[1, None, :])
    # A row change replaces the candidate caller endpoint. A column change
    # replaces the other wearer's endpoint. Compute changes of distances directly.
    shares = (-np.diff(distances, axis=0).mean(), -np.diff(distances, axis=1).mean())
    closure = (old_gap - distances).T.ravel()
    prior = abs(previous[0] - previous[1]) - old_gap
    is_crossing = bool(np.sign(current[0] - current[1]) == -np.sign(endpoint[0] - endpoint[1])
                       and endpoint[0] != endpoint[1])
    return (*closure, *shares, prior, is_crossing)


def independent_class(values):
    if values[3] < 10:
        return "below"
    table = {
        (True, True): "both_and_caller",
        (True, False): "continuation_only",
        (False, True): "caller_only",
    }
    return table.get((values[0] >= 10, values[1] >= 10),
                     "other_suffices" if values[2] >= 10 else "joint_required")


def require_equal(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"Mismatch in {label}")


def check_duplicate_boundary():
    _, a, b, a_minus_b, _ = cfg.PAIRS[0]
    record = score.Record(np.zeros(2), 10.0)
    records = {tag: record for tag in cfg.WEAR}
    trace = np.zeros(2)
    counted_records = {tag: (trace, 10.0, np.zeros(3)) for tag in cfg.WEAR}
    for start_a, want in [(13000.01, 0), (13000.010001, 2)]:
        start_b = 100.01
        # The old directional checks disagreed at the inclusive boundary.
        if want == 0:
            old_veto_a = abs(start_b - (start_a - a_minus_b)) <= 2.0
            old_veto_b = abs(start_a - (start_b + a_minus_b)) <= 2.0
            require_equal((old_veto_a, old_veto_b), (False, True), "old asymmetric veto")
        codas = {tag: [] for tag in cfg.WEAR}
        candidates = []
        for tag, row, start in [(a, 2, start_a), (b, 3, start_b)]:
            codas[tag].append(score.Coda(row, start, start + 0.2, (0.2,)))
            candidates.append((tag, row, start, start + 0.2, (0.2,)))
        scorer, _ = score.screens(codas, records, 0)
        checker, _, _ = clips_to_none(candidates, counted_records, True, 0)
        date = cfg.PAIRS[0][0]
        require_equal(scorer[date]["no_conflict"], want, "scorer duplicate boundary")
        require_equal(checker[date]["no_conflict"], want, "checker duplicate boundary")


def check_ici_boundary():
    date, a, b, _, _ = cfg.PAIRS[0]
    trace = np.zeros(2)
    records = {tag: score.Record(trace, 10.0) for tag in cfg.WEAR}
    counted_records = {tag: (trace, 10.0, np.zeros(3)) for tag in cfg.WEAR}
    for a_ici, b_ici, expected in (
        (0.2, 0.202, 0), (0.202, 0.2, 0), (0.2, 0.2, 0),
        (0.2, 0.201999, 0), (0.201999, 0.2, 0),
        (0.2, 0.202001, 2), (0.202001, 0.2, 2),
    ):
        codas = {tag: [] for tag in cfg.WEAR}
        candidates = []
        for tag, row, start, ici in [(a, 2, 12998.0, a_ici), (b, 3, 100.0, b_ici)]:
            codas[tag].append(score.Coda(row, start, start + ici, (ici,)))
            candidates.append((tag, row, start, start + ici, (ici,)))
        scorer, _ = score.screens(codas, records, 0)
        checker, _, _ = clips_to_none(candidates, counted_records, True, 0)
        require_equal(scorer[date]["no_conflict"], expected, "scorer ICI boundary")
        require_equal(checker[date]["no_conflict"], expected, "checker ICI boundary")


def check_synthetic():
    check_duplicate_boundary()
    check_ici_boundary()
    crossing = np.array([[19, 20, 6], [4, 5, 18]], dtype=float)
    expected = (0.0, 15.0, 12.0, 3.0, 3.0, 0.0, 0.0, True)
    require_equal(gap_table(crossing, True), expected, "synthetic matrix calculation")
    require_equal(score.components(19, 20, 6, 4, 5, 18, True), expected, "synthetic scoring")
    bottom = np.array([[30, 20, 16], [25, 5, 1]], dtype=float)
    require_equal(gap_table(bottom, True)[0], 5.0, "clipped continuation")
    require_equal(gap_table(bottom, False)[0], -10.0, "unclipped continuation")


def check(csv_path, folder):
    check_synthetic()
    score_counts, score_unmasked, score_dups, score_flags, score_values = score.run(csv_path, folder)
    rows, cols, records = read_inputs(csv_path, folder)
    candidates, flagged = candidate_rows(rows, cols)
    require_equal(flagged, score_flags, "flagged row count")

    compared = 0
    for shift in (0, -1, 1):
        tallies, eligible, dups = clips_to_none(candidates, records, True, shift)
        require_equal(tallies, score_counts[shift], "all strict gates")
        require_equal(dups, score_dups, "cross-tag coda contour matches")
        variants = (0, "unclipped") if shift == 0 else (shift,)
        for variant in variants:
            by_cue = score_values[variant]
            require_equal(set(eligible), set(by_cue), "same eligible windows")
            for key, trace in eligible.items():
                separate = gap_table(trace, clip=variant != "unclipped")
                original = by_cue[key]
                if not np.allclose(separate[:7], original[:7], rtol=0, atol=1e-9):
                    raise AssertionError("Endpoint comparisons differ")
                require_equal(separate[7], original[7], "depth crossing")
                require_equal(independent_class(separate), score.class_of(original), "category")
                compared += 1
    unmasked, _, _ = clips_to_none(candidates, records, False, 0)
    require_equal(unmasked, score_unmasked, "unmasked screen-only gates")
    print(f"Independent recount agrees on all gates and {compared} endpoint comparisons.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: check.py RETAG_CSV S06_DIR")
    check(Path(sys.argv[1]), Path(sys.argv[2]))
