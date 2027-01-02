#!/usr/bin/env python3
"""The tables of the two references over the lock draws, from the committed outputs. It runs no study.

It reads reflocks.txt, checks.txt and recount.txt and writes tables.md. Before it
writes, it works out every line of reflocks.txt again from the `Rf` counts of the CELL
blocks and the splits of the PAIR lines, by the rules of plan.md: the words, the
differences, means, spreads and standard errors, F and the unseen F against their
lines, the share of the 40,320 orders, the signs, the exact binomial p, the headline,
the answer and the gap. Nothing printed is left out of that. The first line that does
not follow stops it and is named. So do a missing cell, a line of checks.txt that is
not a pass on the same counts, and a reading of recount.txt that is not the run's.

What it takes as given: the counts and the splits themselves, and what checks W, M
and S compared. Standard library only. The rules shared with T-5737 are called from
experiments/tag-lock-draws/table.py.

    python3 -I experiments/tag-ref-locks/table.py
    python3 -I experiments/tag-ref-locks/table.py --check     writes nothing
"""

import functools
import importlib.util
import itertools
import math
import re
import sys
from operator import mul
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("lock_draws_table", HERE.parent / "tag-lock-draws" / "table.py")
rules = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rules)

LEVELS, LETTERS, N = rules.LEVELS, rules.LETTERS, rules.N
SETS = ("A", "B")
REFS = ("matched", "W0", "W1")
OTHER = ("W0", "W1")
NAME = {"W0": "clock", "W1": "hunt-number"}
CELLS = [(level, letter, s) for level in LEVELS for letter in LETTERS for s in SETS]
# T-5734's eight counts, as in the plan. Check A held the run to them.
PUBLISHED = {
    (50, "a", "A"): {"W0": 125, "W1": 85}, (50, "b", "B"): {"W0": 104, "W1": 93},
    (75, "a", "A"): {"W0": 136, "W1": 110}, (75, "b", "B"): {"W0": 101, "W1": 87},
}
VERDICT = {True: "right", False: "wrong", None: "cannot be told"}
COUNT_WORD = "the-locks-move-this-count"
EXCESS_WORD = "the-locks-move-this-excess"
INPUTS = ("reflocks.txt", "checks.txt", "recount.txt")


def stop(message):
    raise SystemExit("STOP " + message)


# ---------------------------------------------------------------- the plan's rules


def beyond(diff):
    """|mean| of eight differences more than two standard errors from 0. Exactly two is within."""
    return 7 * sum(diff) ** 2 > 4 * rules.about_mean(diff)


def answer(crossed, far):
    return ("both" if far else "the-lock-draw") if crossed else ("the-seeds" if far else "not-separated")


def split_p(more, fewer):
    """Exact two-sided binomial p at one half."""
    n = more + fewer
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(more, fewer) + 1)) / 2**n)


@functools.lru_cache(maxsize=None)
def orders_share(a, b):
    """Share of the orders of set B's draws with F at least the observed one.

    Only the sum of A times B changes with the order, and F rises with it.
    """
    seen = sum(map(mul, a, b))
    hits = total = 0
    for order in itertools.permutations(b):
        total += 1
        hits += sum(map(mul, a, order)) >= seen
    return hits / total


def differences(a, b):
    return [x - y for x, y in zip(a, b)]


def moves(a, b, moved):
    return moved if rules.crosses(a, b) else "not-shown"


def lock_size(a, b):
    """Lock spread, seed spread left, and the one-sided 95% limit of the first over the second."""
    sums, diffs = (x / 56 for x in rules.sums_and_differences(a, b))  # variances, divisor 7
    f = rules.f_ratio(a, b)
    limit = None if f is None else math.sqrt(max(0.0, (rules.LINE / 1000 * f - 1) / 2))
    return math.sqrt(max(0.0, (sums - diffs) / 4)), math.sqrt(diffs / 2), limit


# ---------------------------------------------------------------- reading the outputs


def parse(text):
    """{(level, letter, set): {reference: count}} and {(level, letter, set): {reference: (more, fewer)}}."""
    counts, splits = {}, {}
    key = None
    for line in text.splitlines():
        if line.startswith("CELL "):
            m = re.match(r"CELL world=L(\d+)(\w) .* set=(\w)$", line)
            key = (int(m[1]), m[2], m[3]) if m else None
            counts[key] = {}
        elif line.startswith("READ "):
            key = None
        elif key and (m := re.match(r"Rf ref=(\w+) (\d+)/", line)):
            counts[key][m[1]] = int(m[2])
        elif m := re.match(r"PAIR L(\d+)(\w) ref=(\w+) A \S+ more=(\d+) fewer=(\d+) \S+ B \S+ more=(\d+) fewer=(\d+) ", line):
            for s, pair in (("A", (int(m[4]), int(m[5]))), ("B", (int(m[6]), int(m[7])))):
                splits.setdefault((int(m[1]), m[2], s), {})[m[3]] = pair
    for cell in CELLS:
        where = "L{}{} on set {}".format(*cell)
        for ref in REFS:
            if ref not in counts.get(cell, {}):
                stop(f"reflocks.txt has no {ref} count for {where}")
        for ref in OTHER:
            if ref not in splits.get(cell, {}):
                stop(f"reflocks.txt has no {ref} split for {where}")
    return counts, splits


def columns(table, level, ref):
    return tuple(tuple(table[level, letter, s][ref] for letter in LETTERS) for s in SETS)


def excess(splits, level, ref):
    return tuple(tuple(more - fewer for more, fewer in column) for column in columns(splits, level, ref))


def table_lines(a, b, where, moved):
    diff = differences(a, b)
    lock, seed, limit = lock_size(a, b)
    ua, ub = a[2:], b[2:]
    return [
        f"SEEDS {where} mean_difference={sum(diff) / 8:.3f} sd={rules.sd(diff):.3f} "
        f"standard_error={rules.sd(diff) / math.sqrt(8):.3f} "
        f"{'more-than-two-errors-from-0' if beyond(diff) else 'within-two-errors-of-0'}",
        f"TWOWAY {where} F={rules.num(rules.f_ratio(a, b))} line={rules.LINE / 1000:.3f} {moves(a, b, moved)} "
        f"lock_spread={lock:.3f} seed_spread_left={seed:.3f} lock_over_seed_at_most={rules.num(limit)}",
        f"ORDERS {where} share_at_least={orders_share(a, b):.6f}",
        f"UNSEEN {where} draws=c-h F={rules.num(rules.f_ratio(ua, ub))} line={rules.LINE_UNSEEN / 1000:.3f} "
        f"{'over' if rules.crosses(ua, ub, rules.LINE_UNSEEN) else 'under'}",
    ]


def two_samples(a, b):
    p = (sum(a) + sum(b)) / (16 * N)
    return math.sqrt(2 * N * p * (1 - p))


def signs(splits, level, ref):
    """Cells with the excess above, at and below 0, and the splits with p <= .05 each way."""
    every = [pair for column in columns(splits, level, ref) for pair in column]
    marked = [(m, f) for m, f in every if split_p(m, f) <= 0.05 + 1e-12]
    return (
        sum(m > f for m, f in every), sum(m == f for m, f in every), sum(m < f for m, f in every),
        sum(m > f for m, f in marked), sum(m < f for m, f in marked),
    )


def gap(a, b):
    lock = ((a[0] + b[0]) - (a[1] + b[1])) / 2
    seed = ((a[0] - b[0]) + (a[1] - b[1])) / 2
    return a[0] - b[1], lock, seed


def expected_cells(counts):
    """The head of reflocks.txt and its 32 cells, from the counts."""
    lines = ["tag-ref-locks", "CHECK W PASS", "CHECK M PASS", "CHECK S PASS", "CHECK A PASS"]
    for cell in CELLS:
        lines.append(f"{rules.banner(*cell)} set={cell[2]}")
        lines += [rules.count_line(f"Rf ref={ref}", counts[cell][ref]) for ref in REFS]
    return lines


def expected_reading(counts, splits):
    """The rest of reflocks.txt, line by line, from the counts and the splits."""
    lines = []
    tail = []
    for ref, level in itertools.product(OTHER, LEVELS):
        where = f"level={level} ref={ref}"
        a, b = columns(counts, level, ref)
        lines.append(f"READ {where} reference={NAME[ref]} size=29 studies={N}")
        for letter, x, y in zip(LETTERS, a, b):
            lines.append(
                f"DRAW L{level}{letter} ref={ref} A {x}/{N} {rules.word(x)} B {y}/{N} {rules.word(y)} difference={x - y}"
            )
        lines.append(f"RULER {where} two_samples={two_samples(a, b):.3f}")
        for s, column in zip(SETS, (a, b)):
            p = sum(column) / (8 * N)
            lines.append(
                f"LOCKS {where} set={s} mean={sum(column) / 8:.3f} sd={rules.sd(column):.3f} min={min(column)} "
                f"max={max(column)} one_sample={math.sqrt(N * p * (1 - p)):.3f}"
            )
        lines += table_lines(a, b, where, COUNT_WORD)
        lines.append(f"EXCESS {where} over=matched")
        for letter in LETTERS:
            pieces = []
            for s in SETS:
                cell = (level, letter, s)
                more, fewer = splits[cell][ref]
                # The excess comes from the counts, so a split that does not give it is a line that does not follow.
                pieces.append(f"{s} {counts[cell][ref] - counts[cell]['matched']:+d} more={more} fewer={fewer} "
                              f"p={split_p(more, fewer):.4f}")
                if more - fewer != counts[cell][ref] - counts[cell]["matched"]:
                    stop(f"reflocks.txt: PAIR L{level}{letter} ref={ref} on set {s}: {more} less {fewer} is not the "
                         "difference of the two counts")
            lines.append(f"PAIR L{level}{letter} ref={ref} {' '.join(pieces)}")
        up, zero, down, more, fewer = signs(splits, level, ref)
        lines.append(f"SIGNS {where} above_0={up} at_0={zero} below_0={down} of=16 p_at_.05_more={more} p_at_.05_fewer={fewer}")
        lines += table_lines(*excess(splits, level, ref), f"excess {where}", EXCESS_WORD)
        found = rules.headline(a, b)
        diff = differences(a, b)
        tail.append(
            f"HEADLINE {where} both={found['both']} A_only={found['A']} B_only={found['B']} neither={found['neither']} "
            f"{rules.side(found)} {moves(a, b, COUNT_WORD)} mean_difference={sum(diff) / 8:+.3f}"
        )
        if ref == "W0":
            whole, lock, seed = gap(a, b)
            tail.append(f"ANSWER {where} {answer(rules.crosses(a, b), beyond(diff))}")
            tail.append(f"GAP {where} a_on_A-b_on_B={whole:+d} lock_part={lock:+.1f} seed_part={seed:+.1f}")
    return lines + tail


def expected_checks(counts):
    """checks.txt, if every check passed on these counts. The published cells were run first."""
    lines = ["tag-ref-locks checks", "CHECK W lists 9184/9184 means 232/232 PASS"]
    for cell in list(PUBLISHED) + [c for c in CELLS if c not in PUBLISHED]:
        who = "cue=L{}{} set={}".format(*cell)
        lines += [f"CHECK M {who} 15/15 PASS", f"CHECK S {who} 28/28 PASS"]
        for ref, want in PUBLISHED.get(cell, {}).items():
            lines.append(f"CHECK A {who} ref={ref} Rf {counts[cell][ref]}/{want} PASS")
            if counts[cell][ref] != want:
                stop(f"{who} ref={ref}: {counts[cell][ref]} is not the published {want}")
    return lines + ["CHECK M 480/480 PASS", "CHECK S 896/896 PASS", "CHECK A 8/8 PASS"]


def expected_recount(counts, splits):
    """recount.txt, if the second count gives every reading of the run."""
    lines = ["tag-ref-locks recount"]
    for cell in CELLS:
        for ref in REFS:
            k = counts[cell][ref]
            head = "RF world=L{}{} set={} ref={} found={}/{}".format(*cell, ref, k, N)
            if ref == "matched":
                lines.append(f"{head} run={k} same")
            else:
                more, fewer = splits[cell][ref]
                lines.append(f"{head} more={more} fewer={fewer} run={k} run_split=({more}, {fewer}) same")
    return lines + ["recount: 96 of 96 readings the same"]


def same_lines(name, got, want, first=1):
    for i, (x, y) in enumerate(itertools.zip_longest(got, want), start=first):
        if x != y:
            stop(f"{name} line {i} does not follow. It has: {x}. The counts give: {y}")


# ---------------------------------------------------------------- predictions


def predictions(counts, splits):
    """(what, the plan's words, found, True / False / None), the hunt-number reference first."""
    out = []

    def add(what, words, found, ok):
        out.append((what, words, found, VERDICT[ok]))

    cols = {(level, ref): columns(counts, level, ref) for level in LEVELS for ref in OTHER}
    heads = {key: rules.headline(*ab) for key, ab in cols.items()}
    over = {key: rules.crosses(*ab) for key, ab in cols.items()}
    f_of = {key: rules.num(rules.f_ratio(*ab)) for key, ab in cols.items()}
    ex = {(level, ref): excess(splits, level, ref) for level in LEVELS for ref in OTHER}
    ex_over = {key: rules.crosses(*ab) for key, ab in ex.items()}
    ex_f = {key: rules.num(rules.f_ratio(*ab)) for key, ab in ex.items()}
    up = {key: signs(splits, *key)[0] for key in ex}

    high = named(counts, "W1", LEVELS, rules.GENEROUS)
    add("Hunt number, the 32 cells", "None of its 32 cells is too generous.", f"{len(high)} of 32: {'; '.join(high) or 'none'}",
        not high)
    add("Hunt number, F", "F crosses at neither level.", f"F = {f_of[50, 'W1']} at 50 and {f_of[75, 'W1']} at 75",
        not over[50, "W1"] and not over[75, "W1"])
    sides = [rules.side(heads[level, "W1"]) for level in LEVELS]
    add("Hunt number, headline word", 'The headline word is "mostly not too generous" at both', f"{sides[0]} at 50, {sides[1]} at 75",
        sides == ["mostly-not-too-generous"] * 2)
    both = [heads[level, "W1"]["both"] for level in LEVELS]
    add("Hunt number, both sets", "with 0 of 8 on both sets", f"{both[0]} of 8 at 50, {both[1]} of 8 at 75", both == [0, 0])

    drawn = {}
    for level in LEVELS:
        for s, column in zip(SETS, cols[level, "W0"]):
            drawn[level, s] = [letter for letter, k in zip(LETTERS, column) if rules.word(k) == rules.GENEROUS]
    for s, want in (("A", (3, 6)), ("B", (3, 5))):
        for level, k in zip(LEVELS, want):
            got = drawn[level, s]
            add(f"Clock, {level}, too generous on set {s}", f"{k} of 8", f"{len(got)} of 8: {', '.join(got) or 'none'}", len(got) == k)
    for level, want in ((50, (2, 2, 4)), (75, (5, 1, 2))):
        h = heads[level, "W0"]
        got = (h["both"], h["A"] + h["B"], h["neither"])
        add(f"Clock, {level}, on both, on one, on neither", "{}, {}, {}".format(*want), "{}, {}, {}".format(*got), got == want)
    for level, want in ((50, "split"), (75, "mostly too generous")):
        got = rules.side(heads[level, "W0"])
        add(f"Clock, {level}, headline word", want, got, got == want.replace(" ", "-"))
    diffs = {level: differences(*cols[level, "W0"]) for level in LEVELS}
    for level, want in ((50, "below 0"), (75, "above 0")):
        mean = sum(diffs[level]) / 8
        add(f"Clock, {level}, sign of the mean of D", want, f"{mean:+.3f}", mean < 0 if want == "below 0" else mean > 0)
    for level in LEVELS:
        add(f"Clock, {level}, mean of D against two standard errors", "within",
            f"{sum(diffs[level]) / 8:+.3f}, two standard errors are {2 * rules.sd(diffs[level]) / math.sqrt(8):.3f}", not beyond(diffs[level]))
    for level, want in ((50, "does not cross"), (75, "crosses")):
        add(f"Clock, {level}, F", want, f"F = {f_of[level, 'W0']}", over[level, "W0"] == (want == "crosses"))
    for level, want in ((50, "not separated"), (75, "the lock draw")):
        got = answer(over[level, "W0"], beyond(diffs[level]))
        add(f"Clock, {level}, answer", want, got, got == want.replace(" ", "-"))

    add("Clock, 50, the draws on A", "on A at 50 `a` (known, 125), `c` and `e`", ", ".join(drawn[50, "A"]), drawn[50, "A"] == list("ace"))
    add("Clock, 50, the draws on B", "on B `c`, `e` and `g`", ", ".join(drawn[50, "B"]), drawn[50, "B"] == list("ceg"))
    add("Clock, 75, the draws on A", "At 75 all but `b` and `e`", ", ".join(drawn[75, "A"]), drawn[75, "A"] == list("acdfgh"))
    add("Clock, 75, the draws on B", "less one on B for noise around 120", ", ".join(drawn[75, "B"]),
        len(drawn[75, "B"]) == 5 and set(drawn[75, "B"]) < set("acdfgh"))

    for level, k in ((50, 13), (75, 14)):
        add(f"Excess, clock, {level}", f"at least {k} of 16 at {level}", f"above 0 in {up[level, 'W0']} of 16", up[level, "W0"] >= k)
    add("Excess, clock, 50, F", "F on `E` does not cross at 50", f"F = {ex_f[50, 'W0']}", not ex_over[50, "W0"])
    add("Excess, clock, 75, F", "and crosses at 75", f"F = {ex_f[75, 'W0']}", ex_over[75, "W0"])
    for level in LEVELS:
        add(f"Excess, hunt number, {level}", "in at most 8 of 16 at each level", f"above 0 in {up[level, 'W1']} of 16", up[level, "W1"] <= 8)
    add("Excess, hunt number, F", "F on `E` crosses at neither.", f"F = {ex_f[50, 'W1']} at 50 and {ex_f[75, 'W1']} at 75",
        not ex_over[50, "W1"] and not ex_over[75, "W1"])
    return out


# ---------------------------------------------------------------- tables


def named(counts, ref, levels, word):
    """The cells with this word, as text."""
    return [
        f"L{level}{letter} on {s}, {counts[level, letter, s][ref]}"
        for level, letter, s in CELLS if level in levels and rules.word(counts[level, letter, s][ref]) == word
    ]


def grid(title, head, rows):
    return ["## " + title, "", "| " + " | ".join(head) + " |", "|" + " --- |" * len(head)] + [
        "| " + " | ".join(str(x) for x in row) + " |" for row in rows
    ] + [""]


def plain(word):
    return word.replace("-", " ")


def p_text(p):
    return "under 0.0001" if p < 0.0001 else f"{p:.4f}"


def sections(counts, splits):
    out = ["# The two references over eight lock draws and two seed sets: tables", "",
           "Written by `table.py` from `reflocks.txt`, `checks.txt` and `recount.txt`. Counts are of 2,000 made-up studies.", ""]
    out += grid("Seeds", ("Level", "Seed set", "Seeds", "Lock draws", "Published in T-5734"),
                [(level, s, f"{rules.SEEDS[level, s]:,} to {rules.SEEDS[level, s] + N - 1:,}", "a to h", "a" if s == "A" else "b")
                 for level in LEVELS for s in SETS])
    readings = [(ref, level) for ref in OTHER for level in LEVELS]
    for ref, level in readings:
        rows = []
        for letter, x, y in zip(LETTERS, *columns(counts, level, ref)):
            rows.append((letter, x, plain(rules.word(x)), y, plain(rules.word(y)), f"{x - y:+d}"))
        out += grid(f"Counts, {NAME[ref]} reference, level {level}", ("Lock draw", "Set A", "Word", "Set B", "Word", "D = A − B"), rows)
    rows = []
    for ref, level in readings:
        h = rules.headline(*columns(counts, level, ref))
        rows.append((NAME[ref], level, h["both"], h["A"], h["B"], h["neither"], plain(rules.side(h))))
    out += grid("Headline", ("Reference", "Level", "Both sets", "A only", "B only", "Neither", "Word"), rows)
    rows = []
    for ref, level in readings:
        for s, column in zip(SETS, columns(counts, level, ref)):
            p = sum(column) / (8 * N)
            rows.append((NAME[ref], level, s, f"{sum(column) / 8:.3f}", f"{rules.sd(column):.3f}", min(column), max(column),
                         f"{math.sqrt(N * p * (1 - p)):.3f}"))
    out += grid("Spread over the lock draws", ("Reference", "Level", "Set", "Mean", "SD of the eight", "Min", "Max", "One sample"), rows)

    def seed_row(a, b):
        diff = differences(a, b)
        error = rules.sd(diff) / math.sqrt(8)
        return (f"{sum(diff) / 8:+.3f}", f"{rules.sd(diff):.3f}", f"{error:.3f}", "more than two from 0" if beyond(diff) else "within two")

    def lock_row(a, b):
        lock, seed, limit = lock_size(a, b)
        ua, ub = a[2:], b[2:]
        return (rules.num(rules.f_ratio(a, b)), "over" if rules.crosses(a, b) else "not shown", f"{orders_share(a, b):.6f}",
                f"{lock:.3f}", f"{seed:.3f}", rules.num(limit), rules.num(rules.f_ratio(ua, ub)),
                "over" if rules.crosses(ua, ub, rules.LINE_UNSEEN) else "under")

    seed_head = ("Reference", "Level", "Mean of D", "SD of D", "Standard error", "Against 0, in standard errors")
    lock_head = ("Reference", "Level", "F", "Against 3.787", "Share of orders", "Lock spread", "Seed spread left",
                 "Lock over seed at most", "F, draws c to h", "Against 5.050")
    out += grid("Seeds reading of the counts", seed_head + ("Two samples",),
                [(NAME[ref], level) + seed_row(*columns(counts, level, ref)) + (f"{two_samples(*columns(counts, level, ref)):.3f}",)
                 for ref, level in readings])
    out += grid("Locks reading of the counts", lock_head,
                [(NAME[ref], level) + lock_row(*columns(counts, level, ref)) for ref, level in readings])
    rows = []
    for level in LEVELS:
        a, b = columns(counts, level, "W0")
        whole, lock, seed = gap(a, b)
        crossed, far = rules.crosses(a, b), beyond(differences(a, b))
        rows.append((level, "crosses" if crossed else "does not cross", "more than two from 0" if far else "within two",
                     plain(answer(crossed, far)), f"{a[0]} and {b[1]}", f"{whole:+d}", f"{lock:+.1f}", f"{seed:+.1f}"))
    out += grid("Answer", ("Level", "F", "Mean of D", "Answer", "a on A and b on B", "Gap", "Part with the lock draw", "Part with the seed set"), rows)
    for ref in OTHER:
        rows = []
        for level, letter in itertools.product(LEVELS, LETTERS):
            row = [f"L{level}{letter}"]
            for s in SETS:
                more, fewer = splits[level, letter, s][ref]
                row += [f"{more - fewer:+d}", f"{more} against {fewer}", p_text(split_p(more, fewer))]
            rows.append(row)
        out += grid(f"Excess, {NAME[ref]} reference", ("Cue world", "E on A", "Split", "p", "E on B", "Split", "p"), rows)
    out += grid("Signs of the excess", ("Reference", "Level", "Above 0", "At 0", "Below 0", "p ≤ .05, more found", "p ≤ .05, fewer found"),
                [(NAME[ref], level) + signs(splits, level, ref) for ref, level in readings])
    out += grid("Seeds reading of the excess", seed_head,
                [(NAME[ref], level) + seed_row(*excess(splits, level, ref)) for ref, level in readings])
    out += grid("Locks reading of the excess", lock_head,
                [(NAME[ref], level) + lock_row(*excess(splits, level, ref)) for ref, level in readings])
    rows = []
    for ref in OTHER:
        for levels, label in (((50,), "50"), ((75,), "75"), (LEVELS, "both")):
            words = [named(counts, ref, levels, w) for w in (rules.GENEROUS, "holds", "too-strict")]
            rows.append((NAME[ref], label, *(len(w) for w in words), "; ".join(words[2]) or "none"))
    out += grid("Words of the 32 cells", ("Reference", "Level", "Too generous", "Holds", "Too strict", "The too strict cells"), rows)
    rows = []
    for ref, level in readings:
        old = [(PUBLISHED[level, letter, s][ref]) for letter, s in (("a", "A"), ("b", "B"))]
        every = [k for column in columns(counts, level, ref) for k in column]
        rows.append((NAME[ref], level, *(f"{k}, {plain(rules.word(k))}" for k in old), f"{min(every)} to {max(every)}",
                     f"{sum(rules.word(k) == rules.GENEROUS for k in every)} of 16"))
    out += grid("Beside T-5734", ("Reference", "Level", "T-5734, a on A", "T-5734, b on B", "The sixteen counts here", "Too generous here"), rows)
    judged = predictions(counts, splits)
    out += grid("Predictions", ("Prediction", "The plan's words", "Found", "Verdict"), judged)
    tally = {v: sum(row[3] == v for row in judged) for v in VERDICT.values()}
    out += grid("Predictions counted", ("Predictions", "Right", "Wrong", "Cannot be told"), [(len(judged), *tally.values())])
    return "\n".join(out).rstrip() + "\n"


# ---------------------------------------------------------------- commands


def build(texts):
    counts, splits = parse(texts["reflocks.txt"])
    lines = {name: text.splitlines() for name, text in texts.items()}
    # The cells first: a count that is wrong there is named there, and not at a split that no longer fits it.
    cells = expected_cells(counts)
    same_lines("reflocks.txt", lines["reflocks.txt"][:len(cells)], cells)
    same_lines("reflocks.txt", lines["reflocks.txt"][len(cells):], expected_reading(counts, splits), first=len(cells) + 1)
    same_lines("checks.txt", lines["checks.txt"], expected_checks(counts))
    same_lines("recount.txt", lines["recount.txt"], expected_recount(counts, splits))
    return sections(counts, splits)


def main(argv, folder=HERE):
    if argv not in ([], ["--check"]):
        raise SystemExit("usage: table.py [--check]")
    for name in INPUTS:
        if not (folder / name).exists():
            stop(f"{name} is missing")
    text = build({name: (folder / name).read_text() for name in INPUTS})
    out = folder / "tables.md"
    if argv:
        if not out.exists() or out.read_text() != text:
            stop("tables.md is not what the outputs give")
        print("tables.md is what the outputs give")
        return 0
    out.write_text(text)
    print("wrote tables.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
