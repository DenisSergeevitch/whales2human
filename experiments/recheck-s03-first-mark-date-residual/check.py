"""Independent replay of the timing-adjusted S03 first-mark study."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import re
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from math import fsum, isclose
from pathlib import Path
from statistics import mean

SHA256 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
NUMERIC = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?")


def source(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unregistered source version")
    located = {}
    excluded = []
    keys = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        columns = [header.index(name) for name in ("date", "codanum", "autovpkcodastr")]
        gap_columns = [header.index(f"ICI{j}") for j in range(1, 26)]
        for record in reader:
            day, coda, marks = (record[j].strip() for j in columns)
            if (not re.fullmatch(r"[0-9]{8}", day) or not coda or (day, coda) in keys
                    or not "20230215" <= day <= "20230504"):
                raise ValueError("Unregistered or duplicate encounter key")
            datetime.strptime(day, "%Y%m%d")
            keys.add((day, coda))
            tokens = [record[j].strip() for j in gap_columns]
            length = sum(bool(token) for token in tokens)
            if length < 2 or any(not NUMERIC.fullmatch(token) for token in tokens[:length]):
                excluded.append([day, coda, "ineligible ICI vector"])
                continue
            gaps = tuple(map(Fraction, tokens[:length]))
            if min(gaps) <= 0:
                excluded.append([day, coda, "ineligible ICI vector"])
                continue
            located.setdefault((day, gaps), []).append((coda, marks[:1]))
    records = []
    for (day, gaps), group in located.items():
        for coda, first in group:
            if len(group) > 1:
                excluded.append([day, coda, "repeated ICI vector"])
            elif first in ("a", "i"):
                # Integer class index in the plan's tuple order.
                category = (int(len(gaps) >= 4) + int(len(gaps) >= 5)) * 4
                category += 2 * int(64 * gaps[0] * gaps[1] > 1) + int(gaps[1] < gaps[0])
                records.append((day, coda, category, int(first == "a")))
            else:
                excluded.append([day, coda, "unavailable first mark"])
    return len(keys), sorted(records), sorted(excluded)


def brier(probability, label):
    return (probability - label) ** 2


def bounded(value):
    return min(1.0, max(0.0, value))


def avg(values):
    return fsum(values) / len(values)


def candidate_pairs(groups, categories):
    sample_days = [day for day, indices in groups.items() if len(indices) >= 20]
    targets_by_day = defaultdict(set)
    fallback = []
    dropped = []
    candidates = []
    for day, other in itertools.permutations(sample_days, 2):
        training = [i for owner, ids in groups.items() if owner not in (day, other) for i in ids]
        counts = Counter(categories[i] for i in training)
        stem = f"74600:{day}:{other}:"
        same = random.Random(stem + "same").sample(groups[day], 10)
        foreign = random.Random(stem + "foreign").sample(groups[other], 10)
        unsupported = []
        targets = []
        taken = set(same)
        for i in groups[day]:
            if i not in taken:
                (targets if counts[categories[i]] >= 10 else unsupported).append(i)
        fallback.append([day, other, unsupported])
        if len(targets) >= 5:
            targets_by_day[day].update(targets)
            candidates.append((day, other, same, foreign, targets, counts))
        else:
            dropped.append([day, other, len(targets)])
    used = {day: len(targets_by_day[day]) for day in sample_days if len(targets_by_day[day]) >= 10}
    pairs = [pair for pair in candidates if pair[0] in used]
    return sample_days, used, pairs, fallback, dropped


def label_counts(labels, buckets):
    by_class = {
        owner: [sum(labels[i] for i in indices) for indices in bins]
        for owner, bins in buckets.items()
    }
    all_class = [sum(column) for column in zip(*by_class.values())]
    return by_class, all_class


def rates(day, other, counts, fit_y, all_y):
    a = [
        total - fit_y[day][j] - (0 if other is None else fit_y[other][j])
        for j, total in enumerate(all_y)
    ]
    pool = (sum(a) + 1) / (sum(counts.values()) + 2)
    return pool, [(a[j] + 1) / (counts[j] + 2) if counts[j] >= 10 else pool for j in range(12)]


def primary_fit(labels, categories, buckets, pairs, audit=False):
    by_class, all_class = label_counts(labels, buckets)
    daily = defaultdict(list)
    cases = []
    for day, other, own, foreign, targets, counts in pairs:
        _, q = rates(day, other, counts, by_class, all_class)
        shifts = [
            fsum(labels[i] - q[categories[i]] for i in donors) / 10
            for donors in (own, foreign)
        ]
        predictions = [
            [q[categories[i]], bounded(q[categories[i]] + shifts[0]), bounded(q[categories[i]] + shifts[1])]
            for i in targets
        ]
        grouped = [
            avg([brier(value, labels[i]) for i, value in zip(targets, probabilities)])
            for probabilities in zip(*predictions)
        ]
        daily[day].append(grouped)
        if audit:
            if set(targets).intersection(own + foreign):
                raise AssertionError("Donation and evaluation overlap")
            cases.append({
                "target_date": day, "foreign_date": other,
                "same_donors": own, "foreign_donors": foreign,
                "targets": [[i, labels[i], *p] for i, p in zip(targets, predictions)],
            })
    return {day: [avg(x) for x in zip(*losses)] for day, losses in daily.items()}, cases


def broader_fit(labels, categories, groups, buckets):
    by_class, all_class = label_counts(labels, buckets)
    daily = {}
    cases = []
    for day, indices in groups.items():
        remaining = Counter(categories[i] for owner, ids in groups.items() if owner != day for i in ids)
        pool, q = rates(day, None, remaining, by_class, all_class)
        daily[day] = [
            avg([brier(pool, labels[i]) for i in indices]),
            avg([brier(q[categories[i]], labels[i]) for i in indices]),
        ]
        cases.extend([i, labels[i], pool, q[categories[i]], remaining[categories[i]] < 10] for i in indices)
    return daily, cases


def aggregate(daily, seed):
    order = list(daily)
    gain = {day: daily[day][0] - daily[day][1] for day in order}
    rng = random.Random(seed)
    boot = sorted(mean(gain[d] for d in rng.choices(order, k=len(order))) for _ in range(10_000))
    omit = {
        day: mean(value for d, value in gain.items() if d != day) for day in order
    } if len(order) > 1 else {}
    return {
        "summary": {
            "gain": mean(gain.values()), "interval": [boot[249], boot[9749]], "omit": omit,
        },
        "losses": [mean(values) for values in zip(*daily.values())],
        "date_losses": daily,
    }


def independently_recount(path):
    count, rows, exclusions = source(path)
    categories = [category for _, _, category, _ in rows]
    labels = [label for _, _, _, label in rows]
    groups = defaultdict(list)
    for i, (day, _, _, _) in enumerate(rows):
        groups[day].append(i)
    buckets = {
        day: [[i for i in indices if categories[i] == j] for j in range(12)]
        for day, indices in groups.items()
    }
    sample_days, used, pairs, fallback, dropped = candidate_pairs(groups, categories)
    p_comparison, pair_cases = primary_fit(labels, categories, buckets, pairs, audit=len(used) >= 10)
    if len(used) < 10:
        pair_cases = [{
            "target_date": day, "foreign_date": other, "same_donors": own,
            "foreign_donors": foreign, "targets": [],
        } for day, other, own, foreign, _, _ in pairs]
    broad, broad_cases = broader_fit(labels, categories, groups, buckets)
    report = {
        "source_rows": count, "eligible": len(rows),
        "exclusions": dict(Counter(item[2] for item in exclusions)),
        "date_eligible": {day: len(indices) for day, indices in groups.items()},
        "sample_dates": len(sample_days), "primary_dates": len(used),
        "primary_unique_targets": sum(used.values()), "primary_targets_by_date": used,
        "primary_pairs": len(pairs), "below_five_pairs": dropped,
        "fallback_target_pair_cases": sum(len(ids) for _, _, ids in fallback),
        "candidate_target_pair_cases": sum(len(groups[d]) - 10 for d, _, _ in fallback),
        "primary_scored_pair_cases": sum(len(pair["targets"]) for pair in pair_cases),
        "broader_fallback": sum(row[-1] for row in broad_cases),
        "broader": aggregate(broad, 74603),
        "primary": None, "verdict": "inconclusive coverage",
    }
    if len(used) >= 10:
        primary = aggregate(p_comparison, 74602)
        classes = [[i for i, c in enumerate(categories) if c == j] for j in range(12)]
        rng = random.Random(74601)
        tail = 0
        for _ in range(999):
            randomized = [None] * len(rows)
            for indices in classes:
                values = [labels[i] for i in indices]
                rng.shuffle(values)
                for i, label in zip(indices, values):
                    randomized[i] = label
            table, _ = primary_fit(randomized, categories, buckets, pairs)
            null_gain = mean(row[0] - row[1] for row in table.values())
            tail += null_gain >= primary["summary"]["gain"]
        p_value = (1 + tail) / 1_000
        primary.update(tail=tail, p_value=p_value)
        report["primary"] = primary
        low, high = primary["summary"]["interval"]
        _, same, other = primary["losses"]
        if high < 0.005:
            report["verdict"] = "meaningful gain failed"
        elif low > 0.005 and all(g > 0 for g in primary["summary"]["omit"].values()) and p_value <= 0.05 and same < other:
            report["verdict"] = "meaningful residual gain"
        else:
            report["verdict"] = "inconclusive comparison"
    return {
        "rows": [[day, key] for day, key, _, _ in rows], "exclusions": exclusions,
        "primary_pairs": pair_cases, "fallback_targets": fallback, "broader": broad_cases,
        "report": report,
    }


def confirm(expected, actual, where="cases"):
    if isinstance(actual, dict):
        if not isinstance(expected, dict) or expected.keys() != actual.keys():
            raise AssertionError(f"Different keys at {where}")
        for key in actual:
            confirm(expected[key], actual[key], f"{where}.{key}")
    elif isinstance(actual, list):
        if not isinstance(expected, list) or len(expected) != len(actual):
            raise AssertionError(f"Different sequence at {where}")
        for j, (left, right) in enumerate(zip(expected, actual)):
            confirm(left, right, f"{where}[{j}]")
    elif isinstance(actual, float):
        if not isinstance(expected, (float, int)) or not isclose(expected, actual, abs_tol=1e-12, rel_tol=0):
            raise AssertionError(f"Different numeric output at {where}")
    elif actual != expected:
        raise AssertionError(f"Different value at {where}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path, help="compare all predictions to a private score.py case file")
    args = parser.parse_args()
    independent = independently_recount(args.source)
    if args.cases is not None:
        confirm(json.loads(args.cases.read_text(encoding="utf-8")), independent)
        print("All private case rows and summary values agree (absolute tolerance 1e-12).")
    print(json.dumps(independent["report"], indent=2))


if __name__ == "__main__":
    main()
