#!/usr/bin/env python3
"""The tables of the lock draws at 7 encounters, from the committed outputs. It runs no study.

It reads seven.txt, checks.txt and recount.txt and writes tables.md. Before it writes, it
works out every line of seven.txt again by the rules of plan.md, from the counts of the
CELL blocks, the splits of the PAIR lines and the draw means at 29 encounters: the words,
differences, means, spreads and standard errors, F and the unseen F against their lines,
the shares of the 40,320 orders, the headlines, the answer and the gap, the signs and the
exact binomial p of the excess, the WORDS, ABOVE and CROSS tallies, and the rank
correlations. The first line that does not follow stops it and is named. So do a missing
cell, a line of checks.txt that is not a pass on the same counts, and a reading of
recount.txt that is not the run's.

What it does not make again and takes as given: the counts and the splits themselves, the
eight draw means at 29 encounters, which the MEANS lines print from T-5805, F at 29, which
check P printed, and what checks P, W, B and S compared. test_table.py holds the means at
29 against reflocks.txt and the counts of T-5632 below against its output.txt.

Two tables are not in the plan: how many of 32 cells would fall outside "holds" at a true
5%, and T-5734's counts on draws a and b beside the sixteen counts of each level. Of the
families of readings the plan gives the chance counts of F and of the rank correlation; the
rows of the mean of D and of the splits are not in the plan.

Standard library only. The shared rules are called from experiments/tag-ref-locks/table.py
and, through it, from experiments/tag-lock-draws/table.py.

    python3 -I experiments/tag-draws-seven/table.py
    python3 -I experiments/tag-draws-seven/table.py --check     writes nothing
"""

import functools
import importlib.util
import itertools
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ref_locks_table", HERE.parent / "tag-ref-locks" / "table.py")
refs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(refs)
rules = refs.rules

LEVELS, LETTERS, SETS, N, CELLS = rules.LEVELS, rules.LETTERS, refs.SETS, rules.N, refs.CELLS
REFS, OTHER = refs.REFS, refs.OTHER
NAME = dict(refs.NAME, matched="matched")
FOURTEEN = tuple(comp for comp in rules.ORDER if comp != "Rf")
SEEDS = {(50, "A"): 308000, (50, "B"): 312000, (75, "A"): 316000, (75, "B"): 320000}
READINGS = [(ref, level) for ref in REFS for level in LEVELS]
OTHER_READINGS = [(ref, level) for ref in OTHER for level in LEVELS]
GENEROUS, MOVED = rules.GENEROUS, refs.COUNT_WORD
# T-5734's eight counts at 7 encounters, as in the plan. Check A held the run to them.
PUBLISHED = {
    (50, "a", "A"): {"W0": 110, "W1": 87}, (50, "b", "B"): {"W0": 124, "W1": 97},
    (75, "a", "A"): {"W0": 129, "W1": 100}, (75, "b", "B"): {"W0": 101, "W1": 83},
}
# T-5632's counts at 7 encounters with every cue by the clock (W0) and by hunt number (W1), as in the plan.
ENDS = {
    "W0": dict(zip(rules.ORDER, (288, 79, 48, 81, 123, 123, 125, 119, 148, 120, 268, 167, 189, 109, 256))),
    "W1": dict(zip(rules.ORDER, (274, 83, 36, 75, 182, 184, 188, 194, 103, 170, 284, 247, 152, 83, 293))),
}
VERDICT = refs.VERDICT
# The plan's chance that the mean of eight differences is beyond two standard errors with no shared shift.
BEYOND_BY_CHANCE = 0.086
INPUTS = ("seven.txt", "checks.txt", "recount.txt")
stop = refs.stop


# ---------------------------------------------------------------- the plan's rules that the earlier tables lack


def double_ranks(values):
    """Twice the rank, equal values sharing the mean of their ranks."""
    return [2 * sum(v < x for v in values) + sum(v == x for v in values) + 1 for x in values]


@functools.lru_cache(maxsize=None)
def rank_relation(x, y):
    """Spearman's rho and its exact two-sided p over every order of y. (None, None) without a spread."""
    rx, ry = double_ranks(x), double_ranks(y)
    size = rules.about_mean(rx) * rules.about_mean(ry)
    if size == 0:
        return None, None
    base = sum(rx) * sum(ry)

    def about_means(order):
        return len(rx) * sum(a * b for a, b in zip(rx, order)) - base

    seen = about_means(ry)
    every = [abs(about_means(order)) for order in itertools.permutations(ry)]
    return seen / math.sqrt(size), sum(k >= abs(seen) for k in every) / len(every)


def relation_word(rho, p):
    if p is None or p > 0.05 + 1e-12:
        return "not-shown"
    return "runs-the-same-way" if rho > 0 else "runs-the-opposite-way"


@functools.lru_cache(maxsize=None)
def chance_of(word, rate=(1, 20)):
    """Chance that a count of 2,000 studies gets this word when a study is found with chance 1 in 20."""
    hit, of = rate
    hits = [k for k in range(N + 1) if rules.word(k) == word]
    return sum(math.comb(N, k) * hit**k * (of - hit) ** (N - k) for k in hits) / of**N


# ---------------------------------------------------------------- reading the outputs


def banner(level, letter, s):
    base = SEEDS[level, s]
    return f"CELL world=L{level}{letter} size=7 gap=none how=- share=- studies={N} sets=200 seeds={base}-{base + N - 1} set={s}"


def parse(text):
    """counts[cell][reference or comparison], splits[cell][reference], means at 29 [level, reference]."""
    counts, splits, then = {}, {}, {}
    key = None
    for line in text.splitlines():
        if line.startswith("CELL "):
            m = re.match(r"CELL world=L(\d+)(\w) .* set=(\w)$", line)
            key = (int(m[1]), m[2], m[3]) if m else None
            counts[key] = {}
        elif line.startswith("READ "):
            key = None
        elif key and (m := re.match(r"(?:Rf ref=)?(\w+) (\d+)/", line)):
            counts[key][m[1]] = int(m[2])
        elif m := re.match(r"PAIR L(\d+)(\w) ref=(\w+) A \S+ more=(\d+) fewer=(\d+) \S+ B \S+ more=(\d+) fewer=(\d+) ", line):
            for s, pair in (("A", (int(m[4]), int(m[5]))), ("B", (int(m[6]), int(m[7])))):
                splits.setdefault((int(m[1]), m[2], s), {})[m[3]] = pair
        elif m := re.match(r"MEANS level=(\d+) ref=(\w+) .* at_29=([\d.,]+)$", line):
            then[int(m[1]), m[2]] = tuple(float(x) for x in m[3].split(","))
    for cell in CELLS:
        where = "L{}{} on set {}".format(*cell)
        for name in REFS + FOURTEEN:
            if name not in counts.get(cell, {}):
                stop(f"seven.txt has no {name} count for {where}")
        for ref in OTHER:
            if ref not in splits.get(cell, {}):
                stop(f"seven.txt has no {ref} split for {where}")
            more, fewer = splits[cell][ref]
            if more - fewer != counts[cell][ref] - counts[cell]["matched"]:
                stop(f"seven.txt: PAIR L{cell[0]}{cell[1]} ref={ref} on set {cell[2]}: {more} less {fewer} is not "
                     f"{counts[cell][ref]} less {counts[cell]['matched']}, the counts in its CELL block")
    for ref, level in READINGS:
        if len(then.get((level, ref), ())) != 8:
            stop(f"seven.txt has no eight means at 29 for level={level} ref={ref}")
    return counts, splits, then


def read_f29(text):
    """{(level, reference): F at 29 as check P printed it}."""
    found = re.findall(r"^CHECK P level=(\d+) ref=(\w+) F_at_29 (\S+)/(\S+) PASS$", text, re.M)
    out = {(int(level), ref): got for level, ref, got, want in found if got == want}
    for ref, level in READINGS:
        if (level, ref) not in out:
            stop(f"checks.txt: check P has no pass for level={level} ref={ref}")
    return out


def expected_cells(counts):
    lines = ["tag-draws-seven"] + [f"CHECK {name} PASS" for name in "PWBAS"]
    for cell in CELLS:
        lines.append(banner(*cell))
        lines += [rules.count_line(f"Rf ref={ref}", counts[cell][ref]) for ref in REFS]
        lines += [rules.count_line(comp, counts[cell][comp]) for comp in FOURTEEN]
    return lines


def count_lines(counts, level, name, kind, reference):
    """The reading of one table of counts. `kind` is ref or comp."""
    a, b = refs.columns(counts, level, name)
    where = f"level={level} {kind}={name}"
    lines = [f"READ {where} reference={reference} size=7 studies={N}"]
    for letter, x, y in zip(LETTERS, a, b):
        lines.append(f"DRAW L{level}{letter} {kind}={name} A {x}/{N} {rules.word(x)} B {y}/{N} {rules.word(y)} difference={x - y}")
    lines.append(f"RULER {where} two_samples={refs.two_samples(a, b):.3f}")
    for s, column in zip(SETS, (a, b)):
        c = rules.column_reading(column)
        lines.append(f"LOCKS {where} set={s} mean={c['mean']:.3f} sd={c['sd']:.3f} min={min(column)} max={max(column)} "
                     f"one_sample={c['one_sample']:.3f}")
    return lines + refs.table_lines(a, b, where, MOVED)


def headline_line(counts, level, name, kind):
    a, b = refs.columns(counts, level, name)
    h = rules.headline(a, b)
    return (f"HEADLINE level={level} {kind}={name} both={h['both']} A_only={h['A']} B_only={h['B']} neither={h['neither']} "
            f"{rules.side(h)} {refs.moves(a, b, MOVED)} mean_difference={sum(refs.differences(a, b)) / 8:+.3f}")


def tally(counts, name, levels=LEVELS):
    words = [rules.word(counts[cell][name]) for cell in CELLS if cell[0] in levels]
    return tuple(words.count(w) for w in (GENEROUS, "holds", "too-strict"))


def words_line(counts, name, kind):
    return "WORDS level=50+75 {}={} too_generous={} holds={} too_strict={} of=32".format(kind, name, *tally(counts, name))


def above(counts, ref):
    """Cells in which the reference finds more than, as many as, and fewer than the matched one."""
    every = [counts[cell][ref] - counts[cell]["matched"] for cell in CELLS]
    return sum(e > 0 for e in every), sum(e == 0 for e in every), sum(e < 0 for e in every)


def crossings(counts):
    """{levels: (names, of, mean over the orders, share with at least as many)} for the fourteen others."""
    by_level = {}
    for level in LEVELS:
        table = {(level, comp): refs.columns(counts, level, comp) for comp in FOURTEEN}
        # The shared rule reads fifteen. Eight noughts never cross.
        table[level, "Rf"] = ((0,) * 8, (0,) * 8)
        by_level[level] = rules.crossings_by_order(table, level)
    out = {}
    for levels in ((50,), (75,), LEVELS):
        names = [f"{comp}@{level}" for level in levels for comp in FOURTEEN if rules.crosses(*refs.columns(counts, level, comp))]
        total = [sum(k) for k in zip(*(by_level[level] for level in levels))]
        if total[0] != len(names):
            stop("the crossings and the first order do not agree")
        out[levels] = names, 14 * len(levels), sum(total) / len(total), sum(k >= total[0] for k in total) / len(total)
    return out


def sizes(counts, then, level, ref):
    """The draw means at 7, those at 29, rho, p and the word."""
    now = tuple((x + y) / 2 for x, y in zip(*refs.columns(counts, level, ref)))
    rho, p = rank_relation(now, then[level, ref])
    return now, then[level, ref], rho, p, relation_word(rho, p)


def f29_word(f):
    return MOVED if float(f) >= rules.LINE / 1000 else "not-shown"


def expected_reading(counts, splits, then, f29, crossed):
    lines = []
    for level in LEVELS:
        lines += count_lines(counts, level, "matched", "ref", "matched")
    lines += [line.replace(" size=29 ", " size=7 ") for line in refs.expected_reading(counts, splits)]
    lines += [headline_line(counts, level, "matched", "ref") for level in LEVELS]
    lines += [words_line(counts, ref, "ref") for ref in REFS]
    lines += ["ABOVE ref={} over=matched above_0={} at_0={} below_0={} of=32".format(ref, *above(counts, ref)) for ref in OTHER]
    for level, comp in itertools.product(LEVELS, FOURTEEN):
        lines += count_lines(counts, level, comp, "comp", "none")
    lines += [headline_line(counts, level, comp, "comp") for level in LEVELS for comp in FOURTEEN]
    lines += [words_line(counts, comp, "comp") for comp in FOURTEEN]
    for levels, (names, of, mean, share) in crossed.items():
        label = "+".join(map(str, levels))
        lines.append(f"CROSS level={label} crossed={len(names)} of={of} by_chance={of / 20:.1f} {' '.join(names) or 'none'}")
        lines.append(f"ORDERS level={label} comps=14 observed={len(names)} mean={mean:.4f} share_at_least={share:.6f} "
                     f"{'more-than-chance' if share <= 0.05 else 'not-more-than-chance'}")
    for ref, level in READINGS:
        a, b = refs.columns(counts, level, ref)
        now, old, rho, p, word = sizes(counts, then, level, ref)
        where = f"level={level} ref={ref}"
        lines.append(f"SIZES {where} F_at_7={rules.num(rules.f_ratio(a, b))} {refs.moves(a, b, MOVED)} "
                     f"F_at_29={f29[level, ref]} {f29_word(f29[level, ref])} line={rules.LINE / 1000:.3f}")
        lines.append(f"MEANS {where} draws=a-h at_7={','.join(f'{x:.1f}' for x in now)} at_29={','.join(f'{x:.1f}' for x in old)}")
        shown = "rho=undefined p=undefined" if rho is None else f"rho={rho:+.4f} p={p:.6f}"
        lines.append(f"RANKS {where} {shown} {word}")
    return lines


def expected_checks(counts, f29):
    """checks.txt, if every check passed on these counts. The published cells were run first."""
    lines = ["tag-draws-seven checks", "CHECK P counts at 29 encounters 96/96 PASS"]
    lines += [f"CHECK P level={level} ref={ref} F_at_29 {f29[level, ref]}/{f29[level, ref]} PASS" for ref, level in READINGS]
    lines.append("CHECK W lists 9184/9184 means 232/232 PASS")
    for cell in list(PUBLISHED) + [c for c in CELLS if c not in PUBLISHED]:
        who = "cue=L{}{} set={}".format(*cell)
        lines.append(f"CHECK S {who} 28/28 PASS")
        if cell in PUBLISHED:
            lines.append(f"CHECK B {who} 15/15 PASS")
        for ref, want in PUBLISHED.get(cell, {}).items():
            if counts[cell][ref] != want:
                stop(f"{who} ref={ref}: {counts[cell][ref]} is not the published {want}")
            lines.append(f"CHECK A {who} ref={ref} Rf {want}/{want} PASS")
    return lines + ["CHECK B 60/60 PASS", "CHECK A 8/8 PASS", "CHECK S 896/896 PASS"]


def expected_recount(counts, splits):
    return ["tag-draws-seven recount"] + refs.expected_recount(counts, splits)[1:]


# ---------------------------------------------------------------- predictions


def generous(counts, level, ref, s):
    """The lock draws that are too generous on one seed set."""
    return [letter for letter in LETTERS if rules.word(counts[level, letter, s][ref]) == GENEROUS]


def predictions(counts, splits, then, crossed):
    """(what, the plan's words, found, verdict). F and the hunt-number and matched cells first."""
    out = []

    def add(what, words, found, ok):
        out.append((what, words, found, VERDICT[ok]))

    label = {"matched": "Matched", "W0": "Clock", "W1": "Hunt number"}
    cols = {(level, ref): refs.columns(counts, level, ref) for ref, level in READINGS}
    for ref, level in READINGS:
        ab = cols[level, ref]
        add(f"{label[ref]}, {level}, F", "does not cross", f"F = {rules.num(rules.f_ratio(*ab))}", not rules.crosses(*ab))
    for ref in ("W1", "matched"):
        high = refs.named(counts, ref, LEVELS, GENEROUS)
        add(f"{label[ref]} cells", "Too generous in 0 of 32.", f"{len(high)} of 32: {'; '.join(high) or 'none'}", not high)
    for s, want in (("A", (0, 0, 2, 5, 0, 0)), ("B", (0, 0, 4, 3, 0, 0))):
        for (ref, level), k in zip(READINGS, want):
            got = generous(counts, level, ref, s)
            add(f"{label[ref]}, {level}, draws too generous on {s}", f"{k} of 8", f"{len(got)} of 8: {', '.join(got) or 'none'}", len(got) == k)
    for ref, level in READINGS:
        want = "split" if ref == "W0" else "mostly not too generous"
        got = plain(rules.side(rules.headline(*cols[level, ref])))
        add(f"{label[ref]}, {level}, headline word", want, got, got == want)
    relation = {(level, ref): sizes(counts, then, level, ref) for ref, level in READINGS}
    for ref, level in READINGS:
        rho = relation[level, ref][2]
        add(f"{label[ref]}, {level}, sign of the rank correlation with 29", "above 0",
            "undefined" if rho is None else f"rho = {rho:+.4f}", None if rho is None else rho > 0)
    low = [f"{NAME[ref]} at {level}, p = {relation[level, ref][3]:.6f}" for ref, level in READINGS
           if relation[level, ref][3] is not None and relation[level, ref][3] <= 0.05 + 1e-12]
    add("Rank correlations, p", "p ≤ .05 in none", f"{len(low)} of 6: {'; '.join(low) or 'none'}", not low)

    diffs = {level: refs.differences(*cols[level, "W0"]) for level in LEVELS}
    for level in LEVELS:
        got = plain(refs.answer(rules.crosses(*cols[level, "W0"]), refs.beyond(diffs[level])))
        add(f"Clock, {level}, answer", f"at {level} **not separated**" if level == 75 else "At 50 **not separated**", got, got == "not separated")
    for level, want in ((50, "below 0 at 50"), (75, "above 0 at 75")):
        mean = sum(diffs[level]) / 8
        add(f"Clock, {level}, sign of the mean of D", want, f"{mean:+.3f}", mean < 0 if level == 50 else mean > 0)
    add("Clock, mean of D against two standard errors", "within two standard errors at both",
        "; ".join(f"{sum(diffs[level]) / 8:+.3f} at {level}, two standard errors are {2 * rules.sd(diffs[level]) / math.sqrt(8):.3f}"
                  for level in LEVELS), not any(refs.beyond(diffs[level]) for level in LEVELS))

    up = above(counts, "W0")[0]
    add("Excess, clock, not in every cell", "**Not** above 0 in all 32 cells", f"above 0 in {up} of 32", up < 32)
    add("Excess, clock, most cells", "but in at least 28", f"above 0 in {up} of 32", up >= 28)
    ex = {(level, ref): refs.excess(splits, level, ref) for ref, level in OTHER_READINGS}
    over = [f"{NAME[ref]} at {level}, F = {rules.num(rules.f_ratio(*ex[level, ref]))}" for ref, level in OTHER_READINGS
            if rules.crosses(*ex[level, ref])]
    add("Excess, F", "Crosses in none of the four readings", f"{len(over)} of 4: {'; '.join(over) or 'none'}", not over)

    names = crossed[LEVELS][0]
    add("The fourteen others, crossings", "5 of the 28 readings cross, and a number from 2 to 9 counts as right.",
        f"{len(names)} of 28", 2 <= len(names) <= 9)
    f_in = [refs.columns(counts, level, "In") for level in LEVELS]
    add("The fourteen others, In", "`In` is over the line at both levels",
        " and ".join(f"F = {rules.num(rules.f_ratio(*ab))} at {level}" for level, ab in zip(LEVELS, f_in)), all(rules.crosses(*ab) for ab in f_in))
    hold = [comp for comp in FOURTEEN if tally(counts, comp)[1] == 32]
    add("The fourteen others, holding", "None of the fourteen holds in all 32 cells.", ", ".join(hold) or "none does", not hold)
    four = {comp: tally(counts, comp)[0] for comp in ("Zb", "Me", "Mp", "Mr")}
    add("The fourteen others, too generous", "`Zb`, `Me`, `Mp` and `Mr` are too generous in all 32",
        ", ".join(f"{comp} {k}" for comp, k in four.items()), set(four.values()) == {32})
    add("The fourteen others, too strict", "`Zs` is too strict in all 32", f"Zs {tally(counts, 'Zs')[2]}", tally(counts, "Zs")[2] == 32)
    return out


def families(counts, splits, then, crossed):
    """(reading, how many of how many are over their line, how many would be by chance)."""
    cols = [refs.columns(counts, level, ref) for ref, level in READINGS]
    ex = [refs.excess(splits, level, ref) for ref, level in OTHER_READINGS]
    names, of = crossed[LEVELS][:2]
    same = [sizes(counts, then, level, ref)[4] for ref, level in READINGS]
    rows = [
        ("F on the counts of Rf", sum(rules.crosses(a, b) for a, b in cols), 6, 0.05),
        ("F on the excess", sum(rules.crosses(a, b) for a, b in ex), 4, 0.05),
        ("F on the fourteen others", len(names), of, 0.05),
        ("F on the counts of Rf, draws c to h", sum(rules.crosses(a[2:], b[2:], rules.LINE_UNSEEN) for a, b in cols), 6, 0.05),
        ("Mean of D on the counts of Rf, beyond two standard errors", sum(refs.beyond(refs.differences(a, b)) for a, b in cols), 6, BEYOND_BY_CHANCE),
        ("Mean of D on the excess, beyond two standard errors", sum(refs.beyond(refs.differences(a, b)) for a, b in ex), 4, BEYOND_BY_CHANCE),
        ("Rank correlation with 29, p ≤ .05", sum(word != "not-shown" for word in same), 6, 0.05),
    ]
    for ref in OTHER:
        small = sum(refs.split_p(*splits[cell][ref]) <= 0.05 for cell in CELLS)
        rows.append((f"Split of the excess, {NAME[ref]}, p ≤ .05", small, 32, 0.05))
    out = []
    for what, k, n, rate in rows:
        chance = f"{n * rate:.1f}"
        if what.startswith("Mean of D"):
            chance += ", if the eight D were independent"  # they share their studies
        elif what.startswith("Split"):
            chance = "at most " + chance  # the exact p is discrete
        out.append((what, f"{k} of {n}", chance))
    return out


# ---------------------------------------------------------------- tables


plain, grid = refs.plain, refs.grid


def sections(counts, splits, then, f29, crossed):
    out = ["# Eight lock draws on two seed sets at 7 encounters: tables", "",
           "Written by `table.py` from `seven.txt`, `checks.txt` and `recount.txt`. Counts are of 2,000 made-up studies.", ""]

    def add(title, head, rows):
        out.extend(grid(title, head, rows))

    add("Seeds", ("Level", "Seed set", "Seeds", "Lock draws", "Published"),
        [(level, s, f"{SEEDS[level, s]:,} to {SEEDS[level, s] + N - 1:,}", "a to h", "a" if s == "A" else "b") for level in LEVELS for s in SETS])
    for ref, level in READINGS:
        add(f"Counts, {NAME[ref]} reference, level {level}", ("Lock draw", "Set A", "Word", "Set B", "Word", "D = A − B"),
            [(letter, x, plain(rules.word(x)), y, plain(rules.word(y)), f"{x - y:+d}")
             for letter, x, y in zip(LETTERS, *refs.columns(counts, level, ref))])
    rows = []
    for ref, level in READINGS:
        h = rules.headline(*refs.columns(counts, level, ref))
        rows.append((NAME[ref], level, h["both"], h["A"], h["B"], h["neither"], plain(rules.side(h))))
    add("Headline", ("Reference", "Level", "Both sets", "A only", "B only", "Neither", "Word"), rows)
    rows = []
    for ref in REFS:
        for levels, name in (((50,), "50"), ((75,), "75"), (LEVELS, "both")):
            rows.append((NAME[ref], name) + tally(counts, ref, levels))
    add("Words of the 32 cells", ("Reference", "Level", "Too generous", "Holds", "Too strict"), rows)
    rows = []
    for ref in ("matched", "W1"):
        for word in (GENEROUS, "too-strict"):
            rows.append((NAME[ref], plain(word), "; ".join(refs.named(counts, ref, LEVELS, word)) or "none"))
    add("The cells outside holds", ("Reference", "Word", "Cells"), rows)
    rows = []
    for word in (GENEROUS, "too-strict"):
        i = (GENEROUS, "holds", "too-strict").index(word)
        rows.append((plain(word), f"{100 * chance_of(word):.2f}%", f"{32 * chance_of(word):.2f}") + tuple(tally(counts, r)[i] for r in REFS))
    rows.append(("either", f"{100 * (1 - chance_of('holds')):.2f}%", f"{32 * (1 - chance_of('holds')):.2f}")
                + tuple(32 - tally(counts, r)[1] for r in REFS))
    add("Words by chance", ("Word", "Chance for one cell at a true 5%", "Expected of 32 cells", "Matched", "Clock", "Hunt-number"), rows)
    rows = []
    for ref, level in READINGS:
        for s, column in zip(SETS, refs.columns(counts, level, ref)):
            c = rules.column_reading(column)
            rows.append((NAME[ref], level, s, f"{c['mean']:.3f}", f"{c['sd']:.3f}", min(column), max(column), f"{c['one_sample']:.3f}"))
    add("Spread over the lock draws", ("Reference", "Level", "Set", "Mean", "SD of the eight", "Min", "Max", "One sample"), rows)

    def seed_row(a, b):
        diff = refs.differences(a, b)
        return (f"{sum(diff) / 8:+.3f}", f"{rules.sd(diff):.3f}", f"{rules.sd(diff) / math.sqrt(8):.3f}",
                "more than two from 0" if refs.beyond(diff) else "within two")

    def lock_row(a, b):
        lock, seed, limit = refs.lock_size(a, b)
        ua, ub = a[2:], b[2:]
        return (rules.num(rules.f_ratio(a, b)), "over" if rules.crosses(a, b) else "not shown", f"{refs.orders_share(a, b):.6f}",
                f"{lock:.3f}", f"{seed:.3f}", rules.num(limit), rules.num(rules.f_ratio(ua, ub)),
                "over" if rules.crosses(ua, ub, rules.LINE_UNSEEN) else "under")

    seed_head = ("Reference", "Level", "Mean of D", "SD of D", "Standard error", "Against 0, in standard errors")
    lock_head = ("Reference", "Level", "F", "Against 3.787", "Share of orders", "Lock spread", "Seed spread left",
                 "Lock over seed at most", "F, draws c to h", "Against 5.050")
    add("Locks reading of the counts", lock_head, [(NAME[ref], level) + lock_row(*refs.columns(counts, level, ref)) for ref, level in READINGS])
    add("Seeds reading of the counts", seed_head + ("Two samples",),
        [(NAME[ref], level) + seed_row(*refs.columns(counts, level, ref)) + (f"{refs.two_samples(*refs.columns(counts, level, ref)):.3f}",)
         for ref, level in READINGS])
    rows = []
    for level in LEVELS:
        a, b = refs.columns(counts, level, "W0")
        whole, lock, seed = refs.gap(a, b)
        over, far = rules.crosses(a, b), refs.beyond(refs.differences(a, b))
        rows.append((level, "crosses" if over else "does not cross", "more than two from 0" if far else "within two",
                     plain(refs.answer(over, far)), f"{a[0]} and {b[1]}", f"{whole:+d}", f"{lock:+.1f}", f"{seed:+.1f}"))
    add("Answer", ("Level", "F", "Mean of D", "Answer", "a on A and b on B", "Gap", "Part with the lock draw", "Part with the seed set"), rows)
    for ref in OTHER:
        rows = []
        for level, letter in itertools.product(LEVELS, LETTERS):
            row = [f"L{level}{letter}"]
            for s in SETS:
                more, fewer = splits[level, letter, s][ref]
                row += [f"{more - fewer:+d}", f"{more} against {fewer}", refs.p_text(refs.split_p(more, fewer))]
            rows.append(row)
        add(f"Excess, {NAME[ref]} reference", ("Cue world", "E on A", "Split", "p", "E on B", "Split", "p"), rows)
    add("Signs of the excess", ("Reference", "Level", "Above 0", "At 0", "Below 0", "p ≤ .05, more found", "p ≤ .05, fewer found"),
        [(NAME[ref], level) + refs.signs(splits, level, ref) for ref, level in OTHER_READINGS])
    add("Locks reading of the excess", lock_head, [(NAME[ref], level) + lock_row(*refs.excess(splits, level, ref)) for ref, level in OTHER_READINGS])
    add("Seeds reading of the excess", seed_head, [(NAME[ref], level) + seed_row(*refs.excess(splits, level, ref)) for ref, level in OTHER_READINGS])
    rows = []
    for ref, level in OTHER_READINGS:
        old = [PUBLISHED[level, letter, s][ref] for letter, s in (("a", "A"), ("b", "B"))]
        sixteen = sum(refs.columns(counts, level, ref), ())
        rows.append((NAME[ref], level) + tuple(f"{k}, {plain(rules.word(k))}" for k in old)
                    + (f"{min(sixteen)} to {max(sixteen)}", f"{tally(counts, ref, (level,))[0]} of 16"))
    add("The two published draws beside the sixteen counts",
        ("Reference", "Level", "T-5734, a on A", "T-5734, b on B", "The sixteen counts here", "Too generous here"), rows)
    add("Families of readings", ("Reading", "Over its line", "By chance"), families(counts, splits, then, crossed))

    rows, means = [], []
    for ref, level in READINGS:
        a, b = refs.columns(counts, level, ref)
        now, old, rho, p, word = sizes(counts, then, level, ref)
        rows.append((NAME[ref], level, rules.num(rules.f_ratio(a, b)), "over" if rules.crosses(a, b) else "not shown", f29[level, ref],
                     "over" if f29_word(f29[level, ref]) == MOVED else "not shown", "undefined" if rho is None else f"{rho:+.4f}", "undefined" if p is None else f"{p:.6f}", plain(word)))
        means += [(NAME[ref], level, size) + tuple(f"{x:.1f}" for x in row) for size, row in ((7, now), (29, old))]
    add("7 encounters beside 29", ("Reference", "Level", "F at 7", "Against 3.787", "F at 29", "Against 3.787", "Rank correlation", "Exact p", "Word"), rows)
    add("Draw means at 7 and at 29", ("Reference", "Level", "Encounters") + tuple(LETTERS), means)

    rows = []
    for comp in FOURTEEN:
        both = [rules.headline(*refs.columns(counts, level, comp))["both"] for level in LEVELS]
        ends = [f"{ENDS[w][comp]}, {plain(rules.word(ENDS[w][comp]))}" for w in ("W0", "W1")]
        rows.append((comp,) + tally(counts, comp) + tuple(f"{k} of 8" for k in both) + tuple(ends))
    add("Words of the fourteen others", ("Comparison", "Too generous", "Holds", "Too strict", "Too generous on both sets at 50", "The same at 75",
                                         "T-5632, W0", "T-5632, W1"), rows)
    rows = []
    for comp in FOURTEEN:
        row = [comp]
        for level in LEVELS:
            a, b = refs.columns(counts, level, comp)
            row += [rules.num(rules.f_ratio(a, b)), "over" if rules.crosses(a, b) else "not shown", f"{refs.orders_share(a, b):.6f}"]
        rows.append(row)
    add("Locks reading of the fourteen others", ("Comparison", "F at 50", "Against 3.787", "Share of orders", "F at 75", "Against 3.787", "Share of orders"), rows)
    add("Crossings of the fourteen others", ("Level", "Crossed", "By chance", "Mean over the orders", "Share of orders with as many", "Which"),
        [(" and ".join(map(str, levels)), f"{len(names)} of {of}", f"{of / 20:.1f}", f"{mean:.4f}", f"{share:.6f}",
          ", ".join(name.replace("@", " at ") for name in names) or "none") for levels, (names, of, mean, share) in crossed.items()])

    judged = predictions(counts, splits, then, crossed)
    add("Predictions", ("Prediction", "The plan's words", "Found", "Verdict"), judged)
    add("Predictions counted", ("Predictions", "Right", "Wrong", "Cannot be told"),
        [(len(judged), *(sum(row[3] == v for row in judged) for v in VERDICT.values()))])
    return "\n".join(out).rstrip() + "\n"


# ---------------------------------------------------------------- commands


def build(texts):
    counts, splits, then = parse(texts["seven.txt"])
    f29 = read_f29(texts["checks.txt"])
    lines = {name: text.splitlines() for name, text in texts.items()}
    # The cells first: a count that is wrong there is named there.
    cells = expected_cells(counts)
    refs.same_lines("seven.txt", lines["seven.txt"][:len(cells)], cells)
    crossed = crossings(counts)
    refs.same_lines("seven.txt", lines["seven.txt"][len(cells):], expected_reading(counts, splits, then, f29, crossed), first=len(cells) + 1)
    refs.same_lines("checks.txt", lines["checks.txt"], expected_checks(counts, f29))
    refs.same_lines("recount.txt", lines["recount.txt"], expected_recount(counts, splits))
    return sections(counts, splits, then, f29, crossed)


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
