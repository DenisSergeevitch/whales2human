"""Reconstruct the frozen, held-out interior arrival comparison."""
import argparse
import csv
import hashlib
import io
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import cache
from itertools import combinations, product
from pathlib import Path
from statistics import median

DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DAYS = ("sw119", "sw090", "sw091")
CLOCK = {"sw119b": (Decimal("1019.2"), Decimal("1023.2")),
         "sw091a": (Decimal(6432), Decimal(6432))}
TOL = Decimal(".002")
BUDGETS = (Decimal(".0005"), TOL, Decimal(".004"))
ADVANCES = tuple(Decimal(ms) / 1000 for ms in (5, 10, 20))


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    marks: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1]


def clock_ok(tag, start, end):
    return tag not in CLOCK or end < CLOCK[tag][0] or start > CLOCK[tag][1]


def read_calls(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("S01 dialogue checksum mismatch")
    calls, coverage = defaultdict(list), defaultdict(Counter)
    for number, row in enumerate(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))), 2):
        rec = row["REC"].strip()
        tag = rec[:6]
        if tag not in {day + suffix for day in DAYS for suffix in ("a", "b")}:
            continue
        record = coverage[tag]
        record["rows"] += 1
        try:
            start, count = Decimal(row["TsTo"]), Decimal(row["nClicks"])
            if not start.is_finite() or not count.is_finite() or count != int(count):
                raise ValueError("invalid start or count")
            count = int(count)
        except (InvalidOperation, ValueError):
            record["invalid"] += 1
            continue
        if count < 5:
            record["short"] += 1
        try:
            if count < 1:
                raise ValueError("nonpositive count")
            gaps = [Decimal(row[f"ICI{i}"]) for i in range(1, count)]
            if not all(gap.is_finite() and gap > 0 for gap in gaps):
                raise ValueError("invalid gap")
        except (InvalidOperation, ValueError, KeyError):
            record["incomplete_marks"] += 1
            # A recoverable prefix can still challenge a listed pick.
            gaps = []
            for i in range(1, min(count, 29)):
                try:
                    gap = Decimal(row[f"ICI{i}"])
                except InvalidOperation:
                    break
                if not gap.is_finite() or gap <= 0:
                    break
                gaps.append(gap)
        marks = [start]
        for gap in gaps:
            marks.append(marks[-1] + gap)
        call = Call(number, rec, tuple(marks))
        if not clock_ok(tag, call.start, call.end):
            record["clock"] += 1
            continue
        calls[tag].append((call, count >= 5 and count == len(marks)))
    return calls, coverage


@cache
def context(call, omit):
    marks = call.marks
    return marks if omit is None else marks[:omit] + marks[omit + 1:]


@cache
def similar(a, b, omit):
    if len(a.marks) != len(b.marks):
        return False
    x, y = context(a, omit), context(b, omit)
    return all(abs((v - u) - (t - s)) <= TOL
               for u, v, s, t in zip(x, x[1:], y, y[1:]))


def alternating(a, b):
    # Earliest possible mark at each position leaves the most room for the rest.
    for ordering in ((a, b), (b, a)):
        previous = None
        for stream in ordering * 2:
            previous = next((mark for mark in stream
                             if previous is None or mark > previous + TOL), None)
            if previous is None:
                break
        else:
            return True
    return False


def nominations(calls):
    for x, y in combinations(calls, 2):
        if x.rec != y.rec or x.start >= y.end or y.start >= x.end:
            continue
        for i, j in product(range(1, len(x.marks) - 1), range(1, len(y.marks) - 1)):
            if alternating(context(x, i), context(y, j)):
                yield x, y, i, j


def reference_links(a, b):
    by_bin = defaultdict(list)
    for x, y in product(a, b):
        if similar(x, y, None):
            by_bin[round(y.start - x.start)].append((x, y))
    return by_bin


def calibrated(bins, held_out):
    eligible = [[(a, b) for a, b in pairs if a not in held_out and b not in held_out]
                for pairs in bins.values()]
    eligible.sort(key=len, reverse=True)
    if not eligible or len(eligible[0]) < 5:
        return ()
    if len(eligible) > 1 and len(eligible[1]) == len(eligible[0]):
        return ()
    active = eligible[0]
    counts = Counter(call for link in active for call in link)
    return tuple((a, b) for a, b in active if counts[a] == counts[b] == 1)


def projection(x, y, links, tag_a, tag_b):
    before = [(a, b) for a, b in links if a.rec == x.rec and a.end < x.start]
    after = [(a, b) for a, b in links if a.rec == x.rec and a.start > x.end]
    if not before or not after:
        return None, "bracket"
    a0, b0 = min(before, key=lambda pair: (-pair[0].end, pair[0].row))
    a1, b1 = min(after, key=lambda pair: (pair[0].start, pair[0].row))
    distances = (x.start - a0.end, a1.start - x.end,
                 y.start - b0.end, b1.start - y.end)
    if b0.rec != y.rec or b1.rec != y.rec or not all(0 < d <= 180 for d in distances):
        return None, "bracket"
    if not clock_ok(tag_a, a0.start, a1.end) or not clock_ok(tag_b, b0.start, b1.end):
        return None, "bracket_clock"
    offsets = (b0.start - a0.start, b1.start - a1.start)
    if abs(offsets[1] - offsets[0]) > Decimal(".15"):
        return None, "bracket_drift"
    return sum(offsets) / 2, None


def uniqueness(a, b, x, y, omit, offset):
    within = Decimal(".25")
    if abs(y.end - x.end - offset) > within:
        return "projection"
    forward = sum(row.rec == y.rec and abs(row.end - x.end - offset) <= within
                  and similar(x, row, omit) for row in b)
    reverse = sum(row.rec == x.rec and abs(y.end - row.end - offset) <= within
                  and similar(row, y, omit) for row in a)
    return None if forward == reverse == 1 else "link_ambiguity"


def artifact_flags(x, y):
    shared = False
    # By fixing the smallest delay to one observed difference, search every
    # feasible window. Greedy matching gives the largest ordered match within it.
    delays = set()
    for a, b in product(x, y):
        delays.add(b - a)
        shared |= abs(b - a) <= TOL
    need = max(4, min(len(x), len(y)) - 1)
    for low in delays:
        i = j = matched = 0
        while i < len(x) and j < len(y):
            lag = y[j] - x[i]
            if lag < low:
                j += 1
            elif lag > low + 2 * TOL:
                i += 1
            else:
                i += 1
                j += 1
                matched += 1
                if matched >= need:
                    return True, shared
    return False, shared


def sign_class(a, b, budget):
    if min(abs(a), abs(b)) <= budget:
        return "tie"
    return "cross" if (a < 0) != (b < 0) else "same"


def synthetic():
    assert sign_class(Decimal(".005"), Decimal("-.003"), TOL) == "cross"
    assert sign_class(Decimal(".005"), Decimal(".003"), TOL) == "same"
    assert sign_class(TOL, Decimal("-.003"), TOL) == "tie"
    # Monotone clock transforms with different time origins and rates.
    ra = tuple(1000 + 2 * t for t in (Decimal(".11"), Decimal(".12")))
    rb = tuple(-50 + t / 2 for t in (Decimal(".21"), Decimal(".22")))
    assert sign_class(ra[1] - ra[0], rb[1] - rb[0], TOL) == "same"


def listed(rows, x, y, i, j):
    earlier, later = sorted((x.marks[i], y.marks[j]))
    return any(later - Decimal(".05") <= t < later and t <= earlier + TOL
               for candidate, _ in rows if candidate not in (x, y)
               for t in candidate.marks)


def audit_day(rows_a, rows_b, day):
    a = tuple(row for row, complete in rows_a if complete)
    b = tuple(row for row, complete in rows_b if complete)
    bins = reference_links(a, b)
    targets = defaultdict(list)
    for x, y, i, j in nominations(b):
        targets[len(x.marks), len(y.marks), i, j].append((x, y))
        targets[len(y.marks), len(x.marks), j, i].append((y, x))
    report = Counter(complete_a=len(a), complete_b=len(b))
    nominated_a, qualified_a = set(), set()
    quartets, witnessed = set(), set()
    cases = []
    for x, y, i, j in nominations(a):
        report["a_comparisons"] += 1
        nominated_a.add((x, y))
        accepted = {shift: [] for shift in (0, -30, 30)}
        for u, v in targets[len(x.marks), len(y.marks), i, j]:
            if not similar(x, u, i) or not similar(y, v, j):
                continue
            report["fingerprint_proposals"] += 1
            links = calibrated(bins, {x, y, u, v})
            if not links:
                report["calibration"] += 1
                continue
            offset_x, reason_x = projection(x, u, links, day + "a", day + "b")
            offset_y, reason_y = projection(y, v, links, day + "a", day + "b")
            if reason_x or reason_y:
                report[reason_x or reason_y] += 1
                continue
            for shift in accepted:
                reason = (uniqueness(a, b, x, u, i, offset_x + shift)
                          or uniqueness(a, b, y, v, j, offset_y + shift))
                if reason:
                    if shift == 0:
                        report[reason] += 1
                else:
                    accepted[shift].append((u, v))
        for shift, links in accepted.items():
            if len(links) != 1:
                if shift == 0 and links:
                    report["mapping_ambiguity"] += 1
                continue
            (u, v), = links
            flags = (artifact_flags(context(x, i), context(y, j)),
                     artifact_flags(context(u, i), context(v, j)))
            copied, shared = map(any, zip(*flags))
            if shift == 0:
                report["copy"] += copied
                report["shared"] += shared
                report["copy_and_shared"] += copied and shared
            if copied or shared:
                continue
            if shift:
                report[f"decoy_{shift:+}"] += 1
                continue
            qualified_a.add((x, y))
            quartet = (x.row, y.row, u.row, v.row)
            quartets.add(tuple(sorted(quartet)))
            gap_a, gap_b = y.marks[j] - x.marks[i], v.marks[j] - u.marks[i]
            report["eligible"] += 1
            for budget in BUDGETS:
                report[f"{budget}_{sign_class(gap_a, gap_b, budget)}"] += 1
            raw = sign_class(gap_a, gap_b, Decimal(0))
            report["nominal_cross"] += raw == "cross"
            challenged = False
            if raw == "cross":
                advance = max(Decimal(0), min(abs(gap_a), abs(gap_b)) - TOL)
                challenged = listed(rows_a, x, y, i, j) or listed(rows_b, u, v, i, j)
                primary = sign_class(gap_a, gap_b, TOL) == "cross"
                if primary:
                    report["listed_challenge"] += challenged
                    report["survivors"] += not challenged
                    for cap in ADVANCES:
                        report[f"advance_{cap}_survivors"] += advance > cap and not challenged
                    if not challenged:
                        witnessed.add(tuple(sorted(quartet)))
            else:
                advance = None
            cases.append((quartet, i + 1, j + 1, str(gap_a), str(gap_b),
                          raw, str(advance), challenged))
    report.update(a_pairs=len(nominated_a), one_view=len(nominated_a - qualified_a),
                  quartets=len(quartets), witnessed=len(witnessed))
    return report, cases


def sensitivity(cases):
    gaps = [(Decimal(case[3]), Decimal(case[4])) for case in cases]
    print("POST HOC fixed comparisons", len(cases))
    print("Both tested ordinals within 1–5:", sum(max(case[1:3]) <= 5 for case in cases))
    print("Median absolute tag-A separation (ms):", median(abs(a) for a, _ in gaps) * 1000)
    for shift_ms in (0, -5, 5, -10, 10, -20, 20, -50, 50):
        shift = Decimal(shift_ms) / 1000
        count = sum(sign_class(a, b + shift, TOL) == "cross" for a, b in gaps)
        print(f"Shift {shift_ms:+} ms: {count}/{len(gaps)}")


def run(path, details, posthoc):
    synthetic()
    calls, coverage = read_calls(path)
    reports = {}
    eligible_cases = []
    for day in DAYS:
        for suffix in ("a", "b"):
            tag = day + suffix
            print(tag, dict(sorted(coverage[tag].items())))
        reports[day], cases = audit_day(calls[day + "a"], calls[day + "b"], day)
        print(day, dict(sorted(reports[day].items())))
        if posthoc:
            eligible_cases.extend(cases)
        if details:
            for case in cases:
                print(day, case)
    total = sum(reports.values(), Counter())
    print("TOTAL", dict(sorted(total.items())))
    for omitted in (("sw119",), ("sw090", "sw091")):
        retained = sum((report for day, report in reports.items() if day not in omitted),
                       Counter())
        print("OMIT", "+".join(omitted), "eligible", retained["eligible"],
              "survivors", retained["survivors"])
    print("VERDICT", "witness" if total["survivors"] else
          "prediction fails" if total["eligible"] else "coverage stop")
    if posthoc:
        sensitivity(eligible_cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogue", type=Path)
    parser.add_argument("--details", action="store_true", help="print private source locators")
    parser.add_argument("--posthoc", action="store_true", help="shift tag B after selection")
    config = parser.parse_args()
    run(config.dialogue, config.details, config.posthoc)
