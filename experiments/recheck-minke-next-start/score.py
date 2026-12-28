"""Offline, group-held-out forecast from the pinned T-2749 catalogue."""
import argparse
import ast
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import io
from itertools import combinations
import json
from math import sqrt
from pathlib import Path
from statistics import mean, median
import subprocess

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
BLOBS = {
    "dives.csv": "94480e269911179ad7ebdf7aed3b5aa806d99cb5",
    "rows.py": "1f5285c8fe4b0dfc1b36696b3461fe3b47a647c0",
}
DAY_MS = 86_400_000
MATCH = 30_000
HORIZON = 300_000
OFFSETS = (0, -30, -15, 15, 30)
REASONS = (
    "matching_window_open", "nonunique", "outside_event", "already_started",
    "duplicate", "history", "censored",
)


def raw(name):
    content = subprocess.check_output(
        ["git", "show", f"{BASE}:experiments/lunge-step/{name}"]
    )
    blob = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
    if blob != BLOBS[name]:
        raise ValueError(f"Git blob mismatch: {name}")
    return content


def millis(text, scale):
    return int((Decimal(text) * scale).to_integral_value(rounding=ROUND_HALF_UP))


def load():
    table = io.StringIO(raw("dives.csv").decode("utf-8"))
    if "CC BY-NC-SA 4.0" not in table.readline():
        raise ValueError("Dive catalogue attribution is missing")
    origins, dives = {}, defaultdict(list)
    for row in csv.DictReader(table):
        tag = row["tag"]
        origin = millis(row["record_start"], DAY_MS)
        if origin != origins.setdefault(tag, origin):
            raise ValueError(f"Inconsistent tag origin: {tag}")
        start = origin + millis(row["start_s"], 1000)
        end = origin + millis(row["end_s"], 1000)
        if end <= start or (dives[tag] and start < dives[tag][-1][1]):
            raise ValueError(f"Invalid dive sequence: {tag}")
        dives[tag].append((start, end))

    assignments = {
        node.targets[0].id: node.value
        for node in ast.parse(raw("rows.py")).body
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
    }
    events = ast.literal_eval(assignments["EVENTS"])
    groups = {item.arg: ast.literal_eval(item.value) for item in assignments["GROUP"].keywords}
    if len(dives) != 15 or sum(map(len, dives.values())) != 4864:
        raise ValueError("Unexpected dive catalogue size")
    if set(groups.values()) != set("123456") or set(groups) != set("ABCDEFGHIJKL"):
        raise ValueError("Unexpected event inventory")
    return dives, sorted(events, key=lambda event: (event[1], event[0])), groups


def tag_history(dives, index, first):
    if index - first < 3:
        return None
    recent = dives[index - 3:index + 1]
    period = median(later[0] - earlier[0] for earlier, later in zip(recent, recent[1:]))
    rest = median(later[0] - earlier[1] for earlier, later in zip(recent, recent[1:]))
    return period, rest


def enumerate_pair(a, b, left, right):
    starts = [[row[0] for row in d] for d in (a, b)]
    first = [bisect_left(s, left) for s in starts]
    stop = [bisect_right(s, right) for s in starts]

    def nearby(side, at):
        s = starts[side]
        return range(bisect_left(s, at - MATCH, first[side], stop[side]),
                     bisect_right(s, at + MATCH, first[side], stop[side]))

    for i in range(first[0], stop[0]):
        for j in nearby(1, a[i][0]):
            start_a, end_a = a[i]
            start_b, end_b = b[j]
            landmark = max(end_a, end_b)
            reason = None
            if max(start_a, start_b) + MATCH > landmark:
                reason = "matching_window_open"
            elif len(nearby(1, start_a)) != 1 or len(nearby(0, start_b)) != 1:
                reason = "nonunique"
            elif landmark > right:
                reason = "outside_event"
            elif any(index + 1 < len(s) and s[index + 1] <= landmark
                     for index, s in zip((i, j), starts)):
                reason = "already_started"
            yield i, j, landmark, reason, first


def opportunities(dives, events, groups, offset):
    eligible = defaultdict(list)
    events_count = {}
    details = []
    seen = set()
    for event, text, minutes, members in events:
        group = groups[event]
        begin = datetime.strptime(text, "%Y-%m-%d %H:%M")
        left = (begin.toordinal() + 366) * DAY_MS + (begin.hour * 60 + begin.minute) * 60_000
        right = left + minutes * 60_000
        counts = Counter(dict.fromkeys((
            "candidate", *REASONS, "issued", "retained", "positive", "negative",
            "censored_event", "censored_tag",
        ), 0))
        candidate_pairs, issued_pairs, retained_pairs = set(), set(), set()
        events_count[event] = counts
        for tag_a, tag_b in combinations(sorted(members.split()), 2):
            a = dives[tag_a]
            b = [(start + offset * 1000, end + offset * 1000) for start, end in dives[tag_b]]
            prior = []
            pair = (tag_a, tag_b)
            for i, j, t, reason, first in enumerate_pair(a, b, left, right):
                counts["candidate"] += 1
                candidate_pairs.add(pair)
                start_a, end_a = a[i]
                start_b, end_b = b[j]
                key = group, *pair, i, j
                detail = {"event": event, "key": key, "landmark_ms": t}
                details.append(detail)
                if reason:
                    counts[reason] += 1
                    detail["status"] = reason
                    continue
                # Mutually unique candidates are in both starts' order.
                previous = [entry for entry in prior if entry[0] < min(start_a, start_b)][-3:]
                lag_start, lag_end = start_b - start_a, end_b - end_a
                prior.append((t, lag_start, lag_end))
                if key in seen:
                    counts["duplicate"] += 1
                    detail["status"] = "duplicate"
                    continue
                seen.add(key)
                history_a = tag_history(a, i, first[0])
                history_b = tag_history(b, j, first[1])
                if len(previous) < 3 or history_a is None or history_b is None:
                    counts["history"] += 1
                    detail["status"] = "history"
                    continue
                counts["issued"] += 1
                issued_pairs.add(pair)
                horizon = t + HORIZON
                if horizon > right or horizon > min(a[-1][1], b[-1][1]):
                    counts["censored"] += 1
                    counts["censored_event"] += horizon > right
                    counts["censored_tag"] += horizon > min(a[-1][1], b[-1][1])
                    detail["status"] = "censored"
                    continue

                typical_start = median(entry[1] for entry in previous)
                typical_end = median(entry[2] for entry in previous)
                start_residual = lag_start - typical_start
                end_residual = lag_end - typical_end
                persistent = int(start_residual * end_residual > 0)
                features = [
                    *history_a, end_a - start_a, t - end_a,
                    *history_b, end_b - start_b, t - end_b,
                    typical_start, typical_end, abs(start_residual), abs(end_residual),
                    abs(end_a + history_a[1] - end_b - history_b[1]),
                ]
                # If there is no next row, the last-end horizon guard would have censored.
                next_a, next_b = a[i + 1][0], b[j + 1][0]
                outcome = int(max(next_a, next_b) <= horizon and abs(next_a - next_b) <= MATCH)
                eligible[group].append(([value / 1000 for value in features], persistent, outcome, detail))
                counts["retained"] += 1
                counts["positive" if outcome else "negative"] += 1
                retained_pairs.add(pair)
                detail.update(status="retained", persistent=persistent, outcome=outcome,
                              next_start_ms=(next_a, next_b))
        counts["candidate_pairs"] = len(candidate_pairs)
        counts["issued_pairs"] = len(issued_pairs)
        counts["retained_pairs"] = len(retained_pairs)
        if counts["candidate"] != counts["retained"] + sum(counts[reason] for reason in REASONS):
            raise RuntimeError(f"Candidate tally does not close for event {event}")
        if counts["issued"] != counts["censored"] + counts["retained"]:
            raise RuntimeError(f"Issued tally does not close for event {event}")
    return eligible, events_count, details


def chol_solve(matrix, rhs):
    size = len(rhs)
    lower = [[0.0] * size for _ in rhs]
    for i in range(size):
        for j in range(i + 1):
            value = matrix[i][j] - sum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = sqrt(value) if i == j else value / lower[j][j]
    forward = []
    for i in range(size):
        forward.append((rhs[i] - sum(lower[i][j] * forward[j] for j in range(i))) / lower[i][i])
    solution = [0.0] * size
    for i in reversed(range(size)):
        solution[i] = (forward[i] - sum(lower[j][i] * solution[j] for j in range(i + 1, size))) / lower[i][i]
    return solution


def fit(training, add_order):
    rows = [(features + [cue] if add_order else features, outcome, weight)
            for features, cue, outcome, weight in training]
    weights = [row[2] for row in rows]
    target_mean = sum(y * w for _, y, w in rows)
    columns = list(zip(*(x for x, _, _ in rows)))
    centers = [sum(x * w for x, w in zip(col, weights)) for col in columns]
    scales = [sqrt(sum(w * (x - c) ** 2 for x, w in zip(col, weights)))
              if min(col) != max(col) else 0.0
              for col, c in zip(columns, centers)]
    standardized = [[(x - c) / s if s else 0.0 for x in col]
                    for col, c, s in zip(columns, centers, scales)]
    matrix = [
        [sum(w * x * y for w, x, y in zip(weights, col, other)) + (0.1 if i == j else 0.0)
         for j, other in enumerate(standardized)]
        for i, col in enumerate(standardized)
    ]
    rhs = [sum(w * x * (y - target_mean) for x, (_, y, w) in zip(col, rows))
           for col in standardized]
    slopes = chol_solve(matrix, rhs)
    return target_mean, centers, scales, slopes


def predict(model, features):
    center, means, scales, slopes = model
    value = center + sum(slope * (x - avg) / scale
                         for x, avg, scale, slope in zip(features, means, scales, slopes) if scale)
    return min(1.0, max(0.0, value))


def scores(eligible):
    result = {}
    for group in "123456":
        test = eligible.get(group, [])
        other = [rows for current, rows in eligible.items() if group != current]
        support = [[sum((state, label) == (cue, outcome) for _, cue, outcome, _ in test)
                    for label in (0, 1)] for state in (0, 1)]
        info = {"support": support, "baseline_brier": None, "order_brier": None}
        result[group] = info
        if not test or {row[2] for rows in other for row in rows} != {0, 1}:
            continue
        training = [(x, s, y, 1 / (len(other) * len(rows))) for rows in other for x, s, y, _ in rows]
        base = fit(training, False)
        full = fit(training, True)
        coefficient = full[-1][-1]
        errors = []
        for x, s, y, detail in test:
            p = predict(base, x)
            q = predict(full, x + [s]) if coefficient > 0 else p
            errors.append((abs(p - y), abs(q - y)))
            detail.update(baseline_probability=p, order_probability=q)
        brier_base = mean(p * p for p, _ in errors)
        brier_full = mean(q * q for _, q in errors)
        info.update(baseline_brier=brier_base, order_brier=brier_full,
                    baseline_mae=mean(p for p, _ in errors), order_mae=mean(q for _, q in errors),
                    gain=brier_base - brier_full, cue_coefficient=coefficient)
    return result


def summarize(events_count, group_scores):
    use = {group: info for group, info in group_scores.items() if info["baseline_brier"] is not None}
    gains = {group: info["gain"] for group, info in use.items()}
    both = lambda rows: all(map(sum, rows)) and all(map(sum, zip(*rows)))
    supported = [group for group, info in use.items() if both(info["support"])]
    baseline = mean(info["baseline_brier"] for info in use.values()) if use else None
    full = mean(info["order_brier"] for info in use.values()) if use else None
    gain = baseline - full if use else None
    omission = {key: mean(value for group, value in gains.items() if group != key)
                for key in gains} if len(gains) > 1 else {}
    return {
        "events": events_count, "groups": group_scores, "supported_groups": supported,
        "baseline_brier": baseline, "order_brier": full, "gain": gain, "omit": omission,
        "positive_gain_groups": sum(value > 0 for value in gains.values()),
        "verdict": (
            "insufficient_coverage" if len(supported) < 3 else
            "exploratory_signal" if (gain >= 0.01 and sum(value > 0 for value in gains.values()) >= 3
                                     and min(omission.values()) > 0) else
            "below_threshold"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-cases", type=Path, help="write opportunity decisions to a private path")
    args = parser.parse_args()
    dives, events, groups = load()
    output, private = {}, {}
    for offset in OFFSETS:
        eligible, counts, details = opportunities(dives, events, groups, offset)
        output[str(offset)] = summarize(counts, scores(eligible))
        if args.private_cases is not None:
            private[str(offset)] = details
    robust = output["0"]["verdict"] == "exploratory_signal" and all(
        len(cell["supported_groups"]) >= 3 and cell["gain"] > 0 for cell in output.values()
    )
    print(json.dumps({"offsets_s": output, "offset_robust": robust}, indent=2))
    if args.private_cases is not None:
        args.private_cases.write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
