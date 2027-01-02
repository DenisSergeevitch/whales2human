"""Independent post hoc certificate. Enumerate every partition per row.

Check simultaneous flags on all cues before pooling. Then relax consistency
between cues to bound the contrast, and attain each bound by a legal edit.
This shortcut fails on general data, as a synthetic example demonstrates.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from functools import reduce
from operator import ge, gt, or_
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).parent
source = run_path(str(HERE / "check.py"))
prior = run_path(str(HERE / "verify_stress.py"))
contrast = prior["contrast"]
G = Fraction("0.2739312")  # candidate supplied by the one-cut analysis


def partitions(n, k):
    """Choose m cut positions with distance >= k from each other and each end.

    Subtract k from the first position, k+(k-1) from the second, etc.,
    turning the spacing constraint into ordinary strict increase.
    """
    yield ()
    for m in range(1, n // k):
        for c in combinations(range(n - k - (k - 1) * m), m):
            yield tuple(i + k + (k - 1) * j for j, i in enumerate(c))


def options(seq, cues, k):
    n = len(seq)
    gaps = {i: seq[i] - seq[i - 1] for i in range(k, n - k + 1)}
    pieces = {}

    def mask(a, b):
        if (a, b) not in pieces:
            x, y = source["bits"]([seq[a:b]], cues)
            pieces[a, b] = sum((2 * ((x >> j) & 1) + ((y >> j) & 1)) << (2 * j)
                               for j in range(len(cues)))
        return pieces[a, b]

    all_states = {}
    single = {}
    count = 0
    for cuts in partitions(n, k):
        flags = 0
        for a, b in zip((0,) + cuts, cuts + (n,)):
            flags |= mask(a, b)
        score = min((gaps[i] for i in cuts), default=float("inf"))
        if len(cuts) <= 1 and (flags not in single or score > single[flags][0]):
            single[flags] = score, cuts[0] if cuts else 0
        all_states[flags] = max(score, all_states.get(flags, 0))
        count += 1
    return count, all_states, single


def chain(seq, cues, k):
    """A sufficient condition for reduction to one cut, found post hoc.

    A cut j can only remove X, precisely on original overlaps with t in
    [seq[j-1], seq[j]]. It can only add Y, precisely on original negatives
    with t < seq[j] <= t+4. Several cuts have the union of those effects.
    If the effects of each compatible pair are nested, this union equals
    the effect of one cut already in the chosen set, at any gap threshold.
    This concerns attainable labels, not the number of producing cuts.
    """
    effects = {}
    for j in range(k, len(seq) - k + 1):
        effects[j] = {("X", h) for h, t in enumerate(cues)
                      if seq[0] < t < seq[-1] and seq[j - 1] <= t <= seq[j]}
        effects[j].update(("Y", h) for h, t in enumerate(cues)
                          if not (t < seq[0] <= t + 4) and t < seq[j] <= t + 4)
    pairs = legal = incomparable = 0
    for i, j in combinations(effects, 2):
        pairs += 1
        legal += j - i >= k
        if not (effects[i] <= effects[j] or effects[j] <= effects[i]):
            incomparable += 1
            if j - i >= k:
                raise ValueError("compatible cuts have incomparable effects")
    return pairs, legal, incomparable


def catalogue(blocks, k):
    result = {}
    total = pairs = compatible = incomparable = 0
    for calls, cues in blocks:
        for line, seq in calls.items():
            n, m, bad = chain(seq, list(cues.values()), k)
            pairs += n
            compatible += m
            incomparable += bad
            count, full, single = options(seq, list(cues.values()), k)
            if full != {f: s for f, (s, cut) in single.items()}:
                raise ValueError("a multiple split breaks the single-cut certificate")
            if line in result:
                raise ValueError("duplicate wearer row")
            result[line] = single
            total += count
    print("k", k, "rows", len(result), "partitions", total,
          "dominant single-or-intact states", sum(map(len, result.values())))
    print("k", k, "pairs", pairs, "compatible", compatible,
          "incomparable among all", incomparable)
    return result


def upper(blocks, allowed):
    """Give each cue independent choices, even for the same underlying row."""
    target = {}
    anchors = set()
    free = []
    for calls, cues in blocks:
        for j, q in enumerate(cues):
            possible = {0}
            for i in calls:
                row = {(m >> (2 * j)) & 3 for m in allowed[i]}
                possible = {a | b for a in possible for b in row}
            if len(possible) == 1:
                target[q] = next(iter(possible))
                anchors.add(target[q])
            elif 0 in possible:
                raise ValueError("variable 00 is outside this proof")
            elif 3 in possible:
                # 11 dominates 10 (turn a miss into a hit) and 01 (move a
                # hit to the X arm). Fixed 00 and 11 keep both groups open.
                target[q] = 3
            elif possible == {1, 2}:
                free.append(q)
            else:
                raise ValueError("unexpected label options")
    fixed = Counter(target.values())
    if not {0, 3}.issubset(anchors):
        raise ValueError("empty arm possible")
    scores = []
    for a in range(len(free) + 1):
        table = fixed[0], fixed[1] + a, fixed[2] + len(free) - a, fixed[3]
        scores.append((contrast(table), table, a))
    score, table, a = max(scores)
    target.update({q: 1 if j < a else 2 for j, q in enumerate(free)})
    return score, table, target


def attain(blocks, allowed, target):
    """Find one simultaneous assignment attaining the relaxed bound."""
    edits = {}
    for calls, cues in blocks:
        goal = sum(target[q] << (2 * j) for j, q in enumerate(cues))
        # Only options contained in the target can occur in a witness.
        # Try intact rows first, pruning if a missing bit cannot be supplied.
        lines = list(calls)
        legal = {i: [m for m in allowed[i] if not (m & ~goal)] for i in lines}
        available = [0] * (len(lines) + 1)
        for j in reversed(range(len(lines))):
            available[j] = reduce(or_, legal[lines[j]], available[j + 1])

        def search(j, actual):
            if (actual | available[j]) != goal:
                return False
            if j == len(lines):
                return True
            i = lines[j]
            for m in legal[i]:
                if search(j + 1, actual | m):
                    if allowed[i][m]:
                        edits[i] = allowed[i][m]
                    return True
            return False

        if not search(0, 0):
            raise ValueError("upper bound lacks a matching witness")
    return edits


def verify(blocks, k, edits, test, gap, table):
    for calls, cues in blocks:
        for i, seq in calls.items():
            if i in edits and min(edits[i], len(seq) - edits[i]) < k:
                raise ValueError("piece too short")
    if prior["replay"](blocks, edits, test, gap) != table:
        raise ValueError("replay disagreement")


def certify(blocks, k, catalog, name, test, gap):
    allowed = {i: {m: cut for m, (g, cut) in row.items() if test(g, gap)}
               for i, row in catalog.items()}
    score, table, target = upper(blocks, allowed)
    edits = attain(blocks, allowed, target)
    verify(blocks, k, edits, test, gap, table)
    print("k", k, name, table, score, f"{float(100 * score):+.8f} pp",
          "witness cuts", len(edits))


def longest(seq, k):
    # Compare only eligible positions, with ties broken by earliest index.
    return max(((seq[i] - seq[i - 1], -i) for i in range(k, len(seq) - k + 1)),
               default=None)


def uniform(blocks, k):
    rules = {}
    schedules = defaultdict(list)
    by_line = {}
    current = {}
    for j, (calls, cues) in enumerate(blocks):
        current[j] = prior["replay"]([(calls, cues)], {}, gt, 0)
        for i, seq in calls.items():
            arg = longest(seq, k)
            if arg is not None:
                g, neg = arg
                schedules[g].append(i)
                rules[i] = g, -neg
                by_line[i] = j
    # All equal-gap rows enter together. Every distinct resulting
    # assignment with at least one cut occurs at one of these thresholds.
    edits = {}
    scored = []
    for g, lines in sorted(schedules.items(), reverse=True):
        edits.update({i: rules[i][1] for i in lines})
        for j in {by_line[i] for i in lines}:
            sub = {i: edits[i] for i in blocks[j][0] if i in edits}
            current[j] = prior["replay"]([blocks[j]], sub, ge, g)
        table = tuple(map(sum, zip(*current.values())))
        scored.append((contrast(table), g, table))
    wins = [r for r in scored if r[0] >= 0]
    print("k", k, "uniform successes / nonempty rules", len(wins), len(scored))
    cases = [("best", max(scored)), ("all eligible", scored[-1])]
    if wins:
        cases.append(("strictest success", wins[0]))
    for label, (score, gap, table) in cases:
        edits = {i: t for i, (g, t) in rules.items() if g >= gap}
        verify(blocks, k, edits, ge, gap, table)
        print("k", k, "uniform", label, "at", gap, table, score,
              f"{float(100 * score):+.8f} pp", "cuts", len(edits))


def tests():
    for k in (2, 3):
        for n in range(1, 13):
            brute = {()}
            for m in range(1, n):
                for cuts in combinations(range(1, n), m):
                    if all(b - a >= k for a, b in zip((0,) + cuts, cuts + (n,))):
                        brute.add(cuts)
            got = list(partitions(n, k))
            assert len(got) == len(brute) and set(got) == brute
    _, full, single = options((0, 1, 3, 4, 6, 7), [2, 5], 2)
    # Both cues can become 01 simultaneously only with two cuts.
    assert 5 in full and 5 not in single
    try:
        chain((0, 1, 3, 4, 6, 7), [2, 5], 2)
    except ValueError as exc:
        assert "incomparable" in str(exc)
    else:
        raise AssertionError("incomparable effects of compatible cuts")
    # Two incompatible positions may be incomparable without consequence.
    assert chain((0, 1, 3, 5, 6), [2, 4], 2) == (1, 0, 1)
    assert longest((0, 1, 3, 5, 6), 2) == (2, -2)
    # A pair of individually possible labels need not be jointly feasible.
    toy = [({1: ()}, {2: 0, 3: 1})]
    try:
        attain(toy, {1: {6: 0, 9: 2}}, {2: 1, 3: 1})
    except ValueError as exc:
        assert "matching witness" in str(exc)
    else:
        raise AssertionError("infeasible marginal combination")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("R", type=Path)
    p.add_argument("B", type=Path)
    args = p.parse_args()
    tests()
    r = source["read"](args.R, source["PINS"][0])
    b = source["read"](args.B, source["PINS"][2])
    times = {i: source["series"](row) for i, row in r.items()}
    blocks = list(source["eligible"](r, times, source["bounds"](b)))
    if sum(len(cues) for _, cues in blocks) != 908:
        raise ValueError("unexpected cohort")
    for k in (3, 2):
        catalog = catalogue(blocks, k)
        certify(blocks, k, catalog, "unrestricted", gt, 0)
        if k == 2:
            certify(blocks, k, catalog, ">=g", ge, G)
            certify(blocks, k, catalog, ">g", gt, G)
        uniform(blocks, k)


if __name__ == "__main__":
    main()
