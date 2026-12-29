"""Independent exact-clock replay of the S130 case ledger."""
import argparse
import csv
import json
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import hypot, isclose
from pathlib import Path
from statistics import mean


PINNED = (
    "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d",
    "e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879",
    "172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f",
)
RECORDS = (
    (81356, 3, 3, "Ali"), (81356, 3, 4, "Daren"),
    (81356, 4, 6, "Ali"), (81356, 4, 5, "Daren"),
    (85452, 8, 8, "Ali"), (85452, 8, 9, "Daren"),
    (85452, 9, 11, "Ali"), (85452, 9, 10, "Daren"),
)
MS = Fraction(1, 1000)


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return list(enumerate(csv.DictReader(stream), 2))


def rational(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def grouped_data(paths):
    optical = defaultdict(list)
    for _, row in load(paths[0]):
        optical[int(row["session_id"]), rational(row["T_H0_clust"])].append(row)
    sessions = {81356: load(paths[1]), 85452: load(paths[2])}
    roster, visible = {}, {}
    for session, scene, track, name in RECORDS:
        role = int(name == "Daren")
        key = (scene, role)
        roster[key] = marks = sorted(
            (rational(r["T_H0"]), line) for line, r in sessions[session]
            if int(r["session_id"]) == session and r["scene_id"] == f"scene{scene}" and rational(r["track"]) == track
        )
        assert all(time is not None for time, _ in marks)
        duplicate = Counter(time for time, _ in marks)
        visible[key] = []
        for time, line in marks:
            rows = optical.get((session, time), ())
            if duplicate[time] > 1 or len(rows) != 1:
                continue
            row, = rows
            clock = rational(row["T_H0_loc"])
            x, y = map(rational, (row["ref_anat_x_fov"], row["ref_anat_y_fov"]))
            gates = (
                row["scene_id"] == f"scene{scene}", rational(row["track"]) == track,
                row["final_ID"].strip() == name,
                rational(row["optical_subset"]) == rational(row["focal"]) == 1,
                clock is not None and abs(clock - time) <= MS,
                x is not None and y is not None,
            )
            if all(gates):
                visible[key].append((time, line, x, y))
    return roster, visible


def window(points, begin, end, *, left_closed=True, right_closed=True):
    times = [point[0] for point in points]
    start = (bisect_left if left_closed else bisect_right)(times, begin)
    stop = (bisect_right if right_closed else bisect_left)(times, end)
    return points[start:stop]


def best_pair(a, b, center):
    interval = (center - 200 * MS, center + 200 * MS)
    ranked = []
    for first, second in product(window(a, *interval), window(b, *interval)):
        offset = abs(first[0] + second[0] - 2 * center)
        lag = abs(first[0] - second[0])
        if offset <= 300 * MS and lag <= 100 * MS:
            ranked.append(((offset, lag, first[0], second[0]), (first, second)))
    return min(ranked)[1] if ranked else None


def label(marks, index, multiples):
    if index < 2:
        return "no_two_prior"
    marks = [marks[j][0] for j in (index - 2, index - 1, index)]
    if any(multiples[time] > 1 for time in marks):
        return "duplicate_time"
    left, right = marks[1] - marks[0], marks[2] - marks[1]
    if min(left, right) >= 50 * MS and max(left, right) <= 150 * MS:
        return "short"
    if min(left, right) >= 200 * MS and max(left, right) <= 350 * MS:
        return "ordinary"
    return "outside_gap_contrast"


def geom(a, b):
    return hypot(a[0] - b[0], a[1] - b[1])


def center(endpoints):
    return tuple((a + b) / 2 for a, b in zip(endpoints[0][2:], endpoints[1][2:]))


def rates(near, before):
    return [
        tuple((p[i] - q[i]) / (p[0] - q[0]) for i in (2, 3))
        for p, q in zip(near, before)
    ]


def score_motion(start, target, speeds):
    sa, sb = (p[2:] for p in start)
    initial_separation = geom(sa, sb)
    direction = ((sa[0] - sb[0]) / initial_separation, (sa[1] - sb[1]) / initial_separation)

    def measure(future_a, future_b):
        a = sum(v * (h - k) for v, h, k in zip(direction, future_a, sa))
        b = sum(v * (h - k) for v, h, k in zip(direction, future_b, sb))
        c = hypot(*((h + k - old_a - old_b) / 2 for h, k, old_a, old_b in zip(future_a, future_b, sa, sb)))
        return (b, initial_separation - geom(future_a, future_b), a, (a + b) / 2, c)

    observed = measure(*(p[2:] for p in target))
    continued = measure(*(
        tuple(x + (last[0] - first[0]) * v for x, v in zip(first[2:], speed))
        for first, last, speed in zip(start, target, speeds)
    ))
    return [observed, continued, tuple(a - b for a, b in zip(observed, continued))]


def rebuild(roster, valid):
    result, cores = {}, {}
    for (scene, role), series in roster.items():
        actor = valid[scene, role]
        partner = valid[scene, 1 - role]
        positions = {p[1]: p for p in actor}
        counter = Counter(t for t, _ in series)
        for ix, (t, line) in enumerate(series):
            key = (scene, role, line)
            group = label(series, ix, counter)
            case = result[key] = {"id": list(key), "group": group}
            if group not in ("short", "ordinary"):
                continue
            if line not in positions:
                case["exclusion"] = "no_initial_a"
                continue
            prior_partner = window(partner, t - 100 * MS, t, right_closed=False)
            if not prior_partner:
                case["exclusion"] = "no_initial_b"
                continue
            initial = (positions[line], prior_partner[-1])
            if initial[0][2:] == initial[1][2:]:
                case["exclusion"] = "zero_initial_separation"
                continue
            past = best_pair(actor, partner, t - Fraction(1, 2))
            if past is None:
                case["exclusion"] = "no_reference_pair"
                continue
            future = best_pair(actor, partner, t + Fraction(1, 2))
            if future is None:
                case["exclusion"] = "no_future_pair"
                continue
            speeds = rates(initial, past)
            one_second = best_pair(actor, partner, t - 1)
            placebo = None
            if (one_second is not None and all(p[0] < q[0] for p, q in zip(one_second, past))
                    and past[0][2:] != past[1][2:]):
                placebo = score_motion(past, initial, rates(past, one_second))[2]
            case.update(
                initial=[p[1] for p in initial], past=[p[1] for p in past], future=[p[1] for p in future],
                scores=score_motion(initial, future, speeds), placebo=placebo,
            )
            cores[key] = (group, initial, past, future, speeds)
    return result, cores


def rebuild_pairs(cores, disjoint, max_target_lag):
    scene_order = (3, 4, 8, 9)
    matched = []
    marked = set()
    for scene in scene_order:
        episodes = []
        available = {
            key: (group, current, history, target, speed)
            for key, (group, current, history, target, speed) in cores.items()
            if key[0] == scene and abs(target[0][0] - target[1][0]) <= max_target_lag
        }
        short_ids = sorted(
            (k for k, v in available.items() if v[0] == "short"),
            key=lambda key: (available[key][1][0][0], key[1]),
        )
        for short_id in short_ids:
            _, now, before, after, speed = available[short_id]
            options = []
            for key, (group, other, old, future, other_speed) in available.items():
                if key[:2] != short_id[:2] or group != "ordinary" or key in marked:
                    continue
                t = now[0][0]
                u = other[0][0]
                if abs(t - u) > 5:
                    continue
                if abs((t - now[1][0]) - (u - other[1][0])) > 50 * MS:
                    continue
                if abs(geom(now[0][2:], now[1][2:]) - geom(other[0][2:], other[1][2:])) > 5:
                    continue
                if geom(center(now), center(other)) > 5 or any(geom(a, b) > 20 for a, b in zip(speed, other_speed)):
                    continue
                windows = [(min(row[0] for row in pre), max(row[0] for row in post))
                           for pre, post in ((before, after), (old, future))]
                if disjoint:
                    left, right = windows
                    if not (left[1] < right[0] or right[1] < left[0]):
                        continue
                    if any(not (high < l or h < low) for low, high in windows for l, h in episodes):
                        continue
                options.append((abs(t - u), u, key, windows))
            if options:
                _, _, choice, windows = min(options)
                marked.add(choice)
                episodes.extend(windows)
                matched.append([list(short_id), list(choice)])
    return matched


def rebuild_coverage(roster, valid):
    cases = []
    for scene, role in roster:
        side = (scene, role)
        other = (scene, 1 - role)
        first = min(roster[side][0][0], roster[other][0][0])
        last = max(roster[side][-1][0], roster[other][-1][0])
        partner = valid[other]
        for point in valid[side]:
            t, line, x, y = point
            if not first + 2 <= t <= last - 1:
                continue
            recent = window(partner, t - 1, t, right_closed=False)
            if not recent:
                continue
            previous = recent[-1]
            distance = geom((x, y), previous[2:])
            present = bool(window(partner, t, t + 1, left_closed=False))
            past = bool(window(partner, t - 2, t - 1, right_closed=False))
            strata = [scene, role, int(t - previous[0] > 250 * MS),
                      int(hypot(*center((point, previous))) > 15), int(len(recent) > 1)]
            cases.append([[scene, role, line], strata, [distance, int(present), int(past)]])
    return cases


def calibrate(cases):
    for name, scenes in (("all", (3, 4, 8, 9)), ("081356", (3, 4)), ("085452", (8, 9))):
        buckets = defaultdict(list)
        for _, stratum, values in cases:
            if stratum[0] in scenes:
                buckets[tuple(stratum)].append(values)
        support = 0
        count = 0
        later_total = earlier_total = 0.0
        for rows in buckets.values():
            later = [[], []]
            earlier = [[], []]
            for distance, ahead, before in rows:
                later[ahead].append(distance)
                earlier[before].append(distance)
            weight = min(map(len, later + earlier))
            if weight:
                support += weight
                count += 1
                later_total += weight * (mean(later[1]) - mean(later[0]))
                earlier_total += weight * (mean(earlier[1]) - mean(earlier[0]))
        found = sum(row[1] for rows in buckets.values() for row in rows)
        earlier_found = sum(row[2] for rows in buckets.values() for row in rows)
        total = sum(map(len, buckets.values()))
        later_effect = later_total / support if support else None
        past_effect = earlier_total / support if support else None
        yield name, total, found, earlier_found, count, support, later_effect, past_effect


def equivalent(left, right):
    if isinstance(left, (tuple, list)):
        return isinstance(right, (tuple, list)) and len(left) == len(right) and all(
            equivalent(a, b) for a, b in zip(left, right)
        )
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return isclose(left, right, rel_tol=1e-12, abs_tol=1e-11)
    return left == right


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs=3, type=Path, metavar="CSV")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    for file, digest in zip(args.inputs, PINNED, strict=True):
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {file.name}")
    roster, valid = grouped_data(args.inputs)
    cases, cores = rebuild(roster, valid)
    pairings = {
        "main": rebuild_pairs(cores, True, 100 * MS),
        "overlap_allowed": rebuild_pairs(cores, False, 100 * MS),
        "lag_50ms": rebuild_pairs(cores, True, 50 * MS),
    }
    coverage = rebuild_coverage(roster, valid)
    if args.cases:
        expected = json.loads(args.cases.read_text(encoding="utf-8-sig"))
        saved = {tuple(record["id"]): record for record in expected["trials"]}
        assert cases.keys() == saved.keys()
        for key, record in cases.items():
            assert record.keys() == saved[key].keys(), key
            assert all(equivalent(value, saved[key][name]) for name, value in record.items()), key
        assert pairings == expected["matches"]
        assert equivalent(coverage, expected["coverage"])
        print("Private ledgers agree for all anchor classifications, retained geometries, match variants and coverage cases.")
    print(f"Validated anchors: {len(cases)}; complete geometry: {len(cores)}")
    for group in ("short", "ordinary"):
        chosen = [record for record in cases.values() if record["group"] == group]
        print(group, len(chosen), dict(Counter(record.get("exclusion", "future_pair") for record in chosen)))
    print("Matched pairs:", {key: len(variant) for key, variant in pairings.items()})
    print("Coverage: file, total, later present, earlier present, common strata, weight, later degrees, earlier degrees")
    for figures in calibrate(coverage):
        print(*figures)


if __name__ == "__main__":
    main()
