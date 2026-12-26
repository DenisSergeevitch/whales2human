"""Audit T-2911's retrospective and prefix-identifiable companion click cues."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import file_digest
import json
from pathlib import Path


DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
OFFSETS = {
    "sw14_106a": 0, "sw14_106b": 12898, "sw14_114a": 0, "sw14_114b": 4286,
    "sw14_119a": 0, "sw14_119b": 1870, "sw15_061b": 0, "sw15_061c": 3834,
    "sw15_078a": 0, "sw15_078b": 1224, "sw15_078c": 2467, "sw15_090a": 0,
    "sw15_090b": 1450, "sw15_091a": 0, "sw15_091b": 2011, "sw15_100a": 0,
    "sw15_100b": 2751, "sw18_140a": 0, "sw18_140b": 2093, "sw21_215a": 0,
    "sw21_215b": 13570, "pm10_222a": 0, "pm10_222b": 960, "pm10_228a": 0,
    "pm10_228b": 6600, "sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055,
}
CLOCK_SHIFTS = (-60, -1, 1, 60)


def read_runs(path):
    times = defaultdict(set)
    missing = Counter()
    with path.open("rb") as handle:
        digest = file_digest(handle, "sha256").hexdigest()
        if digest != DIGEST:
            raise ValueError(f"Unexpected input SHA-256: {digest}")
        handle.seek(0)
        if handle.readline().split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("Unexpected click table heading")
        tags = {f'"{tag}"'.encode(): tag for tag in OFFSETS}
        for line in handle:
            row, elapsed, raw_tag, depth = line.split()
            tag = tags.get(raw_tag)
            if tag is None:
                continue
            if b"NA" in (row, elapsed, depth):
                missing["missing_fields"] += 1
                continue
            stamp = Decimal(elapsed.decode("ascii"))
            if tag == "sw15_078c" and stamp >= 16316:
                missing["attachment_cutoff_marks"] += 1
                continue
            if stamp + OFFSETS[tag] in times[tag]:
                missing["repeated_timestamps"] += 1
            times[tag].add(stamp + OFFSETS[tag])
    all_runs = {}
    for tag, stamps in times.items():
        runs = []
        for stamp in sorted(stamps):
            if not runs or stamp - runs[-1][-1] >= 480:
                runs.append([])
            runs[-1].append(stamp)
        all_runs[tag] = runs
    return all_runs, missing


def eligible_runs(tag, runs):
    hunts = [run for run in runs if len(run) >= 302 and
             (not tag.startswith("sw02_254") or run[0] >= 55200)]
    omit = hunts[0] if hunts and hunts[0][0] - OFFSETS[tag] < 480 else None
    candidates = [run for i, run in enumerate(runs) if run is not omit
                  and (i or run[0] - OFFSETS[tag] >= 480)
                  and (not tag.startswith("sw02_254") or run[0] >= 55200)]
    return hunts, candidates


def flags(t, candidates, shifted=False):
    retrospective = any(len(run) >= 302 and 0 < t - run[0] <= 600 for run in candidates)
    prefix = any(0 < t - run[0] <= 600 and bisect_left(run, t) >= 302 for run in candidates)
    shifted_recency = shifted and any(len(run) >= 302 and 0 < t - run[301] <= 600
                                     for run in candidates)
    return retrospective, prefix, shifted_recency


def verify_prefix(t, candidates, expected):
    """Give the decision only marks before the cutoff, retaining run identity."""
    truncated = [run[:bisect_left(run, t)] for run in candidates if run[0] < t]
    if flags(t, truncated)[1] != expected:
        raise ValueError("Prefix decision changed after removing at/after-cutoff marks")


def stable_endpoint(t, bound, candidates, support):
    lo, hi = support
    breaks = {Decimal(-bound), Decimal(bound)}
    for edge in [lo, hi]:
        if abs(t - edge) <= bound:
            breaks.add(t - edge)
    for run in candidates:
        if len(run) >= 302:
            for edge in (run[0], run[0] + 600, run[301]):
                if abs(t - edge) <= bound:
                    breaks.add(t - edge)
    edges = sorted(breaks)
    probes = edges + [(a + b) / 2 for a, b in zip(edges, edges[1:])]
    outputs = set()
    for delta in probes:
        shifted_t = t - delta
        value = flags(shifted_t, candidates)[:2] if lo <= shifted_t <= hi else None
        outputs.add(value)
    return len(outputs) == 1 and None not in outputs


def comparison(records):
    """Each record is an endpoint and the full comparison grid, per flag."""
    n = len(records)
    hits = [sum(row[0][flag] for row in records) for flag in range(3)]
    expected = [sum(Fraction(sum(point[flag] for point in row), len(row))
                    for row in records) for flag in range(3)]
    excess = [(hit - null) * 100 / n for hit, null in zip(hits, expected)] if n else [0] * 3
    return {
        "rows": n, "landmarks": sum(map(len, records)), "hits": hits,
        "expected": [round(float(x), 9) for x in expected],
        "excess_per_100": [round(float(x), 9) for x in excess],
        "erosion_per_100": round(float(excess[0] - excess[1]), 9),
    }


def candidate_counts(seen, all_runs):
    counts = Counter({"qualified": 0, "short_with_next_mark": 0, "terminal_short": 0})
    for tag, first in seen:
        runs = all_runs[tag]
        i = next(i for i, run in enumerate(runs) if run[0] == first)
        if len(runs[i]) >= 302:
            counts["qualified"] += 1
        elif i + 1 < len(runs):
            counts["short_with_next_mark"] += 1
        else:
            counts["terminal_short"] += 1
    known = counts["qualified"] + counts["short_with_next_mark"]
    total = known + counts["terminal_short"]
    bad = counts["short_with_next_mark"]
    return dict(counts, classified_fraction=bad / known if known else None,
                lower=bad / total if total else None,
                upper=(bad + counts["terminal_short"]) / total if total else None)


def audit(all_runs, excluded):
    groups = defaultdict(dict)
    for tag, runs in all_runs.items():
        hunts, candidates = eligible_runs(tag, runs)
        if hunts:
            groups[tag[:-1]][tag] = hunts, candidates
        else:
            excluded["tags_without_hunts"] += 1
    excluded["missing_tags"] = len(set(OFFSETS) - all_runs.keys())
    dates = defaultdict(list)
    unique = defaultdict(dict)
    seen, endpoint_seen = set(), set()
    margins, clock_lost = Counter(), Counter()
    clock_scores = {delta: ([], []) for delta in CLOCK_SHIFTS}
    losses = []
    for date, animals in sorted(groups.items()):
        if len(animals) < 2:
            excluded["dates_without_two_eligible_tags"] += 1
            continue
        for focal, (focal_hunts, _) in sorted(animals.items()):
            for companion, (other_hunts, candidates) in sorted(animals.items()):
                if focal == companion:
                    continue
                lo, hi = other_hunts[0][0], other_hunts[-1][-1]
                for previous, current in zip(focal_hunts, focal_hunts[1:]):
                    end = current[0]
                    if end - previous[-1] < 1200:
                        excluded["short_stay_pairs"] += 1
                        continue
                    if not lo <= end <= hi:
                        excluded["end_outside_companion_span"] += 1
                        continue
                    last = max(lo, previous[-1] + 1200)
                    times = [end - 15 * k for k in range(int((end - last) // 15) + 1)]
                    nominal = [flags(t, candidates, shifted=True) for t in times]
                    dates[date].append(nominal)
                    united = unique[focal, end]
                    for t, value in zip(times, nominal):
                        verify_prefix(t, candidates, value[1])
                        prior = united.get(t, (False, False, False))
                        united[t] = tuple(a or b for a, b in zip(prior, value))
                        matches = [(companion, run[0]) for run in candidates
                                   if 0 < t - run[0] <= 600]
                        seen.update(matches)
                        if t == end:
                            endpoint_seen.update(matches)
                    retrospective, prefix, shifted = nominal[0]
                    if shifted and not prefix:
                        margins["shifted_new_vs_prefix"] += 1
                    if shifted and not retrospective:
                        margins["shifted_new_vs_retrospective"] += 1
                    if retrospective:
                        confirmations = [run[301] for run in candidates
                                         if len(run) >= 302 and 0 < end - run[0] <= 600]
                        lead = end - min(confirmations)
                        bucket = "nonpositive" if lead <= 0 else "1_to_60" if lead <= 60 else (
                            "60_to_300" if lead <= 300 else "above_300")
                        margins[bucket] += 1
                        if any(stamp == end for stamp in confirmations):
                            margins["exact_confirmation_ties"] += 1
                        if not prefix:
                            losses.append({"focal": focal, "companion": companion,
                                           "end": str(end), "lead": str(lead)})
                    for bound in (1, 60):
                        if not stable_endpoint(end, bound, candidates, (lo, hi)):
                            clock_lost[f"unstable_within_{bound}"] += 1
                    common = [i for i, t in enumerate(times)
                              if all(lo <= t - delta <= hi for delta in CLOCK_SHIFTS)]
                    for delta, (zero, shifted_records) in clock_scores.items():
                        clock_lost[f"landmarks_without_support_{delta}"] += sum(
                            not lo <= t - delta <= hi for t in times)
                        if not common or common[0] != 0:
                            continue
                        zero.append([nominal[i] for i in common])
                        shifted_records.append([flags(times[i] - delta, candidates, shifted=True)
                                                for i in common])
    records = [row for date in dates.values() for row in date]
    per_date = {date: comparison(rows) for date, rows in dates.items()}
    pooled = comparison(records)
    marginal = sum(r["erosion_per_100"] for r in per_date.values()) / len(dates)
    leave_out = {date: comparison([row for d, rows in dates.items() if d != date
                                  for row in rows])["erosion_per_100"] for date in dates}
    if (pooled["rows"], pooled["hits"][0], round(pooled["expected"][0], 1)) != (69, 16, 10.0):
        raise ValueError(f"Published click-only reconstruction mismatch: {pooled}")
    return {
        "nominal": pooled, "by_date": per_date, "equal_date_erosion": marginal,
        "leave_date_out_erosion": leave_out, "prefix_landmark_losses": sum(
            point[0] and not point[1] for row in records for point in row),
        "unique_focal_stays": comparison([list(points.values()) for points in unique.values()]),
        "early_candidates": candidate_counts(seen, all_runs),
        "endpoint_early_candidates": candidate_counts(endpoint_seen, all_runs),
        "margin_counts": dict(margins), "excluded": dict(excluded),
        "clock_counts": dict(clock_lost),
        "common_support_clock": {delta: {"nominal": comparison(zero), "shifted": comparison(shifted)}
                                 for delta, (zero, shifted) in clock_scores.items()},
    }, losses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("click_table", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    result, losses = audit(*read_runs(args.click_table))
    if args.private_cases:
        args.private_cases.write_text(json.dumps(losses, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
