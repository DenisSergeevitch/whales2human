"""Replay the frozen T-3216 selector and conditional order comparison."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
import json
from pathlib import Path
from statistics import median

S = 1_000_000_000
TOL = S // 500
HORIZON = 8 * S
DATES = dict(sw106a="2014-04-16", sw114a="2014-04-24", sw119a="2014-04-29",
             sw061b="2015-03-02", sw078a="2015-03-19", sw085a="2015-03-26",
             sw090a="2015-03-31")
AFFECTED = {"sw061b002", "sw061b003", "sw061b004"}


@dataclass(frozen=True)
class Mark:
    line: int
    role: int
    clicks: tuple
    gaps: tuple

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")
    with path.open(newline="", encoding="utf-8") as stream:
        yield from enumerate(csv.DictReader(stream), 2)


def ticks(text, exact=True):
    value = Decimal(text) * S
    result = int(value)
    if exact and value != result:
        raise ValueError("S01 time is not an exact nanosecond")
    return result


def load(dialogues, retag):
    segments = defaultdict(list)
    for line, row in read(dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"):
        rec = row["REC"]
        if rec[:6] not in DATES:
            continue
        n, role = int(row["nClicks"]), int(row["Whale"])
        gaps = tuple(ticks(row[f"ICI{i}"]) for i in range(1, n))
        if min(n, role, *gaps) <= 0:
            raise ValueError(f"Invalid S01 mark at line {line}")
        segments[rec].append(Mark(line, role, tuple(accumulate(gaps, initial=ticks(row["TsTo"]))), gaps))

    retag_marks = []
    for _, row in read(retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
        if row["Tag"].lower() == "sw061b" and row["Bout"]:
            bout = Decimal(row["Bout"])
            if bout.is_finite() and bout == int(bout):
                retag_marks.append((ticks(row["TsTo"], False), int(bout), row))
    return {rec: sorted(rows, key=lambda x: (x.start, x.line))
            for rec, rows in sorted(segments.items())}, retag_marks


def scope_marks(rec, rows, retag_marks):
    if rec not in AFFECTED:
        return [0] * len(rows), [0] * len(rows)
    bouts = []
    for mark in rows:
        matches = [item for item in retag_marks if abs(item[0] - mark.start) <= TOL]
        options = {bout for _, bout, _ in matches}
        if len(options) > 1:
            options = {bout for _, bout, row in matches
                       if Decimal(row["nClicks"]) == len(mark.clicks)
                       and all(row[f"ICI{i}"] and abs(ticks(row[f"ICI{i}"], False) - gap) <= TOL
                               for i, gap in enumerate(mark.gaps[:2], 1))}
        bouts.append(next(iter(options)) if len(options) == 1 else None)
    filled = bouts.copy()
    left = None
    for index, bout in enumerate(bouts):
        if bout is not None:
            left = bout
        elif left is not None:
            right = next((other for other in bouts[index + 1:] if other is not None), None)
            if left == right:
                filled[index] = left
    return bouts, filled


class Recording:
    def __init__(self, rows):
        self.rows = rows
        self.starts = [row.start for row in rows]
        self.ties = Counter(self.starts)
        self.mark_index = sorted((t, row.line) for row in rows for t in row.clicks)
        self.times = [t for t, _ in self.mark_index]
        self.latest_end = list(accumulate((row.end for row in rows), max))

    def collision(self, row, time, until):
        lo = bisect_left(self.times, time - TOL)
        hi = bisect_right(self.times, min(time + TOL, until))
        return any(line != row.line for _, line in self.mark_index[lo:hi])

    def anchors(self):
        for c_index in range(2, len(self.rows)):
            a, b, c = self.rows[c_index - 2:c_index + 1]
            deadline = b.start + S
            if (self.ties[a.start] > 1 or self.ties[b.start] > 1 or a.role == b.role
                    or b.start - a.start > 1500 * (S // 1000)):
                continue
            first = bisect_left(self.starts, a.start - 30*S)
            if not any(mark.role not in {a.role, b.role} for mark in self.rows[first:c_index - 2]):
                continue
            if not deadline < c.start <= b.start + 5*S:
                continue
            if any(self.collision(mark, mark.start, deadline) for mark in (a, b)):
                continue
            if all(len(mark.clicks) >= 5 and mark.clicks[4] <= deadline for mark in (a, b)) and copy(a, b):
                continue
            if self.collision(c, c.start, c.start + TOL) or c.start <= self.latest_end[c_index - 1]:
                continue
            yield c_index, c.role not in {a.role, b.role}

    def evaluate(self, c_index, bouts):
        a, b, c = self.rows[c_index - 2:c_index + 1]
        t = c.end
        result = {"anchor": [a.line, b.line, c.line], "t": t, "forecast": "issued",
                  "clock": "unavailable", "scaled": "unavailable", "strict": None,
                  "loose": None, "follow": []}
        bout = bouts[c_index]
        if bout is None or not (bouts[c_index - 2] == bouts[c_index - 1] == bout):
            result["forecast"] = "anchor scope"
        elif (bisect_right(self.starts, t) > c_index + 1
              or any(self.collision(mark, click, t) for mark in (a, b, c) for click in mark.clicks)):
            result["forecast"] = "anchor competing start or click"
        elif any(copy(left, right) for left, right in combinations((a, b, c), 2)):
            result["forecast"] = "anchor prefix copy"
        if result["forecast"] != "issued":
            return result

        left = c_index - 2
        while left and bouts[left - 1] == bout and self.starts[left - 1] >= t - 30*S:
            left -= 1
        periods = []
        last = []
        for role in (a.role, b.role):
            eligible = [mark.start for mark in self.rows[left:c_index + 1]
                        if mark.role == role and t - 30*S <= mark.start <= t and mark.end <= t
                        and self.ties[mark.start] == 1]
            if eligible:
                last.append(eligible[-1])
            gaps = [right - left for left, right in pairwise(eligible)]
            if gaps:
                periods.append(median([Fraction(gap) for gap in gaps[-3:]]))
        if len(periods) == 2:
            result["clock"] = order(last[0] + periods[0], last[1] + periods[1])
            result["scaled"] = order((last[0] - t) / periods[0], (last[1] - t) / periods[1])

        d_index = bisect_right(self.starts, t)
        follow = self.rows[d_index:d_index + 2]
        for offset in range(2):
            index = d_index + offset
            if index >= len(self.rows) or bouts[index] != bout:
                result["strict"] = result["loose"] = "follow-up boundary"
                return result
            if self.starts[index] > t + HORIZON:
                result["strict"] = result["loose"] = "fewer than two in horizon"
                return result
            result["follow"].append(self.rows[index].line)
        if any(self.ties[mark.start] > 1 or self.collision(mark, mark.start, mark.start + TOL)
               for mark in follow):
            result["strict"] = result["loose"] = "follow-up tied or contested"
            return result

        labels = tuple("A" if mark.role == a.role else "B" if mark.role == b.role else "X"
                       for mark in follow)
        result["loose"] = "".join(labels)
        if any(self.collision(mark, click, click + TOL) for mark in follow for click in mark.clicks):
            result["strict"] = "follow-up tied or contested"
        elif any(mark.start <= self.latest_end[index] for index, mark in enumerate(follow, d_index - 1)):
            result["strict"] = "follow-up overlap"
        else:
            result["strict"] = result["loose"]
        return result


def copy(a, b):
    return (min(len(a.gaps), len(b.gaps)) >= 4
            and all(abs(x - y) <= TOL for x, y in zip(a.gaps[:4], b.gaps[:4])))


def order(left, right):
    if left < right:
        return "AB"
    if right < left:
        return "BA"
    return "tie"


def fmean(gains):
    return sum(gains, Fraction()) / len(gains) if gains else None


def mean_text(value):
    return float(value) if value is not None else None


def summary(cases):
    issued = [case for case in cases if case["forecast"] == "issued"]
    paired = [case for case in issued if case["strict"] in {"AB", "BA"}]
    compared = [case for case in paired if case["clock"] in {"AB", "BA"}]
    disagreement = [case for case in compared if case["clock"] == "BA"]
    scaled = [case for case in paired if case["scaled"] in {"AB", "BA"}]
    unknown = sum(case["loose"] not in LABELS or case["strict"] not in LABELS
                  for case in issued if case["clock"] == "BA")
    a = sum(case["strict"] == "AB" for case in disagreement)
    b = len(disagreement) - a
    return {"anchors": len(cases), "forecast": dict(Counter(c["forecast"] for c in cases)),
            "outcomes": dict(Counter(c["strict"] for c in issued)),
            "loose_outcomes": dict(Counter(c["loose"] for c in issued)),
            "clock": dict(Counter(c["clock"] for c in issued)),
            "compared": len(compared), "order_hits": sum(c["strict"] == "AB" for c in compared),
            "clock_hits": sum(c["strict"] == c["clock"] for c in compared),
            "scaled_compared": len(scaled), "scaled_hits": sum(c["strict"] == c["scaled"] for c in scaled),
            "disagreements": len(disagreement), "AB_disagreements": a, "BA_disagreements": b,
            "unknown_disagreements": unknown,
            "unknown_completion": ([(a-b-unknown)/(a+b+unknown), (a-b+unknown)/(a+b+unknown)]
                                   if a+b+unknown else None)}


LABELS = {a + b for a in "ABX" for b in "ABX"}


def by_date(cases):
    rows = {date: summary([case for case in cases if case["date"] == date])
            for date in DATES.values()}
    gains = {date: Fraction(row["AB_disagreements"] - row["BA_disagreements"], row["disagreements"])
             for date, row in rows.items() if row["disagreements"]}
    return {"dates": rows, "total": summary(cases), "equal_date_gain": mean_text(fmean(list(gains.values()))),
            "leave_one_date_out": {date: mean_text(fmean([v for d, v in gains.items() if d != date]))
                                   for date in rows},
            "support": (sum(row["disagreements"] for row in rows.values()) >= 10
                        and len(gains) >= 3 and any(date != "2015-03-02" for date in gains))}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("dialogues", type=Path)
    cli.add_argument("retag", type=Path)
    cli.add_argument("--details", type=Path)
    args = cli.parse_args()
    segments, retag = load(args.dialogues, args.retag)
    parent = []
    cases = []
    bracketed = []
    disjoint = []
    for rec, marks in segments.items():
        recording = Recording(marks)
        direct, filled = scope_marks(rec, marks, retag)
        end = None
        for index, outside in recording.anchors():
            parent.append([rec, *(mark.line for mark in marks[index - 2:index + 1]), outside])
            if not outside:
                continue
            primary = recording.evaluate(index, direct) | {"rec": rec, "date": DATES[rec[:6]]}
            cases.append(primary)
            bracketed.append(recording.evaluate(index, filled) | {"rec": rec, "date": primary["date"]})
            if primary["forecast"] == "issued" and (end is None or primary["t"] > end):
                disjoint.append(primary)
                end = primary["t"] + HORIZON
    if (len(parent), len(cases)) != (188, 77):
        raise ValueError(f"Parent replay disagrees: {len(parent)} scored, {len(cases)} outside")
    result = {"parent_scored": len(parent), "parent_outside": len(cases),
              "primary": by_date(cases), "bracketed": by_date(bracketed), "disjoint": by_date(disjoint),
              "recordings": {rec: summary([case for case in cases if case["rec"] == rec])
                             for rec in sorted({case["rec"] for case in cases})}}
    if args.details:
        args.details.write_text(json.dumps({"parent": parent, "primary": cases, "bracketed": bracketed,
                                            "disjoint": disjoint, "summary": result},
                                           indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
