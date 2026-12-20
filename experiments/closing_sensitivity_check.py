"""Independent recount of the W01 sensitivity grid in closing-sensitivity.csv.

Does not import closing.py. Implements the launch opening, eligibility and
prediction rules directly from the documented method, then compares every
number in the saved grid with its own count.
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean, median

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
HASHES = {
    "dominica": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
FLOATS = ("expected", "equal_weight_observed", "equal_weight_expected", "sign_p")


def check_hash(source, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[source]:
        raise ValueError(f"{path.name} differs from the release in SOURCES.md")


def opening(gaps):
    first_eight = gaps[:8]
    if len(first_eight) < 8:
        return None
    if min(first_eight) < 0.015 - 1e-8 or max(first_eight[:2]) > 0.230 + 1e-7:
        return None
    larger = 1 if first_eight[1] > first_eight[0] else 0
    if first_eight[larger] >= 0.100 - 1e-10:
        pace = median(first_eight[larger + 1:larger + 7])
    else:
        pace = median(first_eight[:6])
    return pace if 0.030 <= pace <= 0.060 else None


def dominica_calls(path):
    check_hash("dominica", path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    seen = defaultdict(list)
    for row in rows:
        tag = row["REC"][:6]
        clicks = int(row["nClicks"])
        if tag not in DATES or clicks < 9:
            continue
        gaps = [float(row[f"ICI{i}"]) for i in range(1, clicks)]
        if len(gaps) < 8:
            continue
        day = DATES[tag]
        previous = seen[day, len(gaps)]
        if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < 0.002
               for other, old in previous):
            continue
        previous.append((tag, gaps))
        times = [float(row["TsTo"]) + t for t in accumulate(gaps, initial=0)]
        gaps = [b - a for a, b in pairwise(times)]
        if opening(gaps) is None or max(gaps[:2]) > 0.230 + 1e-10:
            continue
        gaps = [round(x, 7) for x in gaps]
        pace = opening(gaps)
        if pace is not None:
            yield day, gaps, pace


def pacific_calls(path):
    check_hash("pacific", path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        gaps = [float(v or 0) for key, v in row.items() if key.startswith("ICI")]
        while gaps and gaps[-1] == 0:
            gaps.pop()
        if len(gaps) >= 8 and min(gaps) <= 0:
            raise ValueError("Nonpositive gap inside Pacific call")
        if len(gaps) < 8:
            continue
        pace = opening(gaps)
        if pace is not None:
            yield row["date"], gaps, pace


def binomial_sign_p(wins, losses):
    total = wins + losses
    if total == 0:
        return 1.0
    smaller = min(wins, losses)
    tail = sum(math.comb(total, k) for k in range(smaller + 1)) / (2 ** total)
    return min(1.0, 2 * tail)


def recount(groups, threshold_ms, allowance, start_click):
    tau = threshold_ms / 1000.0
    start = start_click - 2
    issued = hits = matched = successes = 0
    expected = 0.0
    date_pairs = []
    for day in sorted(groups):
        group = groups[day]
        obs_day, ref_day = [], []
        for gaps, pace in group:
            trigger = None
            for index in range(start, len(gaps)):
                if gaps[index] >= tau:
                    trigger = index + 1
                    break
            if trigger is None:
                continue
            issued += 1
            hit = int(len(gaps) - trigger <= allowance)
            hits += hit
            elapsed = sum(gaps[:trigger])
            peers = []
            for other, other_pace in group:
                if len(other) < trigger or max(other[start:trigger]) >= tau:
                    continue
                time_diff = abs(sum(other[:trigger]) - elapsed)
                pace_diff = abs(other_pace - pace)
                if time_diff <= 0.100 and pace_diff <= 0.010:
                    peers.append((time_diff + 4 * pace_diff, len(other) - trigger))
            if peers:
                peers.sort(key=lambda pair: pair[0])
                nearest = peers[:3]
                obs_day.append(hit)
                ref_day.append(mean(1.0 if left <= allowance else 0.0 for _, left in nearest))
        if obs_day:
            matched += len(obs_day)
            successes += sum(obs_day)
            expected += sum(ref_day)
            date_pairs.append((mean(obs_day), mean(ref_day)))
    diffs = [a - b for a, b in date_pairs] if date_pairs else []
    wins = sum(d > 1e-12 for d in diffs)
    ties = sum(abs(d) <= 1e-12 for d in diffs)
    losses = sum(d < -1e-12 for d in diffs)
    return {
        "issued": issued, "hits": hits, "matched": matched, "successes": successes,
        "expected": expected, "all_dates": len(groups), "matched_dates": len(date_pairs),
        "wins": wins, "ties": ties, "losses": losses,
        "equal_weight_observed": mean([a for a, _ in date_pairs]) if date_pairs else float("nan"),
        "equal_weight_expected": mean([b for _, b in date_pairs]) if date_pairs else float("nan"),
        "sign_p": binomial_sign_p(wins, losses),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dominica", type=Path, required=True, metavar="CSV")
    parser.add_argument("--pacific", type=Path, required=True, metavar="CSV")
    parser.add_argument("--csv", type=Path, default=Path(__file__).with_name("closing-sensitivity.csv"))
    args = parser.parse_args()
    groups = {
        "dominica": defaultdict(list),
        "pacific": defaultdict(list),
    }
    for day, gaps, pace in dominica_calls(args.dominica):
        groups["dominica"][day].append((gaps, pace))
    for day, gaps, pace in pacific_calls(args.pacific):
        groups["pacific"][day].append((gaps, pace))
    with args.csv.open(newline="", encoding="utf-8") as stream:
        saved = list(csv.DictReader(stream))
    checked = 0
    for row in saved:
        source = row["source"]
        threshold_ms = int(row["threshold_ms"])
        allowance = int(row["allowance"])
        start_click = int(row["start_click"])
        expected_row = recount(groups[source], threshold_ms, allowance, start_click)
        for key in ("issued", "hits", "matched", "successes", "all_dates", "matched_dates",
                    "wins", "ties", "losses"):
            if int(row[key]) != expected_row[key]:
                raise SystemExit(f"{source} {key}: saved {row[key]} != recount {expected_row[key]}")
        for key in FLOATS:
            if abs(float(row[key]) - round(expected_row[key], 6)) > 1e-6:
                raise SystemExit(f"{source} {key}: saved {row[key]} != recount {expected_row[key]:.6f}")
        checked += 1
    primary_d = recount(groups["dominica"], 100, 2, 9)
    primary_p = recount(groups["pacific"], 100, 2, 9)
    if (primary_d["issued"], primary_d["hits"], primary_d["matched"], primary_d["successes"]) != (74, 71, 54, 52):
        raise SystemExit("Dominica launch counts differ from closing.py")
    if (primary_p["issued"], primary_p["hits"], primary_p["matched"], primary_p["successes"]) != (285, 268, 129, 123):
        raise SystemExit("Pacific launch counts differ from closing.py")
    print(f"OK: {checked} saved grid rows match the independent recount")
    print(f"dominica launch: {primary_d['successes']}/{primary_d['matched']} vs {primary_d['expected']:.2f}")
    print(f"pacific launch: {primary_p['successes']}/{primary_p['matched']} vs {primary_p['expected']:.2f}")


if __name__ == "__main__":
    main()
