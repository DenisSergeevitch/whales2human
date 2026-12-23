"""Compare local-role rank and onset-position rank in S01 dialogue blocks."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby
import json
from math import comb
from pathlib import Path
from statistics import mean

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TIE = 2_000_000


def ns(value):
    return round(float(value) * 1_000_000_000)


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    start: int
    role: str
    gaps: tuple[int, ...]

    @property
    def day(self):
        return self.rec[:5]

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def valid(self):
        return bool(self.role.strip() and self.gaps and min(self.gaps) > 0)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected the pinned S01 dialogue table")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return [
            Call(r["REC"], i, ns(r["TsTo"]), r["Whale"],
                 tuple(ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))))
            for i, r in enumerate(csv.DictReader(handle), 2)
        ]


def split(rows):
    buckets = defaultdict(list)
    recordings = defaultdict(list)
    disputed = set()
    for call in rows:
        bucket = buckets[call.day, len(call.gaps)]
        for other in bucket:
            if call.rec[:6] != other.rec[:6] and all(
                abs(a - b) <= TIE for a, b in zip(call.gaps, other.gaps)
            ):
                disputed.update((call.row, other.row))
        bucket.append(call)
        recordings[call.rec].append(call)
    segments = []
    for calls in recordings.values():
        ordered = sorted(calls, key=lambda c: c.start)
        segments.extend(list(part) for keep, part in groupby(
            ordered, key=lambda c: c.row not in disputed
        ) if keep)
    return segments, disputed


def sign(a, b):
    diff = sum(a.gaps) - sum(b.gaps)
    return int(diff > TIE) - int(diff < -TIE)


def select(segments):
    cases, excluded = [], Counter()
    for segment in segments:
        for i in range(0, len(segment), 6):
            block = segment[i:i + 6]
            if len(block) < 6:
                excluded["partial_blocks"] += 1
                excluded["partial_rows"] += len(block)
                continue
            excluded["complete_blocks"] += 1
            a, b, *rest = block
            if any(left.start >= right.start for left, right in zip(block, block[1:])):
                excluded["tied_starts"] += 1
                continue
            if not (a.valid and b.valid and a.role != b.role and len(a.gaps) == len(b.gaps)):
                excluded["invalid_opening"] += 1
                continue
            opening = sign(a, b)
            if not opening or max(a.end, b.end) >= rest[0].start:
                excluded["tied_rank_or_already_started"] += 1
                continue
            c = next((r for r in rest if r.role == a.role), None)
            d = next((r for r in rest if r.role == b.role), None)
            if not (c and d and c.valid and d.valid):
                excluded["missing_or_invalid_return"] += 1
                continue
            if len({len(r.gaps) for r in (a, b, c, d)}) != 1:
                excluded["changed_count"] += 1
                continue
            earlier, later = sorted((c, d), key=lambda r: r.start)
            disjoint = a.end < b.start and earlier.end < later.start
            reversed_order = c.start > d.start
            target = sign(c, d)
            position = -opening if reversed_order else opening
            cases.append({
                "day": a.day, "rec": a.rec, "rows": [r.row for r in (a, b, c, d)],
                "reversed": reversed_order, "strict": disjoint, "opening": opening,
                "target": target, "role_points2": points2(opening, target),
                "position_points2": points2(position, target)
            })
    return sorted(cases, key=lambda case: case["rows"]), excluded


def points2(prediction, target):
    return 2 * int(prediction == target) if target else 1


def summarize(cases):
    by_date = defaultdict(list)
    for case in cases:
        by_date[case["day"]].append(case)
    days = [
        [day, len(rows), sum(r["role_points2"] for r in rows),
         sum(r["position_points2"] for r in rows)]
        for day, rows in sorted(by_date.items())
    ]
    if not days:
        return {"days": [], "n": 0}
    gains = [(role - pos) / (2 * n) for _, n, role, pos in days]
    loo = [mean(gains[:i] + gains[i + 1:]) for i in range(len(gains))] if len(gains) > 1 else []
    positive = sum(x > 0 for x in gains)
    negative = sum(x < 0 for x in gains)
    nonzero = positive + negative
    p = min(1.0, 2 * sum(comb(nonzero, i) for i in range(min(positive, negative) + 1))
            / 2 ** nonzero)
    return {
        "days": days, "n": len(cases),
        "role_date_mean": mean(r / (2 * n) for _, n, r, _ in days),
        "position_date_mean": mean(p / (2 * n) for _, n, _, p in days),
        "loo_gain_range": [min(loo), max(loo)] if loo else [],
        "sign_test_two_sided": p,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    rows = read(args.input)
    segments, disputed = split(rows)
    cases, excluded = select(segments)
    summary = {
        "source_rows": len(rows), "source_days": sorted({r.day for r in rows}),
        "recordings": len({r.rec for r in rows}), "disputed": len(disputed),
        "exclusions": dict(sorted(excluded.items())), "strata": {},
    }
    for strict in (True, False):
        for reversed_order in (True, False):
            name = ("strict" if strict else "relaxed") + ("_reversed" if reversed_order else "_same")
            summary["strata"][name] = summarize([
                case for case in cases
                if case["reversed"] == reversed_order and (case["strict"] or not strict)
            ])
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        summary["cases"] = cases
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
