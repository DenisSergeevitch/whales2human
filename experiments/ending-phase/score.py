"""T-3610. Does the exact previous ending improve the five-second ranking?"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate, combinations, product
from math import prod
from pathlib import Path
from random import Random
import runpy
from statistics import mean
import sys

# Use T-2989's pinned readers, matching, window arithmetic and forecasts.
parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "paired_increment.py"))
ctx, q, D = parent["ctx"], parent["q"], parent["D"]
sign, stretch = parent["sign"], parent["stretch"]
Case = parent["Case"]
BONUS = D(".10")
SKIPS = {"078c": 16346, "091a": 6432}


@dataclass(frozen=True)
class Slot:
    tag: str
    run: int       # B line of the first link, which supplies no forecast
    case: Case
    block: tuple   # whole run split by current ending
    flags: tuple   # this position's previous flags at offsets 0,1,...
    offsets: tuple  # (whole-run shift, previous flag) preserving this C


def competing(calls):
    """Same-tag marks within 1 ms in distinct annotations (secondary check)."""
    flagged = set()
    for tag, rows in calls.items():
        marks = sorted((t, m.line) for m in rows
                       for t in accumulate(m.gaps, initial=m.start))
        # If any other row is close, at least one adjacent cross-row
        # boundary in time order will flag this row.
        for (t, i), (u, j) in zip(marks, marks[1:]):
            if i != j and u-t <= D(".001"):
                flagged.update((i, j))
        print("marks", tag, len(rows), "start_only", sum(not m.gaps for m in rows),
              "flagged", sum(m.line in flagged for m in rows))
    return flagged


def inventory(root):
    calls = ctx["markers"](root)
    flagged, risky = competing(calls), set()
    depths = {tag: ctx["sensors"](root, tag) for tag in calls}
    runs, suspect = {}, set()
    for x, y, offset in q["PAIRS"]:
        links = q["links"](calls[x], calls[y], D(offset), D(".5"))
        for tag in (x, y):
            other = y if tag == x else x
            directed = [(a, b) if tag == y else (b, a) for a, b in links
                        if (b if tag == y else a).role == "B"]
            prior = None
            counts = Counter()
            depth = depths[tag]
            for a, b in sorted(directed, key=lambda ab: (ab[1].start, ab[1].line)):
                t = ctx["tick"](b)
                history = [ctx["window"](depth[:t+1], t-k) for k in (100, 50, 0)]
                assert history == [ctx["window"](depth, t-k) for k in (100, 50, 0)]
                _, past, recent = history
                target = ctx["window"](depth, t+50)
                if stretch(a) != stretch(b):
                    reason = "disagree"
                elif None in history:
                    reason = "history"
                elif target is None:
                    reason = "followup"
                elif not past or not recent:
                    reason = "zero"
                else:
                    reason = parent["proximity"](prior, (a, b), 10)
                    if reason == "local":
                        case = Case(b.line, t, stretch(prior[1]), stretch(b),
                                    past, recent, target)
                        runs[tag, first].append(case)
                        if any(m.line in flagged for m in (*prior, a, b)):
                            risky.add(b.line)
                    else:
                        first = b.line
                        runs[tag, first] = []
                    if any(k in SKIPS and m.end + 6 >= SKIPS[k]
                           for k, m in [(other, a), (tag, b)]):
                        suspect.add((tag, first))
                    print("link", tag, first, a.line, b.line, t, int(stretch(b)), reason)
                    prior = a, b
                counts[reason] += 1
            print("cohort", tag, len(directed), dict(counts))
    slots = defaultdict(list)
    for (tag, first), cases in runs.items():
        if not cases:
            continue
        endings = [cases[0].previous] + [c.current for c in cases]
        assert all(c.previous == endings[i] for i, c in enumerate(cases))
        positions = {c.line: i for i, c in enumerate(cases, 1)}
        for current in (False, True):
            group = [c for c in cases if c.current == current]
            flags = tuple(c.previous for c in group)
            for i, case in enumerate(group):
                # All offsets of a constant list give the same assignment.
                cycle = flags[i:] + flags[:i] if len(set(flags)) > 1 else flags[:1]
                j = positions[case.line]
                n = len(endings)
                offsets = tuple((k, endings[(j-1+k) % n]) for k in range(n)
                                if endings[(j+k) % n] == current)
                slots[tag].append(Slot(tag, first, case, (tag, first, current), cycle, offsets))
                print("case", tag, first, case, "S+P S", *case.forecasts(BONUS)[:2],
                      "loss", case.loss)
    print("runs", len(runs), "with forecasts", sum(map(bool, runs.values())),
          "post-skip", sorted(suspect))
    print("risk counts by P and flag", Counter((s.case.previous, s.case.line in risky)
                                               for group in slots.values() for s in group))
    print("risk B lines", sorted(risky))
    return slots, sorted(runs), suspect, risky


@dataclass
class Pair:
    left: Slot
    right: Slot
    base: int        # twice the credit, so a tie is exactly 1
    actual: int
    near: bool
    orders: set
    credits: dict    # (offset in left list, offset in right list) -> twice credit

    @property
    def rotated(self):
        return Fraction(sum(self.credits.values()), len(self.credits))


def compare(x, y):
    a, b = x.case, y.case
    delta = a.forecasts(BONUS)[1] - b.forecasts(BONUS)[1]
    truth = sign(a.loss - b.loss)
    base = 1 + sign(delta) * truth
    # Positions in a shared list must move together, never independently.
    left, right = range(len(x.flags)), range(len(y.flags))
    shifts = zip(left, right) if x.block == y.block else product(left, right)
    orders, credits = set(), {}
    for i, j in shifts:
        order = sign(delta + BONUS * (x.flags[i] - y.flags[j]))
        orders.add(order)
        credits[i, j] = 1 + order * truth
    return Pair(x, y, base, credits[0, 0], abs(delta) <= BONUS, orders, credits)


def panels(slots):
    pairs, excluded = [], Counter()
    for tag, group in slots.items():
        for x, y in combinations(group, 2):
            a, b = x.case, y.case
            if sign(a.c) != sign(b.c):
                excluded[tag, "direction"] += 1
            elif abs(a.t-b.t) < 50:
                excluded[tag, "overlap"] += 1
            else:
                pairs.append(compare(x, y))
    print("excluded", dict(excluded))
    old = [p for p in pairs if p.left.case.previous != p.right.case.previous]
    fixed = [p for p in pairs if p.left.case.current == p.right.case.current]
    return old, pairs, fixed


def phase_tail(day, pairs):
    # Wider margins cannot be overturned by this adjustment.
    close = [p for p in pairs if p.near]
    keys = sorted({s.block: len(s.flags) for p in close for s in (p.left, p.right)}.items())
    lengths = [n for _, n in keys]
    count = prod(lengths)
    if count <= 200_000:
        offsets = product(*(range(n) for n in lengths))
        method = "exact"
    else:
        rng = Random(2989 + int(day))
        offsets = (tuple(rng.randrange(n) for n in lengths) for _ in range(100_000))
        count, method = 100_000, "sample"
    index = {k: i for i, (k, _) in enumerate(keys)}
    lookups = [(index[p.left.block], index[p.right.block], p.credits) for p in close]
    baseline = sum(p.base for p in close)
    threshold = sum(p.actual for p in close) - baseline
    changes = Counter(sum(table[o[i], o[j]] for i, j, table in lookups) - baseline
                      for o in offsets)
    hits = sum(n for delta, n in changes.items() if delta >= threshold)
    print("phase_tail", day, method, hits, count, hits/count)
    if method == "exact":
        print("label_shifts", day, "twice_net_correct", dict(sorted(changes.items())))
        assert Fraction(sum(d*n for d, n in changes.items()), count) == sum(
            p.rotated - p.base for p in pairs)
        return Fraction(min(changes), 2*len(pairs)), Fraction(max(changes), 2*len(pairs))


def audit(day, rows):
    """Conditional gain bound and pair-specific whole-run control (limits.md)."""
    capacity = variable = 0
    credit = Fraction()
    for p in rows:
        x, y = p.left, p.right
        a, b = x.case, y.case
        adjusted_a, movement_a = a.forecasts(BONUS)[:2]
        adjusted_b, movement_b = b.forecasts(BONUS)[:2]
        delta = movement_a - movement_b
        capacity += abs(sign(adjusted_a - adjusted_b) - sign(delta))
        # A single run must have one consistent offset at both positions.
        orders = [sign(delta + BONUS * (u-v))
                  for i, u in x.offsets for j, v in y.offsets
                  if x.run != y.run or i == j]
        assert orders[0] == sign(adjusted_a - adjusted_b)
        variable += len(set(orders)) > 1
        credit += Fraction(len(orders) + sum(orders)*sign(a.loss-b.loss), 2*len(orders))
    bound = Fraction(capacity, 2*len(rows))
    print("history", day, "bound", bound, "variable", variable, "correct", credit)
    return bound, credit / len(rows)


def scores(rows):
    n = 2 * len(rows)
    return (Fraction(sum(p.base for p in rows), n),
            Fraction(sum(p.actual for p in rows), n), sum(p.rotated for p in rows)/n)


def dated(pairs):
    groups = defaultdict(list)
    for p in pairs:
        groups[p.left.tag[:3]].append(p)
    return groups


def equal_dates(groups):
    return tuple(mean(values) for values in zip(*(scores(g) for g in groups.values())))


def report(name, day, n, values):
    base, actual, rotated = values
    print(name, day, n, "movement actual rotated gain excess",
          *(f"{float(v):.9f}" for v in (*values, actual-base, actual-rotated)))


def panel(name, pairs):
    groups = dated(pairs)
    ranges, checks = [], []
    for day, rows in groups.items():
        report(name, day, len(rows), scores(rows))
        print("support", day, "calls near variable fixed spoiled",
              len({s.case.line for p in rows for s in (p.left, p.right)}),
              sum(p.near for p in rows), sum(len(p.orders) > 1 for p in rows),
              sum(p.actual > p.base for p in rows), sum(p.actual < p.base for p in rows))
        if name == "primary":
            ranges.append(phase_tail(day, rows))
            checks.append(audit(day, rows))
    values = equal_dates(groups)
    report(name, "equal", len(pairs), values)
    if checks:
        bound, reference = map(mean, zip(*checks))
        print("history equal bound reference", float(bound), float(reference))
        if None not in ranges:
            low, high = map(mean, zip(*ranges))
            print("label_shifts equal min max gain", float(low), float(high))
    return values


def stress(runs, suspect, fixed):
    groups = dated(fixed)
    for day in groups:
        others = [p for p in fixed if p.left.tag[:3] != day]
        if others:
            report("omit_date", day, len(others), equal_dates(dated(others)))
    for label, drop in [("skip_screen", suspect)] + [(str(k), {k}) for k in runs]:
        kept = [p for p in fixed if all((s.tag, s.run) not in drop
                                        for s in (p.left, p.right))]
        if dated(kept).keys() != groups.keys():
            print("omit", label, "unsupported", {k: len(v) for k, v in dated(kept).items()})
        else:
            report("omit", label, len(kept), equal_dates(dated(kept)))


def clean_comparison(fixed, risky):
    kept = [p for p in fixed if not {p.left.case.line, p.right.case.line} & risky]
    groups = dated(kept)
    for day, rows in groups.items():
        print("clean", day, len(rows), "fixed spoiled",
              sum(p.actual > p.base for p in rows), sum(p.actual < p.base for p in rows),
              "correct", sum(p.base for p in rows)/2, sum(p.actual for p in rows)/2)
    if groups:
        base, actual, _ = equal_dates(groups)
        print("clean equal movement actual gain", float(base), float(actual), float(actual-base))


def main(root):
    slots, runs, suspect, risky = inventory(root)
    old, all_pairs, fixed = panels(slots)
    movement, actual, _ = equal_dates(dated(old))
    print("replay", len(old), float(movement), float(actual), float(actual-movement))
    if len(old) != 288 or round(float(actual-movement), 6) != .018596:
        raise ValueError("T-2989 replay differs")
    panel("bridge", all_pairs)
    print("B tag, two B lines, P flags, C flag, delta S, delta adjusted,"
          " delta loss, twice credits (S, adjusted, mean shifted), possible orders")
    for p in fixed:
        a, b = p.left.case, p.right.case
        u, v = a.forecasts(BONUS), b.forecasts(BONUS)
        print("pair", p.left.tag, a.line, b.line, int(a.previous), int(b.previous),
              int(a.current), u[1]-v[1], u[0]-v[0],
              a.loss-b.loss, p.base, p.actual, p.rotated, sorted(p.orders))
    panel("primary", fixed)
    stress(runs, suspect, fixed)
    clean_comparison(fixed, risky)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
