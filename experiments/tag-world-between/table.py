#!/usr/bin/env python3
"""Print the tables for the worlds between the clock and locked hunts.

Reads between.txt, checks.txt, worlds.txt and recount.txt. Writes tables.md.
Standard library only. The same bytes on every run.

The Wilson interval is the bench's formula with z = 1.96. test_table.py checks
it against three lines of experiments/tag-bench-runs/output.txt.

    python3 -I experiments/tag-world-between/test_table.py
    python3 -I experiments/tag-world-between/table.py
"""

import math
import re
import sys
from decimal import Decimal
from pathlib import Path

Z = 1.96
RATE = 0.05
N_STUDIES = 2000
ORDER = (
    "Zb", "Zf", "Zs", "Zt", "Ta", "Tn", "S2", "S20",
    "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr",
)
ZERO = ("Zb", "Zf", "Zs", "Zt")
LEVELS = (0, 25, 50, 75, 100)
DRAW_LEVELS = (25, 50, 75)
SIZES = (29, 7)
WORLD_ORDER = (
    "L0a", "L0b", "L25a", "L25b", "L50a", "L50b",
    "L75a", "L75b", "L100a", "L100b",
)
NEW_WORLDS = ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b")
EXPECTED_CELLS = tuple(
    (f"L{level}{draw}", size)
    for level in DRAW_LEVELS
    for draw in ("a", "b")
    for size in (7, 29)
)
# The plan's table, size 29. Words are copied from plan.md, including the spaces.
PLAN = {
    "Zb": {"w50": "too generous", "w75": "too generous", "move": "fall", "first": "0"},
    "Zf": {"w50": "holds", "w75": "holds", "move": "fall", "first": "none"},
    "Zs": {"w50": "too strict", "w75": "too strict", "move": "fall", "first": "none"},
    "Zt": {"w50": "holds", "w75": "too strict", "move": "fall", "first": "none"},
    "Ta": {"w50": "too generous", "w75": "too generous", "move": "rise", "first": "0"},
    "Tn": {"w50": "too generous", "w75": "too generous", "move": "rise", "first": "25"},
    "S2": {"w50": "too generous", "w75": "too generous", "move": "rise", "first": "0"},
    "S20": {"w50": "too generous", "w75": "too generous", "move": "rise", "first": "0"},
    "Ck": {"w50": "holds", "w75": "holds", "move": "fall", "first": "0"},
    "In": {"w50": "too generous", "w75": "too generous", "move": "rise", "first": "25"},
    "Me": {"w50": "too generous", "w75": "too generous", "move": "fall", "first": "0"},
    "Mp": {"w50": "too generous", "w75": "too generous", "move": "rise", "first": "0"},
    "Oh": {"w50": "too generous", "w75": "too generous", "move": "fall", "first": "0"},
    "Rf": {"w50": "holds", "w75": "holds", "move": "fall", "first": "none"},
    "Mr": {"w50": "too generous", "w75": "too generous", "move": "rise", "first": "0"},
}
PLAN_WORD = {
    "too generous": "too-generous",
    "too strict": "too-strict",
    "holds": "holds",
    "fall": "fall",
    "rise": "rise",
    "0": "0",
    "25": "25",
    "none": "none",
}
HEADLINE_FIVE = ("Zf", "Zs", "Zt", "Ck", "Rf")
HEADLINE_PLAN = (
    "At size 29 the comparisons that are not too generous at 50 are Zf, Zs, Zt, Ck and Rf. "
    "The same five are not too generous at 75, with Zt too strict rather than holding. "
    "Every other comparison is too generous at both of those levels."
)
SHARE_PLAN = "The two draws are predicted to share it."
MEDIAN_PLAN = (
    "The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, "
    "is within 0.05 of 0.25, 0.50 and 0.75."
)
MEDIAN_OF = {
    "L25a": Decimal("0.25"), "L25b": Decimal("0.25"),
    "L50a": Decimal("0.50"), "L50b": Decimal("0.50"),
    "L75a": Decimal("0.75"), "L75b": Decimal("0.75"),
}

CELL_RE = re.compile(
    r"^CELL world=(L\d+[ab]) size=(7|29) gap=none how=- share=- "
    r"studies=(\d+) sets=200 seeds=\d+-\d+$"
)
COMP_RE = re.compile(
    r"^([A-Za-z][A-Za-z0-9]*) (\d+)/(\d+)\s+([\d.]+)% Wilson\s+([\d.]+)-\s*([\d.]+) "
    r"(too-generous|too-strict|holds)$"
)
LEVEL_RE = re.compile(
    r"^LEVEL (\d+) word=([a-z-]+)( the draws disagree)? mean=([\d.]+) (.+)$"
)
DRAW_RE = re.compile(
    r"(W0|W1|L\d+[ab]) (\d+)/(\d+) (too-generous|too-strict|holds)"
)
CHECK_RE = re.compile(
    r"^CHECK A world=(W0|W1) size=(7|29) score=(buzz|click) "
    r"([A-Za-z][A-Za-z0-9]*) (?:plan (\d+)/(\d+) rank (\d+)/(\d+)|(\d+)/(\d+)) (PASS|FAIL)$"
)
CHECK_SUM_RE = re.compile(r"^CHECK A (\d+)/(\d+) (PASS|FAIL)$")
SUMMARY_RE = re.compile(
    r"^SUMMARY (L\d+[ab]) n=(\d+) median=([0-9.]+|undefined) "
    r"min=([0-9.]+|undefined) max=([0-9.]+|undefined)$"
)
CHECK_W_RE = re.compile(r"^CHECK W (\d+)/(\d+) (PASS|FAIL)$")
RECOUNT_RE = re.compile(
    r"^(L25a|L25b|L50a|L50b|L75a|L75b) lists same (\d+), differ (\d+); "
    r"hunts locked (\d+) of (\d+) \(([0-9.]+)\); cues placed (\d+); "
    r"positions as printed (\d+) of (\d+); "
    r"median ([0-9.]+) min ([0-9.]+) max ([0-9.]+)$"
)


def fail(message):
    raise SystemExit(message)


def wilson(k, n, z=Z):
    """95% Wilson limits of k successes in n trials. z = 1.96."""
    if n <= 0:
        fail(f"wilson: n must be positive, got {n}")
    p = k / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + (z / (2 * n)) ** 2)
    den = 1 + z * z / n
    return (mid - half) / den, (mid + half) / den


def rate_word(k, n, rate=RATE):
    """The bench's word. Lower limit above `rate` is too-generous."""
    lo, hi = wilson(k, n)
    if lo > rate:
        return "too-generous"
    if hi < rate:
        return "too-strict"
    return "holds"


def wilson_pair(k, n):
    lo, hi = wilson(k, n)
    return f"{100 * lo:.4f}", f"{100 * hi:.4f}"


def combine_level(words):
    """Level word, and whether the draws disagree.

    Too generous if either word is. When the words differ and neither is too
    generous, the level word is `disagree` and the level is not too generous.
    """
    disagree = len(set(words)) > 1
    if any(word == "too-generous" for word in words):
        return "too-generous", disagree
    if disagree:
        return "disagree", True
    return words[0], False


def move_word(means):
    """Rise, fall, or does-not-rise. A flat series does not rise."""
    means = [float(value) for value in means]
    up = all(means[i] <= means[i + 1] for i in range(len(means) - 1))
    down = all(means[i] >= means[i + 1] for i in range(len(means) - 1))
    if up and means[-1] > means[0]:
        return "rise"
    if down and means[-1] < means[0]:
        return "fall"
    return "does-not-rise"


def first_too_generous(words):
    for level, word in zip(LEVELS, words):
        if word == "too-generous":
            return str(level)
    return "none"


def judge(plan_word, observed):
    """right, wrong, or cannot be told.

    `cannot be told` is for a missing decisive value, not for a missing line.
    A missing line fails before this runs.
    """
    if observed is None:
        return "cannot be told"
    if plan_word not in PLAN_WORD:
        fail(f"unknown plan word {plan_word}")
    return "right" if PLAN_WORD[plan_word] == observed else "wrong"


def _check_printed_rate(where, k, n, pct, lo, hi, word):
    if int(n) != N_STUDIES:
        fail(f"{where}: denominator {n}, want {N_STUDIES}")
    got_pct = f"{100.0 * int(k) / N_STUDIES:.2f}"
    if pct != got_pct:
        fail(f"{where}: printed {pct}%, recount {got_pct}%")
    got_lo, got_hi = wilson_pair(int(k), N_STUDIES)
    if (lo, hi) != (got_lo, got_hi):
        fail(f"{where}: printed Wilson {lo}-{hi}, formula {got_lo}-{got_hi}")
    got_word = rate_word(int(k), N_STUDIES)
    if word != got_word:
        fail(f"{where}: printed {word}, formula {got_word} for {k}/{n}")


def parse_cells(text):
    """The twelve new cells. Fails if a cell or a comparison is missing."""
    lines = text.splitlines()
    found = []
    index = {}
    i = 0
    while i < len(lines):
        match = CELL_RE.match(lines[i])
        if not match:
            i += 1
            continue
        world, size_s, studies = match.group(1), match.group(2), match.group(3)
        size = int(size_s)
        if studies != str(N_STUDIES):
            fail(f"missing studies=2000 on {world} size {size}")
        if i + 1 >= len(lines) or lines[i + 1] != "SCORE buzz":
            fail(f"missing SCORE buzz under {world} size {size}")
        comps = {}
        for offset, comp in enumerate(ORDER, start=2):
            if i + offset >= len(lines):
                fail(f"missing comparison {comp} in {world} size {size}")
            parsed = COMP_RE.match(lines[i + offset])
            if not parsed or parsed.group(1) != comp:
                fail(f"missing comparison {comp} in {world} size {size}")
            k = int(parsed.group(2))
            n = int(parsed.group(3))
            where = f"{world} size {size} {comp}"
            _check_printed_rate(
                where, k, n, parsed.group(4), parsed.group(5), parsed.group(6), parsed.group(7)
            )
            comps[comp] = {"k": k, "word": parsed.group(7)}
        key = (world, size)
        if key in index:
            fail(f"repeated cell {world} size {size}")
        index[key] = comps
        found.append(key)
        i += 2 + len(ORDER)
    if tuple(found) != EXPECTED_CELLS:
        missing = [f"{world} size {size}" for world, size in EXPECTED_CELLS if (world, size) not in index]
        fail("missing cell " + ", ".join(missing or [str(found)]))
    return index


def _draws(detail):
    draws = DRAW_RE.findall(detail)
    if not draws:
        fail(f"missing draw on level line: {detail}")
    return [(world, int(k), int(n), word) for world, k, n, word in draws]


def parse_reading(text):
    """The READ block. Fails if a comparison or a level is missing."""
    lines = text.splitlines()
    try:
        start = lines.index("READ size=29")
    except ValueError:
        fail("missing READ size=29")
    reading = {29: {}, 7: {}}
    headlines = {}
    size = None
    comp = None
    seen_levels = []
    for line in lines[start:]:
        if line.startswith("READ size="):
            size = int(line.split("=", 1)[1])
            if size not in reading:
                fail(f"unexpected READ size {size}")
            comp = None
            continue
        if line.startswith("HEADLINE "):
            match = re.match(r"^HEADLINE size=29 at=(50|75) not-too-generous (.+)$", line)
            if not match:
                fail(f"bad headline line: {line}")
            names = [] if match.group(2) == "none" else match.group(2).split()
            headlines[int(match.group(1))] = names
            continue
        if size is None:
            fail(f"line outside READ: {line}")
        if line.startswith("COMP "):
            comp = line.split(" ", 1)[1]
            if comp not in ORDER:
                fail(f"unexpected comparison {comp}")
            if comp in reading[size]:
                fail(f"repeated comparison {comp} size {size}")
            reading[size][comp] = {"levels": {}, "first": None, "move": None}
            seen_levels = []
            continue
        if comp is None:
            fail(f"missing comparison before {line}")
        level_match = LEVEL_RE.match(line)
        if level_match:
            level = int(level_match.group(1))
            if level not in LEVELS:
                fail(f"unexpected level {level} for {comp} size {size}")
            if level in reading[size][comp]["levels"]:
                fail(f"repeated level {level} for {comp} size {size}")
            draws = _draws(level_match.group(5))
            for world, k, n, word in draws:
                _check_printed_rate(
                    f"READ size {size} {comp} level {level} {world}",
                    k, n, f"{100.0 * k / n:.2f}", *wilson_pair(k, n), word,
                )
            reading[size][comp]["levels"][level] = {
                "word": level_match.group(2),
                "disagree": level_match.group(3) is not None,
                "mean": level_match.group(4),
                "draws": draws,
            }
            seen_levels.append(level)
            continue
        first_match = re.match(r"^FIRST (\S+) (\S+)$", line)
        if first_match:
            if first_match.group(1) != comp:
                fail(f"FIRST {first_match.group(1)} under {comp}")
            reading[size][comp]["first"] = first_match.group(2)
            continue
        move_match = re.match(r"^MOVE (\S+) (rise|fall|does-not-rise)$", line)
        if move_match:
            if move_match.group(1) != comp:
                fail(f"MOVE {move_match.group(1)} under {comp}")
            reading[size][comp]["move"] = move_match.group(2)
            continue
        fail(f"bad READ line: {line}")
    for size in SIZES:
        for comp in ORDER:
            if comp not in reading[size]:
                fail(f"missing comparison {comp} in READ size {size}")
            got = [level for level in LEVELS if level in reading[size][comp]["levels"]]
            if tuple(got) != LEVELS:
                missing = [str(level) for level in LEVELS if level not in reading[size][comp]["levels"]]
                fail(f"missing level {', '.join(missing)} for {comp} size {size}")
            if reading[size][comp]["first"] is None:
                fail(f"missing FIRST for {comp} size {size}")
            if reading[size][comp]["move"] is None:
                fail(f"missing MOVE for {comp} size {size}")
    for level in (50, 75):
        if level not in headlines:
            fail(f"missing headline at {level}")
    return reading, headlines


def parse_checks(text):
    """Deciding buzz counts from check A, and the summary line."""
    counts = {}
    lines_ok = 0
    summary = None
    for line in text.splitlines():
        if line.startswith("tag-world-between"):
            continue
        summary_match = CHECK_SUM_RE.match(line)
        if summary_match:
            summary = (int(summary_match.group(1)), int(summary_match.group(2)), summary_match.group(3))
            continue
        match = CHECK_RE.match(line)
        if not match:
            if line.strip():
                fail(f"bad check line: {line}")
            continue
        world, size, score, comp = match.group(1), int(match.group(2)), match.group(3), match.group(4)
        status = match.group(11)
        if status != "PASS":
            fail(f"check did not pass: {line}")
        if match.group(7):
            if comp in ZERO:
                fail(f"{comp} has a rank count: {line}")
            got, want = int(match.group(7)), int(match.group(8))
            if got != want:
                fail(f"check mismatch: {line}")
            deciding = got
        else:
            if comp not in ZERO:
                fail(f"{comp} has no rank count: {line}")
            got, want = int(match.group(9)), int(match.group(10))
            if got != want:
                fail(f"check mismatch: {line}")
            deciding = got
        lines_ok += 1
        if score == "buzz":
            counts[(world, size, comp)] = deciding
    if summary is None:
        fail("missing CHECK A summary")
    matched, total, status = summary
    if lines_ok != 90 or matched != 90 or total != 90 or status != "PASS":
        fail(f"check A is {matched}/{total} {status} on {lines_ok} lines, want 90/90 PASS")
    for world in ("W0", "W1"):
        for size in (7, 29):
            for comp in ORDER:
                if (world, size, comp) not in counts:
                    fail(f"missing check {world} size {size} {comp}")
    return counts, f"{matched} of {total} {status}"


def parse_worlds(text):
    positions = {}
    check_w = None
    for line in text.splitlines():
        summary = SUMMARY_RE.match(line)
        if summary:
            world = summary.group(1)
            if world in positions:
                fail(f"repeated summary {world}")
            median, low, high = summary.group(3), summary.group(4), summary.group(5)
            positions[world] = {
                "n": int(summary.group(2)),
                "median": median,
                "min": low,
                "max": high,
            }
            continue
        check = CHECK_W_RE.match(line)
        if check:
            check_w = (int(check.group(1)), int(check.group(2)), check.group(3))
    if check_w is None:
        fail("missing CHECK W")
    for world in WORLD_ORDER:
        if world not in positions:
            fail(f"missing world {world}")
        if positions[world]["n"] != 29:
            fail(f"{world} has n={positions[world]['n']}, want 29")
    matched, total, status = check_w
    return positions, f"{matched} of {total} {status}"


def parse_recount(text):
    rows = []
    nested = None
    closing = None
    for line in text.splitlines():
        match = RECOUNT_RE.match(line)
        if match:
            rows.append({
                "world": match.group(1),
                "same": int(match.group(2)),
                "differ": int(match.group(3)),
                "locked": int(match.group(4)),
                "hunts": int(match.group(5)),
                "share": match.group(6),
                "cues": int(match.group(7)),
                "positions": int(match.group(8)),
                "position_n": int(match.group(9)),
                "median": match.group(10),
                "min": match.group(11),
                "max": match.group(12),
            })
            continue
        if line.startswith("nested locks:"):
            nested = line.split(":", 1)[1].strip()
        elif line.startswith("recount:"):
            closing = line.split(":", 1)[1].strip()
    got = tuple(row["world"] for row in rows)
    if got != NEW_WORLDS:
        missing = [world for world in NEW_WORLDS if world not in got]
        fail("missing recount world " + ", ".join(missing or list(got)))
    if nested is None:
        fail("missing nested locks line")
    if closing is None:
        fail("missing recount line")
    return rows, nested, closing


def row_from_slots(slots):
    """One comparison from endpoint counts and the two draws.

    `slots` maps 0, 100 and '25a', '25b', '50a', '50b', '75a', '75b' to counts.
    The word is the Wilson word. Callers that already checked a printed word
    pass counts whose word matches that print.
    """
    cells = {}
    for key, k in slots.items():
        cells[key] = {"k": int(k), "word": rate_word(int(k), N_STUDIES)}
    level_word = {}
    disagree = {}
    means = []
    for level in LEVELS:
        if level in (0, 100):
            keys = (level,)
        else:
            keys = (f"{level}a", f"{level}b")
        words = [cells[key]["word"] for key in keys]
        counts = [cells[key]["k"] for key in keys]
        level_word[level], disagree[level] = combine_level(words)
        means.append(sum(counts) / len(counts))
    return {
        "cells": cells,
        "level_word": level_word,
        "disagree": disagree,
        "means": means,
        "first": first_too_generous([level_word[level] for level in LEVELS]),
        "move": move_word(means),
    }


def _endpoint_name(level):
    return "W0" if level == 0 else "W1"


def ladders_from(cells, published):
    """Size -> comparison -> row. Published counts are the deciding buzz counts."""
    built = {}
    for size in SIZES:
        built[size] = {}
        for comp in ORDER:
            slots = {}
            for level in (0, 100):
                world = _endpoint_name(level)
                slots[level] = published[(world, size, comp)]
            for level in DRAW_LEVELS:
                for draw in ("a", "b"):
                    world = f"L{level}{draw}"
                    slots[f"{level}{draw}"] = cells[(world, size)][comp]["k"]
            built[size][comp] = row_from_slots(slots)
    return built


def _expect_draws(level, draws):
    if level == 0:
        return ["W0"]
    if level == 100:
        return ["W1"]
    return [f"L{level}a", f"L{level}b"]


def cross_check(ladders, cells, published, reading, headlines):
    """The printed READ block has to match the counts and this file's reading."""
    for size in SIZES:
        for comp in ORDER:
            row = ladders[size][comp]
            parsed = reading[size][comp]
            for level in LEVELS:
                got = parsed["levels"][level]
                if level in (0, 100):
                    keys = (level,)
                else:
                    keys = (f"{level}a", f"{level}b")
                worlds = _expect_draws(level, got["draws"])
                if [draw[0] for draw in got["draws"]] != worlds:
                    fail(f"READ size {size} {comp} level {level} draws are not {worlds}")
                for key, draw in zip(keys, got["draws"]):
                    world, k, _n, word = draw
                    if row["cells"][key]["k"] != k or row["cells"][key]["word"] != word:
                        fail(
                            f"READ size {size} {comp} level {level} {world} "
                            f"{k} {word} does not match the cell"
                        )
                    if level in (0, 100):
                        source = _endpoint_name(level)
                        if published[(source, size, comp)] != k:
                            fail(f"check {source} size {size} {comp} does not match READ")
                    else:
                        if cells[(world, size)][comp]["k"] != k:
                            fail(f"cell {world} size {size} {comp} does not match READ")
                if got["word"] != row["level_word"][level] or got["disagree"] != row["disagree"][level]:
                    fail(
                        f"READ size {size} {comp} level {level} word {got['word']} "
                        f"does not match {row['level_word'][level]}"
                    )
                mean = f"{row['means'][LEVELS.index(level)]:.1f}"
                if got["mean"] != mean:
                    fail(f"READ size {size} {comp} level {level} mean {got['mean']} != {mean}")
            if parsed["first"] != row["first"]:
                fail(f"READ FIRST {comp} size {size} {parsed['first']} != {row['first']}")
            if parsed["move"] != row["move"]:
                fail(f"READ MOVE {comp} size {size} {parsed['move']} != {row['move']}")
    for level in (50, 75):
        names = [
            comp for comp in ORDER
            if ladders[29][comp]["level_word"][level] != "too-generous"
        ]
        if headlines[level] != names:
            fail(f"headline at {level} is {headlines[level]}, reading {names}")


def _median_decimal(text):
    if text is None or text == "undefined":
        return None
    return Decimal(text)


def judge_median(median_text, world):
    """Right when the median is within 0.05 of the level. Undefined cannot be told."""
    target = MEDIAN_OF[world]
    median = _median_decimal(median_text)
    if median is None:
        return "cannot be told", "undefined"
    gap = abs(median - target)
    if median > target:
        side = "above"
    elif median < target:
        side = "below"
    else:
        side = "on"
    shown = f"{median_text} is {gap:.6f} {side} {target}"
    verdict = "right" if gap <= Decimal("0.05") else "wrong"
    return verdict, shown


def judge_share(ladder):
    """The plan predicted one shared word at 50 and at 75, for every comparison."""
    splits = []
    for level in (50, 75):
        for comp in ORDER:
            row = ladder[comp]
            a = row["cells"][f"{level}a"]
            b = row["cells"][f"{level}b"]
            if a["word"] is None or b["word"] is None:
                return "cannot be told", "a draw has no word"
            if a["word"] != b["word"]:
                splits.append(
                    f"{comp} at {level}: {a['k']}/2000 {a['word']} and {b['k']}/2000 {b['word']}"
                )
    if not splits:
        return "right", "At 50 and at 75, both draws of each comparison have the same word."
    return "wrong", "; ".join(splits)


def judge_headline(ladder):
    """The headline paragraph. Wrong if any of its three sentences is wrong."""
    words = {}
    for level in (50, 75):
        words[level] = {}
        for comp in ORDER:
            word = ladder[comp]["level_word"][level]
            if word is None:
                return "cannot be told", "a level word is missing"
            words[level][comp] = word
    got50 = [comp for comp in ORDER if words[50][comp] != "too-generous"]
    got75 = [comp for comp in ORDER if words[75][comp] != "too-generous"]
    sentence1 = tuple(got50) == HEADLINE_FIVE
    sentence2 = tuple(got75) == HEADLINE_FIVE and words[75]["Zt"] == "too-strict"
    others = [comp for comp in ORDER if comp not in HEADLINE_FIVE]
    sentence3 = all(
        words[50][comp] == "too-generous" and words[75][comp] == "too-generous"
        for comp in others
    )
    detail = (
        f"At 50, not too generous: {', '.join(got50) if got50 else 'none'}. "
        f"At 75, not too generous: {', '.join(got75) if got75 else 'none'}; "
        f"Zt is {words[75]['Zt']}. "
        f"The other comparisons are too generous at both levels: "
        f"{'yes' if sentence3 else 'no'}."
    )
    if sentence1 and sentence2 and sentence3:
        return "right", detail
    return "wrong", detail


def prediction_rows(ladder, medians):
    """One line per prediction. `ladder` is size 29. `medians` maps world to text or None."""
    rows = []
    for comp in ORDER:
        row = ladder[comp]
        plan = PLAN[comp]
        for level, key in ((50, "w50"), (75, "w75")):
            a = row["cells"][f"{level}a"]
            b = row["cells"][f"{level}b"]
            mark = ", the draws disagree" if row["disagree"][level] else ""
            result = (
                f"{row['level_word'][level]}{mark}; "
                f"L{level}a {a['k']}/2000 {a['word']}, L{level}b {b['k']}/2000 {b['word']}"
            )
            rows.append((
                f"{comp} word at {level}",
                plan[key],
                result,
                judge(plan[key], row["level_word"][level]),
            ))
        means = ", ".join(f"{value:.1f}" for value in row["means"])
        rows.append((
            f"{comp} how the counts move",
            plan["move"],
            f"{row['move']} ({means})",
            judge(plan["move"], row["move"]),
        ))
        rows.append((
            f"{comp} first too-generous level",
            plan["first"],
            row["first"],
            judge(plan["first"], row["first"]),
        ))
    verdict, detail = judge_share(ladder)
    rows.append(("the two draws share a word", SHARE_PLAN, detail, verdict))
    for world in NEW_WORLDS:
        verdict, detail = judge_median(medians.get(world), world)
        rows.append((f"{world} median", MEDIAN_PLAN, detail, verdict))
    verdict, detail = judge_headline(ladder)
    rows.append(("headline", HEADLINE_PLAN, detail, verdict))
    return rows


def split_level(ladder, level):
    """Not too generous, too generous in both draws, too generous in one draw."""
    groups = {"not": [], "both": [], "one": []}
    for comp in ORDER:
        row = ladder[comp]
        a = row["cells"][f"{level}a"]
        b = row["cells"][f"{level}b"]
        item = {
            "comp": comp,
            "a": a,
            "b": b,
            "level_word": row["level_word"][level],
            "disagree": row["disagree"][level],
        }
        if item["level_word"] != "too-generous":
            groups["not"].append(item)
        elif a["word"] == "too-generous" and b["word"] == "too-generous":
            groups["both"].append(item)
        elif item["disagree"]:
            groups["one"].append(item)
        else:
            fail(f"{comp} at {level} is too-generous without both draws or a disagreement")
    return groups


def largest_differences(ladder):
    """For each two-draw level, the comparisons with the largest |a - b|."""
    found = []
    for level in DRAW_LEVELS:
        best = []
        best_d = -1
        for comp in ORDER:
            a = ladder[comp]["cells"][f"{level}a"]["k"]
            b = ladder[comp]["cells"][f"{level}b"]["k"]
            gap = abs(a - b)
            if gap > best_d:
                best = [(comp, a, b, gap)]
                best_d = gap
            elif gap == best_d:
                best.append((comp, a, b, gap))
        found.append((level, best))
    return found


def disagreements(ladder):
    rows = []
    for level in DRAW_LEVELS:
        for comp in ORDER:
            row = ladder[comp]
            if row["disagree"][level]:
                a = row["cells"][f"{level}a"]
                b = row["cells"][f"{level}b"]
                rows.append((level, comp, a, b, row["level_word"][level]))
    return rows


def _md(headers, rows):
    head = "| " + " | ".join(headers) + " |"
    bar = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join([head, bar, *body])


def _count(cell):
    return f"{cell['k']}/2000 {cell['word']}"


def _level_label(row, level):
    word = row["level_word"][level]
    if row["disagree"][level] and word != "disagree":
        return f"{word}, the draws disagree"
    return word


def _split_table(items):
    rows = []
    for item in items:
        rows.append((
            item["comp"],
            _count(item["a"]),
            _count(item["b"]),
            item["level_word"],
        ))
    return _md(("Comparison", "Draw a", "Draw b", "Level word"), rows)


def _ladder_table(ladder):
    headers = (
        ["Comparison", "0", "25a", "25b", "50a", "50b", "75a", "75b", "100"]
        + [f"Level {level}" for level in LEVELS]
        + ["First too generous", "Move"]
    )
    rows = []
    for comp in ORDER:
        row = ladder[comp]
        counts = [_count(row["cells"][key]) for key in (0, "25a", "25b", "50a", "50b", "75a", "75b", 100)]
        levels = [_level_label(row, level) for level in LEVELS]
        rows.append([comp, *counts, *levels, row["first"], row["move"]])
    return _md(headers, rows)


def _prediction_table(rows):
    counts = {"right": 0, "wrong": 0, "cannot be told": 0}
    for _name, _plan, _result, verdict in rows:
        if verdict not in counts:
            fail(f"bad verdict {verdict}")
        counts[verdict] += 1
    summary = (
        f"{len(rows)} predictions: {counts['right']} right, "
        f"{counts['wrong']} wrong, {counts['cannot be told']} cannot be told."
    )
    table = _md(("Prediction", "Plan", "Result", "Verdict"), rows)
    return summary, table


def render(assembled):
    """Markdown tables. No clock and no path, so the bytes stay fixed."""
    parts = []
    parts.append(
        "Printed by experiments/tag-world-between/table.py from between.txt, "
        "checks.txt, worlds.txt and recount.txt. Each count is of 2000 studies. "
        "Holds means the Wilson interval at z = 1.96 covers 5%. "
        "Too generous means the lower limit is above 5%. "
        "Too strict means the upper limit is below 5%. "
        "On 2000 studies that is 80 or fewer too strict, 81 through 119 holds, "
        "and 120 or more too generous. "
        "A level with two draws is too generous if either draw is. "
        "The mean of the two draws is used only to judge whether the counts rise."
    )
    parts.append("")
    parts.append("## Positions")
    parts.append("")
    parts.append("Check W: " + assembled["check_w"] + ".")
    parts.append("")
    position_rows = []
    for world in WORLD_ORDER:
        item = assembled["positions"][world]
        position_rows.append((world, item["n"], item["median"], item["min"], item["max"]))
    parts.append(_md(("World", "Listeners", "Median", "Minimum", "Maximum"), position_rows))
    parts.append("")
    parts.append("## Check A")
    parts.append("")
    parts.append(_md(("Check", "Result"), (("A", assembled["check_a"]),)))
    parts.append("")
    for size in SIZES:
        ladder = assembled["ladders"][size]
        parts.append(f"## Size {size}")
        parts.append("")
        parts.append("### Ladder")
        parts.append("")
        parts.append(_ladder_table(ladder))
        parts.append("")
        for level in (50, 75):
            groups = split_level(ladder, level)
            parts.append(f"### Level {level}")
            parts.append("")
            parts.append("Not too generous.")
            parts.append("")
            parts.append(_split_table(groups["not"]))
            parts.append("")
            parts.append("Too generous, both draws.")
            parts.append("")
            parts.append(_split_table(groups["both"]))
            parts.append("")
            parts.append("Too generous, one draw.")
            parts.append("")
            parts.append(_split_table(groups["one"]) if groups["one"] else "None.")
            parts.append("")
        parts.append("### Largest differences between draws")
        parts.append("")
        diff_rows = []
        for level, best in largest_differences(ladder):
            for comp, a, b, gap in best:
                diff_rows.append((level, comp, f"{a}/2000", f"{b}/2000", gap))
        parts.append(_md(("Level", "Comparison", "Draw a", "Draw b", "Difference"), diff_rows))
        parts.append("")
        parts.append("### Levels where the draws disagree")
        parts.append("")
        differ = disagreements(ladder)
        if differ:
            differ_rows = []
            for level, comp, a, b, word in differ:
                differ_rows.append((
                    level, comp, _count(a), _count(b), word,
                ))
            parts.append(_md(
                ("Level", "Comparison", "Draw a", "Draw b", "Level word"),
                differ_rows,
            ))
        else:
            parts.append("None.")
        parts.append("")
    parts.append("## Predictions")
    parts.append("")
    parts.append(
        "Size 29. The plan's words are quoted. "
        "The four cells of each comparison are the word at 50, the word at 75, "
        "how the counts move, and the first too-generous level. "
        'The plan also says: "The two draws are predicted to share it." '
        "That line is judged at 50 and at 75, where the table predicted one word. "
        f'Positions: "{MEDIAN_PLAN}" '
        f'Headline: "{HEADLINE_PLAN}"'
    )
    parts.append("")
    summary, table = _prediction_table(assembled["predictions"])
    parts.append(summary)
    parts.append("")
    parts.append(table)
    parts.append("")
    parts.append("## Recount")
    parts.append("")
    recount_rows = []
    for row in assembled["recount"]:
        recount_rows.append((
            row["world"],
            row["same"],
            row["differ"],
            f"{row['locked']} of {row['hunts']}",
            row["share"],
            row["cues"],
            f"{row['positions']} of {row['position_n']}",
            row["median"],
            row["min"],
            row["max"],
        ))
    parts.append(_md(
        (
            "World", "Lists same", "Differ", "Hunts locked", "Lock share",
            "Cues placed", "Positions", "Median", "Minimum", "Maximum",
        ),
        recount_rows,
    ))
    parts.append("")
    parts.append(f"Nested locks: {assembled['nested']}. Recount: {assembled['closing']}.")
    parts.append("")
    return "\n".join(parts)


def load_dir(directory):
    directory = Path(directory)
    between_text = (directory / "between.txt").read_text()
    checks_text = (directory / "checks.txt").read_text()
    worlds_text = (directory / "worlds.txt").read_text()
    recount_text = (directory / "recount.txt").read_text()
    if "CHECK A PASS" not in between_text.splitlines():
        fail("between.txt has no CHECK A PASS")
    cells = parse_cells(between_text)
    reading, headlines = parse_reading(between_text)
    published, check_a = parse_checks(checks_text)
    positions, check_w = parse_worlds(worlds_text)
    recount, nested, closing = parse_recount(recount_text)
    for row in recount:
        printed = positions[row["world"]]
        if (row["median"], row["min"], row["max"]) != (printed["median"], printed["min"], printed["max"]):
            fail(f"recount position for {row['world']} does not match worlds.txt")
    built = ladders_from(cells, published)
    cross_check(built, cells, published, reading, headlines)
    medians = {world: positions[world]["median"] for world in NEW_WORLDS}
    return {
        "positions": positions,
        "check_w": check_w,
        "check_a": check_a,
        "ladders": built,
        "predictions": prediction_rows(built[29], medians),
        "recount": recount,
        "nested": nested,
        "closing": closing,
    }


def main():
    here = Path(__file__).resolve().parent
    text = render(load_dir(here))
    (here / "tables.md").write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
