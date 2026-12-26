"""Recount T-3224 from the source CSV without importing the scorer or NumPy."""

import argparse
import bisect
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from math import dist, sqrt
from pathlib import Path
from statistics import mean, median


def read_tracks(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != "94b25328b7ff60f7687d9f34f7c81c65cc6418c532a2bf4a406a5ee80415e097":
        raise ValueError("incorrect input bytes")
    tracks, track = [], []
    for row in csv.DictReader(raw.decode().splitlines()):
        t = datetime.fromisoformat(row["time_utc"]).replace(tzinfo=timezone.utc).timestamp()
        p = ((float(row["lon"]) + 159.95) * 102.75, (float(row["lat"]) - 22.55) * 110.75)
        if track and (not 0 <= t - track[-1][0] <= 2400 or dist(p, track[-1][1]) > 3):
            tracks.append(track)
            track = []
        track.append((t, p))
    tracks.append(track)
    return tracks


def old_rhythm(track):
    gaps = [right[0] - left[0] for left, right in zip(track, track[1:])]
    for k, gap in enumerate(gaps):
        if not 8 <= gap <= 40:
            continue
        around = []
        for direction in (-1, 1):
            for stride in range(1, 9):
                other = k + direction * stride
                if not 0 <= other < len(gaps) or not 8 <= gaps[other] <= 40:
                    break
                if stride % 2 == 0:
                    around.append(gaps[other])
        if len(around) >= 4:
            expected = median(around)
            if abs(gap - expected) <= 5:
                yield k, expected


def recover_pair_days(tracks):
    used = defaultdict(set)
    intervals = set()
    rows = 0
    for i, receiver in enumerate(tracks):
        begin, end = receiver[0][0], receiver[-1][0]
        times = [row[0] for row in receiver]
        rhythm = list(old_rhythm(receiver))
        for j, sender in enumerate(tracks):
            if i == j or sender[0][0] >= end + 1200 or sender[-1][0] <= begin - 1200:
                continue
            arrivals = []
            for t, p in sender:
                if not begin - 60 <= t <= end + 60:
                    continue
                cut = bisect.bisect_right(times, t)
                if cut == 0 or cut == len(times):
                    estimate = receiver[0 if cut == 0 else -1][1]
                else:
                    left, lp = receiver[cut - 1]
                    right, rp = receiver[cut]
                    estimate = tuple(a + (b - a) / (right - left) * (t - left)
                                     for a, b in zip(lp, rp))
                d = dist(p, estimate)
                if 3 <= d < 40:
                    arrivals.append(t + d / 1.5)
            arrivals.sort()
            for k, expected in rhythm:
                t = times[k]
                first = bisect.bisect_left(arrivals, t)
                if first < len(arrivals) and arrivals[first] - t < expected:
                    rows += 1
                    intervals.add((i, k))
                    used[i, j].add(int(t // 86400))
    counts = (rows, len(intervals), len({i for i, _ in used}),
              len({frozenset(pair) for pair in used}), len(set.union(*used.values())))
    if counts != (9803, 9217, 133, 104, 46):
        raise ValueError(f"incorrect spent scope {counts}")
    return used, counts


def select(tracks, scope):
    retained = []
    rejects = Counter()
    for (i, j), active in scope.items():
        b = tracks[i]
        k, accepted = -1, -1
        for t, p in tracks[j]:
            if int(t // 86400) not in active and int((t - 40) // 86400) not in active:
                continue
            while k + 1 < len(b) and b[k + 1][0] < t:
                k += 1
            next_time = b[k + 1][0] if k + 1 < len(b) else None
            if k < 0 or int(b[k][0] // 86400) not in active:
                rejects["no-spent-anchor"] += 1
                continue
            age = t - b[k][0]
            if age <= 2 or next_time == t:
                rejects["anchor-clock"] += 1
                continue
            gaps = [b[n + 1][0] - b[n][0] for n in range(max(k - 8, 0), k)]
            if k < 8 or any(gap < 8 or gap > 40 for gap in gaps):
                rejects["past-rhythm"] += 1
                continue
            distance = dist(b[k][1], p)
            if not 3 <= distance < 40:
                rejects["range"] += 1
                continue
            ordered = sorted(gaps[::2])
            horizon = (ordered[1] + ordered[2]) / 2
            if age + distance * (2 / 3) >= horizon:
                rejects["outside-expected-interval"] += 1
                continue
            if k == accepted:
                rejects["later-candidate"] += 1
                continue
            accepted = k
            retained.append((int(b[k][0] // 86400), frozenset((i, j)), age, distance, horizon,
                             None if next_time is None else next_time - t))
    return retained, rejects


def scenarios():
    yield (0.5, 0.010, 2.0, 1)
    for e in (0.05, 2.0, 5.0):
        yield (e, 0.010, 2.0, 1)
    for v in (0.0, 0.005, 0.020):
        yield (0.5, v, 2.0, 1)
    for z in (0.0, 0.5):
        yield (0.5, 0.010, z, 1)
    yield (0.5, 0.010, 2.0, 2)


def components(tracks, scope):
    all_days = sorted(set.union(*scope.values()))
    component = {}
    index = 0
    for d in all_days:
        night = d * 86400
        can_extend = any({d - 1, d} <= dates and all(tracks[t][0][0] < night < tracks[t][-1][0]
                         for t in pair) for pair, dates in scope.items())
        if not can_extend:
            index += 1
        component[d] = index
    return component


def recount(rows, groups, scenario):
    e, v, z, u = scenario
    all_order, all_point, order, point = (Counter() for _ in range(4))
    lost = 0
    blocks, days = defaultdict(Counter), defaultdict(Counter)
    for d, _, age, distance, h, next_delta in rows:
        radius = 2 * e + v * (age + 2 * u)
        accepted = age > 2 * u and distance > radius
        bound, nominal = None, "unresolved"
        if age <= 2 * u:
            bound = "unresolved-anchor-clock"
        elif next_delta is None:
            bound = "unresolved-no-next"
        elif age + next_delta <= 2 * u:
            bound = "unresolved-next-clock"
        elif h - next_delta < 2 * u:
            bound = "unresolved-horizon"
        else:
            delta = next_delta * 1.5 - distance
            nominal = "before" if delta < 0 else "after" if delta > 0 else "tie"
            # Compare travel distances at the earliest and latest receiver-note times.
            travel_min = max(0, distance - radius)
            travel_max = sqrt((distance + radius) ** 2 + z ** 2)
            if (next_delta + 2 * u) * (1.55 + v) < travel_min:
                bound = "before"
            elif next_delta > 2 * u and (next_delta - 2 * u) * (1.45 - v) > travel_max:
                bound = "after"
            else:
                bound = "overlap"
        all_order[bound] += 1
        all_point[nominal] += 1
        blocks[groups[d]]["total"] += 1
        days[d]["total"] += 1
        if accepted:
            order[bound] += 1
            point[nominal] += 1
            blocks[groups[d]]["witness"] += 1
            days[d]["witness"] += 1
            if nominal == "after" and bound != "after":
                lost += 1
    largest = min(blocks, key=lambda g: (-blocks[g]["total"], g), default=None)
    remaining = [c["witness"] / c["total"] for g, c in blocks.items() if largest != g]
    return {"scenario": list(scenario), "all_orders": dict(all_order), "all_point": dict(all_point),
            "witness_orders": dict(order), "witness_point": dict(point), "point_after_lost": lost,
            "largest_block": dict(blocks[largest]) if largest is not None else {},
            "equal_block_without_largest": mean(remaining) if remaining else None,
            "blocks": [dict(blocks[g]) for g in sorted(blocks)],
            "days": [dict(days[d]) for d in sorted(days)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes_csv")
    parser.add_argument("--compare", type=Path, help="also compare against this scorer JSON")
    args = parser.parse_args()
    tracks = read_tracks(args.notes_csv)
    scope, original = recover_pair_days(tracks)
    rows, rejects = select(tracks, scope)
    groups = components(tracks, scope)
    results = [recount(rows, groups, scenario) for scenario in scenarios()]
    rejects["kept"] = len(rows)
    if args.compare:
        other = json.loads(args.compare.read_bytes().decode("utf-8-sig"))
        comparisons = {"historical_scope": list(original), "eligible": len(rows),
                       "eligible_pairs": len({p for _, p, *_ in rows}), "candidate_counts": dict(rejects),
                       "spent_directed_pair_days": sum(map(len, scope.values())),
                       "scope_blocks": len(set(groups.values())), "scenarios": results}
        for key, value in comparisons.items():
            if other[key] != value:
                raise ValueError(f"scorer differs on {key}")
        print("Independent recount matches all ten scenarios and group summaries.")
    nominal = results[0]
    witness = sum(nominal["witness_orders"].values())
    print(f"Historical scope {original}; {len(rows)} opportunities; {witness} direct-source witnesses.")
    print(f"Point after {nominal['witness_point']['after']}; "
          f"bounded after {nominal['witness_orders']['after']}; "
          f"before {nominal['witness_orders']['before']}; "
          f"point-after losses {nominal['point_after_lost']}.")


if __name__ == "__main__":
    main()
