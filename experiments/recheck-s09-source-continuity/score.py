"""Offline replay of prior-only cross-buoy S09 timing support."""

import csv
import gzip
import hashlib
import io
import itertools
import json
import math
import statistics
import subprocess
from bisect import bisect_left, bisect_right
from collections import defaultdict
from datetime import date
from pathlib import Path

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
RATE = 100_000
SPAN = 240 * RATE
BIN = 400
TOL = 800
SHIFTS = (730_000, 1_370_000)
SCENARIOS = {
    "primary": (TOL, 0),
    "4 ms": (400, 0),
    "12 ms": (1200, 0),
    "-4 ms offset": (TOL, -400),
    "+4 ms offset": (TOL, 400),
}


def read_inputs():
    manifest = Path(__file__).with_name("plan.md").read_text(encoding="utf-8")
    inputs = {}
    for line in manifest.splitlines():
        digest, space, name = line.partition("  ")
        if not space or len(digest) != 64 or not name.endswith((".gz", ".json")):
            continue
        raw = subprocess.check_output(
            ["git", "show", f"{BASE}:experiments/s09-wideband-rows/{name}"]
        )
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {name}")
        inputs[name] = raw

    def rows(name):
        return csv.DictReader(io.StringIO(gzip.decompress(inputs[name]).decode("utf-8")))

    meta = json.loads(inputs["dates_meta.json"])
    reference = defaultdict(lambda: defaultdict(list))
    partner = defaultdict(lambda: defaultdict(list))
    nav = defaultdict(lambda: defaultdict(dict))
    for key in sorted(inputs):
        if key.startswith("sw_clicks_"):
            for row in rows(key):
                reference[row["date"]][int(row["whale"])].append(int(row["c"]))
    for row in rows("partner_timestamps.csv.gz"):
        partner[row["date"]][row["buoy"]].append(int(row["c"]))
    for row in rows("buoy_tracks.csv.gz"):
        nav[row["date"]][row["buoy"]][int(row["sec"])] = tuple(
            float(row[axis]) for axis in "xyz"
        )
    for collection in (reference, partner):
        for series in collection.values():
            for series_id, times in series.items():
                series[series_id] = sorted(set(times))
    expected_ref_dates = {day for day, info in meta.items() if info["n_sw_clicks"] > 0}
    if len(meta) != 19 or expected_ref_dates != set(reference) or "2023-12-15" in meta:
        raise ValueError("Unexpected frozen date inventory")
    return meta, reference, partner, nav


def interval(times, low, high):
    return times[bisect_left(times, low):bisect_left(times, high)]


def match(queries, targets, tolerance):
    """Maximum cardinality for sorted points with a common symmetric tolerance."""
    found = [0, 0]
    cursor = 0
    for target_time, label in queries:
        cursor = bisect_left(targets, target_time - tolerance, lo=cursor)
        if cursor < len(targets) and targets[cursor] <= target_time + tolerance:
            found[label] += 1
            cursor += 1
    return found


def fit_offset(early, remote, bound, matcher):
    candidates = set()
    for click in early:
        for other in remote[bisect_left(remote, click - bound):bisect_right(remote, click + bound)]:
            center = ((other - click + BIN // 2) // BIN) * BIN
            if abs(center) <= bound:
                candidates.add(center)
    scored = sorted(
        (
            -matcher([(t + center, 0) for t in early], remote, TOL)[0],
            abs(center),
            center,
        )
        for center in candidates
    )
    if not scored or scored[0][0] > -5:
        return None, "sparse timing"
    best, _, center = scored[0]
    if any(n - best < 2 and abs(other - center) > 2 * TOL for n, _, other in scored[1:]):
        return None, "ambiguous mode"
    return (center, -best), None


def early_choice(reference, partner, nav, meta, start, matcher):
    early = {label: interval(times, start, start + 10 * RATE) for label, times in reference.items()}
    eligible = {label: times for label, times in early.items() if len(times) >= 5}
    failure = defaultdict(int)
    if len(eligible) < 2:
        return None, "fewer than two early labels", {}
    by_label = {label: {} for label in eligible}
    for buoy in meta["other_buoys"]:
        seconds = range(start // RATE, start // RATE + 10)
        positions = [(nav[meta["ref_buoy"]].get(sec), nav[buoy].get(sec)) for sec in seconds]
        if any(
            a is None or b is None or not all(map(math.isfinite, a + b))
            for a, b in positions
        ):
            failure["navigation unavailable"] += 1
            continue
        bound = int((max(math.dist(a, b) for a, b in positions) / 1474.5 + 0.005) * RATE)
        if bound > 2 * RATE:
            failure["lag exceeds guard"] += 1
            continue
        remote = interval(partner[buoy], start - bound, start + 12 * RATE)
        for label, clicks in eligible.items():
            result, reason = fit_offset(clicks, remote, bound, matcher)
            if result is None:
                failure[reason] += 1
            else:
                by_label[label][buoy] = result
    choices = []
    for a, b in itertools.combinations(sorted(eligible), 2):
        shared = sorted(by_label[a].keys() & by_label[b].keys())
        if len(shared) >= 2:
            shared_support = sum(min(by_label[a][buoy][1], by_label[b][buoy][1]) for buoy in shared)
            choices.append((-len(shared), -shared_support, a, b, shared))
    if not choices:
        return None, "no pair with two prior offsets", dict(failure)
    _, _, a, b, shared = min(choices)
    anchor, rival = sorted((a, b), key=lambda label: (-sum(by_label[label][q][1] for q in shared), label))
    return (anchor, rival, {buoy: by_label[anchor][buoy][0] for buoy in shared}), None, dict(failure)


def distinct_predictions(a, b, tolerance):
    queries = []
    for label, (own, other) in enumerate(((a, b), (b, a))):
        for t in own:
            index = bisect_left(other, t - 2 * tolerance)
            if index == len(other) or other[index] > t + 2 * tolerance:
                queries.append((t, label))
    return sorted(queries)


def late_readout(later, remote, offset, tolerance, matcher):
    predicted = [
        [t + offset for t in series if tolerance <= t + offset < SPAN - tolerance]
        for series in later
    ]
    n = min(map(len, predicted))
    if n < 5:
        return None
    a, b = [series[:n] for series in predicted]
    queries = distinct_predictions(a, b, tolerance)
    observed = matcher(queries, remote, tolerance)
    shifted = [
        matcher(queries, sorted((t + shift) % SPAN for t in remote), tolerance)[0]
        for shift in SHIFTS
    ]
    return {"slots": n, "anchor": observed[0], "rival": observed[1], "shifted": shifted,
            "collisions": [n - sum(label == 0 for _, label in queries),
                           n - sum(label == 1 for _, label in queries)],
            "edge_exclusions": [len(series) - len(kept) for series, kept in zip(later, predicted)]}


def run(inputs, matcher=match):
    meta, refs, partners, nav = inputs
    results = []
    for day, info in sorted(meta.items()):
        for sec in range(0, 240, 40):
            start = sec * RATE
            choice, reason, modes = early_choice(refs[day], partners[day], nav[day], info, start, matcher)
            block = {"date": day, "start_s": sec, "reason": reason, "modes": modes}
            results.append(block)
            if choice is None:
                continue
            anchor, rival, offsets = choice
            block["labels"] = [anchor, rival]
            later = [interval(refs[day][label], start + 30 * RATE, start + 40 * RATE)
                     for label in (anchor, rival)]
            if min(map(len, later)) < 5:
                block["reason"] = "fewer than five late clicks"
                continue
            block["reads"] = {}
            for scenario, (tolerance, perturbation) in SCENARIOS.items():
                readouts = {
                    buoy: late_readout(later, partners[day][buoy], offset + perturbation, tolerance, matcher)
                    for buoy, offset in offsets.items()
                }
                block["reads"][scenario] = readouts
            if sum(row is not None for row in block["reads"]["primary"].values()) < 2:
                block["reason"] = "fewer than two buoys with late support after edges"
    return results


def report(blocks):
    summaries = {}
    for scenario in SCENARIOS:
        all_days = defaultdict(list)
        for block in blocks:
            rows = [row for row in block.get("reads", {}).get(scenario, {}).values() if row is not None]
            if len(rows) >= 2:
                all_days[block["date"]].append([
                    statistics.mean(row[key] / row["slots"] for row in rows)
                    for key in ("anchor", "rival")
                ] + [statistics.mean(statistics.mean(row["shifted"]) / row["slots"] for row in rows)])
        means = {day: tuple(map(statistics.mean, zip(*scores))) for day, scores in all_days.items()}
        summary = {"dates": len(means), "blocks": sum(map(len, all_days.values())), "by_date": means}
        summaries[scenario] = summary
        if means:
            equal_date = tuple(map(statistics.mean, zip(*means.values())))
            summary["rates"] = equal_date
            groups = []
            previous = None
            for day in sorted({block["date"] for block in blocks}):
                when = date.fromisoformat(day)
                if previous is None or (when - previous).days >= 2:
                    groups.append([])
                if day in means:
                    groups[-1].append(means[day])
                previous = when
            group_rates = [tuple(map(statistics.mean, zip(*group))) for group in groups if group]
            summary["joined_groups"] = len(group_rates)
            summary["joined_rates"] = tuple(map(statistics.mean, zip(*group_rates)))
            if len(means) >= 2:
                summary["omit_date_ranges"] = []
                for index in (1, 2):
                    omissions = [
                        statistics.mean(values[0] - values[index]
                                        for day, values in means.items() if day != omitted)
                        for omitted in means
                    ]
                    summary["omit_date_ranges"].append([min(omissions), max(omissions)])
    primary = summaries["primary"]
    verdict = "inconclusive coverage"
    if primary["dates"] >= 6:
        a, b, shifted = primary["rates"]
        passes = min(a - b, a - shifted) >= 0.15 and all(
            bound[0] > 0 for bound in primary["omit_date_ranges"]
        )
        verdict = "descriptive margin" if passes else "planned margin not met"
    return {"verdict": verdict, "scenarios": summaries}


if __name__ == "__main__":
    blocks = run(read_inputs())
    print(json.dumps(report(blocks), indent=2))
    print("Block accounting (all 114 blocks)")
    for block in blocks:
        print(json.dumps(block, separators=(",", ":")))
