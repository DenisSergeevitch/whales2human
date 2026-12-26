"""Audit fin-whale source separation and order on the spent T-2754 pair-days."""

import argparse
import csv
import hashlib
import json
import math
import os
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, median

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


DIGEST = "94b25328b7ff60f7687d9f34f7c81c65cc6418c532a2bf4a406a5ee80415e097"
EXPECTED = (9803, 9217, 133, 104, 46)
DAY = 86400
SCENARIOS = [(0.5, 0.010, 2.0, 1), (0.05, 0.010, 2.0, 1), (2.0, 0.010, 2.0, 1),
             (5.0, 0.010, 2.0, 1), (0.5, 0.0, 2.0, 1), (0.5, 0.005, 2.0, 1),
             (0.5, 0.020, 2.0, 1), (0.5, 0.010, 0.0, 1), (0.5, 0.010, 0.5, 1),
             (0.5, 0.010, 2.0, 2)]


def load(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("input SHA-256 differs from the pinned S2754F table")
    rows = list(csv.DictReader(raw.decode().splitlines()))
    ids = np.array([int(row["oid"]) for row in rows])
    xyz = np.array([(datetime.fromisoformat(row["time_utc"] + "+00:00").timestamp(),
                     (float(row["lon"]) + 159.95) * 102.75,
                     (float(row["lat"]) - 22.55) * 110.75) for row in rows])
    dt, dx, dy = np.diff(xyz, axis=0).T
    breaks = np.flatnonzero((dt < 0) | (dt > 2400) | (np.hypot(dx, dy) > 3)) + 1
    return list(zip(np.split(ids, breaks), np.split(xyz, breaks)))


def centered(time):
    gaps = np.diff(time)
    lengths = np.full(len(gaps), np.nan)
    good = (gaps >= 8) & (gaps <= 40)
    for i in np.flatnonzero(good):
        neighbors = [gaps[j] for step in (-8, -6, -4, -2, 2, 4, 6, 8)
                     if 0 <= (j := i + step) < len(gaps)
                     and good[min(i, j):max(i, j) + 1].all()]
        if len(neighbors) >= 4:
            lengths[i] = median(neighbors)
    return lengths


def day(time):
    return int(time // DAY)


def recover_scope(tracks):
    sources = [xyz for _, xyz in tracks]
    lengths = [centered(xyz[:, 0]) for xyz in sources]
    starts = np.array([xyz[0, 0] for xyz in sources])
    ends = np.array([xyz[-1, 0] for xyz in sources])
    scope = defaultdict(set)
    cases = 0
    intervals = set()
    for i, receiver in enumerate(sources):
        rt, rx, ry = receiver.T
        expected = lengths[i]
        for j in np.flatnonzero((starts < ends[i] + 1200) & (ends > starts[i] - 1200)):
            if i == j:
                continue
            st, sx, sy = sources[j].T
            clipped = (st >= rt[0] - 60) & (st <= rt[-1] + 60)
            st, sx, sy = st[clipped], sx[clipped], sy[clipped]
            distance = np.hypot(np.interp(st, rt, rx) - sx, np.interp(st, rt, ry) - sy)
            in_range = (distance >= 3) & (distance < 40)
            arrivals = np.sort(st[in_range] + distance[in_range] / 1.5)
            # The historical program sorted absolute UTC arrivals before subtracting the anchor time.
            first = np.searchsorted(arrivals, rt[:-1], side="left")
            within = (first < len(arrivals)) & (abs(np.diff(rt) - expected) <= 5)
            possible = np.flatnonzero(within)
            kept = possible[arrivals[first[possible]] - rt[possible] < expected[possible]]
            if len(kept):
                scope[i, int(j)].update(day(rt[k]) for k in kept)
                intervals.update((i, int(k)) for k in kept)
                cases += len(kept)
    counts = (cases, len(intervals), len({i for i, _ in scope}),
              len({tuple(sorted(pair)) for pair in scope}), len(set.union(*scope.values())))
    if counts != EXPECTED:
        raise ValueError(f"spent scope differs from published counts: {counts} != {EXPECTED}")
    return scope


def eligible(sender, receiver, receiver_time, dates):
    at, ax, ay = sender
    insertion = int(np.searchsorted(receiver_time, at, side="left"))
    k = insertion - 1
    if k < 0 or day(receiver_time[k]) not in dates:
        return "no-spent-anchor", k, None
    bt, bx, by = receiver[k]
    if at - bt <= 2 or (insertion < len(receiver_time) and receiver_time[insertion] == at):
        return "anchor-clock", k, None
    gaps = np.diff(receiver_time[max(0, k - 8):k + 1])
    if len(gaps) != 8 or min(gaps) < 8 or max(gaps) > 40:
        return "past-rhythm", k, None
    horizon = median(gaps[::2])
    distance = math.hypot(ax - bx, ay - by)
    if not 3 <= distance < 40:
        return "range", k, None
    if at - bt + distance / 1.5 >= horizon:
        return "outside-expected-interval", k, None
    return "kept", k, (at - bt, distance, horizon)


def opportunities(tracks, scope):
    rows, denied = [], []
    counts = Counter()
    prefixes = 0
    for (i, j), dates in sorted(scope.items()):
        rid, receiver = tracks[i]
        sid, sender = tracks[j]
        time = receiver[:, 0]
        used = set()
        for oid, note in zip(sid, sender):
            at = note[0]
            # B's qualifying anchor can be on the preceding day for up to 40 s after midnight.
            if day(at) not in dates and day(at - 40) not in dates:
                continue
            reason, k, data = eligible(note, receiver, time, dates)
            if reason == "kept" and k in used:
                reason = "later-candidate"
            counts[reason] += 1
            if reason != "kept":
                denied.append((int(oid), int(rid[k]) if k >= 0 else None, i, j, reason))
                continue
            used.add(k)
            # Drop all future rows, then add a changed synthetic future target.
            replaced = np.vstack((receiver[:k + 1], (at + 1, note[1] + 99, note[2] - 99)))
            if eligible(note, replaced, replaced[:, 0], dates) != ("kept", k, data):
                raise ValueError("eligibility leaked later receiver rows")
            prefixes += 1
            nxt = None if k + 1 == len(time) else (time[k + 1] - at, int(rid[k + 1]))
            rows.append((day(time[k]), (i, j), int(oid), int(rid[k]), data, nxt))
    return rows, denied, counts, prefixes


def classify(data, next_delta, scenario):
    age, distance, horizon = data
    error, speed, depth, clock = scenario
    allowance = 2 * error + speed * (age + 2 * clock)
    witness = age > 2 * clock and distance > allowance
    if age <= 2 * clock:
        return witness, "unresolved-anchor-clock", "unresolved"
    if next_delta is None:
        return witness, "unresolved-no-next", "unresolved"
    if next_delta + age <= 2 * clock:
        return witness, "unresolved-next-clock", "unresolved"
    if next_delta + 2 * clock > horizon:
        return witness, "unresolved-horizon", "unresolved"
    earliest = -clock + max(0, distance - allowance) / (1.55 + speed)
    latest = clock + math.hypot(distance + allowance, depth) / (1.45 - speed)
    point = distance / 1.5
    point_order = "before" if next_delta < point else "after" if next_delta > point else "tie"
    order = "before" if next_delta + clock < earliest else (
        "after" if next_delta - clock > latest else "overlap")
    return witness, order, point_order


def blocks(tracks, scope):
    days = sorted(set.union(*scope.values()))
    attached = set()
    for (i, j), dates in scope.items():
        first = max(tracks[i][1][0, 0], tracks[j][1][0, 0])
        last = min(tracks[i][1][-1, 0], tracks[j][1][-1, 0])
        attached.update(d for d in dates if d - 1 in dates and first < d * DAY < last)
    groups = {}
    for d in days:
        groups[d] = groups[d - 1] if d in attached else len(set(groups.values())) + 1
    return groups


def outcomes(rows, groups, scenario):
    all_orders, witness_orders, points, witness_points = (Counter() for _ in range(4))
    by_day, by_block = defaultdict(Counter), defaultdict(Counter)
    lost = 0
    for d, _, _, _, data, nxt in rows:
        witness, order, point = classify(data, nxt[0] if nxt else None, scenario)
        all_orders[order] += 1
        points[point] += 1
        by_day[d]["total"] += 1
        by_block[groups[d]]["total"] += 1
        if witness:
            witness_orders[order] += 1
            witness_points[point] += 1
            by_day[d]["witness"] += 1
            by_block[groups[d]]["witness"] += 1
            lost += point == "after" and order != "after"
    maximum = max(by_block, key=lambda g: (by_block[g]["total"], -g), default=None)
    rates = [c["witness"] / c["total"] for g, c in by_block.items() if g != maximum]
    return {"scenario": scenario, "all_orders": dict(all_orders), "all_point": dict(points),
            "witness_orders": dict(witness_orders), "witness_point": dict(witness_points),
            "point_after_lost": lost, "largest_block": dict(by_block[maximum]) if maximum else {},
            "equal_block_without_largest": mean(rates) if rates else None,
            "blocks": [dict(by_block[g]) for g in sorted(by_block)],
            "days": [dict(by_day[d]) for d in sorted(by_day)]}


def write_private(path, rows, denied):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("sender_oid", "anchor_oid", "next_oid", "receiver_track", "sender_track",
                         "eligibility", "witness", "bounded_order", "point_order", "error_tolerance_km"))
        for oid, bid, i, j, reason in denied:
            writer.writerow((oid, bid, None, i, j, reason))
        for _, (i, j), oid, bid, data, nxt in rows:
            witness, order, point = classify(data, nxt[0] if nxt else None, SCENARIOS[0])
            age, distance, _ = data
            writer.writerow((oid, bid, nxt[1] if nxt else None, i, j, "kept", witness, order, point,
                             (distance - 0.010 * (age + 2)) / 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes_csv")
    parser.add_argument("--private-cases", type=Path, help="write case locators outside the public tree")
    args = parser.parse_args()
    if args.private_cases and args.private_cases.resolve() == Path(args.notes_csv).resolve():
        parser.error("the private case export must not overwrite the source table")
    tracks = load(args.notes_csv)
    scope = recover_scope(tracks)
    rows, denied, counts, prefixes = opportunities(tracks, scope)
    groups = blocks(tracks, scope)
    reports = [outcomes(rows, groups, scenario) for scenario in SCENARIOS]
    if args.private_cases:
        write_private(args.private_cases, rows, denied)
    allowances = sorted((data[1] - 0.010 * (data[0] + 2)) / 2 for _, _, _, _, data, _ in rows)
    report = {"historical_scope": EXPECTED, "spent_directed_pair_days": sum(map(len, scope.values())),
              "scope_blocks": len(set(groups.values())), "eligible": len(rows),
              "eligible_pairs": len({tuple(sorted(pair)) for _, pair, *_ in rows}),
              "candidate_counts": dict(counts), "prefix_checks": prefixes,
              "error_tolerance_km_min_median_max": [allowances[0], median(allowances), allowances[-1]]
              if allowances else [], "scenarios": reports}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
