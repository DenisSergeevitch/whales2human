"""Score adjacent-gap covariance on the frozen, paired S01 panel."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import mean


DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = ("2014-04-29", "2015-03-31", "2015-04-01")
DEPLOYMENTS = dict(zip(DATES, ("sw119", "sw090", "sw091")))
TAG_DATE = {prefix + tag: date for date, prefix in DEPLOYMENTS.items() for tag in "ab"}
BAD = {"sw119b": (Decimal("1019.2"), Decimal("1023.2")),
       "sw091a": (Decimal("6432"), Decimal("6432"))}
GAP = Decimal(".002")


@dataclass(frozen=True)
class Row:
    number: int
    section: str
    start: Decimal
    gaps: tuple

    @property
    def tag(self):
        return self.section[:6]

    @property
    def end(self):
        return self.start + sum(self.gaps)


def touches(tag, start, end):
    return tag in BAD and start <= BAD[tag][1] and end >= BAD[tag][0]


def read_table(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("S01 SHA-256 does not match the plan")
    rows = defaultdict(list)
    invalid = []
    for number, fields in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        section = fields["REC"].strip()
        tag = section[:6]
        if tag not in TAG_DATE:
            continue
        try:
            count = int(fields["nClicks"])
            start = Decimal(fields["TsTo"])
            gaps = tuple(Decimal(fields[f"ICI{i}"]) for i in range(1, count) if i <= 28)
        except (InvalidOperation, TypeError, ValueError):
            invalid.append((tag, number, "unparseable"))
            continue
        if count < 5:
            invalid.append((tag, number, "short"))
        elif len(gaps) != count - 1 or not start.is_finite() or any(
            not value.is_finite() or value <= 0 for value in gaps
        ):
            invalid.append((tag, number, "incomplete"))
        else:
            rows[tag].append(Row(number, section, start, gaps))
    return rows, invalid


def close_gaps(left, right):
    return len(left) == len(right) and all(abs(a - b) <= GAP for a, b in zip(left, right))


def calibration_pairs(left, right):
    bins = defaultdict(list)
    for a in left:
        if touches(a.tag, a.start, a.end):
            continue
        for b in right:
            if not touches(b.tag, b.start, b.end) and close_gaps(a.gaps, b.gaps):
                bins[round(b.start - a.start)].append((a, b))
    return bins


def bracket(a, b, bins):
    without_targets = {
        tick: [(x, y) for x, y in entries if x != a and y != b]
        for tick, entries in bins.items()
    }
    counts = Counter({tick: len(entries) for tick, entries in without_targets.items()})
    top = counts.most_common(2)
    if not top or top[0][1] < 5 or len(top) == 2 and top[0][1] == top[1][1]:
        return None, "modal_bin"
    candidates = without_targets[top[0][0]]
    a_counts = Counter(x for x, _ in candidates)
    b_counts = Counter(y for _, y in candidates)
    unique = [(x, y) for x, y in candidates if a_counts[x] == b_counts[y] == 1]
    before = [(x, y) for x, y in unique if 0 < a.start - x.start <= 180]
    after = [(x, y) for x, y in unique if 0 < x.start - a.start <= 180]
    if not before or not after:
        return None, "no_reference"
    x1, y1 = min(before, key=lambda pair: (-pair[0].start, pair[0].number))
    x2, y2 = min(after, key=lambda pair: (pair[0].start, pair[0].number))
    if not (x1.section == x2.section == a.section and y1.section == y2.section == b.section):
        return None, "reference_section"
    if not (0 < b.start - y1.start <= 180 and 0 < y2.start - b.start <= 180):
        return None, "reference_time"
    if touches(a.tag, x1.start, x2.start) or touches(b.tag, y1.start, y2.start):
        return None, "reference_clock"
    left = y1.start - x1.start
    right = y2.start - x2.start
    if abs(left - right) > Decimal(".15"):
        return None, "offset_disagreement"
    return (left + right) / 2, "bracketed"


def match(left, right):
    references = calibration_pairs(left, right)
    a_targets = [row for row in left if len(row.gaps) == 4]
    b_targets = [row for row in right if len(row.gaps) == 4]
    candidates = []
    for a in a_targets:
        for b in b_targets:
            if not close_gaps(a.gaps[::3], b.gaps[::3]):
                continue
            offset, reason = bracket(a, b, references)
            margin = None if offset is None else b.start - a.start - offset
            candidates.append((a, b, margin, reason))
    results = {}
    trace = []
    for shift in (0, -30, 30):
        passing = [(a, b) for a, b, margin, _ in candidates
                   if margin is not None and abs(margin - shift) <= Decimal(".25")]
        a_counts = Counter(a for a, _ in passing)
        b_counts = Counter(b for _, b in passing)
        unique = [(a, b) for a, b in passing if a_counts[a] == b_counts[b] == 1]
        results[shift] = unique
        if shift == 0:
            accepted = set(unique)
            duties = set(passing)
            for a, b, margin, reason in candidates:
                if (a, b) in accepted:
                    reason = "matched"
                elif (a, b) in duties:
                    reason = "ambiguous"
                elif margin is not None:
                    reason = "outside_projected_start"
                trace.append((a.number, b.number, reason))
            for side, targets in (("a", a_targets), ("b", b_targets)):
                linked = {a if side == "a" else b for a, b in unique}
                trace.extend((row.number, None, f"unmatched_{side}") for row in targets if row not in linked)
    coverage = dict(complete=[len(left), len(right)], targets=[len(a_targets), len(b_targets)],
                    outer_compatible=len(candidates), primary=Counter(reason for _, _, reason in trace))
    return results, trace, coverage


def centered(values):
    mid = mean(values)
    return [value - mid for value in values]


def inner(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def project_out(columns):
    basis = []
    for column in columns[:2]:
        residual = list(column)
        for direction in basis:
            length = inner(residual, direction)
            residual = [value - length * part for value, part in zip(residual, direction)]
        norm = math.sqrt(inner(residual, residual))
        if norm > 1e-12:
            basis.append([value / norm for value in residual])
    output = []
    for column in columns[2:]:
        residual = list(column)
        for direction in basis:
            length = inner(residual, direction)
            residual = [value - length * part for value, part in zip(residual, direction)]
        output.append(residual)
    return output


def midranks(values):
    ranks = [0.0] * len(values)
    order = sorted(range(len(values)), key=values.__getitem__)
    cursor = 0
    while cursor < len(order):
        end = cursor + 1
        while end < len(order) and values[order[end]] == values[order[cursor]]:
            end += 1
        rank = (cursor + end - 1) / 2
        for position in order[cursor:end]:
            ranks[position] = rank
        cursor = end
    return centered(ranks)


def prepare(matches, mode):
    groups = defaultdict(list)
    for a, b in matches:
        if mode == "different" and a.gaps == b.gaps:
            continue
        if mode == "safe_span" and (touches(a.tag, a.start, a.end) or touches(b.tag, b.start, b.end)):
            continue
        groups[a.section, b.section].append((a, b))
    columns = [[] for _ in range(6)]
    blocks = []
    for key, pairs in sorted(groups.items()):
        if len(pairs) < 2:
            continue
        pairs.sort(key=lambda pair: (pair[0].start, pair[0].number))
        block_data = [
            [float(value * 1000) for value in
             ((a.gaps[0] + b.gaps[0]) / 2, (a.gaps[3] + b.gaps[3]) / 2,
              a.gaps[1], a.gaps[2], b.gaps[1], b.gaps[2])]
            for a, b in pairs
        ]
        columns = [old + centered(group) for old, group in zip(columns, zip(*block_data))]
        blocks.append((key, len(pairs)))
    if not blocks:
        return {"n": 0, "blocks": [], "singletons": len(groups)}
    a2, a3, b2, b3 = columns[2:] if mode == "center_only" else project_out(columns)
    d2 = [b - a for a, b in zip(a2, b2)]
    d3 = [b - a for a, b in zip(a3, b3)]
    n = len(a2)
    mean_within = (inner(a2, a3) + inner(b2, b3)) / (2 * n)
    mean_crossed = (inner(a2, b3) + inner(b2, a3)) / (2 * n)
    difference_cov = inner(d2, d3) / n
    if not math.isclose(mean_within - mean_crossed, difference_cov / 2, abs_tol=1e-8):
        raise ArithmeticError("Covariance identity does not hold")
    block_parts = []
    cursor = 0
    for key, size in blocks:
        first, second = d2[cursor:cursor + size], d3[cursor:cursor + size]
        if mode == "rank":
            first, second = midranks(first), midranks(second)
        block_parts.append((key, first, second))
        cursor += size
    if mode == "rank":
        difference_cov = math.fsum(inner(x, y) for _, x, y in block_parts) / n
    return dict(n=n, within=mean_within, crossed=mean_crossed, difference=difference_cov,
                blocks=block_parts, singletons=sum(len(pairs) == 1 for pairs in groups.values()))


def collapse(by_date):
    groups = ([by_date[date] for date in DATES[:1] if date in by_date],
              [by_date[date] for date in DATES[1:] if date in by_date])
    aggregates = [mean(group) for group in groups if group]
    return mean(aggregates) if aggregates else None, aggregates


def rotation(scores):
    rng = random.Random(261226)
    controls = []
    for _ in range(1999):
        values = {}
        for date, score in scores.items():
            if not score["n"]:
                continue
            total = 0.0
            for _, first, second in score["blocks"]:
                offset = rng.randrange(len(first))
                rotated = second[offset:] + second[:offset]
                total += inner(first, rotated)
            values[date] = total / score["n"]
        controls.append(collapse(values)[0])
    return sorted(controls)[99]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path, help="private JSON output with row locators")
    args = parser.parse_args()
    rows, invalid = read_table(args.source)
    selected = {}
    cases = {"invalid": invalid, "dates": {}}
    bad_shift = False
    for date in DATES:
        prefix = DEPLOYMENTS[date]
        matches, trace, coverage = match(rows[prefix + "a"], rows[prefix + "b"])
        selected[date] = matches[0]
        cases["dates"][date] = dict(
            decisions=trace,
            paired={shift: [(a.number, b.number) for a, b in pairs] for shift, pairs in matches.items()},
            matches=[dict(a=a.number, b=b.number, section_a=a.section, section_b=b.section,
                          d2_ms=float(1000 * (b.gaps[1] - a.gaps[1])),
                          d3_ms=float(1000 * (b.gaps[2] - a.gaps[2])),
                          identical=a.gaps == b.gaps,
                          excluded_span=touches(a.tag, a.start, a.end) or touches(b.tag, b.start, b.end))
                     for a, b in matches[0]]
        )
        print(date, dict(coverage, sections=len({(a.section, b.section) for a, b in matches[0]}),
                         unique={shift: len(pairs) for shift, pairs in matches.items()},
                         identical=sum(a.gaps == b.gaps for a, b in matches[0]),
                         clock_span=sum(item["excluded_span"] for item in cases["dates"][date]["matches"])))
    print("Invalid by tag and reason:", dict(Counter((tag, reason) for tag, _, reason in invalid)))
    for mode in ("primary", "center_only", "rank", "different", "safe_span"):
        scores = {date: prepare(selected[date], mode) for date in DATES}
        values = {date: score["difference"] for date, score in scores.items() if score["n"]}
        result, encounters = collapse(values)
        print(mode, {"difference": result, "encounters": encounters,
                     "dates": {date: {key: value for key, value in score.items() if key != "blocks"}
                               for date, score in scores.items()}})
        if mode != "primary" or result is None:
            continue
        threshold = rotation(scores)
        within = collapse({date: score["within"] for date, score in scores.items() if score["n"]})[0]
        crossed = collapse({date: score["crossed"] for date, score in scores.items() if score["n"]})[0]
        counts = [scores[DATES[0]]["n"], sum(scores[date]["n"] for date in DATES[1:])]
        for dates in (DATES[:1], DATES[1:]):
            if not sum(scores[date]["n"] for date in dates):
                continue
            shifted = [sum(len(cases["dates"][date]["paired"][shift]) for date in dates)
                       for shift in (0, -30, 30)]
            bad_shift |= max(shifted[1:]) >= shifted[0]
        if min(counts) < 10 or bad_shift:
            verdict = "inconclusive"
        elif not (result < 0 and result < threshold):
            verdict = "failed"
        elif max(encounters) >= 0:
            verdict = "inconclusive"
        else:
            verdict = "supported"
        print("Decision", dict(within=within, crossed=crossed, rotated_100=threshold,
                               movable=counts, bad_shift=bad_shift, verdict=verdict))
    # Post hoc influence check kept separate from the frozen verdict.
    omitted = {}
    for date, pairs in selected.items():
        if pairs:
            omit = max(pairs, key=lambda pair: abs(
                (pair[1].gaps[1] - pair[0].gaps[1]) * (pair[1].gaps[2] - pair[0].gaps[2])
            ))
            omitted[date] = (omit[0].number, omit[1].number)
            selected[date] = [pair for pair in pairs if pair != omit]
    if omitted:
        influence = {date: prepare(pairs, "primary") for date, pairs in selected.items()}
        estimate = collapse({date: value["difference"] for date, value in influence.items() if value["n"]})[0]
        if estimate is not None:
            print("Post hoc, remove largest raw product per date:",
                  dict(difference=estimate, rotated_100=rotation(influence)))
        cases["influence_omissions"] = omitted
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
