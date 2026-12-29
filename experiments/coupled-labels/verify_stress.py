"""Post hoc, independent certificate for the largest gap and minimum edit counts.

The candidate threshold is supplied by the primary analysis. This checks the
closed and open boundaries independently, without searching the same grid.
It certifies this data set only and fails if the observed factorisation fails.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import reduce
from itertools import product
from operator import and_, ge, gt
from pathlib import Path
from runpy import run_path

G = Fraction("0.2739312")
RUNS = ((">=g", ge, G), (">g", gt, G), ("unrestricted", gt, 0))
UP = (0, 0, -1, 1)       # 10 -> 11
SWAP = (0, 1, -1, 0)     # 10 -> 01
LOSS = (0, 1, 0, -1)     # 11 -> 01
TWO = (0, 2, 0, -2)      # as above on two cues together
NAMES = {frozenset([UP]): "up", frozenset([SWAP]): "swap",
         frozenset([UP, SWAP]): "either", frozenset([LOSS]): "loss",
         frozenset([TWO]): "loss2"}


def choices(seq, test, gap):
    yield 0
    for k in range(2, len(seq) - 1):
        if test(seq[k] - seq[k - 1], gap):
            yield k


def state(seq, t, k):
    if not k:
        x = seq[0] < t < seq[-1]
        y = t < seq[0] <= t + 4
    else:
        x = seq[0] < t < seq[k - 1] or seq[k] < t < seq[-1]
        y = t < seq[0] <= t + 4 or t < seq[k] <= t + 4
    return 2 * x + y


def effects(blocks, test, gap):
    """Remove flags supplied unconditionally, then check for interacting edits."""
    base = [0] * 4
    deltas = defaultdict(lambda: defaultdict(lambda: [0] * 4))
    seen = set()
    for calls, cues in blocks:
        if seen.intersection(calls):
            raise ValueError("a source row occurs in multiple blocks")
        seen.update(calls)
        cuts = {i: list(choices(seq, test, gap)) for i, seq in calls.items()}
        for t in cues.values():
            forced = 0
            values = {}
            for i, seq in calls.items():
                values[i] = {k: state(seq, t, k) for k in cuts[i]}
                forced |= reduce(and_, values[i].values())
            # After OR with the forced bits, any constant row contributes
            # nothing further. More than one nonconstant row invalidates
            # the reduction, even if no single edit changes this cue.
            active = [i for i, opts in values.items()
                      if len({forced | v for v in opts.values()}) > 1]
            if len(active) > 1:
                raise ValueError("interacting rows at a cue")
            if not active:
                base[forced] += 1
                continue
            i = active[0]
            old = forced | values[i][0]
            base[old] += 1
            for k, v in values[i].items():
                # One cut has to apply to all cues of this row.
                deltas[i][k][old] -= 1
                deltas[i][k][forced | v] += 1

    types = Counter()
    up, swap = [], []
    for i, opts in sorted(deltas.items()):
        cuts = {tuple(d): k for k, d in opts.items() if any(d)}
        if not cuts:
            continue
        kind = NAMES.get(frozenset(cuts))
        if not kind:
            raise ValueError(f"unexpected edit effects {list(cuts)}")
        types[kind] += 1
        if UP in cuts:
            up.append((i, cuts[UP]))
        elif SWAP in cuts:
            swap.append((i, cuts[SWAP]))
    return tuple(base), types, up, swap


def contrast(table):
    a, b, c, d = table
    return Fraction(d, c + d) - Fraction(b, a + b)


def profile(base, up, swap):
    """Exact maxima with k useful edits. Prefix maxima solve an at-most budget.

    Undoing a loss moves one or two hits from X=0 to X=1. This cannot
    decrease the contrast. After discarding all losses and null edits, a
    solution with k edits has k moves out of 10. With k fixed, replacing a
    swap by an up also moves a hit from X=0 to X=1. Thus we should spend
    min(k, len(up)) edits on up, including rows where either is possible.
    Every such assignment is attainable since rows affect disjoint cues.
    """
    a, b, c, d = base
    if a <= 0 or d <= 0 or c < len(up) + len(swap):
        raise ValueError("invalid counts or possible empty group")
    for k in range(len(up) + len(swap) + 1):
        u = min(k, len(up))
        table = a, b + k - u, c - k, d + u
        yield contrast(table), table


def replay(blocks, edits, test, gap):
    """Direct check of an assignment, using all actual segments."""
    out = [0] * 4
    used = set()
    for calls, cues in blocks:
        parts = []
        for i, seq in calls.items():
            if i not in edits:
                parts.append(seq)
                continue
            k = edits[i]
            left, right = seq[:k], seq[k:]
            if min(len(left), len(right)) < 2 or not test(right[0] - left[-1], gap):
                raise ValueError("illegal cut")
            used.add(i)
            parts.extend([left, right])
        for t in cues.values():
            x = any(s[0] < t < s[-1] for s in parts)
            y = any(0 < s[0] - t <= 4 for s in parts)
            out[2 * x + y] += 1
    if used != edits.keys():
        raise ValueError("unrecognised row")
    return tuple(out)


def synthetic():
    # Includes a mutually exclusive choice and one row changing two cues.
    blocks = [({1: (1, 2, 4, 5)}, {11: 3}),
              ({2: (1, 4, 5, 6)}, {12: 3}),
              ({3: (1, 2, 4, 5, 6)}, {13: 3}),
              ({4: (1, 2, 4, 5), 5: (6, 7)}, {14: 3, 15: Fraction(5, 2)}),
              ({6: (1, 2)}, {16: 3}),
              ({7: (1, 4), 8: (6, 7)}, {17: 3})]
    for test, gap in ((ge, 1), (gt, 1), (gt, 0)):
        base, types, up, swap = effects(blocks, test, gap)
        if test(1, gap):
            assert types == Counter(up=1, swap=1, either=1, loss2=1)
        scores = list(profile(base, up, swap))
        opts = {i: list(choices(seq, test, gap)) for calls, cues in blocks
                for i, seq in calls.items()}
        brute = []
        for ks in product(*opts.values()):
            edits = {i: k for i, k in zip(opts, ks) if k}
            brute.append((len(edits), contrast(replay(blocks, edits, test, gap))))
        for k in range(len(opts) + 1):
            assert max(v for j, v in brute if j <= k) == max(scores[:k + 1])[0]
    # Two overlapping calls can jointly remove X when neither alone can.
    try:
        effects([({1: (1, 2, 4, 5), 2: (0, 2, 4, 6)}, {3: 3})], gt, 0)
    except ValueError as exc:
        assert "interacting" in str(exc)
    else:
        raise AssertionError("interacting cues must not be treated independently")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("R", type=Path)
    parser.add_argument("B", type=Path)
    parser.add_argument("--choices", action="store_true",
                        help="also print private R line:cut witnesses")
    args = parser.parse_args()
    synthetic()
    src = run_path(str(Path(__file__).with_name("check.py")))
    r = src["read"](args.R, src["PINS"][0])
    b = src["read"](args.B, src["PINS"][2])
    times = {i: src["series"](v) for i, v in r.items()}
    blocks = list(src["eligible"](r, times, src["bounds"](b)))
    if sum(len(q) for c, q in blocks) != 908:
        raise ValueError("unexpected cue cohort")
    print("g =", G, "s")
    for name, test, gap in RUNS:
        base, types, up, swap = effects(blocks, test, gap)
        print(name, "base", base, "row types", dict(sorted(types.items())))
        scores = list(profile(base, up, swap))
        peak = max(range(len(scores)), key=lambda k: scores[k][0])
        first = next((k for k, (v, _) in enumerate(scores) if v >= 0), None)
        targets = [("maximum", peak)]
        if first is not None:
            targets.append(("minimum_edits", first))
            if first:
                targets.append(("best_below_minimum", max(
                    range(first), key=lambda k: scores[k][0])))
        for label, k in targets:
            edits = dict((up + swap)[:k])
            v, table = scores[k]
            if len(edits) != k or replay(blocks, edits, test, gap) != table:
                raise ValueError("invalid witness")
            print(name, label, k, table, v, f"{float(100 * v):+.8f} pp")
            if args.choices:
                print(" ".join(f"{i}:{j}" for i, j in sorted(edits.items())))


if __name__ == "__main__":
    main()
