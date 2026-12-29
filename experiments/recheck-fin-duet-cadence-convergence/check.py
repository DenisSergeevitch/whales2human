"""Independent standard-library recount from S2754F detections."""

import argparse
import csv
import hashlib
import json
import random
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import UTC, datetime
from math import dist, isclose, sqrt
from pathlib import Path
from statistics import mean, median


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_input(path):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() ==
            "94b25328b7ff60f7687d9f34f7c81c65cc6418c532a2bf4a406a5ee80415e097",
            "incorrect notes digest")
    tracks, marks = [], []
    for record in csv.DictReader(data.decode("utf-8").splitlines()):
        time = int(datetime.fromisoformat(record["time_utc"]).replace(tzinfo=UTC).timestamp())
        point = ((float(record["lon"]) + 159.95) * 102.75,
                 (float(record["lat"]) - 22.55) * 110.75)
        if marks and (time < marks[-1][0] or time - marks[-1][0] > 2400
                      or dist(point, marks[-1][1]) > 3):
            tracks.append(marks)
            marks = []
        marks.append((time, point, int(record["oid"])))
    tracks.append(marks)
    require(sum(map(len, tracks)) == 130402, "incorrect row count")
    return tracks


def pair_days(tracks, times):
    intervals_seen, total, keep = set(), 0, defaultdict(set)
    for b, receiver in enumerate(tracks):
        bt = times[b]
        gaps = [t2 - t1 for t1, t2 in zip(bt, bt[1:])]
        anchors = []
        for k, observed in enumerate(gaps):
            if not 8 <= observed <= 40:
                continue
            nearby = []
            for direction in (-1, 1):
                for offset in range(1, 9):
                    j = k + direction * offset
                    if not 0 <= j < len(gaps) or not 8 <= gaps[j] <= 40:
                        break
                    if offset % 2 == 0:
                        nearby.append(gaps[j])
            if len(nearby) >= 4:
                prediction = median(nearby)
                if abs(observed - prediction) <= 5:
                    anchors.append((k, prediction))
        for a, sender in enumerate(tracks):
            if a == b or sender[0][0] >= bt[-1] + 1200 or sender[-1][0] <= bt[0] - 1200:
                continue
            arrival = []
            for at, ap, _ in sender:
                if not bt[0] - 60 <= at <= bt[-1] + 60:
                    continue
                right = bisect_right(bt, at)
                if right == 0 or right == len(receiver):
                    bp = receiver[0 if right == 0 else -1][1]
                else:
                    bt0, bp0, _ = receiver[right - 1]
                    bt1, bp1, _ = receiver[right]
                    bp = tuple(left + (right - left) / (bt1 - bt0) * (at - bt0)
                               for left, right in zip(bp0, bp1))
                distance = dist(ap, bp)
                if 3 <= distance < 40:
                    arrival.append(at + distance / 1.5)
            arrival.sort()
            for k, predicted in anchors:
                first = bisect_left(arrival, bt[k])
                if first < len(arrival) and arrival[first] - bt[k] < predicted:
                    keep[b, a].add(bt[k] // 86400)
                    intervals_seen.add((b, k))
                    total += 1
    totals = [total, len(intervals_seen), len({b for b, _ in keep}),
              len({frozenset(pair) for pair in keep}), len(set().union(*keep.values()))]
    require(totals == [9803, 9217, 133, 104, 46], f"wrong historical scope {totals}")
    return keep, totals


def past_gaps(mark_times, k):
    if k >= 8:
        gaps = tuple(mark_times[j + 1] - mark_times[j] for j in range(k - 8, k))
        if all(8 <= gap <= 40 for gap in gaps):
            return gaps
    return ()


def typical(gaps):
    return (median(gaps[0::2]) + median(gaps[1::2])) / 2


def bounded_hits(tracks, times, a, bt, bp, lo, hi, prefix, error, clock):
    marks = tracks[a][bisect_left(times[a], bt - 60):bisect_right(times[a], prefix)]
    hits = []
    for time, position, oid in marks:
        distance = dist(position, bp)
        if 3 <= distance < 40:
            allowance = error + error + (abs(time - bt) + clock + clock) / 100
            earliest = time - clock + max(distance - allowance, 0) / 1.56
            latest = time + clock + sqrt((distance + allowance) ** 2 + 4) / 1.44
            if earliest <= hi and latest >= lo:
                hits.append((oid, distance > allowance and lo < earliest and latest < hi))
    return hits


def collect(tracks, times, rivals, history, scope, error, clock):
    counts, accepted, controls, denials = Counter(), [], defaultdict(list), []
    for (b, a), dates in sorted(scope.items()):
        for day in sorted(dates):
            lo = bisect_left(times[b], day * 86400)
            hi = bisect_left(times[b], (day + 1) * 86400)
            for k in range(lo, hi):
                bt, bp, oid = tracks[b][k]
                gaps = history[b][k]
                if not gaps:
                    reason = "receiver-history"
                else:
                    cut = bt + median(gaps[0::2]) / 2
                    last_a = bisect_right(times[a], cut - clock) - 1
                    beat = typical(gaps)
                    if k + 1 < len(times[b]) and times[b][k + 1] <= cut:
                        reason = "receiver-reported-by-cutoff"
                    elif last_a < 0 or cut - times[a][last_a] > 40 or not history[a][last_a]:
                        reason = "sender-history"
                    else:
                        gap = typical(history[a][last_a]) - beat
                        distance = dist(bp, tracks[a][last_a][1])
                        q = 2 * error + (abs(times[a][last_a] - bt) + 2 * clock) / 100
                        if abs(gap) < 2:
                            reason = "tempo-contrast"
                        elif not 3 <= distance < 40 or distance <= q:
                            reason = "matching-source-range"
                        else:
                            hits = bounded_hits(tracks, times, a, bt, bp, bt + clock,
                                                cut, cut, error, clock)
                            if hits and (len(hits) != 1 or not hits[0][1]):
                                reason = "ambiguous-arrival"
                            elif any(bounded_hits(tracks, times, other, bt, bp, bt + clock,
                                                  cut, cut, error, clock)
                                     for other in rivals[b, day] if other != a):
                                reason = "competing-track"
                            else:
                                trend = (sum(gaps[4:]) - sum(gaps[:4])) / 4
                                row = (cut, b, k, a, beat, gap, trend, distance,
                                       hits[0][0] if hits else None)
                                reason = "exposed" if hits else "control"
                                (accepted if hits else controls[b, a]).append(row)
                counts[reason] += 1
                if reason not in ("exposed", "control"):
                    denials.append([oid, a, reason])
    return counts, accepted, controls, denials


def assign(exposed, controls, tracks):
    used, matched, unmatched = set(), [], []
    for event in sorted(exposed):
        t, b, k, a, own, difference, trend, distance, _ = event
        miss = [tracks[b][k][2], a, "anchor-used"]
        if (b, k) in used:
            unmatched.append(miss)
            continue
        for other in sorted(controls[b, a], key=lambda r: (abs(r[0] - t), r[0], r[2])):
            time, _, anchor, _, pace, delta, recent, range_km, _ = other
            if abs(time - t) > 1200:
                break
            if (anchor != k and (b, anchor) not in used and difference * delta > 0
                    and abs(own - pace) <= 2 and abs(difference - delta) <= 2
                    and abs(trend - recent) <= 1 and abs(distance - range_km) <= 3):
                matched.append((event, other))
                used.add((b, k))
                used.add((b, anchor))
                break
        else:
            miss[2] = "no-control"
            unmatched.append(miss)
            continue
        if (b, k) not in used:
            miss[2] = "no-control"
            unmatched.append(miss)
    return matched, unmatched


def components(times, scope, broad, matched):
    edges, used = defaultdict(set), defaultdict(set)
    for (b, a), dates in scope.items():
        for track in (b, a):
            used[track].update(dates)
    for track, dates in used.items():
        for day in dates:
            edges[day]
            if day + 1 in dates and times[track][0] < (day + 1) * 86400 <= times[track][-1]:
                edges[day].add(day + 1)
                edges[day + 1].add(day)
    for b, k in broad:
        for day in range(times[b][k - 8] // 86400, (times[b][k] + 160) // 86400):
            edges[day].add(day + 1)
            edges[day + 1].add(day)
    for row, control in matched:
        b = row[1]
        first, second = times[b][row[2]] // 86400, times[b][control[2]] // 86400
        edges[first].add(second)
        edges[second].add(first)
    roots = {}
    for day in sorted(edges):
        frontier = [day]
        while frontier:
            current = frontier.pop()
            if current not in roots:
                roots[current] = day
                frontier.extend(edges[current])
    return roots


def endpoint(marks, start, cut, clock):
    if len(marks) < 4:
        return "fewer-than-four-marks", None
    p, q, r, s = marks[:4]
    if any(gap < 8 or gap > 40 for gap in (p - start, q - p, r - q, s - r)):
        return "gap-out-of-range", None
    if p <= cut + clock:
        return "first-possibly-underway", None
    if s > start + 160 - clock:
        return "horizon", None
    return "complete", (s - q, q - start)


def measured(tracks, times, event, error, clock):
    cut, b, k, a, pace, difference, trend, _, cue = event
    bt, point, oid = tracks[b][k]
    sign = 1 if difference > 0 else -1
    status, gaps = endpoint(times[b][k + 1:k + 5], bt, cut, clock)
    above = {"status": status, "receiver_oid": oid, "sender": a, "cue_oid": cue,
             "targets": [row[2] for row in tracks[b][k + 1:k + 5]], "trend": trend * sign}
    if gaps is None:
        return dict(above, late=None, early=None, later_cue=None,
                    range=sorted([(8 - pace) * sign, (40 - pace) * sign]))
    late = (gaps[0] / 2 - pace) * sign
    future_end = times[b][k + 4] + clock
    more = bounded_hits(tracks, times, a, bt, point, cut, future_end, future_end + clock, error, clock)
    return dict(above, late=late, early=(gaps[1] / 2 - pace) * sign,
                later_cue=bool(more), range=[late, late])


def percentile(values, fraction):
    ordered = sorted(values)
    index = (len(ordered) - 1) * fraction
    before = int(index)
    return ordered[before] + (ordered[before + 1] - ordered[before]) * (index - before)


def totals(rows):
    results, possible, past, status = defaultdict(list), defaultdict(list), defaultdict(list), [
        Counter(), Counter()]
    future = [0, 0]
    for block, (a, b) in rows:
        for i, observed in enumerate((a, b)):
            status[i][observed["status"]] += 1
            future[i] += bool(observed["later_cue"])
        trend = a["trend"] - b["trend"]
        past[block].append(trend)
        possible[block].append([a["range"][0] - b["range"][1], a["range"][1] - b["range"][0]])
        if a["status"] == b["status"] == "complete":
            results[block].append([a["late"] - b["late"], a["early"] - b["early"], trend])
    table = [[len(results[key]), *map(mean, zip(*results[key]))] for key in sorted(results)]
    estimates = [row[1] for row in table]
    biggest = max(range(len(table)), key=lambda i: table[i][0], default=None)
    rng = random.Random(27543224)
    sim = [mean(estimates[int(rng.random() * len(estimates))] for _ in estimates)
           for _ in range(10000)] if estimates else []
    flatten = [r[0] for block in results.values() for r in block]
    return dict(matched=len(rows), complete=len(flatten), blocks=len(table), match_blocks=len(past),
                follow_up=[dict(s) for s in status], later_cues=future,
                late=mean(estimates) if estimates else None, pooled=mean(flatten) if flatten else None,
                ci95=[percentile(sim, tail) for tail in (0.025, 0.975)] if sim else None,
                early=mean(r[2] for r in table) if table else None,
                pretrend=mean(r[3] for r in table) if table else None,
                pretrend_all=mean(map(mean, past.values())) if past else None,
                largest_matches=0 if biggest is None else table[biggest][0],
                drop_largest=mean(r[1] for i, r in enumerate(table) if i != biggest) if len(table) > 1 else None,
                all_match_bounds=[mean(mean(value[i] for value in values) for values in possible.values())
                                  for i in range(2)] if possible else None, block_rows=table)


def in_collision(tracks, times, senders, time, point):
    for sender in senders:
        start = bisect_left(times[sender], time - 29)
        finish = bisect_right(times[sender], time + 29)
        for at, ap, _ in tracks[sender][start:finish]:
            km = dist(ap, point)
            if 3 <= km < 40 and abs(at - time) <= km / 1.5 + 2:
                return True
    return False


def calibration(tracks, times, history, broad, rivals, roots):
    samples, excluded, counts = set(), Counter(), defaultdict(Counter)
    for b, k in sorted(broad):
        start = times[b][k]
        cut = start + median(history[b][k][0::2]) / 2
        if k + 1 < len(times[b]) and times[b][k + 1] <= cut:
            excluded["receiver-reported-by-cutoff"] += 1
            continue
        before = times[b][k + 1:k + 6]
        status, original = endpoint(before, start, cut, 1)
        if original is None:
            excluded[status] += 1
            continue
        day = start // 86400
        samples.add(roots[day])

        def register(name, notes, direction=0):
            count = counts[name]
            count["attempts"] += 1
            status, after = endpoint(notes, start, cut, 1)
            if after is None:
                count[status] += 1
            else:
                count["retained"] += 1
                change = after[0] - original[0]
                count["large"] += abs(change) >= 2
                count["recovered"] += change * direction >= 2

        for s in (-1, 1):
            register(f"early_{s}", [before[0] + s, *before[1:]], s)
            register(f"persistent_{s}", [*before[:2], before[2] + s, *(t + 2 * s for t in before[3:])], s)
        for n in range(4):
            after = [t for i, t in enumerate(before) if i != n]
            register("delete", after)
            register(f"delete_{n + 1}", after)
            time, point, _ = tracks[b][k + 1 + n]
            if in_collision(tracks, times, rivals[b, day], time, point):
                register("coincidence_delete", after)
    anchors = counts["persistent_1"]["attempts"]
    remains = counts["delete"]["retained"]
    passed = (anchors >= 200 and len(samples) >= 8 and remains > 0
              and 10 * counts["delete"]["large"] <= remains
              and all(10 * counts[f"persistent_{s}"]["recovered"] >= 9 * anchors
                      and 20 * counts[f"early_{s}"]["large"] <= anchors for s in (-1, 1)))
    return {"anchors": anchors, "blocks": len(samples), "passes": passed, "exclusions": dict(excluded),
            "trials": {key: dict(value) for key, value in counts.items()}}


def verify_equal(independent, original, name):
    if isinstance(independent, dict):
        require(original.keys() >= independent.keys(), f"{name}: missing keys")
        for key in independent:
            verify_equal(independent[key], original[key], f"{name}.{key}")
    elif isinstance(independent, list):
        require(len(independent) == len(original), f"{name}: different lengths")
        for index, (a, b) in enumerate(zip(independent, original)):
            verify_equal(a, b, f"{name}[{index}]")
    elif isinstance(independent, float):
        require(isclose(independent, original, abs_tol=1e-10), f"{name}: {independent} != {original}")
    else:
        require(independent == original, f"{name}: {independent} != {original}")


def review_checks(matches, rows):
    signs = Counter(positive=0, negative=0)
    block_signs = defaultdict(list)
    for (exposed, control), (block, follow_up) in zip(matches, rows, strict=True):
        if all(arm["status"] == "complete" for arm in follow_up):
            positive = exposed[5] > 0
            require(positive == (control[5] > 0), "matched cadence signs differ")
            signs["positive" if positive else "negative"] += 1
            block_signs[block].append(positive)

    regular = {}
    for gap in (14, 21):
        marks = [gap * i for i in range(1, 6)]
        _, original = endpoint(marks, 0, gap / 2, 1)
        retained = []
        for index in range(4):
            _, after = endpoint(marks[:index] + marks[index + 1:], 0, gap / 2, 1)
            if after is not None:
                retained.append(after[0] - original[0])
        regular[gap] = {"retained": len(retained), "large": sum(abs(d) >= 2 for d in retained)}

    return {"complete_matches_by_sign": dict(signs),
            "equal_block_positive_fraction": mean(map(mean, block_signs.values())),
            "regular_deletions_by_gap": regular}


def recount(notes, cases, review_diagnostics=False):
    tracks = read_input(notes)
    times = [[mark[0] for mark in track] for track in tracks]
    scope, historical = pair_days(tracks, times)
    history = [[past_gaps(t, k) for k in range(len(t))] for t in times]
    rivals, broad = defaultdict(set), set()
    for (b, a), days in scope.items():
        for day in days:
            rivals[b, day].add(a)
    for b, day in rivals:
        broad.update((b, k) for k in range(bisect_left(times[b], day * 86400),
                                         bisect_left(times[b], (day + 1) * 86400)) if history[b][k])
    report = {"historical": historical, "broad_history_anchors": len(broad)}
    saved = json.loads(cases.read_text(encoding="utf-8")) if cases else None
    diagnostics = None
    for name, error, clock in (("main", 0.5, 1), ("position", 2.0, 1), ("clock", 0.5, 2)):
        counts, exposed, controls, denied = collect(tracks, times, rivals, history, scope, error, clock)
        matches, unmatched = assign(exposed, controls, tracks)
        roots = components(times, scope, broad, matches)
        rows = [[roots[times[a[1]][a[2]] // 86400],
                 [measured(tracks, times, o, error, clock) for o in (a, b)]] for a, b in matches]
        report[name] = dict(totals(rows), opportunities=dict(counts),
                            unmatched=dict(Counter(row[2] for row in unmatched)))
        if name == "main":
            report["calibration"] = calibration(tracks, times, history, broad, rivals, roots)
            if review_diagnostics:
                diagnostics = review_checks(matches, rows)
        if saved:
            verify_equal(rows, saved["cases"][name]["matches"], f"{name}.matches")
            verify_equal(unmatched, saved["cases"][name]["unmatched"], f"{name}.unmatched")
            verify_equal(denied, saved["cases"][name]["refused"], f"{name}.refused")
    if saved:
        verify_equal(report, saved["summary"], "summary")
    if diagnostics is not None:
        report["post_hoc_review"] = diagnostics
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--review-diagnostics", action="store_true",
                        help="include post hoc cadence sign counts and equal-gap deletion examples")
    args = parser.parse_args()
    print(json.dumps(recount(args.notes, args.cases, args.review_diagnostics), sort_keys=True))
