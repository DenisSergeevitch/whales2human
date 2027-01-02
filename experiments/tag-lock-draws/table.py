#!/usr/bin/env python3
"""The tables of the eight lock draws, from the committed outputs. It runs no study.

It reads locks.txt, checks.txt, recount.txt and worlds.txt and writes tables.md. Before
it writes, it works out every line of locks.txt again from the counts in the CELL
blocks, by the rules of plan.md: the Wilson words, the DRAW, SEEDS, LOCKS, TWOWAY,
UNSEEN, HEADLINE and CROSS lines, and the ORDERS lines from all 40,320 orders. The
first line that does not follow stops it. So do a missing cell, a count of recount.txt
or checks.txt that is not the count of locks.txt, and a median of worlds.txt that is
not the middle of its 29 positions. Standard library only.

    python3 -I experiments/tag-lock-draws/table.py
    python3 -I experiments/tag-lock-draws/table.py --check     writes nothing

One section is not in the plan: the split of the gap between the two cells of T-5690.
With T = A + B and D = A - B, the gap A[a] - B[b] is (T[a] - T[b]) / 2 + (D[a] + D[b]) / 2.
The first part goes with the lock draw and the second with the seed set.
"""

import itertools
import math
import sys
from operator import mul
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ("Zb", "Zf", "Zs", "Zt", "Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr")
LEVELS = (50, 75)
LETTERS = "abcdefgh"
SEEDS = {(50, "A"): 310000, (50, "B"): 314000, (75, "A"): 318000, (75, "B"): 322000}
N = 2000
LINE = 3787
LINE_UNSEEN = 5050
WORLDS = [f"L{level}{letter}" for level in LEVELS for letter in LETTERS]
PUBLISHED = (("a", "A"), ("b", "B"))
GENEROUS = "too-generous"
# The readings T-5690 marked at the two levels of this task, and the two where its draws had different words.
MARKED = ((50, "In"), (75, "S2"), (75, "S20"), (75, "Mr"))
DISAGREED = ((50, "Ck"), (75, "Ck"))
# The plan's table: which readings cross the line.
PREDICTED_CROSS = {(50, "In"), (75, "In"), (75, "Mr")}


def stop(message):
    raise SystemExit("STOP " + message)


# ---------------------------------------------------------------- the plan's rules


def wilson(k, n, z=1.96):
    p = k / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + (z / (2 * n)) ** 2)
    den = 1 + z * z / n
    return (mid - half) / den, (mid + half) / den


def word(k, n=N, rate=0.05):
    low, high = wilson(k, n)
    return GENEROUS if low > rate else "too-strict" if high < rate else "holds"


def about_mean(values):
    """n Σx² − (Σx)², a whole number."""
    return len(values) * sum(x * x for x in values) - sum(values) ** 2


def sums_and_differences(a, b):
    return about_mean([x + y for x, y in zip(a, b)]), about_mean([x - y for x, y in zip(a, b)])


def f_ratio(a, b):
    sums, diffs = sums_and_differences(a, b)
    return None if diffs == 0 else sums / diffs


def crosses(a, b, line=LINE):
    sums, diffs = sums_and_differences(a, b)
    return sums > 0 and 1000 * sums >= line * diffs


def sd(values):
    n = len(values)
    return math.sqrt(about_mean(values) / (n * (n - 1)))


def headline(a, b):
    out = {"both": 0, "A": 0, "B": 0, "neither": 0}
    for x, y in zip(a, b):
        on_a, on_b = word(x) == GENEROUS, word(y) == GENEROUS
        out["both" if on_a and on_b else "A" if on_a else "B" if on_b else "neither"] += 1
    return out


def side(found):
    if found["both"] >= 5:
        return "mostly-too-generous"
    if found["neither"] >= 5:
        return "mostly-not-too-generous"
    return "split"


def crossings_by_order(counts, level):
    """Comparisons over the line in each order of set B's lock draws. The first order is the true one."""
    orders = list(itertools.permutations(range(len(LETTERS))))
    total = [0] * len(orders)
    for comp in ORDER:
        a, b = counts[level, comp]
        n = len(a)
        # Only Σ A·B changes with the order, so the line is a limit on that sum.
        squares = n * (sum(x * x for x in a) + sum(y * y for y in b))
        base_sums, base_diffs = squares - (sum(a) + sum(b)) ** 2, squares - (sum(a) - sum(b)) ** 2
        for i, order in enumerate(orders):
            cross = 2 * n * sum(map(mul, a, [b[j] for j in order]))
            sums = base_sums + cross
            total[i] += sums > 0 and 1000 * sums >= LINE * (base_diffs - cross)
    return total


def num(value):
    return "undefined" if value is None else f"{value:.3f}"


# ---------------------------------------------------------------- locks.txt


def banner(level, letter, seed_set):
    base = SEEDS[level, seed_set]
    return (
        f"CELL world=L{level}{letter} size=29 gap=none how=- share=- studies={N} sets=200 "
        f"seeds={base}-{base + N - 1}"
    )


def count_line(comp, k):
    low, high = wilson(k, N)
    return f"{comp} {k}/{N} {100 * k / N:6.2f}% Wilson {100 * low:7.4f}-{100 * high:7.4f} {word(k)}"


def read_cells(lines):
    """counts[level, comparison] = (the eight counts on A, the eight on B), from the CELL blocks."""
    counts = {(level, comp): ([], []) for level in LEVELS for comp in ORDER}
    for level in LEVELS:
        for letter in LETTERS:
            for s, seed_set in enumerate("AB"):
                name = f"L{level}{letter} on set {seed_set}"
                head = banner(level, letter, seed_set)
                if lines.count(head) != 1:
                    stop(f"locks.txt: missing cell or repeated cell {name}")
                at = lines.index(head)
                for comp, line in zip(ORDER, lines[at + 2:at + 2 + len(ORDER)]):
                    parts = line.split()
                    if len(parts) < 2 or parts[0] != comp or not parts[1].endswith(f"/{N}"):
                        stop(f"locks.txt: cell {name} has no count for {comp}: {line}")
                    k = int(parts[1].split("/")[0])
                    if line != count_line(comp, k):
                        stop(f"locks.txt: cell {name}, the count and its word do not agree: {line}")
                    counts[level, comp][s].append(k)
    return counts


def expected_lines(counts):
    """Every line of locks.txt but the ORDERS lines, from the counts."""
    lines = ["tag-lock-draws", "CHECK W PASS", "CHECK A PASS"]
    for level in LEVELS:
        for d, letter in enumerate(LETTERS):
            for s, seed_set in enumerate("AB"):
                lines += [banner(level, letter, seed_set), "SCORE buzz"]
                lines += [count_line(comp, counts[level, comp][s][d]) for comp in ORDER]
    tail = []
    for level in LEVELS:
        lines.append(f"READ level={level} size=29 studies={N}")
        crossed = []
        for comp in ORDER:
            a, b = counts[level, comp]
            r = reading(a, b)
            lines.append(f"COMP {comp}")
            for letter, x, y in zip(LETTERS, a, b):
                lines.append(f"DRAW L{level}{letter} A {x}/{N} {word(x)} B {y}/{N} {word(y)} difference={x - y}")
            lines.append(
                f"SEEDS {comp} mean_difference={num(r['mean_difference'])} sd={num(r['sd'])} "
                f"two_samples={num(r['two_samples'])}"
            )
            for seed_set, column in (("A", a), ("B", b)):
                c = column_reading(column)
                lines.append(
                    f"LOCKS {comp} set={seed_set} mean={num(c['mean'])} sd={num(c['sd'])} min={min(column)} "
                    f"max={max(column)} one_sample={num(c['one_sample'])}"
                )
            lines.append(
                f"TWOWAY {comp} F={num(r['F'])} line={LINE / 1000:.3f} "
                f"{'the-locks-move-it' if r['over'] else 'not-shown'} lock_spread={num(r['lock'])} "
                f"seed_spread_left={num(r['seed'])} lock_over_seed_at_most={num(r['limit'])}"
            )
            lines.append(
                f"UNSEEN {comp} draws=c-h F={num(r['F_unseen'])} line={LINE_UNSEEN / 1000:.3f} "
                f"{'over' if r['over_unseen'] else 'under'}"
            )
            found = r["found"]
            tail.append(
                f"HEADLINE level={level} {comp} both={found['both']} A_only={found['A']} B_only={found['B']} "
                f"neither={found['neither']} {side(found)}"
            )
            if r["over"]:
                crossed.append(comp)
        tail.append(f"CROSS level={level} {len(crossed)}/15 {' '.join(crossed) or 'none'}")
    return lines + tail


def column_reading(column):
    mean = sum(column) / len(column)
    p = mean / N
    return {"mean": mean, "sd": sd(column), "one_sample": math.sqrt(N * p * (1 - p))}


def reading(a, b):
    """The plan's numbers for one comparison at one level."""
    sums = [x + y for x, y in zip(a, b)]
    diffs = [x - y for x, y in zip(a, b)]
    p = sum(sums) / (2 * len(a) * N)
    f = f_ratio(a, b)
    return {
        "mean_difference": sum(diffs) / len(diffs),
        "sd": sd(diffs),
        "two_samples": math.sqrt(2 * N * p * (1 - p)),
        "F": f,
        "over": crosses(a, b),
        "lock": math.sqrt(max(0.0, (sd(sums) ** 2 - sd(diffs) ** 2) / 4)),
        "seed": sd(diffs) / math.sqrt(2),
        "limit": None if f is None else math.sqrt(max(0.0, (LINE / 1000 * f - 1) / 2)),
        "F_unseen": f_ratio(a[2:], b[2:]),
        "over_unseen": crosses(a[2:], b[2:], LINE_UNSEEN),
        "found": headline(a, b),
    }


def orders_lines(counts):
    by_level = [crossings_by_order(counts, level) for level in LEVELS]
    out = []
    for label, total in (("50", by_level[0]), ("75", by_level[1]), ("50+75", [x + y for x, y in zip(*by_level)])):
        share = sum(k >= total[0] for k in total) / len(total)
        out.append(
            f"ORDERS level={label} observed={total[0]} mean={sum(total) / len(total):.4f} share_at_least={share:.6f} "
            f"{'more-than-chance' if share <= 0.05 else 'not-more-than-chance'}"
        )
    return out


def compare(name, got, want):
    for i, (x, y) in enumerate(itertools.zip_longest(got, want), start=1):
        if x != y:
            stop(f"{name} line {i} does not follow from the counts: {x!r}, want {y!r}")


def read_locks(text):
    lines = text.splitlines()
    counts = read_cells(lines)
    want = expected_lines(counts)
    compare("locks.txt", lines[:len(want)], want)
    orders = orders_lines(counts)
    compare("locks.txt (ORDERS)", lines[len(want):], orders)
    return counts, orders


# ---------------------------------------------------------------- the other outputs


def fields(line):
    return dict(part.split("=", 1) for part in line.split() if "=" in part)


def read_checks(text, counts):
    """checks.txt has to be the 60 counts of the four published cells, each equal to locks.txt."""
    want = ["tag-lock-draws checks", "CHECK W lists 9184/9184 means 232/232 PASS"]
    for level in LEVELS:
        for letter, seed_set in PUBLISHED:
            for comp in ORDER:
                k = counts[level, comp]["AB".index(seed_set)][LETTERS.index(letter)]
                want.append(f"CHECK A world=L{level}{letter} set={seed_set} {comp} {k}/{k} PASS")
    want.append("CHECK A 60/60 PASS")
    compare("checks.txt", text.splitlines(), want)
    return want


def read_recount(text, counts):
    """The lists of each world, and the Rf count of each cell beside the one of locks.txt."""
    lines = text.splitlines()
    lists = {}
    rf = {}
    for line in lines:
        got = fields(line)
        if line.startswith("LISTS "):
            lists[got["world"]] = got
        elif line.startswith("RF "):
            rf[got["world"], got["set"]] = (line, got)
    for world in WORLDS:
        level, d = int(world[1:3]), LETTERS.index(world[3])
        if world not in lists or lists[world]["same"] != "2296" or lists[world]["differ"] != "0":
            stop(f"recount.txt: the lists of {world} are missing or differ")
        for s, seed_set in enumerate("AB"):
            k = counts[level, "Rf"][s][d]
            base = SEEDS[level, seed_set]
            want = f"RF world={world} set={seed_set} seeds={base}-{base + N - 1} found={k}/{N} run={k} same"
            if (world, seed_set) not in rf:
                stop(f"recount.txt: no Rf count for {world} on set {seed_set}")
            if rf[world, seed_set][0] != want:
                stop(f"recount.txt differs from locks.txt: {rf[world, seed_set][0]!r}, want {want!r}")
    if len(lines) != 2 + len(lists) + len(rf) or len(rf) != 32 or lines[-1] != "recount: 32 of 32 cells the same":
        stop("recount.txt: its last line or its number of lines is not the one expected")
    return lists


def read_worlds(text):
    """The median, smallest and largest position of each world, checked against its 29 positions."""
    lines = text.splitlines()
    out = {}
    for world in WORLDS:
        if lines.count(f"POSITION {world}") != 1:
            stop(f"worlds.txt: no positions for {world}")
        at = lines.index(f"POSITION {world}")
        values = sorted((line.split()[1] for line in lines[at + 1:at + 30]), key=float)
        want = f"SUMMARY {world} n=29 median={values[14]} min={values[0]} max={values[28]}"
        if lines[at + 30] != want:
            stop(f"worlds.txt: {lines[at + 30]!r}, want {want!r}")
        out[world] = (values[14], values[0], values[28])
    return out


# ---------------------------------------------------------------- predictions


def verdict(holds):
    """True, False, or None when the sentence cannot be judged from the outputs."""
    return "cannot be told" if holds is None else "right" if holds else "wrong"


def share_of(both, of=8):
    return f"{both} of {of}"


def predictions(counts, medians):
    """(prediction, the plan's words, the result, verdict), one row per prediction."""
    r = {key: reading(*counts[key]) for key in counts}
    rows = []
    for level in LEVELS:
        for comp in ORDER:
            said = (level, comp) in PREDICTED_CROSS
            got = r[level, comp]
            rows.append((
                f"{comp} crosses the line at {level}", "**yes**" if said else "no",
                f"F = {num(got['F'])}, {'the locks move it' if got['over'] else 'not shown'}",
                verdict(got["over"] == said),
            ))
    crossed = sum(got["over"] for got in r.values())
    rows.append(("how many cross", "between 2 and 8 of the 30 readings in all", f"{crossed} of 30", verdict(2 <= crossed <= 8)))

    ck = r[75, "Ck"]["found"]
    rows.append(("Ck at 75, on both seed sets", "Too generous on both seed sets in **0 of 8** draws", share_of(ck["both"]), verdict(ck["both"] == 0)))
    rows.append(("Ck at 75, on neither", "on neither in at least five", share_of(ck["neither"]), verdict(ck["neither"] >= 5)))
    ck = r[50, "Ck"]["found"]
    rows.append(("Ck at 50, on both seed sets", "Too generous on both in 3 of 8.", share_of(ck["both"]), verdict(ck["both"] == 3)))
    rows.append(("Ck at 50, the word", "\"Split\".", side(ck), verdict(side(ck) == "split")))

    for comp in ("Rf", "Zf", "Zt", "Zs"):
        both = [r[level, comp]["found"]["both"] for level in LEVELS]
        quote = "Zs neither." if comp == "Zs" else "No draw is too generous on both seed sets, at 50 or at 75."
        rows.append((f"{comp}, no draw on both sets", quote, f"{both[0]} of 8 at 50, {both[1]} of 8 at 75", verdict(both == [0, 0])))
    for comp in ("Zb", "Ta", "Tn", "S2", "S20", "In", "Me", "Mp", "Oh", "Mr"):
        both = [r[level, comp]["found"]["both"] for level in LEVELS]
        least = 6 if comp == "In" else 7
        quote = "except In at 50, in at least 6" if comp == "In" else "in at least 7 of 8 draws at both levels"
        rows.append((f"{comp}, too generous on both sets", quote, f"{both[0]} of 8 at 50, {both[1]} of 8 at 75", verdict(both[0] >= least and both[1] >= 7)))
    for comp in ("Ta", "Tn", "S2", "S20"):
        mean = r[75, comp]["mean_difference"]
        rows.append((f"{comp}, set A runs higher at 75", "At 75 the mean of the eight differences is above 0 for Ta, Tn, S2 and S20", f"mean difference {mean:+.3f}", verdict(mean > 0)))
    for world in WORLDS:
        level = int(world[1:3]) / 100
        off = float(medians[world][0]) - level
        rows.append((f"{world} median position", "within 0.05 of the level", f"{medians[world][0]}, {off:+.6f} from {level:.2f}", verdict(abs(off) <= 0.05)))

    others = [got for (_level, comp), got in r.items() if comp != "In"]
    inside = sum(5 <= got["lock"] <= 8 for got in others)
    rows.append(("size of the lock spread", "a lock spread of about 5 to 8 studies for most comparisons", f"{inside} of the 28 readings other than In are between 5 and 8", verdict(inside > 14)))
    left = sum(9 <= got["seed"] <= 15 for got in r.values())
    rows.append(("size of the seed spread", "against a seed spread of 9 to 15", f"the plan does not say which spread; the seed spread left is between 9 and 15 in {left} of 30 readings", verdict(None)))
    most = all(r[level, "In"]["lock"] > max(r[level, c]["lock"] for c in ORDER if c != "In") for level in LEVELS)
    rows.append(("In has more", "and more for In", f"lock spread {num(r[50, 'In']['lock'])} at 50 and {num(r[75, 'In']['lock'])} at 75, the largest at each level" if most else "not the largest", verdict(most)))
    return rows


# The order in which predictions() gives them.
GROUPS = (
    ("crossings of the line", 30), ("how many cross", 1), ("Ck", 4), ("Rf, Zf, Zt, Zs and the other ten", 14),
    ("seed sets at 75", 4), ("median positions", 16), ("sizes", 3),
)


def tally(judged):
    """Verdicts per group of predictions, and for all of them."""
    if sum(n for _name, n in GROUPS) != len(judged):
        stop("the groups of predictions do not add up")
    rows = []
    at = 0
    for name, n in GROUPS + (("all", len(judged)),):
        part = [row[3] for row in (judged if name == "all" else judged[at:at + n])]
        rows.append((name, *(part.count(kind) for kind in ("right", "wrong", "cannot be told")), len(part)))
        at += n
    return rows


# ---------------------------------------------------------------- tables


def table(head, rows):
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    return lines + ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]


def shown(k):
    """Bold: too generous. Italic: too strict. Plain: holds."""
    return {GENEROUS: f"**{k}**", "too-strict": f"*{k}*", "holds": str(k)}[word(k)]


def orders_of(share):
    """The number of orders behind a printed share. Six decimals tell 40,320 orders apart."""
    return round(float(share) * math.factorial(len(LETTERS)))


def counted(names):
    names = list(names)
    return f"{len(names)}: {', '.join(names)}"


def split_gap(a, b):
    """T-5690's gap A[a] − B[b], the part with the lock draw and the part with the seed set."""
    lock = ((a[0] + b[0]) - (a[1] + b[1])) / 2
    seed = ((a[0] - b[0]) + (a[1] - b[1])) / 2
    return a[0] - b[1], lock, seed


def rank_of(sums, d):
    """1 for the smallest sum. Equal sums share the lower rank."""
    return 1 + sum(x < sums[d] for x in sums)


def build(texts):
    counts, orders = read_locks(texts["locks.txt"])
    read_checks(texts["checks.txt"], counts)
    lists = read_recount(texts["recount.txt"], counts)
    medians = read_worlds(texts["worlds.txt"])
    r = {key: reading(*counts[key]) for key in counts}
    parts = []

    def add(title, head, rows):
        parts.append((title, table(head, rows)))

    add("Cells", ["Level", "Seed set", "Seeds", "Lock draws", "Published in T-5690", "New"], [
        (level, s, f"{SEEDS[level, s]:,} to {SEEDS[level, s] + N - 1:,}", "a to h", "ab"["AB".index(s)], 7)
        for level in LEVELS for s in "AB"
    ])
    add("Crossings", ["Level", "Over the line", "Which", "Mean over the 40,320 orders", "Orders with at least as many", "Their share", "Word"], [
        (
            got["level"], f"{got['observed']} of {15 if '+' not in got['level'] else 30}",
            ", ".join(c for c in ORDER if r[int(got["level"]), c]["over"]) if "+" not in got["level"] else "both lists",
            got["mean"], orders_of(got["share_at_least"]), got["share_at_least"], line.split()[-1],
        )
        for line, got in ((line, fields(line)) for line in orders)
    ])
    add("One side of the line or not", ["Level", "Too generous on both sets in 8 of 8", "On both sets in 0 of 8 and on neither in 8 of 8", "Neither of these"], [
        (
            level,
            counted(c for c in ORDER if r[level, c]["found"]["both"] == 8),
            counted(c for c in ORDER if r[level, c]["found"]["neither"] == 8),
            counted(c for c in ORDER if 8 not in (r[level, c]["found"]["both"], r[level, c]["found"]["neither"])),
        )
        for level in LEVELS
    ])
    for level in LEVELS:
        rows = []
        for comp in ORDER:
            for s, seed_set in enumerate("AB"):
                column = counts[level, comp][s]
                c = column_reading(column)
                rows.append((comp, seed_set, *map(shown, column), num(c["mean"]), num(c["sd"]), min(column), max(column), num(c["one_sample"])))
        add(f"Counts at {level}", ["Comparison", "Set", *LETTERS, "Mean", "SD", "Min", "Max", "One sample"], rows)
        add(f"Reading at {level}", [
            "Comparison", "Mean A − B", "SD of A − B", "Two samples", "F", "Plan's word", "Lock spread", "Seed spread left",
            "Lock over seed at most", "F, draws c to h", "Against 5.050", "Both", "A only", "B only", "Neither", "Headline",
        ], [
            (
                comp, num(got["mean_difference"]), num(got["sd"]), num(got["two_samples"]), num(got["F"]),
                "**the locks move it**" if got["over"] else "not shown", num(got["lock"]), num(got["seed"]), num(got["limit"]),
                num(got["F_unseen"]), "over" if got["over_unseen"] else "under",
                got["found"]["both"], got["found"]["A"], got["found"]["B"], got["found"]["neither"], side(got["found"]),
            )
            for comp, got in ((comp, r[level, comp]) for comp in ORDER)
        ])
    add("Each comparison at the two levels", ["Comparison", "At 50", "Six unseen draws, 50", "At 75", "Six unseen draws, 75"], [
        (comp, *(
            cell for level in LEVELS for cell in (
                "**the locks move it**" if r[level, comp]["over"] else f"not shown, at most {num(r[level, comp]['limit'])}",
                "over" if r[level, comp]["over_unseen"] else "under",
            )
        ))
        for comp in ORDER
    ])
    rows = []
    for d, letter in enumerate(LETTERS):
        row = [letter]
        for level in LEVELS:
            a, b = (column[d] for column in counts[level, "Ck"])
            where = next(k for k, v in headline([a], [b]).items() if v)
            row += [f"{a} {word(a)}", f"{b} {word(b)}", {"A": "A only", "B": "B only"}.get(where, where)]
        rows.append(row)
    add("Ck by lock draw", ["Lock draw", "50 on A", "50 on B", "50, too generous on", "75 on A", "75 on B", "75, too generous on"], rows)
    rows = []
    for level, comp in MARKED + DISAGREED:
        a, b = counts[level, comp]
        gap, lock, seed = split_gap(a, b)
        sums = [x + y for x, y in zip(a, b)]
        rows.append((
            level, comp, f"{a[0]} and {b[1]}", f"{gap:+d}", f"{lock:+.1f}", f"{seed:+.1f}",
            f"{rank_of(sums, 0)} of 8", f"{rank_of(sums, 1)} of 8", f"{min(sums)} to {max(sums)}",
        ))
    add("The two draws of T-5690", ["Level", "Comparison", "a on A and b on B", "Gap", "Part with the lock draw", "Part with the seed set", "Rank of a", "Rank of b", "A + B over the eight draws"], rows)
    add("Positions", ["World", "Median", "Minimum", "Maximum"], [(world, *medians[world]) for world in WORLDS])
    add("Recount", ["World", "Lists the same", "Lists that differ", "Hunts locked", "Rf on A, run and recount", "Rf on B, run and recount"], [
        (
            world, lists[world]["same"], lists[world]["differ"], lists[world]["hunts_locked"].replace("/", " of "),
            *(f"{counts[int(world[1:3]), 'Rf'][s][LETTERS.index(world[3])]} and the same" for s in (0, 1)),
        )
        for world in WORLDS
    ])
    judged = predictions(counts, medians)
    add("Verdicts", ["Predictions", "Right", "Wrong", "Cannot be told", "All"], tally(judged))
    add("Predictions", ["Prediction", "The plan's words", "Result", "Verdict"], judged)
    lines = ["# Tables of the eight lock draws", "", "Printed by `table.py` from the committed outputs. Do not edit."]
    for title, body in parts:
        lines += ["", f"## {title}", "", *body]
    return "\n".join(lines) + "\n"


def main(argv, folder=HERE):
    if argv not in ([], ["--check"]):
        raise SystemExit("usage: table.py [--check]")
    text = build({name: (folder / name).read_text() for name in ("locks.txt", "checks.txt", "recount.txt", "worlds.txt")})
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
