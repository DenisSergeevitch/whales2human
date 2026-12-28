"""Replay the frozen S-GOC directional GPS test and its conditional calibration."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import file_digest
from io import TextIOWrapper
from itertools import combinations, product
import json
import math
from pathlib import Path
from random import Random
from statistics import mean, median
from zipfile import ZipFile

GPS_HASH = "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"
PRESSURE_HASH = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"
WINDOWS = (
    ("2007-03-27", "2007-04-02"), ("2007-04-02", "2007-04-07 20:00"),
    ("2007-04-07 20:00", "2007-05-20"), ("2008-04-20", "2008-04-29 16:00"),
    ("2008-04-29 16:00", "2008-05-20"), ("2008-06-28", "2008-08-01"),
)
MODES = ("utc", "gate", "plant25", "plant50")


def timestamp(value):
    return datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp()


def verify_hash(path, expected):
    with path.open("rb") as handle:
        if file_digest(handle, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected input hash for {path.name}")


def number(value):
    return float(value) if value else math.nan


def load_gps(path):
    verify_hash(path, GPS_HASH)
    obs = defaultdict(dict)
    devices, owners = defaultdict(set), defaultdict(set)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            counts["source rows"] += 1
            x, y = number(row["location-long"]), number(row["location-lat"])
            if (row["visible"].lower() == "false" or row["manually-marked-outlier"].lower() == "true"
                    or not all(map(math.isfinite, (x, y))) or not number(row["gps:satellite-count"]) >= 5):
                counts["fix quality excluded"] += 1
                continue
            whale, tag = row["individual-local-identifier"], row["tag-local-identifier"]
            time = timestamp(row["timestamp"])
            obs[(whale, tag)][time] = (111.195 * math.cos(math.radians(27.5)) * (x + 111.5),
                                         111.195 * (y - 27.5))
            devices[whale, time].add(tag)
            owners[tag, time].add(whale)
    tracks = {}
    for key, values in sorted(obs.items(), key=lambda item: item[0][::-1]):
        whale, tag = key
        kept = [(t, pos) for t, pos in sorted(values.items())
                if len(devices[whale, t]) == len(owners[tag, t]) == 1]
        counts["conflicting stamps excluded"] += len(values) - len(kept)
        if kept:
            tracks[key] = tuple(zip(*kept))
    return tracks, dict(counts)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def scale(a, factor):
    return (a[0] * factor, a[1] * factor)


def subtract(a, b):
    return (a[0] - b[0], a[1] - b[1])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def rotate(point, degrees):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    x, y = point
    return c * x - s * y, s * x + c * y


def past(track, origin):
    times, points = track
    i = bisect_right(times, origin) - 1
    if i < 1 or origin - times[i] > 2700:
        return None, "fresh fix"
    left = bisect_left(times, times[i] - 6300, 0, i)
    right = bisect_right(times, times[i] - 2700, left, i)
    if left == right:
        return None, "prior fix"
    previous = min(range(left, right), key=lambda j: (abs(times[i] - times[j] - 3600), times[j]))
    velocity = scale(subtract(points[i], points[previous]), 3600 / (times[i] - times[previous]))
    if not 0.72 <= math.hypot(*velocity) <= 14.4:
        return None, "prior speed"
    return (add(points[i], scale(velocity, (origin - times[i]) / 3600)), velocity), None


def bracket(times, target):
    j = bisect_left(times, target)
    if j < len(times) and times[j] == target:
        return (j, j, 0.0)
    if j == 0 or j == len(times) or times[j] - times[j - 1] > 5400:
        return None
    return (j - 1, j, (target - times[j - 1]) / (times[j] - times[j - 1]))


def interpolate(a, b, fraction):
    return add(a, scale(subtract(b, a), fraction))


def angles(positions, prior):
    result = []
    for start, end in zip(positions, positions[1:]):
        x, y = subtract(end, start)
        magnitude = math.hypot(x, y)
        result.append(0.0 if magnitude < 0.05 else
                      (prior[0] * y - prior[1] * x) / (math.hypot(*prior) * magnitude))
    return result


def groups_from_context(context):
    parents = list(range(len(WINDOWS)))

    def root(i):
        while parents[i] != i:
            i = parents[i]
        return i

    for labels in context.values():
        if labels:
            first = min(labels)
            for label in labels:
                a, b = sorted((root(first), root(label)))
                parents[b] = a
    return {i: root(i) for i in range(len(WINDOWS))}


def scan(tracks, offset, frozen_groups=None):
    rows, misses = [], []
    context = defaultdict(set)
    for win, (start, end) in enumerate(WINDOWS):
        left, right = timestamp(start), timestamp(end)
        partial = {}
        for key, (times, points) in tracks.items():
            i, j = bisect_left(times, left), bisect_left(times, right)
            if i < j:
                partial[key] = (times[i:j], points[i:j])
        for a, b in combinations(partial, 2):
            if a[0] == b[0] or a[1] == b[1]:
                continue
            raw_a, raw_b = partial[a], partial[b]
            track_a = raw_a
            shifted = [(t + offset, pos) for t, pos in zip(*raw_b) if left <= t + offset < right]
            if not shifted:
                continue
            track_b = tuple(zip(*shifted))
            first = max(left, track_a[0][0], track_b[0][0])
            last = min(right - 1, track_a[0][-1] + 2700, track_b[0][-1] + 2700)
            for t in range(math.ceil(first / 3600) * 3600, math.floor(last / 3600) * 3600 + 1, 3600):
                locator = (win, a, b, t)
                pa, err_a = past(track_a, t)
                pb, err_b = past(track_b, t)
                if err_a or err_b:
                    misses.append((*locator, err_a or err_b))
                    continue
                delta = subtract(pa[0], pb[0])
                distance = math.hypot(*delta)
                if not 0.5 <= distance <= 5:
                    misses.append((*locator, "distance"))
                    continue
                context[a[0]].add(win)
                context[b[0]].add(win)
                common = scale(add(pa[1], pb[1]), 0.5)
                speed = math.hypot(*common)
                if speed < 1.44:
                    misses.append((*locator, "mean speed"))
                    continue
                axis = scale(common, 1 / speed)
                gap = dot(delta, axis)
                if abs(gap) < 0.25:
                    misses.append((*locator, "longitudinal gap"))
                    continue
                sign = 1 if gap > 0 else -1
                guards = [rotate(axis, degrees) for degrees in (-10, 0, 10)]
                if any(sign * dot(delta, ax) <=
                       0.10 + max(abs(dot(pa[1], ax)), abs(dot(pb[1], ax))) / 30 for ax in guards):
                    misses.append((*locator, "position and clock guard"))
                    continue
                if t + 7200 >= right:
                    misses.append((*locator, "window end"))
                    continue
                sides = []
                for tr, prior in ((track_a, pa), (track_b, pb)):
                    brackets = [bracket(tr[0], target) for target in (t, t + 3600, t + 7200)]
                    if any(item is None for item in brackets):
                        break
                    sampled = [interpolate(tr[1][i], tr[1][j], w) for i, j, w in brackets]
                    sample_times = [(tr[0][i], tr[0][j], w) for i, j, w in brackets]
                    sides.append((angles(sampled, prior[1]), sample_times))
                if len(sides) < 2:
                    misses.append((*locator, "outcome coverage"))
                    continue
                rows.append(dict(loc=locator, front=0 if gap > 0 else 1, distance=distance,
                                 axis=axis, prior=(pa, pb), values=(sides[0][0], sides[1][0]),
                                 times=(sides[0][1], sides[1][1])))
    groups = frozen_groups if frozen_groups is not None else groups_from_context(context)
    for row in rows:
        row["group"] = groups[row["loc"][0]]
    return rows, misses, groups


def match(rows):
    dyads = defaultdict(list)
    for i, row in enumerate(rows):
        dyads[(row["group"], *row["loc"][1:3])].append(i)
    picks = []
    for ids in dyads.values():
        candidates = []
        for i, j in combinations(ids, 2):
            a, b = rows[i], rows[j]
            if a["front"] == b["front"]:
                continue
            t1, t2 = sorted((a["loc"][3], b["loc"][3]))
            gap = abs(a["distance"] - b["distance"])
            if t2 - t1 <= 86400 and gap <= 1 and dot(a["axis"], b["axis"]) >= math.sqrt(0.5):
                candidates.append((t2 - t1, gap, t1, t2, i, j))
        used = set()
        for _, _, _, _, i, j in sorted(candidates):
            if i not in used and j not in used:
                picks.append((i, j))
                used.update((i, j))
    return picks


def load_phase(path, rows):
    verify_hash(path, PRESSURE_HASH)
    needed = defaultdict(set)
    for row in rows:
        _, a, b, t = row["loc"]
        for key in (a, b):
            needed[key].add(t)
    bins = defaultdict(dict)
    duplicates = defaultdict(set)
    with ZipFile(path) as archive:
        member, = [name for name in archive.namelist()
                   if name.endswith("-accessory.csv") and not name.startswith("__")]
        with TextIOWrapper(archive.open(member), encoding="utf-8-sig") as handle:
            for row in csv.DictReader(handle):
                key = (row["individual-local-identifier"], row["tag-local-identifier"])
                if key not in needed or row["visible"].lower() == "false":
                    continue
                time_text = row["timestamp"]
                if time_text[14:16] not in ("00", "59"):
                    continue
                t = timestamp(time_text)
                origin = math.ceil(t / 3600) * 3600
                if origin not in needed[key] or origin - t > 60:
                    continue
                depth = -number(row["bar:barometric-depth"])
                if not math.isfinite(depth):
                    continue
                index = key, origin
                if t in bins[index]:
                    duplicates[index].add(t)
                bins[index][t] = depth
    phases = {}
    for index, values in bins.items():
        clean = [depth for t, depth in values.items() if t not in duplicates[index]]
        if len(clean) >= 55:
            depth = median(clean)
            phases[index] = "shallow" if depth < 10 else ("deep" if depth > 200 else "middle")
    for row in rows:
        _, a, b, t = row["loc"]
        codes = [phases.get((key, t), "unknown") for key in (a, b)]
        row["phase"] = "unknown" if "unknown" in codes else str(codes.count("deep"))


def ordered(values, front):
    f, r = values[front], values[1 - front]
    return f[0] * r[1], r[0] * f[1]


def units(rows, picks):
    return [(i, j) for i, j in picks] if picks is not None else [(i,) for i in range(len(rows))]


def grouped(rows, index_units, values):
    dyads = defaultdict(list)
    for ids in index_units:
        row = rows[ids[0]]
        dyads[(row["group"], *row["loc"][1:3])].append(mean(values[i] for i in ids))
    groups = defaultdict(list)
    for (group, *pair), scores in dyads.items():
        groups[group].append(mean(scores))
    return {g: mean(values) for g, values in sorted(groups.items())}


def row_values(rows):
    directed = [ordered(row["values"], row["front"]) for row in rows]
    return directed, [a - b for a, b in directed]


def describe(rows, picks):
    direct, scores = row_values(rows)
    ix = units(rows, picks)
    groups = grouped(rows, ix, scores)
    den = [i for item in ix for i in item]
    groups_n = Counter(rows[i]["group"] for i in den)
    out = dict(hours=len(den), groups=len(groups), group_hours=dict(groups_n),
               by_window=dict(Counter(rows[i]["loc"][0] for i in den)),
               by_phase=dict(Counter(rows[i].get("phase", "unknown") for i in den)),

               dyads=len({rows[i]["loc"][1:3] for i in den}),
               forward=None, reverse=None, score=None, fixed_lower=None, group_scores=groups)
    if not groups:
        return out
    out["forward"] = mean(grouped(rows, ix, [a for a, _ in direct]).values())
    out["reverse"] = mean(grouped(rows, ix, [b for _, b in direct]).values())
    out["score"] = mean(groups.values())
    out["fixed_lower"] = mean(grouped(rows, ix,
        [score if row["front"] == 0 else -score for row, score in zip(rows, scores)]).values())
    out["leave_one_out"] = {g: mean(v for k, v in groups.items() if g != k) for g in groups} if len(groups) > 1 else {}
    if picks is None:
        out["phase_scores"] = {
            phase: mean(grouped(rows, [(i,) for i in den if rows[i].get("phase", "unknown") == phase],
                                scores).values())
            for phase in out["by_phase"]
        }
    out["sign_yardstick"] = mean(
        mean(sign * v for sign, v in zip(signs, groups.values())) >= out["score"] - 1e-12
        for signs in product((-1, 1), repeat=len(groups)))
    return out


def sample_path(position, velocity, at, turn, private_sign, sign):
    if at <= 0:
        return add(position, scale(velocity, at))
    point, now = position, 0.0
    for when, angle in sorted(((0.5, private_sign * 7), (turn, sign * 35))):
        if when > at:
            break
        point = add(point, scale(velocity, when - now))
        velocity = rotate(velocity, angle)
        now = when
    return add(point, scale(velocity, at - now))


def quantile(values, q):
    return sorted(values)[math.ceil(q * len(values)) - 1]


def prepare_probes(rows):
    for row in rows:
        f = row["front"]
        front, rear = row["prior"][f], row["prior"][1 - f]
        axis = row["axis"]
        row["gate_start"] = dot(subtract(front[0], rear[0]), axis)
        row["front_speed"] = dot(front[1], axis)
        row["rear_speed"] = dot(rear[1], axis)


def calibrate(rows, picks):
    if not rows:
        return {}
    prepare_probes(rows)
    denominator = {"broad": units(rows, None), "matched": units(rows, picks)}
    draws = {d: defaultdict(list) for d, ids in denominator.items() if ids}
    blocks = sorted({(row["group"], row["loc"][3] // 21600) for row in rows})
    tag_blocks = sorted({(row["group"], row["loc"][3] // 21600, key[1])
                         for row in rows for key in row["loc"][1:3]})
    tags = sorted({key[2] for key in tag_blocks})
    fixes = sorted({(key[1], t) for row in rows
                    for key, samples in zip(row["loc"][1:3], row["times"])
                    for a, b, _ in samples for t in (a, b)})
    for seed in range(192900, 193300):
        rng = Random(seed)
        block = {key: (rng.random(), rng.choice((-1, 1)), rng.random()) for key in blocks}
        private = {key: rng.choice((-1, 1)) for key in tag_blocks}
        offset = {tag: rng.uniform(-60, 60) for tag in tags}
        noise = {key: (rng.gauss(0, .05), rng.gauss(0, .05)) for key in fixes}
        for clock in ("zero", "drift"):
            directions = {m: [] for m in MODES}
            for row in rows:
                _, a, b, origin = row["loc"]
                block_id = (row["group"], origin // 21600)
                u, sign, selector = block[block_id]
                gate_gap = row["gate_start"] + u * row["front_speed"]
                gate = (gate_gap / row["rear_speed"] if gate_gap >= 0 and row["rear_speed"] > 0 else math.inf)
                if gate > 2:
                    gate = math.inf
                values = []
                for i, key in enumerate((a, b)):
                    is_front = i == row["front"]
                    turns = (u, (u if row["front_speed"] > 0 else math.inf) if is_front else gate,
                             u + (not is_front and selector < .25), u + (not is_front and selector < .50))
                    pos, vel = row["prior"][i]
                    tag = key[1]
                    delta = offset[tag] if clock == "drift" else 0.0
                    private_turn = private[(*block_id, tag)]
                    by_turn = {}
                    for turn in set(turns):
                        unique = {t for left, right, _ in row["times"][i] for t in (left, right)}
                        observed = {t: add(sample_path(pos, vel, (t - origin - delta) / 3600, turn,
                                                       private_turn, sign), noise[tag, t]) for t in unique}
                        triplet = [interpolate(observed[l], observed[r], w) for l, r, w in row["times"][i]]
                        by_turn[turn] = angles(triplet, vel)
                    values.append([by_turn[turn] for turn in turns])
                for mode, a_angles, b_angles in zip(MODES, *values):
                    f, r = ordered((a_angles, b_angles), row["front"])
                    directions[mode].append(f - r)
            for kind, results in draws.items():
                for mode, scores in directions.items():
                    group = grouped(rows, denominator[kind], scores)
                    fixed = [s if row["front"] == 0 else -s for row, s in zip(rows, scores)]
                    fixed_mean = mean(grouped(rows, denominator[kind], fixed).values())
                    loo_positive = (len(group) >= 3 and all(mean(v for k, v in group.items() if g != k) > 0
                                                               for g in group))
                    results[clock, mode].append((mean(group.values()), loo_positive, fixed_mean))
    return {name: summarize_draws(draw) for name, draw in draws.items()}


def summarize_draws(draw):
    nulls = [(c, m) for c in ("zero", "drift") for m in ("utc", "gate")]
    envelope = max(quantile([s for s, _, _ in draw[key]], .95) for key in nulls)
    limits = []
    for i in range(400):
        limits.append(max(quantile([s for j, (s, _, _) in enumerate(draw[key]) if j != i], .95)
                          for key in nulls))
    summary = {"envelope": envelope, "draws": 400}
    for (clock, mode), values in draw.items():
        scores = [s for s, _, _ in values]
        fixed = [s for _, _, s in values]
        summary[f"{clock}_{mode}"] = {
            "p05": quantile(scores, .05), "p50": quantile(scores, .50), "p95": quantile(scores, .95),
            "fixed_p05": quantile(fixed, .05), "fixed_p50": quantile(fixed, .50), "fixed_p95": quantile(fixed, .95),
            "exceed": sum(s > limits[i] for i, (s, _, _) in enumerate(values)),
            "pass": sum(s >= .05 and s > limits[i] and loo for i, (s, loo, _) in enumerate(values)),
        }
    return summary


def match_signature(rows, pair):
    items = sorted((rows[i]["loc"][3], rows[i]["front"]) for i in pair)
    return (*rows[pair[0]]["loc"][1:3], *items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("private_cases", type=Path)
    args = parser.parse_args()
    if args.private_cases.exists() and args.private_cases.resolve() in {
            (args.input_dir / name).resolve() for name in ("gps.csv", "accessory.csv.zip")}:
        parser.error("private case output must differ from the two inputs")
    tracks, quality = load_gps(args.input_dir / "gps.csv")
    rows, misses, groups = scan(tracks, 0)
    load_phase(args.input_dir / "accessory.csv.zip", rows)
    picks = match(rows)
    summary = dict(quality=quality, broad=describe(rows, None), matched=describe(rows, picks),
                   excluded=dict(Counter(miss[-1] for miss in misses)), groups_by_window=groups)
    chosen = {i for pair in picks for i in pair}
    front_roles = defaultdict(set)
    for row in rows:
        front_roles[row["loc"][1:3]].add(row["front"])
    status = []
    for i, row in enumerate(rows):
        status.append("matched" if i in chosen else
                      ("unpaired role match" if len(front_roles[row["loc"][1:3]]) > 1 else "fixed role"))
    summary["unmatched"] = dict(Counter(label for label in status if label != "matched"))
    summary["fixed_role_only"] = describe(
        [row for row, label in zip(rows, status) if label == "fixed role"], None)
    match_sets = {0: {match_signature(rows, pair): pair for pair in picks}}
    nominal = match_sets[0].keys()
    nominal_dyads = {signature[:2] for signature in nominal}
    replay_rows = {0: rows}
    clocks = {}
    for delta in (-120, 120):
        alternative, excluded, _ = scan(tracks, delta, groups)
        matches = match(alternative)
        replay_rows[delta] = alternative
        match_sets[delta] = {match_signature(alternative, pair): pair for pair in matches}
        shifted = match_sets[delta].keys()
        shifted_dyads = {signature[:2] for signature in shifted}
        alt_roles = {row["loc"]: row["front"] for row in alternative}
        main_roles = {row["loc"]: row["front"] for row in rows}
        summary[str(delta)] = dict(broad=describe(alternative, None), matched=describe(alternative, matches),
                                   matched_dyads_lost=len(nominal_dyads - shifted_dyads),
                                   matched_dyads_gained=len(shifted_dyads - nominal_dyads),
                                   matches_lost=len(nominal - shifted),
                                   matches_gained=len(shifted - nominal),
                                   role_flipped=sum(main_roles[k] != alt_roles[k] for k in main_roles.keys() & alt_roles.keys()),
                                   row_lost=len(main_roles.keys() - alt_roles.keys()),
                                   row_gained=len(alt_roles.keys() - main_roles.keys()))
        clocks[delta] = dict(rows=[dict(loc=r["loc"], front=r["front"], values=r["values"])
                                    for r in alternative], misses=excluded, matches=matches)
    common = nominal & match_sets[-120].keys() & match_sets[120].keys()
    for delta, pairs in match_sets.items():
        report = summary if delta == 0 else summary[str(delta)]
        report["same_matches"] = describe(
            replay_rows[delta], [pair for signature, pair in pairs.items() if signature in common])
    summary["calibration"] = calibrate(rows, picks)
    summary["verdict"] = "insufficient role-switch support"
    if summary["matched"]["groups"] >= 3:
        observed = summary["matched"]["score"]
        fitted = summary["calibration"]["matched"]
        enough = all(fitted[f"{clock}_plant25"]["pass"] >= 320 for clock in ("zero", "drift"))
        clean = all(fitted[f"{clock}_{mode}"]["pass"] <= 40
                    for clock in ("zero", "drift") for mode in ("utc", "gate"))
        positive = (observed >= .05 and observed > fitted["envelope"]
                    and all(v > 0 for v in summary["matched"]["leave_one_out"].values())
                    and all((summary[str(d)]["matched"]["score"] or 0) > 0 for d in (-120, 120)))
        summary["verdict"] = ("directional pattern nominated" if positive else
                              ("planted contrast distinguishable; observed rule missed" if enough and clean else
                               "directional contrast unresolved"))
    private_rows = [dict(loc=r["loc"], front=r["front"], values=r["values"], pressure=r["phase"],
                         status=status[i])
                    for i, r in enumerate(rows)]
    by_tag = defaultdict(list)
    for i, row in enumerate(rows):
        forward, reverse = ordered(row["values"], row["front"])
        for tag in row["loc"][1:3]:
            by_tag[tag[1]].append((status[i], forward - reverse))
    tag_details = {tag: dict(hours=len(items), status=dict(Counter(label for label, _ in items)),
                             unweighted_score=mean(value for _, value in items))
                   for tag, items in sorted(by_tag.items())}
    with args.private_cases.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(dict(rows=private_rows, misses=misses, matches=picks, clocks=clocks, tags=tag_details,
                       summary=summary),
                  handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
