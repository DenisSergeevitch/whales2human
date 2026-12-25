"""Independent source-row recount for the T-1268 personal-pause sample."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import replace
from decimal import Decimal
import hashlib
from math import sqrt
from pathlib import Path
import runpy
from statistics import mean


SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
VIEW = runpy.run_path(str(Path(__file__).with_name("reply_shortening.py")))
EDGE = Decimal(".010")
SHORT = Decimal("2.5")


def load(source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA256:
        raise ValueError("S01 dialogue SHA-256 mismatch")
    records = defaultdict(list)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            if VIEW["date"](rec) not in VIEW["DEVELOPMENT"]:
                continue
            start = Decimal(row["TsTo"])
            try:
                label, n = int(row["Whale"]), int(row["nClicks"])
                icis = [Decimal(row[f"ICI{i}"]) for i in range(1, n)]
                if label < 1 or n < 2 or any(not x.is_finite() or x <= 0 for x in icis):
                    raise ValueError
                end = start + sum(icis)
            except (ValueError, ArithmeticError, KeyError):
                label, end = None, None
            records[rec].append((start, line, end, label))
    return {rec: sorted(rows) for rec, rows in records.items()}


def candidates(rows):
    dense = {
        j
        for i, (earlier, later) in enumerate(zip(rows, rows[1:]))
        if later[0] - earlier[0] <= EDGE
        for j in (i, i + 1)
    }
    output = []
    gates = Counter()
    for i, (start, line, end, label) in enumerate(rows):
        if end is None or i in dense:
            gates["invalid or tied"] += 1
            continue
        # Rebuild each prefix by walking backwards to the nearest break.
        prefix = []
        next_start = start
        for j in range(i - 1, -1, -1):
            prior_start, _, prior_end, prior_label = rows[j]
            if j in dense or prior_end is None or prior_end > next_start or next_start - prior_start > 10:
                break
            prefix.append((prior_start, prior_end, prior_label))
            next_start = prior_start
        if not prefix:
            gates["no prefix"] += 1
            continue
        counts = Counter(prior_label for _, _, prior_label in prefix)
        if len(counts) != 2:
            gates["outside two-role history"] += 1
            continue
        if any(n < 2 for n in counts.values()):
            gates["missing prior interval"] += 1
            continue
        positive_counts = defaultdict(int)
        previous_ends = {}
        for prior_start, prior_end, prior_label in reversed(prefix):
            if prior_label in previous_ends and previous_ends[prior_label] < prior_start:
                positive_counts[prior_label] += 1
            previous_ends[prior_label] = prior_end
        if min(positive_counts.get(k, 0) for k in counts) < 1:
            gates["missing positive interval"] += 1
            continue
        _, recent_end, recent_label = prefix[0]
        pause = start - recent_end
        if pause < EDGE:
            gates["10 ms end guard"] += 1
            continue
        output.append((line, pause, label != recent_label, label not in counts))
        gates["eligible"] += 1
    return output, gates


def totals(records):
    summaries = defaultdict(Counter)
    coverage = defaultdict(Counter)
    locators = []
    for rec, rows in records.items():
        date = VIEW["date"](rec)
        outcomes, counts = candidates(rows)
        coverage[date].update(counts)
        for line, gap, y, other in outcomes:
            summaries[date][gap < SHORT, y] += 1
            summaries[date]["third"] += other
            summaries[date]["shared support"] += 2 <= gap <= Decimal("4.1")
            locators.append(line)
    return summaries, coverage, locators


def check_brier(rows, score):
    # Reuse the frozen design, but solve from weighted residuals by coordinate descent.
    dates = Counter(e.date for e in rows)
    reference, _, _ = score(rows)
    results = {}
    for date in sorted(dates):
        train = [e for e in rows if e.date != date]
        test = [e for e in rows if e.date == date]
        weights = [1 / ((len(dates) - 1) * dates[e.date]) for e in train]
        scores = []
        for model in ("history", "actual", "past"):
            columns = list(zip(*(e.design(model) for e in train)))
            mu = [sum(w * x for w, x in zip(weights, col)) for col in columns]
            scales = [
                sqrt(sum(w * (x - m) ** 2 for w, x in zip(weights, col))) or 1.0
                for m, col in zip(mu, columns)
            ]
            z = [[(x - m) / s for x in col] for m, s, col in zip(mu, scales, columns)]
            denominators = [sum(w * x * x for w, x in zip(weights, col)) + .05 for col in z]
            intercept = sum(w * e.switch for w, e in zip(weights, train))
            residuals = [e.switch - intercept for e in train]
            beta = [0.0] * len(z)
            for _ in range(4000):
                max_change = 0.0
                for j, col in enumerate(z):
                    update = (sum(w * x * r for w, x, r in zip(weights, col, residuals))
                              - .05 * beta[j]) / denominators[j]
                    beta[j] += update
                    max_change = max(max_change, abs(update))
                    for i, value in enumerate(col):
                        residuals[i] -= update * value
                if max_change < 1e-12:
                    break
            estimates = [
                min(1, max(0, intercept + sum(
                    b * (x - m) / s for b, x, m, s in zip(beta, e.design(model), mu, scales)
                )))
                for e in test
            ]
            scores.append(mean((p - e.switch) ** 2 for e, p in zip(test, estimates)))
        results[date] = scores
    discrepancy = max(abs(a - b) for d in results for a, b in zip(results[d], reference[d]))
    if discrepancy > 1e-9:
        raise ValueError(f"Independent Brier mismatch: {discrepancy}")
    print("Independent fold losses agree; maximum difference", discrepancy)
    print("Independent date-mean Brier:", *(f"{mean(col):.8f}" for col in zip(*results.values())))


def review_refits(rows, score):
    def report(label, sample):
        losses, _, _ = score(sample)
        history, cutoff, _ = map(mean, zip(*losses.values()))
        print(f"{label}: {len(sample)} starts, {len(losses)} dates, "
              f"history {history:.8f}, cutoff {cutoff:.8f}, gain {history - cutoff:+.8f}")

    print("Date-omission sensitivity (post hoc sweep, full refit):")
    for date, count in sorted(Counter(event.date for event in rows).items()):
        report(f"Omit {date} ({count} starts)", [event for event in rows if event.date != date])

    # Keep count, duration, repeat flags, completed shared gaps and both pace medians.
    # Drop the four absolute and two pace-scaled current elapsed transforms in both fits.
    without_elapsed = [
        replace(event, features=event.features[:6] + event.features[12:])
        for event in rows
    ]
    report("Post hoc without current elapsed terms", without_elapsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--lines", type=Path)
    args = parser.parse_args()
    all_records = load(args.input)
    anchor = {
        rec: [VIEW["Coda"](float(row[0]), 0, "", 0, 0) for row in rows]
        for rec, rows in all_records.items()
    }
    selected, _ = VIEW["one_view"](anchor)
    summary, coverage, locators = totals({rec: all_records[rec] for rec in selected})
    print("date short-repeat short-switch long-repeat long-switch third 2.0–4.1s")
    for date in sorted(coverage):
        cells = summary[date]
        print(date, cells[True, False], cells[True, True], cells[False, False],
              cells[False, True], cells["third"], cells["shared support"], dict(sorted(coverage[date].items())))
    print(f"{len(locators)} unique eligible source rows: {len(set(locators))}")
    print("Independent gate totals", dict(sorted(sum(coverage.values(), Counter()).items())))
    primary = runpy.run_path(str(Path(__file__).with_name("personal_pause.py")))
    rows, _ = primary["events"](primary["choose_view"](primary["read"](args.input))[0])
    assert sorted(e.line for e in rows) == sorted(locators), "different source rows"
    check_brier(rows, primary["score"])
    review_refits(rows, primary["score"])
    if args.lines:
        args.lines.write_text("".join(f"{line}\n" for line in sorted(locators)), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
