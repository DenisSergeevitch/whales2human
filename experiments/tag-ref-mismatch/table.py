#!/usr/bin/env python3
"""Print the tables for a reference placed in another world from the cues.

Reads mismatch.txt, checks.txt, recount.txt and paired.txt. Writes tables.md.
Standard library only. The same bytes on every run.

The Wilson interval is the bench's formula with z = 1.96. test_table.py checks
it against three lines of experiments/tag-bench-runs/output.txt.

    python3 -I experiments/tag-ref-mismatch/test_table.py
    python3 -I experiments/tag-ref-mismatch/table.py
    python3 -I experiments/tag-ref-mismatch/table.py --check
"""

import math
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

Z = 1.96
RATE = 0.05
N_STUDIES = 2000
GROUPS = ("clock", "hunt", "other")
SIZES = (29, 7)
GROUP_LEVELS = {
    "clock": (25, 50, 75, 100),
    "hunt": (0, 25, 50, 75),
    "other": (25, 50, 75),
}
# Low distance from the reference first. Other locks have no level distance.
DISTANCE_ORDER = {
    "clock": (25, 50, 75, 100),
    "hunt": (75, 50, 25, 0),
}
CLOCK_CUES = ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "W1")
HUNT_CUES = ("W0", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b")
OTHER_CUES = ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b")
OTHER_REF = {
    "L25a": "L25b", "L25b": "L25a",
    "L50a": "L50b", "L50b": "L50a",
    "L75a": "L75b", "L75b": "L75a",
}
WORLDS = ("W0", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "W1")
FILE_GROUP = {"clock": "clock", "hunt": "hunt-number", "other": "other-locks"}
PARSE_GROUP = {"clock": "clock", "hunt-number": "hunt", "other-locks": "other"}
MATCHED_WORLDS = ("W0", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "W1")

# Exact wording from plan.md. test_table.py checks each one is in the plan.
Q_CLOCK_25 = "At cue level 25, `Rf` holds."
Q_CLOCK_50 = "At 50, `Rf` holds."
Q_CLOCK_75 = "At 75, `Rf` holds."
Q_CLOCK_100 = "At 100, cue world W1, `Rf` holds."
Q_CLOCK_MOVE = "The count does not rise with the distance from W0."
Q_FIRST = "The first too-generous level is none."
Q_HUNT_0 = "At cue level 0, cue world W0, `Rf` holds."
Q_HUNT_25 = "At 25, `Rf` holds."
Q_HUNT_50 = "At 50, `Rf` holds."
Q_HUNT_75 = "At 75, `Rf` holds."
Q_HUNT_MOVE = "The count does not rise with the distance from W1."
Q_OTHER_25 = "At 25, `Rf` holds."
Q_OTHER_50 = "At 50, `Rf` holds."
Q_OTHER_75 = "At 75, `Rf` holds."
Q_OTHER_MOVE = "There is no level distance to rise along."
Q_CLOCK7_HOLDS = "`Rf` holds at 25, 50, 75 and 100"
Q_CLOCK7_MOVE = "the count does not rise with distance from W0"
Q_HUNT7_HOLDS = "`Rf` holds at 0, 25, 50 and 75"
Q_HUNT7_MOVE = "the count does not rise with distance from W1"
Q_OTHER7 = "`Rf` holds at 25, 50 and 75"
Q_DRAWS = (
    "The two draws of a level are predicted to share the word, "
    "so the level is not marked as disagreeing."
)
Q_ALL = "At 50 and at 75, all three references hold,"
Q_ALL_SIZES = "at size 29 and at size 7"
Q_HEADLINE = (
    "The headline answer is that `Rf` is not too generous at size 29, "
    "clock reference, levels 50 and 75."
)
Q_SIGN = (
    "On the exposure-false `SCORE` lines, the line of W1 minus the line of W0 "
    "is positive. W1 sits above W0."
)
QUOTES = (
    Q_CLOCK_25, Q_CLOCK_50, Q_CLOCK_75, Q_CLOCK_100, Q_CLOCK_MOVE, Q_FIRST,
    Q_HUNT_0, Q_HUNT_25, Q_HUNT_50, Q_HUNT_75, Q_HUNT_MOVE,
    Q_OTHER_25, Q_OTHER_50, Q_OTHER_75, Q_OTHER_MOVE,
    Q_CLOCK7_HOLDS, Q_CLOCK7_MOVE, Q_HUNT7_HOLDS, Q_HUNT7_MOVE, Q_OTHER7,
    Q_DRAWS, Q_ALL, Q_ALL_SIZES, Q_HEADLINE, Q_SIGN,
)

CELL_RE = re.compile(
    r"^CELL group=(clock|hunt|other) cue=(\S+) ref=(\S+) size=(7|29) "
    r"gap=none how=- share=- studies=2000 sets=200 seeds=\d+-\d+$"
)
COMP_RE = re.compile(
    r"^([A-Za-z][A-Za-z0-9]*) (\d+)/(\d+)\s+([\d.]+)% Wilson\s+([\d.]+)-\s*([\d.]+) "
    r"(too-generous|too-strict|holds)$"
)
SCORE_RE = re.compile(
    r"^SCORE world=(W0|W1|L\d+[ab]) exposure=(yes|no) n=(\d+) "
    r"mean=([+-][0-9.]+) min=([+-][0-9.]+) max=([+-][0-9.]+)$"
)
LEVEL_RE = re.compile(
    r"^LEVEL (\d+) word=([a-z-]+)( the draws disagree)? matched=([a-z-]+) "
    r"(.+) \| matched (.+)$"
)
DRAW_RE = re.compile(
    r"(W0|W1|L\d+[ab]) (\d+)/(\d+) (too-generous|too-strict|holds)"
)
READ_RE = re.compile(r"^READ group=(clock|hunt|other) size=(7|29)$")
FIRST_RE = re.compile(r"^FIRST group=(clock|hunt|other) size=(7|29) (\d+|none)$")
MOVE_RE = re.compile(
    r"^MOVE group=(clock|hunt|other) size=(7|29) "
    r"(rise|fall|does-not-rise|same-level)$"
)
HEAD_RE = re.compile(
    r"^HEADLINE size=29 group=(clock|hunt|other) at=(50|75) "
    r"word=([a-z-]+) too-generous=(yes|no)$"
)
SPREAD_RE = re.compile(
    r"^SPREAD world=(\S+) listeners=(\d+) mean_of_means=([+-][0-9.]+) "
    r"mean_sd_across_strangers=([0-9.]+) smallest_sd=([0-9.]+) largest_sd=([0-9.]+)$"
)
NEW_RE = re.compile(
    r"^NEW group=(clock|hunt-number|other-locks) cue=(\S+) ref=(\S+) "
    r"size=(7|29) found=(\d+)/2000 run=(\d+) same$"
)
NEW_ANY_RE = re.compile(r"^NEW group=\S+ cue=\S+ ref=\S+ size=\d+ found=\d+/2000")
MATCHED_RE = re.compile(
    r"^MATCHED cue=(\S+) ref=(\S+) size=(7|29) found=(\d+)/2000$"
)
PAIR_RE = re.compile(
    r"^PAIR group=(clock|hunt-number|other-locks) cue=(\S+) ref=(\S+) size=(7|29) "
    r"matched=(\d+)/2000 other=(\d+)/2000 both=(\d+) more=(\d+) fewer=(\d+) "
    r"p=([0-9.]+)( marked-at-\.05/40| marked-at-\.05)?$"
)
CHECK_A_SUM = re.compile(r"^CHECK A (\d+)/(\d+) (PASS|FAIL)$")
CHECK_C_SUM = re.compile(r"^CHECK C (\d+) (PASS|FAIL)$")


def fail(message):
    raise SystemExit(message)


def expected_cells():
    cells = []
    for cue in CLOCK_CUES:
        for size in (7, 29):
            cells.append(("clock", cue, "W0", size))
    for cue in HUNT_CUES:
        for size in (7, 29):
            cells.append(("hunt", cue, "W1", size))
    for cue in OTHER_CUES:
        cells.append(("other", cue, OTHER_REF[cue], 7))
        cells.append(("other", cue, OTHER_REF[cue], 29))
    return tuple(cells)


def ref_of(group, cue):
    if group == "clock":
        return "W0"
    if group == "hunt":
        return "W1"
    return OTHER_REF[cue]


def worlds_at(level):
    if level == 0:
        return ("W0",)
    if level == 100:
        return ("W1",)
    return (f"L{level}a", f"L{level}b")


def wilson(k, n, z=Z):
    """95% Wilson limits of k successes in n trials. z = 1.96."""
    if n <= 0:
        fail(f"wilson: n must be positive, got {n}")
    p = k / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + (z / (2 * n)) ** 2)
    den = 1 + z * z / n
    return (mid - half) / den, (mid + half) / den


def wilson_pair(k, n):
    lo, hi = wilson(k, n)
    return f"{100 * lo:.4f}", f"{100 * hi:.4f}"


def rate_word(k, n, rate=RATE):
    """The bench's word. Lower limit above `rate` is too-generous."""
    lo, hi = wilson(k, n)
    if lo > rate:
        return "too-generous"
    if hi < rate:
        return "too-strict"
    return "holds"


def combine_level(words):
    """Too generous if either draw is. `disagree` when the words differ and neither is."""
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


def first_too_generous(group, level_words):
    """Walk the group's levels in numeric order, not in distance order."""
    for level in GROUP_LEVELS[group]:
        if level_words[level] == "too-generous":
            return str(level)
    return "none"


def judge(want, got):
    """right, wrong, or cannot be told.

    `cannot be told` is a missing decisive value. A missing line fails before this.
    """
    if got is None:
        return "cannot be told"
    return "right" if want == got else "wrong"


def _check_printed_rate(where, k, n, pct, lo, hi, word):
    if int(n) != N_STUDIES:
        fail(f"{where}: denominator {n}, want {N_STUDIES}")
    got_pct = f"{100.0 * int(k) / N_STUDIES:.2f}"
    if pct != got_pct:
        fail(f"{where}: printed {pct}%, recount {got_pct}% of count {k}")
    got_lo, got_hi = wilson_pair(int(k), N_STUDIES)
    if (lo, hi) != (got_lo, got_hi):
        fail(f"{where}: printed Wilson {lo}-{hi}, formula {got_lo}-{got_hi} for count {k}")
    got_word = rate_word(int(k), N_STUDIES)
    if word != got_word:
        fail(f"{where}: printed word {word}, formula {got_word} for count {k}/{n}")


def _draws(detail, where):
    found = DRAW_RE.findall(detail)
    if not found:
        fail(f"missing draw on {where}: {detail}")
    return [
        {"world": world, "k": int(k), "n": int(n), "word": word}
        for world, k, n, word in found
    ]


def parse_cells(text):
    """The 40 new cells, Rf only. Fails if a cell or its Rf line is missing."""
    lines = text.splitlines()
    found = {}
    i = 0
    while i < len(lines):
        match = CELL_RE.match(lines[i])
        if not match:
            i += 1
            continue
        group, cue, ref, size = match.group(1), match.group(2), match.group(3), int(match.group(4))
        key = (group, cue, ref, size)
        if key in found:
            fail(f"repeated cell {group} {cue} ref {ref} size {size}")
        block = []
        j = i + 1
        while j < len(lines) and not lines[j].startswith("CELL ") and not lines[j].startswith("READ "):
            block.append(lines[j])
            j += 1
        rf_lines = [line for line in block if line.startswith("Rf ")]
        if len(rf_lines) != 1:
            fail(f"missing Rf in cell {group} {cue} ref {ref} size {size}")
        parsed = COMP_RE.match(rf_lines[0])
        if not parsed or parsed.group(1) != "Rf":
            fail(f"bad Rf line in cell {group} {cue} size {size}: {rf_lines[0]}")
        k, n = int(parsed.group(2)), int(parsed.group(3))
        where = f"cell {group} {cue} size {size} Rf"
        _check_printed_rate(
            where, k, n, parsed.group(4), parsed.group(5), parsed.group(6), parsed.group(7)
        )
        found[key] = {"k": k, "word": parsed.group(7)}
        i = j
    wanted = expected_cells()
    missing = [key for key in wanted if key not in found]
    if missing:
        group, cue, ref, size = missing[0]
        fail(f"missing cell {group} {cue} ref {ref} size {size}")
    extra = [key for key in found if key not in set(wanted)]
    if extra:
        group, cue, ref, size = extra[0]
        fail(f"unexpected cell {group} {cue} ref {ref} size {size}")
    return found


def parse_scores(text):
    """Eight worlds, both exposure settings. The sign uses exposure no."""
    found = {}
    for line in text.splitlines():
        match = SCORE_RE.match(line)
        if not match:
            continue
        world, exposure, n = match.group(1), match.group(2), int(match.group(3))
        if n != 29:
            fail(f"SCORE {world} exposure {exposure} has n={n}, want 29")
        key = (world, exposure)
        if key in found:
            fail(f"repeated SCORE {world} exposure {exposure}")
        found[key] = {
            "mean": Decimal(match.group(4)),
            "min": Decimal(match.group(5)),
            "max": Decimal(match.group(6)),
        }
    for world in WORLDS:
        for exposure in ("no", "yes"):
            if (world, exposure) not in found:
                fail(f"missing SCORE {world} exposure {exposure}")
    return found


def parse_reading(text):
    """LEVEL, FIRST, MOVE and HEADLINE lines. A missing one fails later, against the cells."""
    reading = {}
    headlines = {}
    current = None
    for line in text.splitlines():
        if not line:
            continue
        read = READ_RE.match(line)
        if read:
            current = (read.group(1), int(read.group(2)))
            if current in reading:
                fail(f"repeated READ {current[0]} size {current[1]}")
            reading[current] = {"levels": {}, "first": None, "move": None}
            continue
        head = HEAD_RE.match(line)
        if head:
            key = (head.group(1), int(head.group(2)))
            if key in headlines:
                fail(f"repeated headline {key[0]} at {key[1]}")
            headlines[key] = {"word": head.group(3), "flag": head.group(4)}
            continue
        if line.startswith("HEADLINE "):
            fail(f"bad headline line: {line}")
        if line.startswith("READ "):
            fail(f"bad READ line: {line}")
        if current is None:
            if line.startswith(("LEVEL ", "FIRST ", "MOVE ")):
                fail(f"line outside READ: {line}")
            continue
        group, size = current
        level_match = LEVEL_RE.match(line)
        if level_match:
            level = int(level_match.group(1))
            if level not in GROUP_LEVELS[group]:
                fail(f"unexpected LEVEL {level} for {group} size {size}")
            if level in reading[current]["levels"]:
                fail(f"repeated LEVEL {level} for {group} size {size}")
            where = f"LEVEL {group} size {size} level {level}"
            reading[current]["levels"][level] = {
                "word": level_match.group(2),
                "disagree": level_match.group(3) is not None,
                "matched_word": level_match.group(4),
                "draws": _draws(level_match.group(5), where),
                "matched_draws": _draws(level_match.group(6), where + " matched"),
            }
            continue
        if line.startswith("LEVEL "):
            fail(f"bad LEVEL line: {line}")
        first = FIRST_RE.match(line)
        if first:
            key = (first.group(1), int(first.group(2)))
            if key != current:
                fail(f"FIRST {first.group(1)} size {first.group(2)} under {group} size {size}")
            reading[current]["first"] = first.group(3)
            continue
        move = MOVE_RE.match(line)
        if move:
            key = (move.group(1), int(move.group(2)))
            if key != current:
                fail(f"MOVE {move.group(1)} size {move.group(2)} under {group} size {size}")
            reading[current]["move"] = move.group(3)
            continue
        if line.startswith(("FIRST ", "MOVE ")):
            fail(f"bad READ line: {line}")
    for size in SIZES:
        for group in GROUPS:
            key = (group, size)
            if key not in reading:
                fail(f"missing READ {group} size {size}")
            got = reading[key]
            for level in GROUP_LEVELS[group]:
                if level not in got["levels"]:
                    fail(f"missing LEVEL {level} for {group} size {size}")
            if got["first"] is None:
                fail(f"missing FIRST for {group} size {size}")
            if got["move"] is None:
                fail(f"missing MOVE for {group} size {size}")
    for group in GROUPS:
        for level in (50, 75):
            if (group, level) not in headlines:
                fail(f"missing headline {group} at {level}")
    return reading, headlines


def parse_spread(text):
    found = {}
    for line in text.splitlines():
        match = SPREAD_RE.match(line)
        if not match:
            continue
        world = match.group(1)
        if world in found:
            fail(f"repeated SPREAD {world}")
        if int(match.group(2)) != 29:
            fail(f"SPREAD {world} has listeners={match.group(2)}, want 29")
        found[world] = {
            "mean": Decimal(match.group(3)),
            "sd": Decimal(match.group(4)),
            "small": Decimal(match.group(5)),
            "large": Decimal(match.group(6)),
        }
    for world in WORLDS:
        if world not in found:
            fail(f"missing SPREAD {world}")
    return found


def parse_recount(text):
    """New cells and the 16 published matched counts. A line that is not `same` stops."""
    new = {}
    matched = {}
    closing = None
    for line in text.splitlines():
        if line.startswith("NEW ") and not NEW_RE.match(line):
            if NEW_ANY_RE.match(line):
                fail(f"recount is not the same: {line}")
            fail(f"bad recount line: {line}")
        got = NEW_RE.match(line)
        if got:
            group = PARSE_GROUP[got.group(1)]
            cue, ref, size = got.group(2), got.group(3), int(got.group(4))
            key = (group, cue, ref, size)
            if key in new:
                fail(f"repeated recount cell {group} {cue} size {size}")
            found, run = int(got.group(5)), int(got.group(6))
            if found != run:
                fail(f"recount found {found} does not match run {run} for {cue} size {size}")
            new[key] = found
            continue
        got = MATCHED_RE.match(line)
        if got:
            cue, ref, size = got.group(1), got.group(2), int(got.group(3))
            if cue != ref:
                fail(f"matched recount cue {cue} ref {ref}")
            key = (cue, size)
            if key in matched:
                fail(f"repeated matched recount {cue} size {size}")
            matched[key] = int(got.group(4))
            continue
        if line.startswith("recount:"):
            closing = line
    if closing != "recount: 40 of 40 cells the same":
        fail(f"missing recount line, got {closing}")
    for key in expected_cells():
        if key not in new:
            group, cue, ref, size = key
            fail(f"missing recount cell {group} {cue} ref {ref} size {size}")
    for world in MATCHED_WORLDS:
        for size in (7, 29):
            if (world, size) not in matched:
                fail(f"missing matched recount {world} size {size}")
    return new, matched


def _mark_name(raw):
    if raw == " marked-at-.05/40":
        return "marked-at-.05/40"
    if raw == " marked-at-.05":
        return "marked-at-.05"
    return "no mark"


def parse_paired(text):
    found = {}
    summary = None
    for line in text.splitlines():
        match = PAIR_RE.match(line)
        if match:
            group = PARSE_GROUP[match.group(1)]
            cue, ref, size = match.group(2), match.group(3), int(match.group(4))
            key = (group, cue, ref, size)
            if key in found:
                fail(f"repeated paired cell {group} {cue} size {size}")
            found[key] = {
                "matched": int(match.group(5)),
                "other": int(match.group(6)),
                "both": int(match.group(7)),
                "more": int(match.group(8)),
                "fewer": int(match.group(9)),
                "p": match.group(10),
                "mark": _mark_name(match.group(11)),
            }
            continue
        if line.startswith("SUMMARY "):
            summary = line
    # The summary is checked against the marks below. A missing line stops here.
    if summary is None:
        fail("missing paired summary")
    for key in expected_cells():
        if key not in found:
            group, cue, ref, size = key
            fail(f"missing paired cell {group} {cue} ref {ref} size {size}")
    marked = sum(1 for row in found.values() if row["mark"] != "no mark")
    strict = sum(1 for row in found.values() if row["mark"] == "marked-at-.05/40")
    if summary != f"SUMMARY cells=40 marked-at-.05={marked} of-which-at-.05/40={strict}":
        fail(f"paired summary does not match the marks: {summary}")
    return found


def parse_checks(text):
    """One summary line each. A FAIL line stops. The detail lines are counted."""
    a_sum = None
    c_sum = None
    a_lines = 0
    c_pass = 0
    for line in text.splitlines():
        if "FAIL" in line:
            fail(f"check failed: {line}")
        if line.startswith("CHECK A world="):
            if not line.endswith(" PASS"):
                fail(f"bad check line: {line}")
            a_lines += 1
            continue
        got = CHECK_A_SUM.match(line)
        if got:
            a_sum = (int(got.group(1)), int(got.group(2)), got.group(3))
            continue
        if line.startswith("CHECK C group="):
            if line.endswith(" PASS"):
                c_pass += 1
            elif line.endswith(" allowed"):
                pass
            else:
                fail(f"bad check line: {line}")
            continue
        got = CHECK_C_SUM.match(line)
        if got:
            c_sum = (int(got.group(1)), got.group(2))
    if a_sum != (90, 90, "PASS") or a_lines != 90:
        fail(f"check A is {a_sum} on {a_lines} lines, want 90 of 90 PASS")
    if c_sum != (588, "PASS") or c_pass != 588:
        fail(f"check C is {c_sum} on {c_pass} PASS lines, want 588 PASS")
    return "90 of 90 PASS", "588 PASS"


def _bind(cells, matched_counts):
    """Group readings from the cell counts, by the plan's rule."""
    out = {}
    for size in SIZES:
        for group in GROUPS:
            counts = {}
            matched = {}
            for level in GROUP_LEVELS[group]:
                for world in worlds_at(level):
                    cell = cells[(group, world, ref_of(group, world), size)]
                    counts[world] = cell["k"]
                    matched[world] = matched_counts[(world, size)]
            out[(group, size)] = group_reading(group, counts, matched)
    return out


def group_reading(group, counts, matched):
    """Level words, the first too-generous level, and the move, from counts.

    `counts` and `matched` map a cue world to a count of 2,000.
    Callers that already checked a printed word pass counts whose word matches.
    """
    levels = {}
    words = {}
    for level in GROUP_LEVELS[group]:
        worlds = worlds_at(level)
        draws = []
        matched_draws = []
        for world in worlds:
            k = int(counts[world])
            mk = int(matched[world])
            draws.append({"world": world, "k": k, "word": rate_word(k, N_STUDIES)})
            matched_draws.append({"world": world, "k": mk, "word": rate_word(mk, N_STUDIES)})
        word, disagree = combine_level([item["word"] for item in draws])
        matched_word, matched_disagree = combine_level([item["word"] for item in matched_draws])
        mean = sum(item["k"] for item in draws) / len(draws)
        levels[level] = {
            "word": word,
            "disagree": disagree,
            "matched_word": matched_word,
            "matched_disagree": matched_disagree,
            "draws": draws,
            "matched_draws": matched_draws,
            "mean": mean,
        }
        words[level] = word
    if group == "other":
        move = "same-level"
        series = None
    else:
        series = [levels[level]["mean"] for level in DISTANCE_ORDER[group]]
        move = move_word(series)
    return {
        "levels": levels,
        "first": first_too_generous(group, words),
        "move": move,
        "series": series,
    }


def _same_draws(where, printed, computed):
    if [item["world"] for item in printed] != [item["world"] for item in computed]:
        fail(f"{where} draws do not match")
    for got, want in zip(printed, computed):
        if got["k"] != want["k"]:
            fail(
                f"LEVEL count {got['k']} for {where} {got['world']} "
                f"does not match the cell count {want['k']}"
            )
        if got["word"] != want["word"]:
            fail(
                f"LEVEL draw word {got['word']} does not match {want['word']} "
                f"for count {got['k']}"
            )


def check_reading(parsed, headlines, built):
    """A LEVEL, FIRST, MOVE or HEADLINE line has to follow from the cells."""
    for size in SIZES:
        for group in GROUPS:
            want = built[(group, size)]
            got = parsed[(group, size)]
            for level in GROUP_LEVELS[group]:
                where = f"{group} size {size} level {level}"
                block = got["levels"][level]
                computed = want["levels"][level]
                _same_draws(where, block["draws"], computed["draws"])
                _same_draws(where + " matched", block["matched_draws"], computed["matched_draws"])
                if block["word"] != computed["word"] or block["disagree"] != computed["disagree"]:
                    fail(
                        f"LEVEL word {block['word']} does not match {computed['word']} "
                        f"for {where}"
                    )
                if block["matched_word"] != computed["matched_word"]:
                    fail(
                        f"LEVEL matched word {block['matched_word']} does not match "
                        f"{computed['matched_word']} for {where}"
                    )
            if got["first"] != want["first"]:
                fail(f"FIRST {group} size {size} {got['first']} does not match {want['first']}")
            if got["move"] != want["move"]:
                fail(f"MOVE {group} size {size} {got['move']} does not match {want['move']}")
    for group in GROUPS:
        for level in (50, 75):
            printed = headlines[(group, level)]
            computed = built[(group, 29)]["levels"][level]["word"]
            flag = "yes" if printed["word"] == "too-generous" else "no"
            if printed["flag"] != flag:
                fail(
                    f"headline size 29 group {group} at {level} "
                    f"flag {printed['flag']} does not match word {printed['word']}"
                )
            if printed["word"] != computed:
                fail(
                    f"headline size 29 group {group} at {level} "
                    f"word {printed['word']} does not match {computed}"
                )


def check_counts(cells, recount_new, matched, paired):
    """recount.txt and paired.txt have to carry the same counts as mismatch.txt."""
    for key in expected_cells():
        group, cue, ref, size = key
        cell_k = cells[key]["k"]
        recounted = recount_new[key]
        if recounted != cell_k:
            fail(
                f"recount count {recounted} for {group} {cue} size {size} "
                f"does not match mismatch count {cell_k}"
            )
        row = paired[key]
        if row["other"] != cell_k:
            fail(
                f"paired count {row['other']} for {group} {cue} size {size} "
                f"does not match mismatch count {cell_k}"
            )
        if row["matched"] != matched[(cue, size)]:
            fail(
                f"paired matched count {row['matched']} for {cue} size {size} "
                f"does not match recount count {matched[(cue, size)]}"
            )
        if row["both"] + row["more"] != row["other"] or row["both"] + row["fewer"] != row["matched"]:
            fail(
                f"paired split does not add up for {group} {cue} size {size}: "
                f"more {row['more']} fewer {row['fewer']} both {row['both']}"
            )


def check_spread(scores, spread):
    for world in WORLDS:
        if spread[world]["mean"] != scores[(world, "no")]["mean"]:
            fail(
                f"SPREAD mean {spread[world]['mean']} for {world} "
                f"does not match SCORE {scores[(world, 'no')]['mean']}"
            )


def _draw_text(block):
    parts = []
    for item in block["draws"]:
        parts.append(f"{item['world']} {item['k']}/2000 {item['word']}")
    text = ", ".join(parts)
    if block["disagree"]:
        return f"{block['word']}, the draws disagree; {text}"
    return f"{block['word']}; {text}"


def _series_text(series):
    if series is None:
        return "none"
    return ", ".join(f"{value:.1f}" for value in series)


def _level_result(built, group, size, level):
    return _draw_text(built[(group, size)]["levels"][level])


def _holds_clause(built, group, size, levels):
    parts = []
    ok = True
    for level in levels:
        block = built[(group, size)]["levels"][level]
        parts.append(f"level {level} {_draw_text(block)}")
        if block["word"] != "holds":
            ok = False
    return ("holds" if ok else "not-holds"), "; ".join(parts)


def _disagree_bits(built):
    bits = []
    for size in SIZES:
        for group in GROUPS:
            for level in (25, 50, 75):
                block = built[(group, size)]["levels"][level]
                if block["disagree"]:
                    bits.append(f"{FILE_GROUP[group]} size {size} level {level}")
    return bits


def prediction_rows(built, scores):
    """One row per prediction. The plan's words are the quote, not a paraphrase."""
    rows = []

    def add(name, quote, want, got, result):
        rows.append((name, quote, result, judge(want, got)))

    def level(name, quote, group, size, number):
        block = built[(group, size)]["levels"][number]
        add(name, quote, "holds", block["word"], _level_result(built, group, size, number))

    def move(name, quote, group, size, want):
        got = built[(group, size)]["move"]
        series = _series_text(built[(group, size)]["series"])
        add(name, quote, want, got, f"{got} ({series})")

    def first(name, group, size):
        got = built[(group, size)]["first"]
        add(name, Q_FIRST, "none", got, got)

    level("Clock, size 29, level 25", Q_CLOCK_25, "clock", 29, 25)
    level("Clock, size 29, level 50", Q_CLOCK_50, "clock", 29, 50)
    level("Clock, size 29, level 75", Q_CLOCK_75, "clock", 29, 75)
    level("Clock, size 29, level 100", Q_CLOCK_100, "clock", 29, 100)
    move("Clock, size 29, move", Q_CLOCK_MOVE, "clock", 29, "does-not-rise")
    first("Clock, size 29, first too-generous level", "clock", 29)

    level("Hunt-number, size 29, level 0", Q_HUNT_0, "hunt", 29, 0)
    level("Hunt-number, size 29, level 25", Q_HUNT_25, "hunt", 29, 25)
    level("Hunt-number, size 29, level 50", Q_HUNT_50, "hunt", 29, 50)
    level("Hunt-number, size 29, level 75", Q_HUNT_75, "hunt", 29, 75)
    move("Hunt-number, size 29, move", Q_HUNT_MOVE, "hunt", 29, "does-not-rise")
    first("Hunt-number, size 29, first too-generous level", "hunt", 29)

    level("Other locks, size 29, level 25", Q_OTHER_25, "other", 29, 25)
    level("Other locks, size 29, level 50", Q_OTHER_50, "other", 29, 50)
    level("Other locks, size 29, level 75", Q_OTHER_75, "other", 29, 75)
    move("Other locks, size 29, no level distance", Q_OTHER_MOVE, "other", 29, "same-level")

    got, result = _holds_clause(built, "clock", 7, (25, 50, 75, 100))
    add("Clock, size 7, holds at 25, 50, 75 and 100", Q_CLOCK7_HOLDS, "holds", got, result)
    move("Clock, size 7, move", Q_CLOCK7_MOVE, "clock", 7, "does-not-rise")
    first("Clock, size 7, first too-generous level", "clock", 7)

    got, result = _holds_clause(built, "hunt", 7, (0, 25, 50, 75))
    add("Hunt-number, size 7, holds at 0, 25, 50 and 75", Q_HUNT7_HOLDS, "holds", got, result)
    move("Hunt-number, size 7, move", Q_HUNT7_MOVE, "hunt", 7, "does-not-rise")
    first("Hunt-number, size 7, first too-generous level", "hunt", 7)

    got, result = _holds_clause(built, "other", 7, (25, 50, 75))
    add("Other locks, size 7, holds at 25, 50 and 75", Q_OTHER7, "holds", got, result)

    bits = _disagree_bits(built)
    draw_got = "share" if not bits else "disagree"
    draw_result = "the draws share a word" if not bits else f"{len(bits)} of 18 two-draw levels disagree: " + "; ".join(bits)
    add("The two draws share a word", Q_DRAWS, "share", draw_got, draw_result)

    misses = []
    for size in SIZES:
        for group in GROUPS:
            for number in (50, 75):
                block = built[(group, size)]["levels"][number]
                if block["word"] != "holds":
                    misses.append(f"{FILE_GROUP[group]} size {size} level {number} {block['word']}")
    all_got = "holds" if not misses else "not-holds"
    all_result = "holds at both levels in all three references, at size 29 and at size 7" if not misses else "; ".join(misses)
    add("All three references at 50 and at 75", Q_ALL, "holds", all_got, all_result)

    head_bits = []
    head_ok = True
    for number in (50, 75):
        block = built[("clock", 29)]["levels"][number]
        head_bits.append(f"level {number} {_draw_text(block)}")
        if block["word"] == "too-generous":
            head_ok = False
    add(
        "Headline",
        Q_HEADLINE,
        "not-too-generous",
        "not-too-generous" if head_ok else "too-generous",
        "; ".join(head_bits),
    )

    if scores is None:
        add("Sign of the gap", Q_SIGN, "positive", None, "missing")
    else:
        w0 = scores[("W0", "no")]["mean"]
        w1 = scores[("W1", "no")]["mean"]
        gap = w1 - w0
        got = "positive" if gap > 0 else "not-positive"
        add("Sign of the gap", Q_SIGN, "positive", got, f"W1 {w1:+.6f} minus W0 {w0:+.6f} = {gap:+.6f}")
    return rows


def _direction(more, fewer):
    if more > fewer:
        return "more"
    if fewer > more:
        return "fewer"
    return "tie"


def _suggest(gap, ratio):
    """Explanation only. The count is two-sided: a gap of either sign suggests more.

    A tighter reference (ratio above 1) suggests more and a wider one suggests fewer.
    """
    by_gap = "more" if gap != 0 else "flat"
    by_ratio = "more" if ratio > 1 else "fewer" if ratio < 1 else "flat"
    if by_gap == by_ratio and by_gap != "flat":
        return by_gap
    return "disagree"


def gap_rows(scores, spread, paired):
    rows = []
    for group, cue, ref, size in expected_cells():
        gap = scores[(cue, "no")]["mean"] - scores[(ref, "no")]["mean"]
        ratio = (spread[cue]["sd"] / spread[ref]["sd"]).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
        row = paired[(group, cue, ref, size)]
        rows.append({
            "group": group,
            "cue": cue,
            "ref": ref,
            "size": size,
            "gap": gap,
            "ratio": ratio,
            "direction": _direction(row["more"], row["fewer"]),
            "suggested": _suggest(gap, ratio),
            "mark": row["mark"],
            "word": rate_word(row["other"], N_STUDIES),
            "more": row["more"],
            "fewer": row["fewer"],
        })
    return rows


def gap_summary(rows):
    marked = [row for row in rows if row["mark"] != "no mark"]
    agreed = [row for row in marked if row["suggested"] == row["direction"]]
    split = [row for row in marked if row["suggested"] == "disagree"]
    names = ", ".join(
        f"{FILE_GROUP[row['group']]} {row['cue']} size {row['size']}" for row in split
    )
    mixed = False
    for suggestion in ("more", "fewer"):
        flagged = {row["mark"] != "no mark" for row in rows if row["suggested"] == suggestion}
        if flagged == {True, False}:
            mixed = True
    sort_line = (
        "The gap and the spread ratio do not sort the cells."
        if mixed
        else "The gap and the spread ratio put the marked cells on one side."
    )
    watched = [
        row for row in rows
        if row["group"] == "clock" and row["cue"] == "L75b"
    ]
    watch = "; ".join(
        f"size {row['size']} gap {row['gap']:+.6f} ratio {row['ratio']} "
        f"suggested {row['suggested']} direction {row['direction']} "
        f"{row['more']} against {row['fewer']} {row['mark']} {row['word']}"
        for row in watched
    )
    def by_ratio(row):
        return "more" if row["ratio"] > 1 else "fewer" if row["ratio"] < 1 else "flat"

    ratio_marked = sum(1 for row in marked if by_ratio(row) == row["direction"])
    ratio_all = sum(1 for row in rows if by_ratio(row) == row["direction"])
    pairs = len({(row["cue"], row["ref"]) for row in rows})
    marked_pairs = len({(row["cue"], row["ref"]) for row in marked})
    return (
        f"Of {len(marked)} marked cells, {len(agreed)} have the paired direction "
        f"that the gap and the spread ratio both suggest. "
        f"{len(split)} marked cells have the gap and the ratio pointing opposite ways: {names}. "
        f"The spread ratio alone gives the paired direction in {ratio_marked} of {len(marked)} marked cells "
        f"and in {ratio_all} of {len(rows)} cells. A ratio belongs to a cue world and a reference world and not to a size: "
        f"the {len(rows)} cells are {pairs} such pairs of worlds, and the marked cells are {marked_pairs} of them. "
        f"{sort_line} L75b against the clock: {watch}."
    )


def _count(k, word):
    return f"{k}/2000 {word}"


def _md(headers, rows):
    head = "| " + " | ".join(str(item) for item in headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(item) for item in row) + " |" for row in rows]
    return "\n".join([head, sep, *body])


def _prediction_summary(rows):
    counts = {"right": 0, "wrong": 0, "cannot be told": 0}
    for _name, _quote, _result, verdict in rows:
        if verdict not in counts:
            fail(f"bad verdict {verdict}")
        counts[verdict] += 1
    return (
        f"{len(rows)} predictions: {counts['right']} right, "
        f"{counts['wrong']} wrong, {counts['cannot be told']} cannot be told."
    )


def render(assembled):
    """Markdown tables. No clock and no path, so the bytes stay fixed."""
    parts = []
    parts.append(
        "Printed by experiments/tag-ref-mismatch/table.py from mismatch.txt, "
        "checks.txt, recount.txt and paired.txt. Each count is of 2000 studies. "
        "Holds means the Wilson interval at z = 1.96 covers 5%. "
        "Too generous means the lower limit is above 5%. "
        "Too strict means the upper limit is below 5%. "
        "On 2000 studies that is 80 or fewer too strict, 81 through 119 holds, "
        "and 120 or more too generous. "
        "A level with two draws is too generous if either draw is. "
        "The mean of the two draws is used only to judge whether the counts rise."
    )
    parts.append("")
    parts.append("## Worlds, exposure false")
    parts.append("")
    parts.append(
        "Mean is the SCORE line at exposure no. "
        "Mean sd is the SPREAD line, the mean over 29 listeners of the standard deviation "
        "of the list score across a listener's strangers."
    )
    parts.append("")
    world_rows = []
    for world in WORLDS:
        score = assembled["scores"][(world, "no")]
        spread = assembled["spread"][world]
        world_rows.append((
            world, 29, f"{score['mean']:+.6f}", f"{score['min']:+.6f}", f"{score['max']:+.6f}",
            f"{spread['sd']:.6f}", f"{spread['small']:.6f}", f"{spread['large']:.6f}",
        ))
    parts.append(_md(
        ("World", "Listeners", "Mean", "Minimum", "Maximum", "Mean sd across strangers", "Smallest sd", "Largest sd"),
        world_rows,
    ))
    parts.append("")
    parts.append("## Headline")
    parts.append("")
    head_rows = []
    for group in GROUPS:
        for level in (50, 75):
            block = assembled["built"][(group, 29)]["levels"][level]
            flag = "yes" if block["word"] == "too-generous" else "no"
            head_rows.append((FILE_GROUP[group], level, block["word"], flag))
    parts.append(_md(("Group", "Level", "Word", "Too generous"), head_rows))
    parts.append("")
    for size in SIZES:
        for group in GROUPS:
            built = assembled["built"][(group, size)]
            parts.append(f"## Size {size}, {FILE_GROUP[group]}")
            parts.append("")
            ladder = []
            for level in GROUP_LEVELS[group]:
                block = built["levels"][level]
                mark = "yes" if block["disagree"] else "no"
                for new, old in zip(block["draws"], block["matched_draws"]):
                    ladder.append((
                        level, new["world"], _count(new["k"], new["word"]),
                        _count(old["k"], old["word"]), block["word"], mark,
                    ))
            parts.append(_md(
                ("Level", "Cue", "Count", "Matched count", "Level word", "Draws disagree"),
                ladder,
            ))
            parts.append("")
            parts.append(_md(
                ("First too-generous level", "Move", "Series"),
                ((built["first"], built["move"], _series_text(built["series"])),),
            ))
            parts.append("")
    parts.append("## Paired reading")
    parts.append("")
    parts.append(
        "Added after the results. Not in the plan. "
        "`more` is studies found under the other reference and not under the matched one. "
        "`fewer` is the other way. The mark is the exact two-sided binomial p of that split."
    )
    parts.append("")
    pair_rows = []
    for key in expected_cells():
        row = assembled["paired"][key]
        group, cue, ref, size = key
        pair_rows.append((
            FILE_GROUP[group], cue, ref, size,
            f"{row['matched']}/2000", f"{row['other']}/2000",
            row["more"], row["fewer"], row["p"], row["mark"],
        ))
    parts.append(_md(
        ("Group", "Cue", "Reference", "Size", "Matched", "Other", "More", "Fewer", "p", "Mark"),
        pair_rows,
    ))
    parts.append("")
    parts.append("## Plan word against paired mark")
    parts.append("")
    parts.append(
        "The plan's word here is the bench's word of the cell. "
        "The mark was added after the results. Neither column is chosen as the right reading."
    )
    parts.append("")
    words = ("holds", "too-generous", "too-strict")
    marks = ("no mark", "marked-at-.05", "marked-at-.05/40")
    cross = {(word, mark): 0 for word in words for mark in marks}
    for key in expected_cells():
        row = assembled["paired"][key]
        word = rate_word(row["other"], N_STUDIES)
        cross[(word, row["mark"])] += 1
    cross_rows = [
        (word, cross[(word, "no mark")], cross[(word, "marked-at-.05")], cross[(word, "marked-at-.05/40")])
        for word in words
    ]
    parts.append(_md(("Bench word", "No mark", "Marked at .05", "Marked at .05/40"), cross_rows))
    parts.append("")
    parts.append("## Gap and spread")
    parts.append("")
    parts.append(
        "Explanation only, not a cause. "
        "Gap is the cue world's exposure-false mean minus the reference world's. "
        "Spread ratio is the cue world's mean sd across strangers divided by the reference world's. "
        "The count is two-sided, so a gap of either sign suggests more studies found under the other reference. "
        "A spread ratio above 1 suggests more, because the reference strangers spread less, and a ratio below 1 suggests fewer. "
        "When the two agree, that is the suggested direction. With a ratio below 1 they oppose each other and the column says disagree."
    )
    parts.append("")
    parts.append(gap_summary(assembled["gaps"]))
    parts.append("")
    gap_table = []
    for row in assembled["gaps"]:
        gap_table.append((
            FILE_GROUP[row["group"]], row["cue"], row["ref"], row["size"],
            f"{row['gap']:+.6f}", f"{row['ratio']:.4f}",
            row["direction"], row["suggested"], row["mark"],
        ))
    parts.append(_md(
        ("Group", "Cue", "Reference", "Size", "Gap", "Spread ratio", "Paired direction", "Suggested", "Mark"),
        gap_table,
    ))
    parts.append("")
    parts.append("## Predictions")
    parts.append("")
    parts.append(
        "Each line is one prediction, in the plan's words. "
        "A line is right, wrong, or cannot be told."
    )
    parts.append("")
    parts.append(_prediction_summary(assembled["predictions"]))
    parts.append("")
    parts.append(_md(("Prediction", "Plan", "Result", "Verdict"), assembled["predictions"]))
    parts.append("")
    parts.append("## Checks")
    parts.append("")
    parts.append(_md(("Check", "Result"), (("A", assembled["check_a"]), ("C", assembled["check_c"]))))
    parts.append("")
    parts.append("## Recount")
    parts.append("")
    recount_rows = []
    for label, file_group in (("clock", "clock"), ("hunt-number", "hunt"), ("other-locks", "other")):
        keys = [key for key in expected_cells() if key[0] == file_group]
        recount_rows.append((label, len(keys), f"{len(keys)} of {len(keys)}"))
    parts.append(_md(("Group", "Cells", "The same"), recount_rows))
    parts.append("")
    parts.append("recount: 40 of 40 cells the same. The 16 published matched counts agree with the level lines.")
    parts.append("")
    return "\n".join(parts)


def load_dir(directory):
    directory = Path(directory)
    mismatch = (directory / "mismatch.txt").read_text()
    checks = (directory / "checks.txt").read_text()
    recount = (directory / "recount.txt").read_text()
    paired_text = (directory / "paired.txt").read_text()
    if "CHECK A PASS" not in mismatch.splitlines():
        fail("mismatch.txt has no CHECK A PASS")
    cells = parse_cells(mismatch)
    scores = parse_scores(mismatch)
    reading, headlines = parse_reading(mismatch)
    spread = parse_spread(recount)
    recount_new, matched = parse_recount(recount)
    paired = parse_paired(paired_text)
    check_a, check_c = parse_checks(checks)
    check_counts(cells, recount_new, matched, paired)
    check_spread(scores, spread)
    built = _bind(cells, matched)
    check_reading(reading, headlines, built)
    return {
        "scores": scores,
        "spread": spread,
        "built": built,
        "paired": paired,
        "gaps": gap_rows(scores, spread, paired),
        "predictions": prediction_rows(built, scores),
        "check_a": check_a,
        "check_c": check_c,
    }


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    here = Path(__file__).resolve().parent
    text = render(load_dir(here))
    if "--check" in argv:
        path = here / "tables.md"
        if not path.exists():
            fail("missing tables.md")
        if path.read_text() != text:
            fail("tables.md differs")
        return 0
    (here / "tables.md").write_text(text)
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
