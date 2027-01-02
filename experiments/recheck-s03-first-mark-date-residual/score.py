"""Frozen timing-class and same-date comparisons for the pinned S03 release."""

import argparse
import csv
import hashlib
import io
import json
import random
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from math import fsum
from pathlib import Path
from statistics import mean

DIGEST = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def load(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Wrong S03 SHA-256")
    candidate = []
    exclusions = []
    keys = set()
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")):
        day, key = row["date"].strip(), row["codanum"].strip()
        if not re.fullmatch(r"[0-9]{8}", day) or not key or (day, key) in keys:
            raise ValueError("Malformed or duplicate coda key")
        if not date(2023, 2, 15) <= date.fromisoformat(day) <= date(2023, 5, 4):
            raise ValueError("Source date outside the frozen range")
        keys.add((day, key))
        fields = [row[f"ICI{i}"].strip() for i in range(1, 26)]
        stop = fields.index("") if "" in fields else len(fields)
        if stop < 2 or any(fields[stop:]) or not all(map(DECIMAL.fullmatch, fields[:stop])):
            exclusions.append([day, key, "ineligible ICI vector"])
            continue
        intervals = tuple(map(Decimal, fields[:stop]))
        if any(value <= 0 for value in intervals):
            exclusions.append([day, key, "ineligible ICI vector"])
            continue
        candidate.append((day, key, intervals, row["autovpkcodastr"]))
    repeats = Counter((day, intervals) for day, _, intervals, _ in candidate)
    eligible = []
    for day, key, intervals, codes in candidate:
        if repeats[day, intervals] > 1:
            exclusions.append([day, key, "repeated ICI vector"])
            continue
        first = codes.strip()[:1]
        if first not in ("a", "i"):
            exclusions.append([day, key, "unavailable first mark"])
            continue
        count = len(intervals) + 1
        first_gap, second_gap = intervals[:2]
        timing_class = (
            0 if count <= 4 else 1 if count == 5 else 2,
            int(Fraction(first_gap) * Fraction(second_gap) > Fraction(1, 64)),
            int(first_gap > second_gap),
        )
        eligible.append((day, key, timing_class, int(first == "a")))
    return len(keys), sorted(eligible), sorted(exclusions)


def mean_interval(values, seed):
    rng = random.Random(seed)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10_000))
    return [draws[249], draws[9749]]


def summarize(date_rows, correction, baseline, seed):
    gains = [row[baseline] - row[correction] for row in date_rows.values()]
    leave_out = {}
    if len(gains) > 1:
        for day in date_rows:
            leave_out[day] = mean(
                row[baseline] - row[correction]
                for other, row in date_rows.items() if other != day
            )
    return {
        "gain": mean(gains), "interval": mean_interval(gains, seed),
        "omit": leave_out,
    }


class Comparison:
    def __init__(self, rows):
        self.days = defaultdict(list)
        self.classes = defaultdict(list)
        self.class_by_row = []
        for i, (day, _, category, _) in enumerate(rows):
            self.days[day].append(i)
            self.classes[category].append(i)
            self.class_by_row.append(category)
        self.date_counts = {
            day: Counter(self.class_by_row[i] for i in indices)
            for day, indices in self.days.items()
        }
        all_counts = Counter(self.class_by_row)
        self.sizes = {}
        for day in self.days:
            for other in [None, *(d for d in self.days if d != day)]:
                sizes = all_counts - self.date_counts[day]
                if other is not None:
                    sizes -= self.date_counts[other]
                self.sizes[day, other] = sizes
        self.sample_days = [day for day, indices in self.days.items() if len(indices) >= 20]
        self.pairs = defaultdict(list)
        self.targets = defaultdict(set)
        self.unsupported = []
        self.pair_fallback = {}
        for day in self.sample_days:
            for other in self.sample_days:
                if other == day:
                    continue
                same = random.Random(f"74600:{day}:{other}:same").sample(self.days[day], 10)
                foreign = random.Random(f"74600:{day}:{other}:foreign").sample(self.days[other], 10)
                remainder = [i for i in self.days[day] if i not in same]
                sizes = self.sizes[day, other]
                targets = [i for i in remainder if sizes[self.class_by_row[i]] >= 10]
                unsupported = [i for i in remainder if sizes[self.class_by_row[i]] < 10]
                self.pair_fallback[day, other] = unsupported
                if len(targets) < 5:
                    self.unsupported.append((day, other, len(targets)))
                    continue
                assert set(targets).isdisjoint(same + foreign)
                self.pairs[day].append((other, same, foreign, targets))
                self.targets[day].update(targets)
        self.used_days = [day for day in self.sample_days if len(self.targets[day]) >= 10]

    def totals(self, labels):
        counts = defaultdict(Counter)
        pooled = Counter()
        for day, indices in self.days.items():
            for i in indices:
                counts[day][self.class_by_row[i]] += labels[i]
            pooled.update(counts[day])
        return counts, pooled

    def predictor(self, day, other, counts, pooled):
        sizes = self.sizes[day, other]
        held_out = counts[other] if other is not None else {}
        positives = {
            c: pooled[c] - counts[day][c] - held_out.get(c, 0) for c in sizes
        }
        base = (sum(positives.values()) + 1) / (sum(sizes.values()) + 2)
        rates = {
            c: (positives[c] + 1) / (size + 2)
            for c, size in sizes.items() if size >= 10
        }
        return base, rates

    def primary(self, labels, capture=None):
        counts, pooled = self.totals(labels)
        date_rows = {}
        for day in self.used_days:
            pair_losses = []
            for other, same, foreign, targets in self.pairs[day]:
                base, rates = self.predictor(day, other, counts, pooled)
                offsets = [
                    fsum(labels[i] - rates.get(self.class_by_row[i], base) for i in donor) / 10
                    for donor in (same, foreign)
                ]
                losses = []
                for i in targets:
                    q = rates[self.class_by_row[i]]
                    predictions = [q, *(min(1.0, max(0.0, q + shift)) for shift in offsets)]
                    row_losses = tuple((prediction - labels[i]) ** 2 for prediction in predictions)
                    losses.append(row_losses)
                    if capture is not None:
                        capture[day, other]["targets"].append([i, labels[i], *predictions])
                pair_losses.append([fsum(values) / len(targets) for values in zip(*losses)])
            date_rows[day] = tuple(fsum(values) / len(pair_losses) for values in zip(*pair_losses))
        return date_rows

    def broader(self, labels, cases):
        counts, pooled = self.totals(labels)
        scores = {}
        for day, indices in self.days.items():
            base, rates = self.predictor(day, None, counts, pooled)
            losses = []
            for i in indices:
                category = self.class_by_row[i]
                q = rates.get(category, base)
                cases.append([i, labels[i], base, q, category not in rates])
                losses.append(((base - labels[i]) ** 2, (q - labels[i]) ** 2))
            scores[day] = tuple(fsum(values) / len(indices) for values in zip(*losses))
        return scores


def run(path):
    source_count, rows, exclusions = load(path)
    model = Comparison(rows)
    labels = [row[3] for row in rows]
    pairs = {
        (day, other): {
            "target_date": day, "foreign_date": other, "same_donors": same,
            "foreign_donors": foreign, "targets": [],
        }
        for day in model.used_days for other, same, foreign, _ in model.pairs[day]
    }
    broader_cases = []
    broader = model.broader(labels, broader_cases)
    primary = model.primary(labels, pairs) if len(model.used_days) >= 10 else {}
    report = {
        "source_rows": source_count, "eligible": len(rows),
        "exclusions": dict(Counter(row[2] for row in exclusions)),
        "date_eligible": {day: len(indices) for day, indices in model.days.items()},
        "sample_dates": len(model.sample_days), "primary_dates": len(model.used_days),
        "primary_unique_targets": sum(len(model.targets[day]) for day in model.used_days),
        "primary_targets_by_date": {day: len(model.targets[day]) for day in model.used_days},
        "primary_pairs": len(pairs),
        "below_five_pairs": model.unsupported,
        "fallback_target_pair_cases": sum(map(len, model.pair_fallback.values())),
        "candidate_target_pair_cases": sum(
            len(model.days[day]) - 10 for day, _ in model.pair_fallback
        ),
        "primary_scored_pair_cases": sum(len(pair["targets"]) for pair in pairs.values()),
        "broader_fallback": sum(row[-1] for row in broader_cases),
        "broader": {
            "summary": summarize(broader, 1, 0, 74603),
            "losses": [mean(values) for values in zip(*broader.values())],
            "date_losses": broader,
        },
        "primary": None,
        "verdict": "inconclusive coverage",
    }
    if primary:
        summary = summarize(primary, 1, 0, 74602)
        losses = [mean(values) for values in zip(*primary.values())]
        rng = random.Random(74601)
        tail = 0
        for _ in range(999):
            shuffled = labels.copy()
            for _, indices in sorted(model.classes.items()):
                group = [labels[i] for i in indices]
                rng.shuffle(group)
                for i, value in zip(indices, group):
                    shuffled[i] = value
            null = model.primary(shuffled)
            tail += mean(row[0] - row[1] for row in null.values()) >= summary["gain"]
        p_value = (tail + 1) / 1000
        report["primary"] = {
            "summary": summary, "losses": losses, "date_losses": primary,
            "tail": tail, "p_value": p_value,
        }
        if summary["interval"][1] < 0.005:
            report["verdict"] = "meaningful gain failed"
        elif (summary["interval"][0] > 0.005 and min(summary["omit"].values()) > 0
              and p_value <= 0.05 and losses[1] < losses[2]):
            report["verdict"] = "meaningful residual gain"
        else:
            report["verdict"] = "inconclusive comparison"
    cases = {
        "rows": [[day, key] for day, key, _, _ in rows],
        "exclusions": exclusions, "primary_pairs": list(pairs.values()),
        "fallback_targets": [[day, other, indices] for (day, other), indices in model.pair_fallback.items()],
        "broader": broader_cases, "report": report,
    }
    return report, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path, help="write a private case file")
    args = parser.parse_args()
    report, cases = run(args.source)
    if args.cases is not None:
        args.cases.write_text(json.dumps(cases, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
