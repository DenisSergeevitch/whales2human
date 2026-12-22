"""Check the 2.5 s rule on T-1268's all-pause sample. Standard library only."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations, pairwise, product
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shared_pause as parent

CUT = D("2.5")
TIE = D("0.010")
DATE_SHA = "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304"


class Mark(NamedTuple):
    line: int
    role: str
    start: D
    duration: D
    usable: bool


class Gap(NamedTuple):
    line: int  # arrival, with the CSV header on line 1
    a: str
    b: str
    pause: D
    step: D  # time between starts


def read_marks(root):
    data = parent.verified(root / parent.S19A[0], parent.S19A[1])
    table = parent.verified(parent.DEPLOY, DATE_SHA).decode().splitlines()
    dates = {r["tag"]: r["date"] for r in csv.DictReader(table)}
    groups = defaultdict(list)
    for line, r in enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2):
        tag, role = r["Tag"], r["Whale"].strip()
        start, duration = D(r["TsTo"]), D(r["Duration"])
        if duration <= TIE or D(r["nClicks"]) < 2:
            raise ValueError(f"Recheck duration and tie assumptions at line {line}")
        before_cut = tag not in parent.FLAGS or start < parent.FLAGS[tag] - 30
        usable = bool(role) and r["Focal"] in ("0.0", "1.0") and before_cut
        groups[dates[tag], tag, r["REC"]].append(Mark(line, role, start, duration, usable))
    return groups


def runs(marks, strict):
    """In strict mode an omitted mark breaks the run. Tied starts always break it."""
    seq = sorted((m for m in marks if strict or m.usable), key=lambda m: (m.start, m.line))
    tied = {m.line for a, b in pairwise(seq) if b.start - a.start <= TIE for m in (a, b)}
    run = []
    for m in seq:
        stop = not m.usable or m.line in tied
        if run and (stop or not run[-1].duration <= m.start - run[-1].start <= 10):
            if len(run) >= 4:
                yield run
            run = []
        if not stop:
            run.append(m)
    if len(run) >= 4:
        yield run


def close(roles, bounds):
    """Each path from a to b bounds shift[b] - shift[a]."""
    d = bounds.copy()
    for k in roles:
        for a, b in product(roles, repeat=2):
            d[a, b] = min(d[a, b], d[a, k] + d[k, b])
    return d


def limits(gaps, margin=0):
    roles = sorted({role for g in gaps for role in (g.a, g.b)})
    d = {(a, b): D(0) if a == b else D("Infinity") for a, b in product(roles, repeat=2)}
    for g in gaps:
        d[g.a, g.b] = min(d[g.a, g.b], 10 - g.step)
        clearance = margin if g.a != g.b else 0
        d[g.b, g.a] = min(d[g.b, g.a], g.pause - clearance)
    return roles, close(roles, d)


def place(roles, d, switches, budget, margin):
    """Find a joint placement with at most 'budget' short switches."""
    if budget < 0 or any(d[r, r] < 0 for r in roles):
        return None
    if not switches:
        # Distances from any one role satisfy all the difference bounds.
        return {r: d[roles[0], r] for r in roles}
    g, *rest = switches
    if g.pause + d[g.a, g.b] >= CUT + margin:
        # Make this gap long. Its new lower bound is an upper bound in reverse.
        key = g.b, g.a
        tighter = {**d, key: min(d[key], g.pause - CUT - margin)}
        found = place(roles, close(roles, tighter), rest, budget, margin)
        if found is not None:
            return found
    # Spend one short switch. Only the clearance check needs a forbidden
    # band between the two branches.
    if margin:
        key = g.a, g.b
        d = close(roles, {**d, key: min(d[key], CUT - margin - g.pause)})
    return place(roles, d, rest, budget - 1, margin)


def proof(gaps):
    """Lower bound using only nonnegative pauses with invariant sums.

    If each role enters as often as it leaves, all shifts cancel. A sum
    below 2.5 forces each member short. Below 5, any pair contributes at
    least one short gap. Only scored switches can be charged to the bound.
    """
    changes = [g for g in gaps if g.a != g.b]
    scored = {g.line for g in gaps[2:]}
    fixed, candidates = {}, {}
    for size in (2, 3, 4):
        for block in combinations(changes, size):
            if sorted(g.a for g in block) != sorted(g.b for g in block):
                continue
            total = sum(g.pause for g in block)
            lines = tuple(g.line for g in block)
            targets = [i for i in lines if i in scored]
            if total < CUT:
                for i in targets:
                    fixed.setdefault(i, (lines, total))
            if total < 2 * CUT:
                for pair in combinations(targets, 2):
                    candidates.setdefault(pair, (lines, total))
    # Greedy disjoint pairs suffice here. Accept the count only when place()
    # also reaches it. The supporting sums can reuse uncharged gaps.
    pairs = {}
    used = set(fixed)
    for pair in sorted(candidates, key=lambda p: candidates[p][1], reverse=True):
        if used.isdisjoint(pair):
            pairs[pair] = candidates[pair]
            used.update(pair)
    return fixed, pairs


def analyze(run, details=False, margin=0):
    gaps = [Gap(y.line, x.role, y.role, y.start - x.start - x.duration, y.start - x.start)
            for x, y in pairwise(run)]
    roles, d = limits(gaps)
    changes = [g for g in gaps[2:] if g.a != g.b]
    fixed, pairs = proof(gaps)
    floor = len(fixed) + len(pairs)
    bounds = limits(gaps, margin)[1] if margin else d
    shifts = place(roles, bounds, changes, floor, margin)
    if shifts is None:
        raise ArithmeticError(f"unverified lower bound at line {run[0].line}")
    moved = {}
    for g in gaps:
        delta = shifts[g.b] - shifts[g.a]
        moved[g.line] = g.pause + delta
        clearance = margin if g.a != g.b else 0
        if moved[g.line] < clearance or g.step + delta > 10:
            raise ArithmeticError(f"invalid placement at line {g.line}")
    if any(abs(moved[g.line] - CUT) < margin for g in changes):
        raise ArithmeticError("placement too close to the cutoff")
    if sum(moved[g.line] < CUT for g in changes) != floor:
        raise ArithmeticError("placement and proof disagree")
    if details:
        print("shifts", run[0].line, *(f"{r}={s}" for r, s in shifts.items()))
        for target, (lines, total) in [*fixed.items(), *pairs.items()]:
            print("charge", target, "from", lines, "sum", total)
    for j, g in enumerate(gaps[2:], 3):
        a, b = g.a, g.b
        lo, hi = g.pause - d[b, a], g.pause + d[a, b]
        _, window_bounds = limits(gaps[j - 3:j])
        _, prefix_bounds = limits(gaps[:j])
        four = g.pause + window_bounds[a, b]
        prefix = g.pause + prefix_bounds[a, b]
        if (a != b and hi < CUT) != (g.line in fixed):
            raise ArithmeticError(f"single-gap proof mismatch at line {g.line}")
        yield g, lo, hi, four, prefix, moved[g.line]


def score(groups, strict=False, details=False, margin=0):
    by_tag = defaultdict(Counter)
    targets = {}
    for (date, tag, rec), marks in sorted(groups.items()):
        for run in runs(marks, strict):
            c = by_tag[date, tag]
            c["runs"] += 1
            for g, lo, hi, four, prefix, moved in analyze(run, details, margin):
                change = g.a != g.b
                targets[g.line] = (date, tag, rec, change, float(g.pause))
                c["n"] += 1
                if change:
                    c["changes"] += 1
                    c["short_changes"] += g.pause < CUT
                    c["four"] += four < CUT
                    c["prefix"] += prefix < CUT
                    c["fixed"] += hi < CUT
                    c["floor"] += moved < CUT
                else:
                    c["short_repeats"] += g.pause < CUT
                if details:
                    print("target", date, tag, rec, run[0].line, g.line, int(change),
                          g.pause, lo, hi, four, prefix, moved)
    return by_tag, targets


def net(c):
    return c["floor"] - c["short_repeats"]


def report(by_tag):
    daily = defaultdict(list)
    for (date, _), c in by_tag.items():
        daily[date].append(c)
    totals = {day: sum(cs, Counter()) for day, cs in daily.items()}
    pooled = sum(totals.values(), Counter())
    columns = "runs n changes short_changes short_repeats four prefix fixed floor".split()
    print("scoring tags", len(by_tag))
    print("date", *columns, "net")
    for name, c in {**totals, "pooled": pooled}.items():
        print(name, *(c[k] for k in columns), net(c))
    base = pooled["n"] - pooled["changes"]
    observed = base + pooled["short_changes"] - pooled["short_repeats"]
    print("repeat", base, "observed", observed, "minimum", base + net(pooled))
    dropped = [net(pooled) - net(c) for c in totals.values()]
    print("net omitting one date", min(dropped), max(dropped))
    choices = [[net(c) for c in tags] for tags in daily.values()]
    print("net with one tag per date", sum(map(min, choices)), sum(map(max, choices)))


def check_parent(root, targets):
    reference, tally = parent.load(root)
    if (len(targets) != len(reference) or len(targets) != 1049
            or sum(t["y"] for t in reference) != 415):
        raise ValueError("T-1268 count mismatch")
    for t in reference:
        key = (t["date"], t["tag"], t["rec"], t["y"])
        row = targets[t["line"]]
        if row[:4] != key or abs(row[4] - t["p"]) > 1e-9:
            raise ValueError(f"parent mismatch on line {t['line']}")
    print("parent", tally)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", action="store_true", help="print placements, proof and targets")
    p.add_argument("--interior", action="store_true",
                   help="require a 1 ms margin at zero and the cutoff for shifted switches")
    args = p.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(HERE.parent):
        p.error("keep inputs outside the repository")
    groups = read_marks(root)
    if args.details:
        print("target date tag REC first_line line change gap min max four_max prefix_max joint_gap")
    margin = D("0.001") if args.interior else 0
    tags, targets = score(groups, details=args.details, margin=margin)
    check_parent(root, targets)
    print("scoring recordings", len({row[:3] for row in targets.values()}))
    report(tags)
    if args.interior:
        print("1 ms clearance verified in every run")
    strict, kept = score(groups, strict=True, margin=margin)
    if (tags, targets) == (strict, kept):
        print("breaking at omitted marks keeps every target and count")
    else:
        print("breaking at omitted marks")
        report(strict)


if __name__ == "__main__":
    main()
