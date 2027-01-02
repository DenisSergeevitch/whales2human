"""Audit transfer of pre-established caller roles across paired DTags."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import asdict, dataclass, replace
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MS = 10**6
SECOND = 10**9
PAIRS = (("119a", "119b"), ("078a", "078c"), ("090a", "090b"), ("091a", "091b"))


def decimal(text):
    try:
        number = Decimal(text)
    except (InvalidOperation, ValueError):
        return None
    return number if number.is_finite() else None


def integer(text):
    number = decimal(text)
    return int(number) if number is not None and number == int(number) else None


def ticks(text):
    number = decimal(text)
    return round(number * SECOND) if number is not None else None


@dataclass(frozen=True)
class Mark:
    line: int
    start: int
    scope: tuple
    n: int | None
    gaps: tuple
    role: int | None

    @property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.start))

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def valid(self):
        return self.n is not None and 4 <= self.n <= 41 and len(self.gaps) == self.n - 1


def read_marks(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S19A digest")
    wanted = {tag for pair in PAIRS for tag in pair}
    marks = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"].removeprefix("sw")
            if tag not in wanted:
                continue
            start = ticks(row["TsTo"])
            if start is None:
                raise ValueError(f"Non-finite onset at CSV line {line}")
            rec, bout = row["REC"].strip(), integer(row["Bout"])
            n, role, focal = (integer(row[key]) for key in ("nClicks", "Whale", "Focal"))
            valid_role = role is not None and role > 0 and focal == int(role == 1)
            gaps = []
            for i in range(1, min(41, max(1, n or 1))):
                gap = ticks(row[f"ICI{i}"])
                if gap is None or gap <= 0:
                    break
                gaps.append(gap)
            marks[tag].append(Mark(line, start, (rec, bout), n, tuple(gaps),
                                   role if valid_role else None))
    return {tag: tuple(sorted(marks[tag], key=lambda m: (m.start, m.line)))
            for tag in sorted(wanted)}


class Recording:
    def __init__(self, marks):
        self.marks = marks
        self.by_start = tuple(mark.start for mark in marks)
        self.ties = Counter(self.by_start)
        self.timeline = sorted((time, mark.line) for mark in marks for time in mark.clicks)
        self.click_times = tuple(time for time, _ in self.timeline)
        self.shapes = defaultdict(list)
        for mark in marks:
            if mark.valid:
                self.shapes[mark.n].append(mark)

    def clean(self, mark, cutoff):
        if self.ties[mark.start] != 1:
            return False
        for click in mark.clicks:
            lo = bisect_left(self.click_times, click - 2 * MS)
            hi = bisect_right(self.click_times, min(click + 2 * MS, cutoff))
            if any(line != mark.line for _, line in self.timeline[lo:hi]):
                return False
        return True

    def prior(self, cue):
        if not valid_scope(cue):
            return ()
        lo = bisect_left(self.by_start, cue.start - 60 * SECOND)
        hi = bisect_left(self.by_start, cue.start)
        return tuple(mark for mark in self.marks[lo:hi]
                     if mark.scope == cue.scope and mark.valid and mark.end < cue.start)

    def first_after(self, cue):
        index = bisect_right(self.by_start, cue.start)
        if index == len(self.marks):
            return None, "missing"
        mark = self.marks[index]
        horizon = cue.end + 8 * SECOND
        if self.ties[mark.start] != 1:
            return mark, "tie"
        if mark.scope != cue.scope:
            return mark, "scope"
        if mark.start <= cue.end:
            return mark, "overlap"
        if mark.start > horizon:
            return mark, "late"
        if not mark.valid:
            return mark, "unusable"
        if mark.end > horizon:
            return mark, "incomplete"
        if not self.clean(mark, horizon):
            return mark, "collision"
        return mark, "eligible"

    def followups(self, cue, count):
        horizon = cue.end + 8 * SECOND
        return tuple(mark for mark in self.shapes[count] if mark.scope == cue.scope
                     and cue.end < mark.start and mark.end <= horizon and self.clean(mark, horizon))

    def truncated(self, cutoff):
        marks = tuple(replace(mark, gaps=tuple(b - a for a, b in zip(
            mark.clicks, mark.clicks[1:]) if b <= cutoff))
            for mark in self.marks if mark.start <= cutoff)
        return Recording(marks)

    def perturbed(self, cutoff):
        prefix = self.truncated(cutoff).marks
        return Recording(prefix + (Mark(-1, cutoff + 1, ("synthetic", 0), 4,
                                        (MS, MS, MS), 1),))


def valid_scope(mark):
    return bool(mark.scope[0]) and mark.scope[1] is not None


def resembles(a, b, tolerance):
    return a.valid and b.valid and a.n == b.n and all(
        abs(x-y) <= tolerance for x, y in zip(a.gaps, b.gaps))


def unique(edges):
    counts_a = Counter(a.line for a, _ in edges)
    counts_b = Counter(b.line for _, b in edges)
    return tuple((a, b) for a, b in edges if counts_a[a.line] == counts_b[b.line] == 1)


def history(a_rec, b_rec, a, b, tolerance, corridor):
    earlier_a = [r for r in a_rec.prior(a) if a_rec.clean(r, a.end)]
    earlier_b = [r for r in b_rec.prior(b) if b_rec.clean(r, b.end)]
    center = b.start - a.start
    edges = [(x, y) for x, y in product(earlier_a, earlier_b)
             if abs(y.start - x.start - center) <= corridor and resembles(x, y, tolerance)]
    return unique(edges)


def cue_pairs(a_rec, b_rec, tolerance, corridor):
    supported = []
    for a in a_rec.marks:
        if not a.valid:
            continue
        for b in b_rec.shapes[a.n]:
            if not resembles(a, b, tolerance):
                continue
            links = history(a_rec, b_rec, a, b, tolerance, corridor)
            if len(links) >= 2:
                supported.append((a, b, links))
    exclusive = {(a.line, b.line) for a, b in unique([(a, b) for a, b, _ in supported])}
    return supported, exclusive


def pair_roles(a_rec, a, b, links):
    newest = {}
    for mark in reversed(a_rec.prior(a)):
        if mark.role is not None and mark.role != 1:
            newest.setdefault(mark.role, mark)
        if len(newest) == 2:
            break
    if len(newest) != 2:
        return "fewer than two", ()
    if any(a_rec.ties[m.start] != 1 for m in newest.values()):
        return "prior onset tie", ()
    counts = Counter((x.role, y.role) for x, y in links
                     if x.role is not None and y.role is not None)
    matches = []
    for role in newest:
        others = [y for x, y in counts if x == role]
        if len(others) != 1:
            return ("incomplete map" if not others else "conflicting map"), ()
        other = others[0]
        if other == b.role or any(y == other and x != role for x, y in counts):
            return "conflicting map", ()
        if counts[role, other] < 2:
            return "incomplete map", ()
        matches.append((role, other))
    return "mapped", tuple(matches)


def same_endpoint(a_rec, b_rec, a, b, x, y, tolerance, corridor):
    offset = (y.start - x.start) - (b.start - a.start)
    comparable = resembles(x, y, tolerance)
    placebo = tuple(comparable and abs(offset - shift * SECOND) <= corridor for shift in (-1, 1))
    if abs(offset) > corridor:
        return "target offset", placebo
    if not comparable:
        return ("target count" if x.n != y.n else "target gaps"), placebo
    center = b.start - a.start
    other_a = [z for z in a_rec.followups(a, y.n) if z.line != x.line
               and abs(y.start - z.start - center) <= corridor and resembles(z, y, tolerance)]
    other_b = [z for z in b_rec.followups(b, x.n) if z.line != y.line
               and abs(z.start - x.start - center) <= corridor and resembles(x, z, tolerance)]
    return ("target ambiguous" if other_a or other_b else "linked"), placebo


@dataclass
class Case:
    direction: str
    a: int
    b: int | None = None
    a_start: int | None = None
    scopes: tuple = ()
    status: str = "invalid cue"
    target_a: int | None = None
    target_b: int | None = None
    follow_a: str = ""
    follow_b: str = ""
    decoded: tuple = ()
    mapping: tuple = ()
    placebo: tuple = ()
    audit: tuple = ()


def score(marks, tolerance, corridor, check_prefix=True):
    cases = []
    for pair in PAIRS:
        recordings = {tag: Recording(marks[tag]) for tag in pair}
        for name_a, name_b in (pair, pair[::-1]):
            a_rec, b_rec = recordings[name_a], recordings[name_b]
            supported, exclusive = cue_pairs(a_rec, b_rec, tolerance, corridor)
            options = defaultdict(list)
            for a, b, links in supported:
                options[a.line].append((b, links))
            for a in a_rec.marks:
                if a.role != 1:
                    continue
                case = Case(f"{name_a}>{name_b}", a.line, a_start=a.start)
                cases.append(case)
                if not a.valid or not valid_scope(a):
                    continue
                partners = options[a.line]
                if not partners:
                    case.status = "no clock-supported cue"
                    continue
                if len(partners) != 1 or (a.line, partners[0][0].line) not in exclusive:
                    case.status = "ambiguous cue"
                    continue
                b, links = partners[0]
                case.b = b.line
                case.scopes = (a.scope, b.scope)
                if b.role in (None, 1):
                    case.status = "conflicting cue credit"
                    continue
                if not a_rec.clean(a, a.end) or not b_rec.clean(b, b.end):
                    case.status = "cue collision or tie"
                    continue
                case.status, case.mapping = pair_roles(a_rec, a, b, links)
                if check_prefix:
                    # Adding a row 1 ns after issue cannot veto even the last cue click.
                    pa, pb = a_rec.perturbed(a.end), b_rec.perturbed(b.end)
                    pl = history(pa, pb, a, b, tolerance, corridor)
                    assert links == pl and pair_roles(pa, a, b, pl) == (case.status, case.mapping)
                    assert pa.clean(a, a.end) and pb.clean(b, b.end)
                    at_cutoff = tuple(sorted(
                        (*a_rec.truncated(a.end).marks,
                         Mark(-2, a.end, a.scope, 4, (MS, MS, MS), 2)),
                        key=lambda row: (row.start, row.line)))
                    ca = Recording(at_cutoff)
                    assert not ca.clean(a, a.end)
                    assert ca.prior(a) == a_rec.prior(a)
                if case.status != "mapped":
                    continue
                x, case.follow_a = a_rec.first_after(a)
                y, case.follow_b = b_rec.first_after(b)
                case.target_a, case.target_b = (r.line if r is not None else None for r in (x, y))
                if (case.follow_a, case.follow_b) != ("eligible", "eligible"):
                    case.status = "endpoint exclusion"
                    continue
                case.status, case.placebo = same_endpoint(
                    a_rec, b_rec, a, b, x, y, tolerance, corridor)
                case.audit = (max((abs(g-h) for g, h in zip(x.gaps, y.gaps)), default=0),
                              (y.start - x.start) - (b.start - a.start))
                if case.status != "linked":
                    continue
                decode = {b_role: a_role for a_role, b_role in case.mapping}
                left = x.role if x.role in decode.values() else None
                right = decode.get(y.role)
                case.decoded = (left, right)
                if left is None or right is None:
                    case.status = "one mapped" if left is not None or right is not None else "neither mapped"
                else:
                    case.status = "agree" if left == right else "crossed"
    return cases


def encounter(case):
    code = case.direction[:3]
    return "090/091" if code in ("090", "091") else code


def summary(cases):
    strata = defaultdict(list)
    for case in sorted(cases, key=lambda c: (c.a_start, c.a)):
        if case.decoded and None not in case.decoded:
            strata[case.direction, case.scopes].append(case.decoded)
    expected = Fraction(0)
    informative = 0
    for seq in strata.values():
        aa, bb = map(Counter, zip(*seq))
        expected += Fraction(sum(aa[key] * bb[key] for key in aa), len(seq))
        informative += int(len(aa) > 1 and len(bb) > 1)
    mapped = [case for case in cases if case.mapping]
    linked = [case for case in mapped if case.decoded]
    return {
        "cues": len(cases), "stages": dict(sorted(Counter(c.status for c in cases).items())),
        "mapped": len(mapped), "linked": len(linked),
        "agree": sum(c.status == "agree" for c in linked),
        "crossed": sum(c.status == "crossed" for c in linked),
        "rotation_expected": str(expected) if strata else None, "informative_rotation_strata": informative,
        "marginal_A": dict(Counter(c.decoded[0] for c in linked if None not in c.decoded)),
        "marginal_B": dict(Counter(c.decoded[1] for c in linked if None not in c.decoded)),
        "first_mark_reasons": dict(sorted(Counter(
            f"{c.follow_a}/{c.follow_b}" for c in mapped).items())),
        "placebo_matches": [sum(c.placebo[i] for c in mapped if c.placebo) for i in (0, 1)],
    }


def report(cases):
    groups = sorted({encounter(case) for case in cases})
    return {
        "all": summary(cases),
        "groups": {group: summary([c for c in cases if encounter(c) == group]) for group in groups},
        "omit": {group: summary([c for c in cases if encounter(c) != group]) for group in groups},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private per-cue JSON destination")
    args = parser.parse_args()
    marks = read_marks(args.retag)
    primary = score(marks, 2 * MS, 100 * MS)
    strict = score(marks, MS, 50 * MS)
    results = {"primary": report(primary), "strict": report(strict)}
    if args.cases:
        args.cases.write_text(json.dumps({"primary": [asdict(c) for c in primary],
                                          "strict": [asdict(c) for c in strict]}, indent=2) + "\n",
                              encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
