"""Compare the latest and earlier four-click openings on fixed-count returns."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from math import log, sqrt
from pathlib import Path
from runpy import run_path
from statistics import fmean

# T-3092 pins all three inputs and restores recording sections and dates.
source = run_path(str(Path(__file__).resolve().parents[1] / "count-roles" / "audit.py"))
Call, DAY, DATES = (source[k] for k in ("Call", "DAY", "DATES"))


def fourth(c):
    gaps = c.gaps[:3]
    if len(gaps) == 3 and min(gaps) >= .015:
        return c.start + sum(gaps)


def bend(c):
    x, y, z = c.gaps[:3]
    return log(y / sqrt(x * z))


def freeze(p, cutoff, others):
    """Use only the first four marks of prior openings. Return the first loss."""
    if not 0 < cutoff - p.start <= 30:
        return "time"
    end = fourth(p)
    if end is None or end >= cutoff:
        return "P"

    def latest(window, upper):
        eligible = (c for c in window if (t := fourth(c)) is not None and t < upper)
        return max(eligible, key=lambda c: (fourth(c), c.row), default=None)

    a = latest((x for x in others if end < x.start < cutoff), cutoff)
    if a is None:
        return "A"
    c = latest((x for x in others if p.start - 30 <= x.start < p.start), p.start)
    if c is None:
        return "C"
    b = bend(p)
    return c, a, (b, .75 * b, .75 * b + .25 * bend(c), .75 * b + .25 * bend(a))


@dataclass(frozen=True)
class Case:
    calls: tuple[Call, Call, Call, Call]
    errors: tuple
    step: float
    earlier: float
    change: float
    screen: str
    same_type: bool

    @property
    def day(self):
        return DAY[self.calls[1].tag]

    @property
    def lines(self):
        return tuple(c.row for c in self.calls)


def screen(calls, others, linked, disputed):
    c, p, a, q = calls
    if not all(x.complete and min(x.gaps) >= .015 for x in calls):
        return "gaps"
    if any(x.end >= DATES[DAY[q.tag]][2] - 30 for x in calls):
        return "release"
    if any(x.row in linked for x in calls):
        return "link"
    if p.row in disputed or q.row in disputed:
        return "dispute"
    if any(x.end >= y.start for x, y in pairwise(calls)):
        return "overlap"
    if any(a.start < x.start < q.start for x in others):
        return "intervening"
    return "keep"


def collect(root):
    calls, linked = source["read"](root)
    disputed = source["disputes"](calls)
    with (root / "retag.csv").open(encoding="utf-8-sig", newline="") as f:
        types = {i: row["guy_coda_type"] for i, row in enumerate(csv.DictReader(f), 2)}
    sections = defaultdict(list)
    for c in calls:
        if c.tag == DATES[DAY[c.tag]][1]:
            sections[c.tag, c.section].append(c)

    losses = Counter()
    pairs = 0
    cases = []
    for group in sections.values():
        own = sorted((x for x in group if x.focal), key=lambda x: (x.start, x.row))
        others = [x for x in group if not x.focal]
        for p, q in pairwise(own):
            pairs += 1
            result = freeze(p, q.start, others)
            if isinstance(result, str):
                losses[result] += 1
                continue
            c, a, estimates = result
            if fourth(q) is None:
                losses["Q"] += 1
                continue
            quartet = c, p, a, q
            target = bend(q)
            errors = tuple(abs(target - value) for value in estimates)
            same = a.n == c.n and bool(types[a.row]) and types[a.row] == types[c.row]
            cases.append(Case(quartet, errors, bend(a) - estimates[0], bend(c) - estimates[0],
                              target - estimates[0], screen(quartet, others, linked, disputed), same))
    print("labelled, selected, sections, B pairs, losses:", len(calls),
          sum(map(len, sections.values())), len(sections), pairs, dict(losses))
    return sorted(cases, key=lambda x: (x.day, x.calls[-1].start, x.calls[-1].row))


def report(label, cases):
    days = defaultdict(list)
    for x in cases:
        days[x.day].append((*x.errors, x.step * x.change, x.step ** 2))
    if not days:
        print(label, "empty")
        return
    means = [tuple(map(fmean, zip(*rows))) for rows in days.values()]
    print(label, len(cases), len(days), *(f"{fmean(col):.9f}" for col in zip(*means)))


def by_date(cases):
    for date in DATES:
        report(date, [x for x in cases if x.day == date])
    for date in DATES:
        if any(x.day == date for x in cases):
            report("omit " + date, [x for x in cases if x.day != date])


def main(root, show):
    usable = collect(root)
    cases = [x for x in usable if x.calls[1].n == x.calls[-1].n]
    print("excluded by count:", len(usable) - len(cases))
    rows = {i for x in cases for i in x.lines}
    print("distinct sections, rows, prefix clicks:",
          len({(x.calls[1].tag, x.calls[1].section) for x in cases}), len(rows), len(rows) * 4)
    for j, label in enumerate(("P", "zero", "C")):
        diff = [x.errors[j] - x.errors[3] for x in cases]
        wins = sum(d > 1e-12 for d in diff)
        losses = sum(d < -1e-12 for d in diff)
        print("A vs", label, "W/L/T", wins, losses, len(diff) - wins - losses)

    opposite = [x for x in cases if x.step * x.earlier < 0]
    print("opposite direction", dict(Counter(
        "tie" if x.change == 0 else "A" if x.step * x.change > 0 else "C" for x in opposite)))
    used, disjoint = set(), []
    for x in cases:
        if used.isdisjoint(x.lines):
            used.update(x.lines)
            disjoint.append(x)
    print("strict", dict(Counter(x.screen for x in cases)))
    print("sample n dates MAE(P) MAE(zero) MAE(C) MAE(A) mean(d*r) mean(d*d)")
    report("all", cases)
    by_date(cases)
    report("opposite", opposite)
    report("A!=P", [x for x in cases if x.calls[2].n != x.calls[1].n])
    report("same A,C type and count", [x for x in cases if x.same_type])
    report("disjoint", disjoint)
    strict = [x for x in cases if x.screen == "keep"]
    report("strict", strict)
    print("Post hoc checks")
    by_date(strict)
    dates = {x.day for x in strict}
    report("primary on strict dates", [x for x in cases if x.day in dates])
    report("before count filter", usable)
    if show:
        print("date C P A Q errors(P zero C A) opposite different_count same_type screen")
        for x in cases:
            print(x.day, *x.lines, *(f"{e:.9f}" for e in x.errors), x.step * x.earlier < 0,
                  x.calls[2].n != x.calls[1].n, x.same_type, x.screen)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--cases", action="store_true")
    args = cli.parse_args()
    main(args.root, args.cases)
