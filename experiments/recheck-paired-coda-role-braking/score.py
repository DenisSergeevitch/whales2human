"""Frozen paired coda role comparison. Optional fourth path receives the private audit."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import product
import json
from math import ceil, floor
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06

DEPS = (
    ("2015-03-19", "sw15_078a", "sw15_078c", Decimal("-2466.838")),
    ("2015-03-31", "sw15_090a", "sw15_090b", Decimal("-1449.715")),
    ("2015-04-01", "sw15_091a", "sw15_091b", Decimal("-2000.202")),
)
WEAR = {
    "sw15_078a": (0, 35538, None), "sw15_078c": (0, 36143, 163460),
    "sw15_090a": (0, 36851, None), "sw15_090b": (0, 32423, None),
    "sw15_091a": (0, 31504, 64320), "sw15_091b": (5373, 29500, None),
}
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SCALE = (0.50, 0.25, 10.0) * 2
EPS = Decimal("0.002000000001")
CLOCK = Decimal("0.5")


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    start: Decimal
    gaps: tuple
    role: str

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def stretch(self):
        return self.gaps[3] > self.gaps[2]


@dataclass
class Issue:
    day: str
    a: Mark
    b: Mark
    j: tuple
    u: tuple
    day_time: Decimal
    features: tuple
    directions: tuple
    lead: tuple
    burst: int = 0
    main: tuple | None = None
    shifts: tuple = ()
    own_other: bool = False
    any_other: bool = False

    @property
    def stratum(self):
        return self.day, self.b.tag, *self.directions

    @property
    def flag(self):
        return self.b.stretch


def pinned(path, digest):
    with path.open("rb") as stream:
        checksum = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    if checksum.hexdigest() != digest:
        raise ValueError(f"Input SHA-256 differs for {path.name}")
    return path


def inputs(csv_path, folders):
    with pinned(csv_path, RETAG_SHA).open(encoding="utf-8-sig", newline="") as stream:
        calls = defaultdict(list)
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = "sw15_" + row["Tag"][2:]
            if tag not in WEAR:
                continue
            count = int(row["nClicks"])
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, count))
            focal, whale = row["Focal"], row["Whale"]
            role = "A" if (focal, whale) == ("1.0", "1") else (
                "B" if focal == "0.0" and whale not in ("", "1") else "?")
            calls[tag].append(Mark(line, tag, Decimal(row["TsTo"]), gaps, role))
    pins = {}
    for line in Path(__file__).with_name("plan.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| sw15_"):
            filename, digest = (part.strip() for part in line.split("|")[1:3])
            pins[filename] = digest
    paths = {}
    for tag in WEAR:
        name = f"{tag}prh10.mat"
        matches = [folder / name for folder in dict.fromkeys(folders) if (folder / name).is_file()]
        if not matches:
            raise FileNotFoundError(name)
        for path in matches:
            pinned(path, pins[name])
        paths[tag] = matches[0]
    return calls, paths


def pressure(paths):
    depths = {}
    for tag, path in paths.items():
        data = s06.loadmat(path, repair=("faults", "end"), squeeze_me=True,
                           variable_names=["p", "fs"])
        if data["fs"] != 10:
            raise ValueError(f"Expected 10 Hz on {tag}")
        depth = np.asarray(data["p"], dtype=float)
        start, stop, mask = WEAR[tag]
        depth[:start * 10] = np.nan
        depth[stop * 10:] = np.nan
        if mask is not None:
            depth[mask] = np.nan
        depths[tag] = depth
    return depths


def acoustic_pool(calls):
    return [mark for mark in calls if 2 <= len(mark.gaps) <= 40
            and all(g.is_finite() and g > 0 for g in mark.gaps)]


def linked(first, second, offset, counts, audit):
    compatible = [(x, y) for x, y in product(acoustic_pool(first), acoustic_pool(second))
                  if len(x.gaps) == len(y.gaps)
                  and all(abs(g - h) <= EPS for g, h in zip(x.gaps, y.gaps))]
    edges = [(x, y) for x, y in compatible if
             max(abs(y.start - x.start - offset), abs(y.end - x.end - offset)) <= CLOCK]
    degree = Counter(mark.line for edge in edges for mark in edge)
    double = {mark.line for x, y in compatible if x.role == y.role == "A" for mark in (x, y)}
    have_wearers = all(any(mark.role == "A" for mark in seq) for seq in (first, second))
    counts["compatible_clock_links"] = len(edges)
    counts["compatible_gap_pairs"] = len(compatible)
    edge_keys = {(x.line, y.line) for x, y in edges}
    audit.extend((x.line, y.line, "clock") for x, y in compatible
                 if (x.line, y.line) not in edge_keys)
    for x, y in edges:
        if max(degree[x.line], degree[y.line]) != 1:
            counts["ambiguous"] += 1
            audit.append((x.line, y.line, "ambiguous"))
        elif {x.role, y.role} != {"A", "B"}:
            counts["roles"] += 1
            audit.append((x.line, y.line, "roles"))
        elif x.line in double or y.line in double:
            counts["opposite_wearer_conflict"] += 1
            audit.append((x.line, y.line, "opposite_wearer_conflict"))
        elif not have_wearers:
            counts["unverified_wearer_credit"] += 1
            audit.append((x.line, y.line, "unverified_wearer_credit"))
        elif len(x.gaps) != 4:
            counts["other_click_count"] += 1
            audit.append((x.line, y.line, "other_click_count"))
        elif x.stretch != y.stretch:
            counts["discordant_flag"] += 1
            audit.append((x.line, y.line, "discordant_flag"))
        else:
            counts["five_click_links"] += 1
            yield (x, y) if x.role == "A" else (y, x)


def finite(depth, start, stop):
    return 0 <= start <= stop < depth.size and bool(np.isfinite(depth[start:stop + 1]).all())


def displacement(depth, tick):
    medians = np.median(depth[tick - 49:tick + 1].reshape(5, 10), axis=1)
    return float(medians[-1] - medians[0])


def history(depth, end):
    if not finite(depth, end - 149, end):
        return None
    recent, previous, earlier = (displacement(depth, end - lag) for lag in (0, 50, 100))
    sign = int(np.sign(recent))
    braking = sign * (previous - recent)
    lead = sign * (2 * previous - earlier - recent)
    return (recent, braking, float(depth[end])), sign, lead


def make_issue(day, a, b, first, offset, depths):
    j = tuple(ceil(10 * (mark.start - Decimal("0.8"))) - 1 for mark in (a, b))
    b_issue = b.end + 1
    a_to_b = offset if a.tag == first else -offset
    u = floor(10 * (b_issue - a_to_b)) + 50, floor(10 * b_issue) + 50
    histories = [history(depths[mark.tag], end) for mark, end in zip((a, b), j)]
    if any(record is None for record in histories):
        return "missing_history"
    features, directions, lead = zip(*histories)
    if 0 in directions:
        return "zero_direction"
    if any(target < end + 50 for end, target in zip(j, u)):
        return "early_target"
    prefix = [history(depths[mark.tag][:end + 1], end) for mark, end in zip((a, b), j)]
    if prefix != histories:
        raise AssertionError("A later sample changed history")
    common_time = b_issue if b.tag == first else b_issue - offset
    return Issue(day, a, b, j, u, common_time, sum(features, ()), directions, lead)


def put_in_bursts(issues):
    previous = None
    burst = 0
    for issue in sorted(issues, key=lambda case: (case.day, case.day_time, case.b.line)):
        if (previous is None or previous.day != issue.day
                or issue.day_time - previous.day_time >= 5):
            burst += 1
        issue.burst = burst
        previous = issue


def greedy(issues):
    by_stratum = defaultdict(list)
    for issue in issues:
        by_stratum[issue.stratum].append(issue)
    candidates = []
    for group in by_stratum.values():
        for stretched, other in product((i for i in group if i.flag), (i for i in group if not i.flag)):
            gap = abs(stretched.day_time - other.day_time)
            if 5 <= gap <= 60:
                distance = sum(((x - y) / scale) ** 2
                               for x, y, scale in zip(stretched.features, other.features, SCALE))
                candidates.append((distance, gap, stretched.b.line, other.b.line, stretched, other))
    used = set()
    matches = []
    for distance, _, left, right, stretched, other in sorted(candidates, key=lambda item: item[:4]):
        if left not in used and right not in used:
            used.update((left, right))
            matches.append((stretched, other, distance))
    return matches


def outcome(issue, depths, delta=0):
    result = []
    for index, (mark, end, target) in enumerate(zip((issue.a, issue.b), issue.j, issue.u)):
        target += delta if index == 0 else 0
        depth = depths[mark.tag]
        if not finite(depth, end + 1, target):
            return None
        recent, brake = issue.features[3 * index:3 * index + 2]
        loss = issue.directions[index] * (recent - displacement(depth, target))
        result.append(loss - (target - end) / 50 * brake)
    return tuple(result)


def annotate_followup(issues, depths, calls):
    for issue in issues:
        issue.main = outcome(issue, depths)
        issue.shifts = (outcome(issue, depths, -5), outcome(issue, depths, 5))
        lo, hi = Decimal(issue.j[1]) / 10, Decimal(issue.u[1]) / 10
        for mark in calls[issue.b.tag]:
            if (mark.line != issue.b.line and mark.start.is_finite()
                    and all(g.is_finite() for g in mark.gaps)
                    and mark.start <= hi and mark.end >= lo):
                issue.any_other = True
                issue.own_other |= mark.role == "A"


def pair_delta(stretch, other):
    a, b = (left - right for left, right in zip(stretch, other))
    return b, a, b - a


def vector_mean(rows):
    return tuple(mean(column) for column in zip(*rows)) if rows else None


def matched_summary(matches, get=lambda issue: issue.main, plant=False):
    bursts = defaultdict(list)
    for stretch, other, _ in matches:
        left, right = get(stretch), get(other)
        if left is None or right is None:
            continue
        delta = pair_delta((left[0], left[1] + 0.10) if plant else left, right)
        for issue in (stretch, other):
            bursts[issue.day, issue.burst].append(delta)
    dates = defaultdict(list)
    for (day, _), votes in bursts.items():
        dates[day].append(vector_mean(votes))
    by_date = {day: vector_mean(rows) for day, rows in sorted(dates.items())}
    return {"means": vector_mean(list(by_date.values())), "dates": by_date,
            "bursts": len(bursts)}


def broader(issues, mode):
    strata = defaultdict(list)
    for issue in issues:
        if issue.main is not None:
            strata[issue.stratum].append(issue)
    days = defaultdict(list)
    included = {}
    for key, events in sorted(strata.items()):
        rows = sorted(events, key=lambda issue: (issue.day_time, issue.b.line))
        flags = [case.flag for case in rows]
        if not any(flags) or all(flags):
            continue
        if mode == "rotated":
            flags = flags[-1:] + flags[:-1]
        classes = [[], []]
        for flag, case in zip(flags, rows):
            observed = case.lead if mode == "lead" else case.main
            if mode == "planted" and case.flag:
                observed = (observed[0], observed[1] + .10)
            classes[flag].append(observed)
        included["/".join(map(str, key))] = [len(group) for group in classes]
        days[key[0]].append(pair_delta(vector_mean(classes[1]), vector_mean(classes[0])))
    groups = {day: vector_mean(rows) for day, rows in sorted(days.items())}
    return {"means": vector_mean(list(groups.values())), "dates": groups, "mixed_strata": included}


def support(matches, statistic):
    dates = Counter(left.day for left, _, _ in matches)
    return (len(matches) >= 10 and sum(n >= 2 for n in dates.values()) >= 2
            and statistic["bursts"] >= 8)


def positive(means):
    return means is not None and means[0] > 0 and means[2] > 0


def stability(matches, plant=False):
    def evaluate(rows):
        return matched_summary(rows, plant=plant)["means"]
    single = [evaluate(matches[:index] + matches[index + 1:]) for index in range(len(matches))]
    bursts = {i.burst for match in matches for i in match[:2]}
    burst = [evaluate([m for m in matches if omitted not in (m[0].burst, m[1].burst)])
             for omitted in sorted(bursts)]
    return single, burst


def decision(matches, primary, lead, robust):
    if not support(matches, primary):
        return "insufficient support"
    b, a, excess = primary["means"]
    if b <= 0 or excess <= 0 or excess <= lead["means"][2]:
        return "directional forecast failed"
    if (b >= .10 and excess >= .10 and b - max(a, 0) >= .10
            and excess - lead["means"][2] >= .05
            and all(positive(means) for means in [*primary["dates"].values(), *robust])):
        return "exploratory candidate"
    return "inconclusive"


def table(issues, frozen, complete, flow):
    main = matched_summary(complete)
    lead = matched_summary(complete, lambda case: case.lead)
    shifts = [[m for m in complete if all(x.shifts[index] is not None for x in m[:2])]
              for index in range(2)]
    variants = [matched_summary(rows, lambda case: case.shifts[index])
                for index, rows in enumerate(shifts)]
    for stats, rows in zip(variants, shifts):
        stats["matches"] = len(rows)
    single, by_burst = stability(complete)
    shifted_means = [score["means"] if len(rows) == len(complete) else None
                     for score, rows in zip(variants, shifts)]
    clean = [m for m in complete if not any(case.own_other for case in m[:2])]
    clean_score = matched_summary(clean)
    clean_score["matches"] = len(clean)
    planted = matched_summary(complete, plant=True)
    planted_single, planted_burst = stability(complete, plant=True)
    planted_shifts = [matched_summary(rows, lambda case: case.shifts[index], plant=True)["means"]
                      if len(rows) == len(complete) else None
                      for index, rows in enumerate(shifts)]

    match_digest = sha256()
    for left, right in sorted((left.b.line, right.b.line) for left, right, _ in frozen):
        match_digest.update(f"{left},{right}\n".encode())
    return {
        "flow": {day: dict(counts) for day, counts in flow.items()},
        "frozen_matches": len(frozen), "complete_matches": len(complete),
        "match_key_sha256": match_digest.hexdigest(),
        "complete_by_date": dict(Counter(left.day for left, _, _ in complete)),
        "matched": main, "lead": lead,
        "matched_by_recipient": {
            tag: dict(matches=len(rows), **matched_summary(rows))
            for tag in sorted({left.b.tag for left, _, _ in complete})
            if (rows := [m for m in complete if m[0].b.tag == tag])
        },
        "mean_signed_scaled_feature_balance": vector_mean([
            tuple((x - y) / scale for x, y, scale in zip(left.features, right.features, SCALE))
            for left, right, _ in complete]),
        "mean_matching_distance_squared": mean([d for _, _, d in complete]) if complete else None,
        "shift_A_minus_5_ticks": variants[0], "shift_A_plus_5_ticks": variants[1],
        "drop_match_ranges": bounds(single), "drop_burst_ranges": bounds(by_burst),
        "without_competing_B_wearer_marks": clean_score,
        "other_B_mark_complete_calls": sum(case.any_other for m in complete for case in m[:2]),
        "other_B_wearer_complete_calls": sum(case.own_other for m in complete for case in m[:2]),
        "broader": {mode: broader(issues, mode) for mode in ("main", "lead", "rotated", "planted")},
        "decision": decision(complete, main, lead, [*single, *by_burst, *shifted_means]),
        "planted": planted,
        "planted_decision": decision(complete, planted, lead, [
            *planted_single, *planted_burst, *planted_shifts]),
    }


def bounds(rows):
    available = [row for row in rows if row is not None]
    return [[min(col), max(col)] for col in zip(*available)]


def run(csv_path, folders, audit_path=None):
    calls, paths = inputs(csv_path, folders)
    depths = pressure(paths)
    issues, rejected, acoustic_rejected = [], [], []
    flow = {}
    for day, first, second, offset in DEPS:
        counts = flow[day] = Counter()
        counts["source_marks"] = len(calls[first]) + len(calls[second])
        for a, b in linked(calls[first], calls[second], offset, counts, acoustic_rejected):
            case = make_issue(day, a, b, first, offset, depths)
            if isinstance(case, str):
                counts[case, b.stretch] += 1
                rejected.append((a.line, b.line, case))
            else:
                counts[f"history_eligible_{int(case.flag)}"] += 1
                issues.append(case)
        for key in list(counts):
            if isinstance(key, tuple):
                counts[f"{key[0]}_{int(key[1])}"] = counts.pop(key)

    put_in_bursts(issues)
    frozen = greedy(issues)
    annotate_followup(issues, depths, calls)
    # Keeping published links fixed, later call annotations cannot move a match.
    links_before = [(left.b.line, right.b.line, distance) for left, right, distance in frozen]
    for issue in issues:
        before = issue.features, issue.j, issue.u, issue.flag
        old = issue.any_other, issue.own_other
        later_start = issue.b.end + 2
        later = Mark(-1, issue.b.tag, later_start, (Decimal("0.3"),) * 4, "A")
        annotate_followup([issue], depths, {issue.b.tag: [*calls[issue.b.tag], later]})
        if (issue.features, issue.j, issue.u, issue.flag) != before:
            raise AssertionError("A later B annotation changed fixed-link features")
        issue.any_other, issue.own_other = old
    if [(left.b.line, right.b.line, distance) for left, right, distance in greedy(issues)] != links_before:
        raise AssertionError("Follow-up data changed a match")
    complete = [m for m in frozen if m[0].main is not None and m[1].main is not None]
    for issue in issues:
        flow[issue.day][f"target_{'lost' if issue.main is None else 'complete'}_{int(issue.flag)}"] += 1
    for left, right, _ in frozen:
        flow[left.day]["frozen_matches"] += 1
        if left.main is None or right.main is None:
            flow[left.day]["matched_followup_lost"] += 1
    result = table(issues, frozen, complete, flow)
    if audit_path is not None:
        audit_path.write_text(json.dumps({
            "acoustic_rejected": acoustic_rejected,
            "history_rejected": rejected,
            "issues": [{
                "day": i.day, "A_line": i.a.line, "B_line": i.b.line,
                "flag": i.flag, "burst": i.burst, "j": i.j, "u": i.u,
                "features": i.features, "outcomes_A_B": i.main, "lead_A_B": i.lead,
                "any_other_B_mark": i.any_other, "own_other_B_mark": i.own_other,
            } for i in issues],
            "matches": [{
                "stretched": left.b.line, "other": right.b.line, "distance": distance,
                "contrasts_B_A_difference": pair_delta(left.main, right.main)
                if left.main is not None and right.main is not None else None,
            } for left, right, distance in frozen],
        }, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    arguments = [Path(argument) for argument in sys.argv[1:]]
    if len(arguments) not in (3, 4):
        raise SystemExit("usage: score.py RETAG_CSV MAT_DIR OTHER_MAT_DIR [PRIVATE_AUDIT_JSON]")
    print(json.dumps(run(arguments[0], arguments[1:3], *arguments[3:]),
                     indent=2, sort_keys=True, allow_nan=False))
