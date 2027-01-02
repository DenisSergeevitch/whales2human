"""Frozen local source-sensitivity audit of recipient opening pace."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import cache
import hashlib
from itertools import accumulate
import json
from pathlib import Path
from statistics import median

DIGESTS = (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
)
MAIN = {
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-31": ("sw090a", "sw090b"),
    "2015-04-01": ("sw091a", "sw091b"),
}
CALIBRATION = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114b", "sw114a"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090a", "sw090b"),
}
DATE_BY_TAG = {tag: day for pool in (MAIN, CALIBRATION) for day, tags in pool.items()
               for tag in tags}
RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
    "sw119a": 33470, "sw119b": 31620,
}
MS = Decimal(".001")
NEAR = Decimal(".002")
OFFSET = Decimal(".5")
IPI_MARGIN = Decimal(".05")
WINDOW = 16
SHIFTS = (-5, -2, 2, 5)


@dataclass(frozen=True)
class Row:
    release: int
    line: int
    rec: str
    day: str
    bout: str
    start_text: str
    start: Decimal | None
    role: bool | None
    count: int | None
    marks: tuple
    ipi: Decimal | None

    @property
    def locator(self):
        return self.release, self.line

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def prefix(self):
        return self.marks[:5] if len(self.marks) >= 5 else ()

    @property
    def fourth_gap_end(self):
        return self.prefix[-1]

    @property
    def gaps(self):
        return tuple(right - left for left, right in zip(self.prefix, self.prefix[1:]))

    @property
    def span(self):
        return (self.fourth_gap_end - self.start) / MS


def number(value):
    try:
        parsed = Decimal(value.strip())
    except (AttributeError, InvalidOperation):
        return None
    return parsed if parsed.is_finite() else None


def whole(value):
    parsed = number(value)
    return int(parsed) if parsed is not None and parsed == int(parsed) else None


def normalize_day(value):
    tokens = value.strip().split("-")
    try:
        day, month, year = tokens
        month = {"מרץ": "03", "מאי": "05"}.get(month, month)
        return date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return ""


def read_inputs(paths):
    tables = []
    for release, (path, expected) in enumerate(zip(paths, DIGESTS, strict=True)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch in source {release}")
        rows = []
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for line, fields in enumerate(csv.DictReader(handle), 2):
                rec = fields["REC"].strip()
                tag = rec[:6]
                if tag not in DATE_BY_TAG:
                    continue
                day = DATE_BY_TAG[tag]
                if release and (fields["Tag"].strip() != tag
                                or normalize_day(fields["Date"]) != day):
                    day = ""
                role = whole(fields["Whale"])
                focal = role == 1 if role is not None and role > 0 else None
                if release and whole(fields["Focal"]) != focal:
                    focal = None
                start_text = fields["TsTo"].strip()
                start = number(start_text)
                count = whole(fields["nClicks"])
                gaps = []
                if start is not None and count is not None and count > 0:
                    for ordinal in range(1, count):
                        gap = number(fields.get(f"ICI{ordinal}"))
                        if gap is None or gap <= 0:
                            break
                        gaps.append(gap)
                    marks = tuple(accumulate(gaps, initial=start))
                else:
                    marks = ()
                ipi_values = ()
                if release:
                    ipi_values = tuple(
                        value for ordinal in range(1, 6)
                        if (value := number(fields[f"IPI{ordinal}"])) is not None
                        and 0 < value != 65535
                    )
                rows.append(Row(
                    release, line, rec, day, fields.get("Bout", "").strip(), start_text,
                    start, focal, count, marks,
                    median(ipi_values) if len(ipi_values) >= 3 else None,
                ))
        tables.append(rows)
    return tables


def alike(first, second, tolerance=NEAR, inclusive=False):
    if not first.prefix or not second.prefix:
        return False
    largest = max(abs(left - right) for left, right in zip(first.gaps, second.gaps))
    return largest <= tolerance if inclusive else largest < tolerance


def local_group(row):
    return row.release, row.rec, row.bout


def chronological(row):
    return row.start, row.line


def release_ok(row, cutoff):
    return (row.tag not in RELEASE or cutoff <= RELEASE[row.tag] - 30) and cutoff >= 0


class Audit:
    def __init__(self, tables):
        self.tables = tables
        self.tag_rows = defaultdict(list)
        self.groups = defaultdict(list)
        self.records = defaultdict(list)
        self.crosswalk = {}
        keys = [defaultdict(list), defaultdict(list)]
        for rows in tables:
            for row in rows:
                keys[row.release][(row.tag, row.start_text)].append(row)
                self.tag_rows[(row.release, row.tag)].append(row)
                self.groups[local_group(row)].append(row)
                self.records[(row.release, row.rec)].append(row)
        for key, left in keys[0].items():
            right = keys[1][key]
            if len(left) == len(right) == 1 and left[0].start is not None:
                a, b = left[0], right[0]
                if a.day and a.day == b.day:
                    self.crosswalk[a] = b
                    self.crosswalk[b] = a
        self.directed = defaultdict(list)
        self.shift_counts = defaultdict(Counter)
        self.primary_pairs = {}
        for day in MAIN.keys() | CALIBRATION.keys():
            options = set()
            for group in (MAIN, CALIBRATION):
                tags = group.get(day, ())
                if len(tags) > 1:
                    options.update((tags[0], other) for other in tags[1:])
            for tag_a, tag_b in sorted(options):
                pairs = self.supported_pairs(tag_a, tag_b)
                self.primary_pairs[(tag_a, tag_b)] = pairs
                for a, b in pairs:
                    self.directed[a].append(b)
                    self.directed[b].append(a)
        self.primary = []
        self.broad = []

    def supported_pairs(self, tag_a, tag_b):
        candidates_a = [r for r in self.tag_rows[(0, tag_a)] if r.prefix]
        candidates_b = [r for r in self.tag_rows[(0, tag_b)] if r.prefix]
        candidates_b.sort(key=lambda row: row.gaps[0])
        gap_b = [row.gaps[0] for row in candidates_b]
        candidates = []
        for a in candidates_a:
            gap = a.gaps[0]
            first = bisect_left(gap_b, gap - NEAR)
            last = bisect_right(gap_b, gap + NEAR)
            candidates.extend((a.start - b.start, a, b) for b in candidates_b[first:last]
                              if alike(a, b))
        candidates.sort(key=lambda pair: pair[0])
        offsets = [pair[0] for pair in candidates]
        supported = []
        for offset, a, b in candidates:
            lo = bisect_left(offsets, offset - OFFSET)
            hi = bisect_right(offsets, offset + OFFSET)
            other = [(p, q) for _, p, q in candidates[lo:hi] if p != a and q != b]
            if len({p for p, _ in other}) < 2 or len({q for _, q in other}) < 2:
                continue
            supported.append((a, b))
            if a.role is not True or b.role is not True:
                continue
            for shift in SHIFTS:
                lo = bisect_left(offsets, offset + shift - OFFSET)
                hi = bisect_right(offsets, offset + shift + OFFSET)
                self.shift_counts[(tag_a, tag_b)][shift] += sum(
                    (p == a or q == b) and (p, q) != (a, b)
                    for _, p, q in candidates[lo:hi]
                )
        return supported

    def mapped(self, row):
        other = self.crosswalk.get(row)
        if (other is None or row.role is None or row.role != other.role
                or not alike(row, other, tolerance=MS, inclusive=True)):
            return None
        return other

    def partner(self, row, tag):
        options = [p for p in self.directed[row] if p.tag == tag]
        if len(options) != 1:
            return None
        other = options[0]
        if sum(p.tag == row.tag for p in self.directed[other]) != 1:
            return None
        mapped_row, mapped_other = self.mapped(row), self.mapped(other)
        if (mapped_row is None or mapped_other is None
                or not alike(mapped_row, mapped_other)):
            return None
        return other

    def dual_credit(self, row):
        return row.role is True and any(p.role is True for p in self.directed[row])

    @cache
    def clean(self, row, extension=Decimal(0)):
        if not row.prefix:
            return False
        cutoff = row.fourth_gap_end + extension
        if not release_ok(row, cutoff):
            return False
        for other in self.records[(row.release, row.rec)]:
            if other == row:
                continue
            if other.start is None:
                return False
            if other.start > cutoff:
                continue
            if row.start - WINDOW <= other.start < row.start:
                if other.count is None or len(other.marks) != other.count:
                    return False
                last_before_cutoff = max((m for m in other.marks if m <= cutoff),
                                         default=other.start)
                if last_before_cutoff >= row.start:
                    return False
                if (row.start - other.start <= 1 and alike(row, other)
                        and other.fourth_gap_end <= cutoff):
                    return False
            if any(
                row.start <= mark <= row.fourth_gap_end
                or any(abs(mark - own) <= NEAR for own in row.prefix)
                for mark in other.marks if mark <= cutoff
            ):
                return False
        return True

    @staticmethod
    def same_group(row, anchor):
        return local_group(row) == local_group(anchor)

    def history(self, anchor, focal):
        candidates = [
            row for row in self.groups[local_group(anchor)]
            if row.start is not None and anchor.start - WINDOW <= row.start < anchor.start
            and row.role in (focal, None)
        ]
        if not candidates:
            return None
        winner = max(candidates, key=chronological)
        if winner.role is not focal or sum(r.start == winner.start for r in candidates) > 1:
            return None
        return winner

    def history_pair(self, anchor, focal):
        mapped_anchor = self.mapped(anchor)
        row = self.history(anchor, focal)
        mapped_history = self.mapped(row) if row else None
        if (mapped_history is None or self.history(mapped_anchor, focal) != mapped_history
                or not self.clean(row) or not self.clean(mapped_history)
                or row.fourth_gap_end >= anchor.start
                or mapped_history.fourth_gap_end >= mapped_anchor.start):
            return None
        return row

    def target_in_release(self, anchor):
        cutoff = anchor.fourth_gap_end
        rows = self.tag_rows[(anchor.release, anchor.tag)]
        for row in rows:
            if row.rec == anchor.rec and row.start is None:
                return "unknown-target-clock", None
            if (row != anchor and row.rec == anchor.rec
                    and row.start is not None and row.role is not False
                    and anchor.start <= row.start <= cutoff):
                return "target-already-started", None
        options = [
            row for row in rows
            if row.start is not None and cutoff < row.start <= cutoff + WINDOW
            and row.role is not False
        ]
        if not options:
            return "no-marked-target", None
        first = min(options, key=chronological)
        if sum(row.start == first.start for row in options) > 1:
            return "tied-target", None
        if not self.same_group(first, anchor):
            return "target-outside-group", first
        if first.role is not True:
            return "target-role-unknown", first
        if not first.prefix:
            return "short-target", first
        if not self.clean(first, NEAR):
            return "competing-target", first
        return "target", first

    def paired_target(self, anchor):
        one_status, one = self.target_in_release(anchor)
        two_status, two = self.target_in_release(self.mapped(anchor))
        if one_status != "target":
            return one_status, one, two
        if two_status != "target":
            return f"retag-{two_status}", one, two
        if self.mapped(one) != two:
            return "target-crosswalk", one, two
        return "target", one, two

    def ipi_preference(self, a, b):
        maps = self.mapped(a), self.mapped(b)
        exemplars = {True: [], False: []}
        for row in self.groups[local_group(b)]:
            if not row.prefix or row.role is None or row.fourth_gap_end >= b.start:
                continue
            other = self.partner(row, a.tag)
            if (other is None or other.role is None or other.role == row.role
                    or other.fourth_gap_end >= a.start
                    or not self.same_group(other, a)):
                continue
            mapped_row, mapped_other = self.mapped(row), self.mapped(other)
            if (mapped_row.ipi is None or mapped_other.ipi is None
                    or mapped_row.fourth_gap_end >= maps[1].start
                    or mapped_other.fourth_gap_end >= maps[0].start
                    or not self.same_group(mapped_row, maps[1])
                    or not self.same_group(mapped_other, maps[0])
                    or not all(self.clean(r) for r in (row, other, mapped_row, mapped_other))):
                continue
            exemplars[row.role].append((mapped_other.ipi, mapped_row.ipi))

        counts = [len(exemplars[False]), len(exemplars[True])]
        if min(counts) < 10:
            return "insufficient-history", counts
        if any(row.ipi is None for row in maps):
            return "missing-anchor-ipi", counts

        def vote(past_a, past_b):
            delta = []
            for index, row in enumerate(maps):
                dist_a = abs(row.ipi - median(x[index] for x in past_a))
                dist_b = abs(row.ipi - median(x[index] for x in past_b))
                delta.append(dist_b - dist_a)
            if min(delta) > IPI_MARGIN:
                return "A"
            if max(delta) < -IPI_MARGIN:
                return "B"
            return "discordant-or-small-margin"

        history_a, history_b = exemplars[False], exemplars[True]
        preference = vote(history_a, history_b)
        if preference in ("A", "B"):
            drop_a = (vote(history_a[:i] + history_a[i + 1:], history_b)
                      for i in range(len(history_a)))
            drop_b = (vote(history_a, history_b[:i] + history_b[i + 1:])
                      for i in range(len(history_b)))
            if not all(check == preference for checks in (drop_a, drop_b) for check in checks):
                return "unstable-preference", counts
        return preference, counts

    def score_primary(self):
        for day, (tag_a, tag_b) in MAIN.items():
            for a, b in self.primary_pairs[(tag_a, tag_b)]:
                if a.role is not True or b.role is not True:
                    continue
                case = {"day": day, "anchor": b.line, "peer": a.line,
                        "retag_anchor": line_or_none(self.crosswalk.get(b)),
                        "retag_peer": line_or_none(self.crosswalk.get(a))}
                self.primary.append(case)
                aon, bon = self.mapped(a), self.mapped(b)
                if self.partner(b, tag_a) != a:
                    case["status"] = "ambiguous-pair-or-crosswalk"
                    continue
                if not all(self.clean(row) for row in (a, b, aon, bon)):
                    case["status"] = "unclean-prefix"
                    continue
                last_a = self.history_pair(b, False)
                last_b = self.history_pair(b, True)
                if last_a is None or last_b is None:
                    case.update(status="history-missing-or-ambiguous",
                                s01_history_a=line_or_none(self.history(b, False)),
                                s01_history_b=line_or_none(self.history(b, True)))
                    continue
                far_a = self.partner(last_a, tag_a)
                far_b = self.partner(last_b, tag_a)
                if not all(
                    far is not None and far.role is expected
                    and self.same_group(far, a) and self.same_group(self.mapped(far), aon)
                    and self.clean(far) and self.clean(self.mapped(far))
                    and far.fourth_gap_end < a.start
                    and self.mapped(far).fourth_gap_end < aon.start
                    for far, expected in ((far_a, True), (far_b, False))
                ):
                    case["status"] = "history-peer-uncertain"
                    continue
                preference, counts = self.ipi_preference(a, b)
                case.update(past_a=last_a.line, past_b=last_b.line, cutoff=str(b.fourth_gap_end),
                            preference=preference, exemplar_counts=counts,
                            known_release=b.tag in RELEASE,
                            shift_ms=str(abs(last_b.span - last_a.span) / 2),
                            forecasts=[float(value) for value in (
                                last_b.span, (last_b.span + b.span) / 2,
                                b.span, (b.span + last_a.span) / 2,
                            )])
                status, target, retag_y = self.paired_target(b)
                case.update(status=status, target=line_or_none(target),
                            retag_target=line_or_none(retag_y))
                if status != "target":
                    continue
                peer_y = self.partner(target, tag_a)
                if (peer_y is None or peer_y.role is not False
                        or not self.same_group(peer_y, a)
                        or not self.same_group(self.mapped(peer_y), aon)
                        or peer_y.start <= a.fourth_gap_end
                        or self.mapped(peer_y).start <= aon.fourth_gap_end
                        or not self.clean(peer_y, NEAR)
                        or not self.clean(self.mapped(peer_y), NEAR)):
                    case["status"] = "target-peer-uncertain"
                    continue
                case.update(target_peer=peer_y.line, outcome=float(target.span))

    def score_calibration(self):
        for day, (tag, *peers) in CALIBRATION.items():
            candidates = [row for row in self.tag_rows[(0, tag)] if row.role is False]
            by_cutoff = Counter((row.rec, row.fourth_gap_end) for row in candidates if row.prefix)
            by_prev = set()
            trials = defaultdict(list)
            ordered = sorted(candidates, key=lambda r: (
                r.fourth_gap_end if r.prefix else Decimal("Infinity"), r.line,
            ))
            for anchor in ordered:
                case = {"day": day, "anchor": anchor.line}
                self.broad.append(case)
                mapped_anchor = self.mapped(anchor)
                if mapped_anchor is None or not self.clean(anchor) or not self.clean(mapped_anchor):
                    case["status"] = "short-unclean-or-unlinked-anchor"
                    continue
                if by_cutoff[(anchor.rec, anchor.fourth_gap_end)] > 1:
                    case["status"] = "tied-cutoff"
                    continue
                past = self.history_pair(anchor, True)
                if past is None or self.dual_credit(past) or alike(past, anchor):
                    case["status"] = "history-missing-or-ambiguous"
                    continue
                if past in by_prev:
                    case["status"] = "repeat-history"
                    continue
                by_prev.add(past)
                case.update(past=past.line, cutoff=str(anchor.fourth_gap_end),
                            persistence=float(past.span), cue=float(anchor.span))
                trials[(anchor.rec, int(anchor.start // 60))].append((anchor, past, case))
            for group in trials.values():
                group.sort(key=lambda triple: chronological(triple[0]))
                cues = group[1:] + group[:1]
                for (anchor, past, case), (shifted, _, _) in zip(group, cues, strict=True):
                    case.update(borrow=float((past.span + anchor.span) / 2),
                                rotated=float((past.span + shifted.span) / 2),
                                rotated_anchor=shifted.line, movable=len(group) > 1)
                    status, target, retag_y = self.paired_target(anchor)
                    case.update(status=status, target=line_or_none(target),
                                retag_target=line_or_none(retag_y))
                    if status != "target":
                        continue
                    if self.dual_credit(target):
                        case["status"] = "target-double-credit"
                        continue
                    case.update(outcome=float(target.span), complementary=any(
                        self.complementary_turn(anchor, past, target, peer) for peer in peers
                    ))

    def complementary_turn(self, anchor, past, target, tag):
        a, p, y = (self.partner(row, tag) for row in (anchor, past, target))
        if not all((a, p, y)) or (a.role, p.role, y.role) != (True, False, False):
            return False
        aa, pp, yy = (self.mapped(row) for row in (a, p, y))
        return (
            self.same_group(p, a) and self.same_group(y, a)
            and self.same_group(pp, aa) and self.same_group(yy, aa)
            and p.fourth_gap_end < a.start and pp.fourth_gap_end < aa.start
            and a.fourth_gap_end < y.start and aa.fourth_gap_end < yy.start
            and all(self.clean(row) for row in (a, p, aa, pp))
            and all(self.clean(row, NEAR) for row in (y, yy))
        )

    def ledger(self):
        return {
            "primary": sorted(self.primary, key=case_key),
            "calibration": sorted(self.broad, key=case_key),
            "shifted_partners": {
                DATE_BY_TAG[a]: {str(shift): self.shift_counts[(a, b)][shift] for shift in SHIFTS}
                for a, b in MAIN.values()
            },
        }


def line_or_none(row):
    return row.line if row else None


def case_key(case):
    return case["day"], case["anchor"], case.get("peer", 0)


def date_mean(cases, value):
    groups = defaultdict(list)
    for case in cases:
        groups[case["day"]].append(value(case))
    return (sum(sum(group) / len(group) for group in groups.values()) / len(groups)
            if groups else None)


def first_per_target(cases):
    first = {}
    for case in sorted(cases, key=lambda c: Decimal(c["cutoff"])):
        key = case["day"], case["target"]
        if key not in first:
            first[key] = case
        elif first[key] and Decimal(first[key]["cutoff"]) == Decimal(case["cutoff"]):
            first[key] = None
    return [case for case in first.values() if case]


def omit_largest(cases):
    counts = Counter(case["day"] for case in cases)
    if not counts:
        return None, []
    day = min(counts, key=lambda group: (-counts[group], group))
    return day, [case for case in cases if case["day"] != day]


def primary_losses(cases):
    def errors(case):
        return tuple(abs(forecast - case["outcome"]) for forecast in case["forecasts"])

    def gain(case):
        h_a, c_a, h_b, c_b = errors(case)
        return h_a - c_a, h_b - c_b

    def if_preferred(case):
        gains = gain(case)
        if case["preference"] == "A":
            return gains[:1]
        if case["preference"] == "B":
            return gains[1:]
        return gains

    return {
        "n": len(cases),
        "days": len({c["day"] for c in cases}),
        "mae_h_a_c_a_h_b_c_b": [date_mean(cases, lambda c, i=i: errors(c)[i])
                               for i in range(4)],
        "switches": sum(a * b < 0 for a, b in map(gain, cases)),
        "ties": sum(a == 0 or b == 0 for a, b in map(gain, cases)),
        "gain_range": [date_mean(cases, lambda c: choice(gain(c))) for choice in (min, max)],
        "gain_range_conditioned_on_ipi": [date_mean(cases, lambda c: choice(if_preferred(c)))
                                         for choice in (min, max)],
        "ipi_preferred_gain": date_mean(
            [c for c in cases if c["preference"] in ("A", "B")], lambda c: if_preferred(c)[0],
        ),
    }


def calibration_losses(cases):
    return {
        "n": len(cases), "days": len({c["day"] for c in cases}),
        "mae_h_c_rotated": [date_mean(cases, lambda c, key=key: abs(c[key] - c["outcome"]))
                            for key in ("persistence", "borrow", "rotated")],
        "complementary": sum(c["complementary"] for c in cases),
    }


def summarize(ledger):
    pri, cal = ledger["primary"], ledger["calibration"]
    issued = [c for c in pri if "forecasts" in c]
    shifts = [Decimal(c["shift_ms"]) for c in issued]
    pri_targets = [c for c in pri if "outcome" in c]
    cal_targets = [c for c in cal if "outcome" in c]
    drop_pri, remaining_pri = omit_largest(pri_targets)
    drop_cal, remaining_cal = omit_largest(cal_targets)
    return {
        "primary": {
            "candidates": len(pri), "candidate_anchors": len({c["anchor"] for c in pri}),
            "statuses": dict(Counter(c["status"] for c in pri)),
            "candidate_count_by_date": dict(Counter(c["day"] for c in pri)),
            "stages_by_date": {day: dict(Counter(c["status"] for c in pri if c["day"] == day))
                               for day in MAIN},
            "shifted_partners": ledger["shifted_partners"],
            "issued": len(issued), "known_release": sum(c["known_release"] for c in issued),
            "preferences": dict(Counter(c["preference"] for c in issued)),
            "missing_local_s01_history": {
                side: sum(c.get("status") == "history-missing-or-ambiguous"
                          and c.get(f"s01_history_{side.lower()}") is None for c in pri)
                for side in ("A", "B")
            },
            "shift_max_ms": float(max(shifts)) if shifts else None,
            "shifts_at_least_five_ms": sum(shift >= 5 for shift in shifts),
            "paired": primary_losses(pri_targets),
            "largest_paired_date": drop_pri, "without_largest": primary_losses(remaining_pri),
            "one_per_target": primary_losses(first_per_target(pri_targets)),
        },
        "calibration": {
            "candidates": len(cal),
            "issued": sum("cutoff" in c for c in cal),
            "statuses": dict(Counter(c["status"] for c in cal)),
            "count_by_date": dict(Counter(c["day"] for c in cal_targets)),
            "all": calibration_losses(cal_targets),
            "movable": calibration_losses([c for c in cal_targets if c["movable"]]),
            "largest_date": drop_cal, "without_largest": calibration_losses(remaining_cal),
        },
    }


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("cases", type=Path)
    return parser.parse_args()


def main():
    args = arguments()
    audit = Audit(read_inputs((args.s01, args.s19a)))
    audit.score_primary()
    audit.score_calibration()
    ledger = audit.ledger()
    ledger["summary"] = summarize(ledger)
    args.cases.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(ledger["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
