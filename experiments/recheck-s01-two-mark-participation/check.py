"""Independent S01 reconstruction and ridge replay without importing score.py."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
from itertools import pairwise
import json
import math
from pathlib import Path
from statistics import median


NS = 1_000_000_000
NEAR = 2_000_000
TAG_DAYS = {
    "sw106a": "2014-04-16", "sw114a": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}


def csv_source(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Input differs from registered release: {path}")
    return csv.DictReader(data.decode("utf-8").splitlines())


def nanos(value):
    scaled = Decimal(value) * NS
    if scaled != scaled.to_integral_value():
        raise ValueError("Nonintegral S01 nanoseconds")
    return int(scaled)


def load(s01, s19):
    dialogues = defaultdict(list)
    for number, row in enumerate(csv_source(
            s01, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"), 2):
        name = row["REC"]
        if name[:6] not in TAG_DAYS:
            continue
        length = int(row["nClicks"])
        role = int(row["Whale"])
        gaps = [nanos(row["ICI" + str(i)]) for i in range(1, length)]
        if min([length, role, *gaps]) < 1:
            raise ValueError(f"Invalid S01 mark at line {number}")
        arrivals = [nanos(row["TsTo"])]
        for gap in gaps:
            arrivals.append(arrivals[-1] + gap)
        dialogues[name].append((arrivals[0], arrivals[-1], number, role, gaps, arrivals))

    retag = []
    for row in csv_source(s19, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
        if row["Tag"].casefold() == "sw061b" and row["Bout"]:
            value = Decimal(row["Bout"])
            if value.is_finite() and value == value.to_integral_value():
                retag.append((int(Decimal(row["TsTo"]) * NS), int(value), row))
    return dialogues, retag


def bout_groups(name, calls, lookup):
    if name not in ("sw061b002", "sw061b003", "sw061b004"):
        return [0 for _ in calls]
    labels = []
    for start, _, _, _, gaps, _ in calls:
        available = [(bout, row) for time, bout, row in lookup if abs(start - time) <= NEAR]
        ids = {bout for bout, _ in available}
        if len(ids) > 1:
            ids = set()
            for bout, row in available:
                if Decimal(row["nClicks"]) != len(gaps) + 1:
                    continue
                comparable = [row["ICI" + str(i)] for i in range(1, min(2, len(gaps)) + 1)]
                if all(value and abs(int(Decimal(value) * NS) - gap) <= NEAR
                       for gap, value in zip(gaps, comparable)):
                    ids.add(bout)
        labels.append(ids.pop() if len(ids) == 1 else None)
    scope = -1
    assigned = []
    for index, label in enumerate(labels):
        if index == 0 or label != labels[index - 1]:
            scope += 1
        assigned.append(scope if label is not None else None)
    return assigned


def earliest_conflicts(calls):
    """Find earliest external mark inside any click's conflict interval."""
    conflict = [math.inf] * len(calls)
    arrivals = sorted((time, i) for i, call in enumerate(calls) for time in call[5])
    for index, (time, owner) in enumerate(arrivals):
        before = index - 1
        while before >= 0 and time - arrivals[before][0] <= NEAR:
            earlier, other = arrivals[before]
            if other != owner:
                conflict[owner] = min(conflict[owner], earlier)
                conflict[other] = min(conflict[other], time)
            before -= 1
    return conflict


def shape(gaps):
    count = math.log(len(gaps) + 1)
    mean_gap = math.log1p(sum(gaps) / (len(gaps) * NS)) if gaps else 0
    ratio = math.log(gaps[1] / gaps[0]) if len(gaps) > 1 else 0
    return count, mean_gap, ratio


def feature_vectors(calls, history, a, b, roster, edges):
    start_a, end_a, _, role_a, gaps_a, _ = calls[a]
    start_b, end_b, _, role_b, gaps_b, _ = calls[b]
    positions = history + [a, b]
    roles = [calls[i][3] for i in positions]
    nearest = [calls[j][0] - calls[i][0] for i, j in pairwise(positions)
               if j == i + 1 and calls[j][0] > calls[i][0]]
    spectrum_a, spectrum_b = shape(gaps_a), shape(gaps_b)
    time_inputs = [math.log1p(t / NS) for t in
                   (start_b - start_a, end_a - start_a, end_b - start_b, median(nearest) if nearest else 30 * NS)]
    common = [*time_inputs, math.log1p(len(positions)), math.log1p(len(roster)),
              *spectrum_a, *spectrum_b, len(gaps_a) < 2, len(gaps_b) < 2]

    endpoints = [r for _, r, _, _ in edges]
    origins = [u for u, _, _, _ in edges]
    vectors, partner = [], []
    for r in roster:
        own = [calls[i] for i in positions if calls[i][3] == r]
        renewal = [second[0] - first[0] for first, second in pairwise(own) if second[0] > first[0]]
        form = shape(own[-1][4])
        vectors.append([
            *common, r == role_a, r == role_b, len(own[-1][4]) < 2, len(own) < 2,
            math.log1p((end_b - own[-1][0]) / NS),
            math.log1p(median(renewal[-3:]) / NS) if renewal else math.log(31), math.log1p(roles.count(r)),
            *form, *[abs(value - first) for value, first in zip(form, spectrum_a)],
            *[abs(value - second) for value, second in zip(form, spectrum_b)],
        ])
        exposure = math.fsum(
            origins.count(source) * endpoints.count(r) / sum(destination != source for destination in endpoints)
            for source in (role_a, role_b) if source != r and any(destination != source for destination in endpoints)
        )
        observed = sum((source == role_a or source == role_b) and destination == r
                       for source, destination, _, _ in edges)
        partner.append((observed - exposure) / math.sqrt(1 + exposure))
    return vectors, partner


def read_recording(name, raw, lookup):
    calls = sorted(raw, key=lambda call: (call[0], call[2]))
    scopes = bout_groups(name, calls, lookup)
    conflicts = earliest_conflicts(calls)
    onsets = Counter(call[0] for call in calls)
    overlaps = [any(first[1] >= call[0] for first in calls[:i]) for i, call in enumerate(calls)]
    ledger, wait = [], []

    for b in range(1, len(calls)):
        a = b - 1
        start_a, _, line_a, role_a, gaps_a, _ = calls[a]
        start_b, cutoff, line_b, role_b, gaps_b, _ = calls[b]
        row = dict(date=TAG_DAYS[name[:6]], rec=name, a=line_a, b=line_b)
        ledger.append(row)
        if role_a == role_b:
            row["issue"] = "same_role"
        elif onsets[start_a] != 1 or onsets[start_b] != 1:
            row["issue"] = "anchor_tie"
        elif start_b - start_a > 1_500_000_000:
            row["issue"] = "anchor_lag"
        elif not gaps_a or not gaps_b:
            row["issue"] = "anchor_single_click"
        elif scopes[a] is None or scopes[a] != scopes[b]:
            row["issue"] = "anchor_boundary"
        elif overlaps[a] or overlaps[b]:
            row["issue"] = "anchor_overlap"
        elif any(start_b < call[0] <= cutoff for call in calls[b + 1:]):
            row["issue"] = "anchor_intervening_start"
        elif min(conflicts[a], conflicts[b]) <= cutoff:
            row["issue"] = "anchor_click_conflict"
        elif min(len(gaps_a), len(gaps_b)) >= 4 and max(abs(gaps_a[i] - gaps_b[i]) for i in range(4)) <= NEAR:
            row["issue"] = "anchor_prefix_copy"
        else:
            left = start_a - 30 * NS
            history = [
                i for i, (start, end, _, _, _, _) in enumerate(calls[:a])
                if left <= start and end < start_a and scopes[i] == scopes[a] and onsets[start] == 1
                and not overlaps[i] and not any(c[0] <= end for c in calls[i + 1:a])
                and conflicts[i] > start_a
            ]
            roster = sorted({role_a, role_b}.union(calls[i][3] for i in history))
            if len(roster) < 3:
                row["issue"] = "fewer_than_three_roles"
                continue
            graph = []
            keep = set(history)
            for i in history:
                if i + 1 in keep:
                    lag = calls[i + 1][0] - calls[i][0]
                    if 0 < lag <= 1_500_000_000 and calls[i][3] != calls[i + 1][3]:
                        graph.append([calls[i][3], calls[i + 1][3], calls[i][0] >= start_a - 15 * NS,
                                      lag > 500_000_000])
            if not graph:
                row["issue"] = "no_history_transition"
                continue
            base, partner = feature_vectors(calls, history, a, b, roster, graph)
            row.update(issue="issued", anchor_roles=[role_a, role_b], roster=roster, base=base, partner=partner,
                       decision=cutoff, history_start=left, history=[calls[i][2] for i in history], edges=graph)
            wait.append((b, row))

    last = -math.inf
    for b, row in sorted(wait, key=lambda item: (item[1]["decision"], item[1]["b"])):
        row["separated"] = row["history_start"] > last
        if row["separated"]:
            last = row["decision"] + 8 * NS
        observed, lines = [], []
        tail = "rec_end"
        deadline = row["decision"] + 8 * NS
        for i in range(b + 1, min(len(calls), b + 3)):
            start, _, line, role, _, _ = calls[i]
            if start > deadline:
                tail = "no_mark_by_horizon"
                break
            if scopes[i] != scopes[b]:
                tail = "follow_boundary"
                break
            if onsets[start] > 1:
                tail = "follow_tie"
                break
            if overlaps[i]:
                tail = "follow_overlap"
                break
            if math.isfinite(conflicts[i]):
                tail = "follow_click_conflict"
                break
            observed.append(role)
            lines.append(line)
        row.update(follow=observed, follow_lines=lines, follow_status="resolved" if len(observed) == 2 else tail)
    return ledger


def ridge_qr(samples):
    """Solve the weighted ridge as augmented least squares by reorthogonalized QR."""
    values, y, w = zip(*samples)
    p = len(values[0])
    columns = list(zip(*values))
    centers = [math.fsum(weight * value for weight, value in zip(w, col)) for col in columns]
    spreads = [math.sqrt(math.fsum(weight * (value - centers[i]) ** 2 for weight, value in zip(w, col)))
               if min(col) != max(col) else 0 for i, col in enumerate(columns)]
    sqrt_weights = [math.sqrt(weight) for weight in w]
    intercept = math.fsum(label * weight for label, weight in zip(y, w))
    adjusted_y = [(label - intercept) * root for label, root in zip(y, sqrt_weights)] + [0] * p
    basis = []
    triangle = [[0.0] * p for _ in range(p)]

    def dot(left, right):
        return math.fsum(a * b for a, b in zip(left, right))

    for i, (col, center, spread) in enumerate(zip(columns, centers, spreads)):
        vector = [(value - center) * root / spread if spread else 0 for value, root in zip(col, sqrt_weights)]
        vector.extend(math.sqrt(0.05) if j == i else 0 for j in range(p))
        for _ in range(2):
            for j, unit in enumerate(basis):
                projection = dot(vector, unit)
                triangle[j][i] += projection
                vector = [x - projection * z for x, z in zip(vector, unit)]
        length = math.sqrt(dot(vector, vector))
        triangle[i][i] = length
        basis.append([x / length for x in vector])
    slopes = [0] * p
    for i in reversed(range(p)):
        slopes[i] = (dot(basis[i], adjusted_y) -
                     math.fsum(triangle[i][j] * slopes[j] for j in range(i + 1, p))) / triangle[i][i]

    def predict(values):
        normalized = [(x - center) / spread if spread else 0 for x, center, spread in zip(values, centers, spreads)]
        return sorted((0.0, intercept + dot(slopes, normalized), 1.0))[1]
    return predict


def train_and_predict(issued, horizon):
    def vectors(record, extended):
        return [x + [value] for x, value in zip(record["base"], record["partner"])] if extended else record["base"]

    results = {}, {}
    for date in TAG_DAYS.values():
        training = [row for row in issued if row["date"] != date and len(row["follow"]) >= horizon]
        counts = Counter(row["date"] for row in training)
        if len(counts) < 2:
            continue
        for added, result in enumerate(results):
            samples = []
            for row in training:
                members = row["follow"][:horizon]
                weight = 1 / (len(counts) * counts[row["date"]] * len(row["roster"]))
                samples.extend((values, role in members, weight)
                               for role, values in zip(row["roster"], vectors(row, added)))
            predict = ridge_qr(samples)
            for record in issued:
                if record["date"] == date:
                    result[record["b"]] = [predict(values) for values in vectors(record, added)]
    return results


def averages(rows, predictions, horizon):
    losses = defaultdict(list)
    for r in rows:
        if len(r["follow"]) < horizon or r["b"] not in predictions[0]:
            continue
        targets = [role in r["follow"][:horizon] for role in r["roster"]]
        outsider = bool(set(r["follow"][:horizon]) & (set(r["roster"]) - set(r["anchor_roles"])))
        losses[r["date"]].append([*(math.fsum((prob - y) ** 2 for prob, y in
                                             zip(prediction[r["b"]], targets)) / len(targets)
                                    for prediction in predictions), outsider])
    dates = {}
    for date, cases in losses.items():
        base, plus, extra = zip(*cases)
        have, add = math.fsum(base) / len(cases), math.fsum(plus) / len(cases)
        dates[date] = dict(windows=len(cases), outsider=sum(extra), base=have, augmented=add, gain=have-add)
    result = {"windows": sum(r["windows"] for r in dates.values()), "dates": dates}
    if dates:
        result.update(outsider=sum(r["outsider"] for r in dates.values()))
        for key in ("base", "augmented", "gain"):
            result[key] = math.fsum(day[key] for day in dates.values()) / len(dates)
        result["omit"] = {omit: math.fsum(row["gain"] for day, row in dates.items() if day != omit) /
                          (len(dates) - 1) for omit in dates if len(dates) > 1}
    return result


def compare(current, reference, context):
    if isinstance(current, dict):
        if not current.keys() <= reference.keys():
            raise ValueError(f"{context}: missing fields")
        for key, value in current.items():
            compare(value, reference[key], f"{context}/{key}")
    elif isinstance(current, list):
        if len(current) != len(reference):
            raise ValueError(f"{context}: list sizes differ")
        for i, (value, expect) in enumerate(zip(current, reference)):
            compare(value, expect, f"{context}/{i}")
    elif isinstance(current, float):
        if not math.isclose(current, reference, rel_tol=1e-9, abs_tol=1e-10):
            raise ValueError(f"{context}: {current} != {reference}")
    elif current != reference:
        raise ValueError(f"{context}: {current} != {reference}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path, help="cross-check against the primary private ledger")
    opts = parser.parse_args()
    recs, lookup = load(opts.dialogues, opts.retag)
    ledger = [row for rec, calls in sorted(recs.items()) for row in read_recording(rec, calls, lookup)]
    issued = [row for row in ledger if row["issue"] == "issued"]
    separated = [row for row in issued if row["separated"]]
    two, first = train_and_predict(issued, 2), train_and_predict(issued, 1)
    summary = {
        "primary": averages(issued, two, 2), "separated": averages(separated, two, 2),
        "separated_issued": len(separated), "first": averages(issued, first, 1),
        "first_on_two_mark_windows": averages([r for r in issued if len(r["follow"]) == 2], first, 1),
    }
    coverage = {}
    for day in TAG_DAYS.values():
        rows = [item for item in ledger if item["date"] == day]
        observed = {}
        for horizon in (1, 2):
            known = [item for item in rows if len(item.get("follow", [])) >= horizon]
            count = 0
            for item in known:
                outsiders = set(item["roster"]).difference(item["anchor_roles"])
                if any(r in outsiders for r in item["follow"][:horizon]):
                    count += 1
            observed[str(horizon)] = dict(windows=len(known), outsider=count)
        coverage[day] = {
            "issue": dict(Counter(item["issue"] for item in rows)),
            "follow": dict(Counter(str(len(item["follow"])) + ":" + item["follow_status"]
                                   for item in rows if item["issue"] == "issued")),
            "observed": observed,
        }
    summary["coverage"] = coverage
    if opts.cases:
        archive = json.loads(opts.cases.read_text(encoding="utf-8"))
        for row in issued:
            for name, values in zip(("two_base", "two_partner", "first_base", "first_partner"), (*two, *first)):
                if row["b"] in values:
                    row[name] = values[row["b"]]
        compare(ledger, archive["cases"], "cases")
        compare(summary, archive["summary"], "summary")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"Independent replay: {len(ledger)} adjacent pairs, {len(issued)} issued, cases matched={bool(opts.cases)}")


if __name__ == "__main__":
    main()
