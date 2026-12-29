"""T-4402. What can change inside a fixed chain? No sequence is printed."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import permutations, product
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import turns

RULES = ("locked", "free_bits", "ceiling")


def extrema(run, rule):
    """Min and max via a recursion on remaining multisets by role."""
    n = len(run)
    assert n >= 5 and rule in RULES
    at = [x.at for x in run]
    roles = [x.role for x in run]
    raw = [(x.n, x.stop-x.at) for x in run]
    if rule == "ceiling":
        raw = [(k, 0) for k, _ in raw]
    matches = turns.matches(run)
    divisors = Counter(roles[2:-1])
    items = range(n) if rule == "ceiling" else range(1, n-1)
    bags = tuple(tuple(sorted(raw[i] for i in items if roles[i] == r)) for r in (0, 1))

    @cache
    def visit(i, previous, remaining):
        if i == n:
            assert not any(remaining)
            return Q(0), Q(0)
        fixed = rule != "ceiling" and i in (0, n-1)
        role = roles[i]
        options = [raw[i]] if fixed else remaining[role]
        tails = []
        for j, (count, length) in enumerate(options):
            if j and options[j] == options[j-1]:
                continue
            if rule != "ceiling" and i < n-1:
                if not Q(1, 1000) < at[i+1]-at[i]-length <= 5:
                    continue
            match = int(count == previous)
            if rule == "locked" and i in (1, n-1) and match != matches[i-1]:
                continue
            after = list(remaining)
            if not fixed:
                after[role] = options[:j]+options[j+1:]
            child = visit(i+1, count, tuple(after))
            if child is None:
                continue
            bonus = Q(match*(2*role-1), divisors[role]) if 2 <= i <= n-2 else Q(0)
            tails.append((bonus+child[0], bonus+child[1]))
        if tails:
            return min(x for x, _ in tails), max(x for _, x in tails)
        return None

    result = visit(0, None, bags)
    visit.cache_clear()
    assert result is not None
    assert result[0] <= turns.interior(run) <= result[1]
    return result


def direct(run, rule):
    """Enumerate all role-preserving assignments, without the recursion."""
    n = len(run)
    items = range(n) if rule == "ceiling" else range(1, n-1)
    left, right = ([i for i in items if run[i].role == role] for role in (0, 1))
    found = set()
    for a, b in product(permutations(left), permutations(right)):
        pos = list(range(n))
        for x, y in zip(left+right, a+b, strict=True):
            pos[x] = y
        moved = [run[k] for k in pos]
        if rule != "ceiling":
            pauses = [run[i+1].at-run[i].at-(v.stop-v.at) for i, v in enumerate(moved[:-1])]
            if min(pauses) <= Q(1, 1000) or max(pauses) > 5:
                continue
        def ends(rows):
            return rows[0].n == rows[1].n, rows[-2].n == rows[-1].n
        if rule == "locked" and ends(moved) != ends(run):
            continue
        by_role = {0: [], 1: []}
        for i in range(1, n-2):
            by_role[moved[i].role].append(int(moved[i].n == moved[i+1].n))
        r = [Q(sum(v), len(v)) for v in by_role.values()]
        found.add(r[0]-r[1])
    return min(found), max(found)


def check(run, brute=True):
    out = [extrema(run, name) for name in RULES]
    assert out[2][0] <= out[1][0] <= out[0][0] <= out[0][1] <= out[1][1] <= out[2][1]
    if brute:
        for name, result in zip(RULES, out, strict=True):
            assert direct(run, name) == result
    return out


def toy():
    cases = 0
    for length in (5, 6):
        for start in range(2):
            for counts in product([4, 5], repeat=length):
                run = []
                for i, n in enumerate(counts):
                    t = Q(i) if i < 3 else Q(i)+Q(9, 2)
                    stop = t + (Q(1, 4) if n == 4 else Q(3, 4))
                    run.append(turns.Call(i, None, "", (), t, (i+start) % 2, "", n, stop))
                if run[3].at-run[2].stop <= 5:
                    check(run)
                    cases += 1
    print("Toy chains, comparisons", cases, cases*3)


def report(sample, variant):
    runs = [r for r in sample.chains(variant)[0] if len(r) >= 5]
    print(variant, "lengths", *sorted(Counter(map(len, runs)).items()))
    outcomes = [check(r, len(r) <= 9) for r in runs]
    print("Small-chain comparisons", 3*sum(len(r) <= 9 for r in runs))
    if not runs:
        print("No support")
        return
    for k, rule in enumerate(RULES):
        intervals = [bounds[k] for bounds in outcomes]
        days = defaultdict(list)
        for run, bounds in zip(runs, intervals, strict=True):
            days[run[0].day].append(bounds)
        limits = [(mean(a for a, _ in values), mean(b for _, b in values))
                  for values in days.values()]
        active = sum(x != (0, 0) for x in limits)
        lo, hi = zip(*limits, strict=True)
        floor = Q(1, 2**max(0, active-1))
        attainable = min(turns.reversals(lo)[0], turns.reversals(hi)[0])
        assert attainable >= floor
        print(rule, "variable / nonzero possible, chains",
              sum(a < b for a, b in intervals), sum(x != (0, 0) for x in intervals),
              "dates", sum(a < b for a, b in limits), active)
        print("range", mean(lo), mean(hi), "floor", floor,
              "minimum tail", attainable, "passes 5%", attainable <= Q(1, 20))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser()
    parser.add_argument("s19a", type=Path)
    panel = turns.Sample(parser.parse_args().s19a)
    toy()
    for name in ("main", "one_per_role"):
        report(panel, name)
