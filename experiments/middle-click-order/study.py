"""Does a middle-click ordering survive a change of recorder? T-3447."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D, getcontext
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recheck-interior-gap-covariance"))
import score as clock

getcontext().prec = 60
DATES = clock.DATES


def masked(row):
    if len(row.gaps) != 4:
        return row
    first, left, right, last = row.gaps
    half = (left + right) / 2
    return replace(row, gaps=(first, half, half, last))


def safe(row):
    return not clock.touches(row.tag, row.start, row.end)


def links(x, y):
    result, _, funnel = clock.match(x, y)
    return {s: [(a, b) for a, b in group if safe(a) and safe(b)]
            for s, group in result.items()}, funnel


def select(matched):
    """Use only masked rows for the greedy matching of two distinct codas."""
    groups = defaultdict(list)
    for a, b in matched:
        groups[a.section, b.section].append((a, b))
    counts = Counter(sections=len(groups))
    chosen = []
    for group in groups.values():
        candidates = []
        for (x, y), (u, v) in combinations(sorted(group, key=lambda p: p[0].start), 2):
            if x.end >= u.start or y.end >= v.start:
                counts["overlap_or_order"] += 1
                continue
            distance = max(abs(i-j) for m, n in ((x, u), (y, v))
                           for i, j in zip(m.gaps, n.gaps))
            if distance > D(".010"):
                counts["over_10ms"] += 1
                continue
            candidates.append((distance, x.number, u.number, y.number, v.number))
        used = set()
        for dist, i, j, k, l in sorted(candidates):
            if i in used or j in used:
                counts["already_used"] += 1
                continue
            used.update((i, j))
            chosen.append(((i, j, k, l), dist))
    counts.update(pairs=len(chosen), unpaired=len(matched)-2*len(chosen))
    return chosen, counts


def sign(value):
    return (value > 0) - (value < 0)


def points(x, y):
    return Fraction(1 + x*y, 2)


@dataclass(frozen=True)
class Case:
    date: str
    section: tuple
    start: D
    ids: tuple
    close: bool
    small: bool
    identical: bool
    a: int
    b: int
    pace_a: int
    pace_b: int

    @property
    def agreement(self):
        return points(self.a, self.b)


def reveal(date, source, ids, distance):
    x, u, y, v = [source[n] for n in ids]

    def change(p, q, i, j):
        return (q.gaps[i] - q.gaps[j]) - (p.gaps[i] - p.gaps[j])

    # Positive divisors 2 and 6 cancel in the sign comparison.
    a, b = change(x, u, 1, 2), change(y, v, 1, 2)
    return Case(date, (x.section, y.section), x.start, ids,
                distance <= D(".002"), abs(a) <= D(".004"),
                x.gaps == y.gaps or u.gaps == v.gaps,
                sign(a), sign(b), sign(change(x, u, 0, 3)), sign(change(y, v, 0, 3)))


def build(path, verbose=False):
    rows, invalid = clock.read_table(path)
    source = {r.number: r for group in rows.values() for r in group}
    if verbose:
        print("S01 exclusions", dict(Counter(reason for _, _, reason in invalid)))
    cases, rosters = [], {}
    for date, expected in zip(DATES, (60, 137, 46)):
        prefix = clock.DEPLOYMENTS[date]
        left, right = rows[prefix+"a"], rows[prefix+"b"]
        original, _ = links(left, right)
        if len(original[0]) != expected:
            raise ValueError(f"{date} #3207 did not reproduce")
        found, funnel = links(list(map(masked, left)), list(map(masked, right)))
        rosters[date] = {s: {(x.number, y.number) for x, y in group} for s, group in found.items()}
        picked, counts = select(found[0])
        cases.extend(reveal(date, source, ids, gap) for ids, gap in picked)
        if verbose:
            shared = len({(x.number, y.number) for x, y in original[0]} & rosters[date][0])
            print(date, "targets", *funnel["targets"], "unmasked", expected, "shared", shared,
                  "masked/shift-30/+30", *(len(found[s]) for s in (0, -30, 30)))
            print(" proposals", funnel["outer_compatible"], dict(funnel["primary"]))
            print(" pairing", dict(counts))
    return rosters, cases


def rotations(cases):
    groups = defaultdict(list)
    for c in cases:
        groups[c.date, c.section].append(c)
    result = {}
    for group in groups.values():
        ordered = sorted(group, key=lambda c: (c.start, c.ids[0]))
        n = len(ordered)
        if n >= 2:
            for i, c in enumerate(ordered):
                result[c] = mean(points(c.a, ordered[(i+s) % n].b) for s in range(1, n))
    return result


def scores(cases):
    return (mean(c.agreement for c in cases),
            mean(points(c.pace_a, c.b) for c in cases),
            mean(points(c.pace_b, c.a) for c in cases))


def by_group(cases):
    for year, dates in (("2014", DATES[:1]), ("2015", DATES[1:])):
        group = [c for c in cases if c.date in dates]
        yield year, dates, group


def weighted(group, dates, metric):
    daily = [[c for c in group if c.date == date] for date in dates]
    if all(daily):
        return mean(mean(metric(c) for c in day) for day in daily)


def percent(x):
    return "-" if x is None else f"{float(100*x):.2f}"


def table(label, group):
    if not group:
        print(label, "n=0")
        return
    n = Counter(c.agreement for c in group)
    print(label, "n", len(group), "agree/opposite/tie", n[1], n[0], n[Fraction(1, 2)],
          "direct/pace-A/pace-B %", *(percent(x) for x in scores(group)))


def report(rosters, cases, details):
    broken = rotations(cases)
    supported, passed = True, True
    both = []
    for year, dates, group in by_group(cases):
        sections = sorted({(c.date, c.section) for c in group})
        sizes = [sum(len(rosters[d][s]) for d in dates) for s in (0, -30, 30)]
        supported &= len(group) >= 10 and len(sections) >= 2 and sizes[0] > max(sizes[1:])
        for date in dates:
            day = [c for c in group if c.date == date]
            table(date, day)
            supported &= bool(day)
        rates = [weighted(group, dates, f) for f in
                 (lambda c: c.agreement, lambda c: points(c.pace_a, c.b),
                  lambda c: points(c.pace_b, c.a))]
        print(year, "sections", len(sections), "pairs", len(group), "equal-date %",
              *(percent(x) for x in rates))
        if rates[0] is not None:
            passed &= rates[0] >= Fraction(3, 4) and rates[0]-rates[1] >= Fraction(1, 10)
            both.append(rates)
        controlled = [c for c in group if c in broken]
        print(" rotation support", len(controlled), "intact/rotated %",
              percent(weighted(controlled, dates, lambda c: c.agreement)),
              percent(weighted(controlled, dates, broken.get)))
        for key, predicate in (("A <=2 ms", lambda c: c.small), ("A >2 ms", lambda c: not c.small),
                               ("context <=2 ms", lambda c: c.close),
                               ("no exact copies", lambda c: not c.identical)):
            table(" "+key, [c for c in group if predicate(c)])
        for i, section in enumerate(sections, 1):
            rest = [c for c in group if (c.date, c.section) != section]
            print(" omit", year, i, "direct/pace %",
                  percent(weighted(rest, dates, lambda c: c.agreement)),
                  percent(weighted(rest, dates, lambda c: points(c.pace_a, c.b))))
    if len(both) == 2:
        print("equal-encounter %", *(percent(mean(x)) for x in zip(*both)))
    print("verdict", "inconclusive" if not supported else "pass" if passed else "retire")
    if details:
        for c in cases:
            print(c)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true", help="local row evidence only")
    args = parser.parse_args()
    report(*build(args.csv, verbose=True), args.details)
