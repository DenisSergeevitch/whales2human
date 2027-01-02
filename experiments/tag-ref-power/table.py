#!/usr/bin/env python3
"""Print the tables of the planted silence read under three placements of the strangers.

Reads power.txt, checks.txt and recount.txt. Writes tables.md. Standard library only.
No study is run. The same bytes on every run.

Every CELL, PAIR, HEADLINE and LEVEL line of power.txt is made again from its counts
by the rule of plan.md and compared with the printed line. The first line that does
not follow stops the program. The mean= of a GROUP line is checked for its form only.

    python3 -I experiments/tag-ref-power/test_table.py
    python3 -I experiments/tag-ref-power/table.py
    python3 -I experiments/tag-ref-power/table.py --check
"""

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATE = 0.05
N = 1000
NULL_N = 2000
PAIRS = 40
SHARES = ("0.2", "0.5")
SIZES = (7, 29)
NEW_WORLDS = ("L50a", "L50b", "L75a", "L75b")
CUES = ("W0",) + NEW_WORLDS + ("W1",)
HUNT = "W1"
CLOCK = "W0"
HEAD = ("0.2", 7)
NOT_POWER = "null too generous: not power"
PUBLISHED_BASE = {
    ("W0", "0.2", 7): 100000, ("W0", "0.2", 29): 102000,
    ("W1", "0.2", 7): 104000, ("W1", "0.2", 29): 106000,
    ("W0", "0.5", 7): 108000, ("W0", "0.5", 29): 110000,
    ("W1", "0.5", 7): 112000, ("W1", "0.5", 29): 114000,
}

# The plan's table under "Predictions": matched count, then difference and word of the
# hunt-number reference and of the clock reference. test_table.py holds it against plan.md.
PLAN_TABLE = {
    "L50a": (580, (530, -50, "fewer"), (555, -25, "not-told-apart")),
    "L50b": (575, (575, 0, "not-told-apart"), (600, 25, "more")),
    "L75a": (660, (630, -30, "fewer"), (650, -10, "not-told-apart")),
    "L75b": (675, (635, -40, "fewer"), (660, -15, "not-told-apart")),
}
DIFF_TOLERANCE = 25
MATCHED_TOLERANCE = 50

# Exact words of plan.md. test_table.py checks each one.
Q_COUNTS = "Predicted counts of 1,000"
Q_CLOCK = (
    "The clock reference does not find more, in spite of its higher nulls, except in `L50b`."
)
Q_CLOCK_MARK = "Under the rule above, `L50b` and `L75a` are `not power` under the clock."
Q_W0 = "A small loss, about 20 of 1,000 (365 beside 384), `not-told-apart`."
Q_W0_29 = "At size 29, within 10 of the published 944."
Q_W1 = "About 20 more than the published 683, `more`,"
Q_W1_MARK = "and not power (null 144 of 2,000)."
Q_29_FLOOR = "At share 0.2 every `Lq` cell is at 980 or more under every reference,"
Q_29_DIFF = "and no difference from the matched count is larger than 10."
Q_29_HALF = "At share 0.5 every cell is at 995 or more."
Q_7_RANGE = "Every `Lq` cell is between 940 and 1,000 under every reference,"
Q_7_DIFF = "and no difference is larger than 15."
Q_7_W0 = "W0 against hunt number loses about 15 (825 beside 839)."
Q_BETWEEN = "each matched `Lq` count lies between the published 384 (W0) and 683 (W1),"
Q_ORDER = "and both draws of 75 are above both draws of 50."
QUOTES = (
    Q_COUNTS, Q_CLOCK, Q_CLOCK_MARK, Q_W0, Q_W0_29, Q_W1, Q_W1_MARK, Q_29_FLOOR,
    Q_29_DIFF, Q_29_HALF, Q_7_RANGE, Q_7_DIFF, Q_7_W0, Q_BETWEEN, Q_ORDER,
)


def fail(message):
    raise SystemExit(f"table.py stops: {message}")


# ---------------------------------------------------------------- the plan's rule


def refs_of(cue):
    out = [cue]
    for ref in (HUNT, CLOCK):
        if ref not in out:
            out.append(ref)
    return out


def role_of(cue, ref):
    roles = []
    if ref == cue:
        roles.append("matched")
    if ref == HUNT:
        roles.append("hunt-number")
    if ref == CLOCK:
        roles.append("clock")
    return "+".join(roles)


def base_of(cue, share, size):
    if cue in NEW_WORLDS:
        return 764000 + 1000 * (
            4 * NEW_WORLDS.index(cue) + 2 * SHARES.index(share) + SIZES.index(size)
        )
    return PUBLISHED_BASE[(cue, share, size)]


def wilson(k, n, z=1.96):
    """The bench's limits."""
    p = k / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + (z / (2 * n)) ** 2)
    den = 1 + z * z / n
    return (mid - half) / den, (mid + half) / den


def null_word(k):
    low, high = wilson(k, NULL_N)
    if low > RATE:
        return "too-generous"
    return "too-strict" if high < RATE else "holds"


def power_mark(null):
    return NOT_POWER if null_word(null) == "too-generous" else "power"


def split_p(more, fewer):
    """Exact two-sided binomial p of the split at one half. No split is p = 1."""
    n = more + fewer
    tail = sum(math.comb(n, i) for i in range(min(more, fewer) + 1))
    return min(1.0, 2 * tail / 2**n)


def pair_word(more, fewer):
    if split_p(more, fewer) > RATE:
        return "not-told-apart"
    return "more" if more > fewer else "fewer"


def level_reading(a, b):
    return a if a == b else "the draws disagree"


# ---------------------------------------------------------------- power.txt


def label(cue, share, size):
    return f"cue={cue} share={share} size={size}"


def cell_text(cue, share, size, ref, found, null):
    low, high = wilson(found, N)
    return (
        f"CELL {label(cue, share, size)} ref={ref} role={role_of(cue, ref)} found={found}/{N} "
        f"{100 * found / N:.1f}% Wilson {100 * low:.2f}-{100 * high:.2f} "
        f"null={null}/{NULL_N} {null_word(null)} [{power_mark(null)}]"
    )


def pair_text(cue, share, size, ref, cells, both, more, fewer):
    """The line that follows from the two CELL counts and the split."""
    cell = cells[(cue, share, size, ref)]
    matched = cells[(cue, share, size, cue)]
    p = split_p(more, fewer)
    strict = " marked-at-.05/40" if p <= RATE / PAIRS else ""
    return (
        f"PAIR {label(cue, share, size)} ref={ref} role={role_of(cue, ref)} "
        f"found={cell['found']} matched={matched['found']} of={N} "
        f"diff={cell['found'] - matched['found']:+d} both={both} more={more} fewer={fewer} "
        f"p={p:.6f} {pair_word(more, fewer)}{strict} [{power_mark(cell['null'])}]"
    )


class Lines:
    """The lines of one file in order, with their numbers for a message."""

    def __init__(self, name, text):
        self.name = name
        self.lines = text.splitlines()
        self.at = 0

    def take(self, start):
        if self.at >= len(self.lines):
            fail(f"{self.name} ends where a line '{start}' is due")
        line = self.lines[self.at]
        self.at += 1
        if not line.startswith(start):
            fail(f"{self.name} line {self.at}: '{start}' is due, the file has '{line}'")
        return line

    def same(self, line, want):
        if line != want:
            fail(f"{self.name} line {self.at} does not follow: '{line}' should be '{want}'")

    def number(self, pattern, line):
        found = re.search(pattern, line)
        if not found:
            fail(f"{self.name} line {self.at}: no '{pattern}' in '{line}'")
        return [int(value) for value in found.groups()]

    def end(self):
        if self.at != len(self.lines):
            fail(f"{self.name} line {self.at + 1} is not expected: '{self.lines[self.at]}'")


def parse_power(text):
    """Cells and pairs. Each line is made again from its counts and must be the printed one."""
    src = Lines("power.txt", text)
    for head in ("tag-ref-power", "CHECK A PASS", "CHECK B PASS"):
        src.same(src.take(head), head)
    cells, pairs, bodies = {}, {}, {}
    for cue in CUES:
        for share in SHARES:
            for size in SIZES:
                base = base_of(cue, share, size)
                start = (
                    f"GROUP {label(cue, share, size)} how=silence gap=none studies={N} "
                    f"sets=200 seeds={base}-{base + N - 1} mean="
                )
                line = src.take(start)
                if not re.fullmatch(r"[+-]\d\.\d{6}", line[len(start):]):
                    fail(f"power.txt line {src.at}: no mean in '{line}'")
                for ref in refs_of(cue):
                    line = src.take(f"CELL {label(cue, share, size)} ref={ref} ")
                    found, null = src.number(r"found=(\d+)/1000 .* null=(\d+)/2000 ", line)
                    if found > N or null > NULL_N:
                        fail(f"power.txt line {src.at}: a count is above its total: '{line}'")
                    src.same(line, cell_text(cue, share, size, ref, found, null))
                    cells[(cue, share, size, ref)] = {"found": found, "null": null}
                    other = cells.get((cue, SHARES[0], size, ref))
                    if other["null"] != null:
                        fail(f"power.txt line {src.at}: the null count differs from share 0.2: '{line}'")
                for ref in refs_of(cue)[1:]:
                    line = src.take(f"PAIR {label(cue, share, size)} ref={ref} ")
                    both, more, fewer = src.number(r" both=(\d+) more=(\d+) fewer=(\d+) ", line)
                    want = pair_text(cue, share, size, ref, cells, both, more, fewer)
                    src.same(line, want)
                    cell = cells[(cue, share, size, ref)]
                    if (
                        both + more != cell["found"]
                        or both + fewer != cells[(cue, share, size, cue)]["found"]
                        or both + more + fewer > N
                    ):
                        fail(f"power.txt line {src.at}: the split does not add up: '{line}'")
                    pairs[(cue, share, size, ref)] = make_pair(both, more, fewer)
                    bodies[(cue, share, size, ref)] = want.split(" ", 1)[1]
    for cue in NEW_WORLDS:
        for ref in (HUNT, CLOCK):
            src.same(src.take("HEADLINE "), "HEADLINE " + bodies[(cue,) + HEAD + (ref,)])
    for ref in (HUNT, CLOCK):
        for level in (50, 75):
            a, b, reading = level_of(pairs, ref, level)
            src.same(src.take("LEVEL "), f"LEVEL {level} ref={ref} a={a} b={b}: {reading}")
    src.end()
    return cells, pairs


def make_pair(both, more, fewer):
    p = split_p(more, fewer)
    return {
        "both": both, "more": more, "fewer": fewer, "diff": more - fewer, "p": p,
        "word": pair_word(more, fewer), "strict": p <= RATE / PAIRS,
    }


def level_of(pairs, ref, level):
    a, b = (pairs[(f"L{level}{draw}",) + HEAD + (ref,)]["word"] for draw in "ab")
    return a, b, level_reading(a, b)


# ---------------------------------------------------------------- the two other files


def parse_checks(text, cells):
    """Eight lines of check A on the counts of power.txt, then 24 of check B. All PASS."""
    src = Lines("checks.txt", text)
    src.same(src.take("tag-ref-power checks"), "tag-ref-power checks")
    for share in SHARES:
        for cue in ("W0", "W1"):
            for size in SIZES:
                k = cells[(cue, share, size, cue)]["found"]
                line = src.take("CHECK A ")
                src.same(line, f"CHECK A {label(cue, share, size)} Rf {k}/{k} PASS")
    compared = 0
    for cue in CUES:
        for share in SHARES:
            for size in SIZES:
                refs = refs_of(cue)
                n = 2 * 14 * (len(refs) - 1) * N
                compared += n
                src.same(
                    src.take("CHECK B "),
                    f"CHECK B {label(cue, share, size)} refs={','.join(refs)} studies={N} "
                    f"compared={n}/{n} differ=0 PASS",
                )
    src.end()
    return compared


def parse_recount(text, cells):
    """One line for each cell. Its own count and the run's count are both power.txt's."""
    src = Lines("recount.txt", text)
    src.same(src.take("tag-ref-power recount"), "tag-ref-power recount")
    for (cue, share, size, ref), cell in cells.items():
        k = cell["found"]
        line = src.take("RF ")
        src.same(line, f"RF {label(cue, share, size)} ref={ref} found={k}/{N} run={k} same")
    src.same(src.take("recount:"), f"recount: {len(cells)} of {len(cells)} cells the same")
    src.end()
    return len(cells)


# ---------------------------------------------------------------- predictions


def verdict(ok):
    """None is a prediction the plan gives no way to fail, or one whose count is missing."""
    return "cannot be told" if ok is None else ("right" if ok else "wrong")


def judge_pair(pair, diff, word):
    """The plan's rule for 1 to 4: the word written, and a difference within 25 of it."""
    if pair is None:
        return None
    return pair["word"] == word and abs(pair["diff"] - diff) <= DIFF_TOLERANCE


def said(pair):
    return f"difference {pair['diff']:+d}, {pair['word']}" if pair else "missing"


def prediction_rows(cells, pairs):
    """(number in the plan, subject, the plan's words or table value, printed, verdict)."""
    rows = []

    def add(item, subject, words, printed, ok):
        rows.append((item, subject, words, printed, verdict(ok)))

    def found(cue, share, size, ref):
        return cells[(cue, share, size, ref)]["found"]

    def head(cue, ref):
        return pairs.get((cue,) + HEAD + (ref,))

    for cue in NEW_WORLDS:
        want, k = PLAN_TABLE[cue][0], found(cue, *HEAD, cue)
        add("table", f"{cue}, matched count", f"table: {want}", f"{k}/{N}, {k - want:+d} from it",
            abs(k - want) <= MATCHED_TOLERANCE)
    for item, ref, at, name in (("1", HUNT, 1, "hunt number"), ("2", CLOCK, 2, "clock")):
        for cue in NEW_WORLDS:
            _count, diff, word = PLAN_TABLE[cue][at]
            pair = head(cue, ref)
            away = f", {pair['diff'] - diff:+d} from it" if pair else ""
            add(item, f"{cue}, {name} against matched", f"table: difference {diff:+d}, {word}",
                said(pair) + away, judge_pair(pair, diff, word))
    counts = ", ".join(
        f"{cue} {found(cue, *HEAD, HUNT)} and {found(cue, *HEAD, CLOCK)}" for cue in NEW_WORLDS
    )
    add("table", "Hunt-number and clock counts themselves", Q_COUNTS,
        f"{counts}; the plan gives these counts no distance at which they fail", None)
    more = [cue for cue in NEW_WORLDS if head(cue, CLOCK)["word"] == "more"]
    add("2", "Where the clock finds more", Q_CLOCK, f"the word is more in: {', '.join(more) or 'none'}",
        more == ["L50b"])
    marked = [cue for cue in NEW_WORLDS if power_mark(cells[(cue,) + HEAD + (CLOCK,)]["null"]) == NOT_POWER]
    add("2", "Clock cells that are not power", Q_CLOCK_MARK, f"marked: {', '.join(marked) or 'none'}",
        marked == ["L50b", "L75a"])
    pair = head("W0", HUNT)
    add("3", "W0 cues, hunt number, size 7", Q_W0, f"{found('W0', *HEAD, HUNT)} beside {found('W0', *HEAD, 'W0')}, {said(pair)}",
        judge_pair(pair, -20, "not-told-apart"))
    k = found("W0", "0.2", 29, HUNT)
    add("3", "W0 cues, hunt number, size 29", Q_W0_29, f"{k}/{N}, {k - 944:+d} from it", abs(k - 944) <= 10)
    pair = head("W1", CLOCK)
    add("4", "W1 cues, clock, size 7", Q_W1, f"{found('W1', *HEAD, CLOCK)} beside {found('W1', *HEAD, 'W1')}, {said(pair)}",
        judge_pair(pair, 20, "more"))
    null = cells[("W1",) + HEAD + (CLOCK,)]["null"]
    add("4", "W1 cues, clock, the mark", Q_W1_MARK, f"null {null}/{NULL_N}, {power_mark(null)}",
        null == 144 and power_mark(null) == NOT_POWER)

    def lq(share, size):
        return {(c, r): found(c, share, size, r) for c in NEW_WORLDS for r in refs_of(c)}

    def largest(share, size):
        worst = max((abs(pairs[(c, share, size, r)]["diff"]), c, r) for c in NEW_WORLDS for r in (HUNT, CLOCK))
        return worst[0]

    low = min(lq("0.2", 29).values())
    add("5", "Size 29, share 0.2, Lq cells", Q_29_FLOOR, f"the lowest is {low}/{N}", low >= 980)
    add("5", "Size 29, share 0.2, differences", Q_29_DIFF, f"the largest is {largest('0.2', 29)}", largest("0.2", 29) <= 10)
    low = min(c["found"] for key, c in cells.items() if key[1:3] == ("0.5", 29))
    add("5", "Size 29, share 0.5, every cell", Q_29_HALF, f"the lowest is {low}/{N}", low >= 995)
    out = [f"{c} ref={r} {k}" for (c, r), k in lq("0.5", 7).items() if k < 940]
    add("6", "Share 0.5, size 7, Lq cells", Q_7_RANGE, f"below 940: {', '.join(out) or 'none'}", not out)
    add("6", "Share 0.5, size 7, differences", Q_7_DIFF, f"the largest is {largest('0.5', 7)}", largest("0.5", 7) <= 15)
    diff = pairs[("W0", "0.5", 7, HUNT)]["diff"]
    add("6", "Share 0.5, size 7, W0 cues, hunt number", Q_7_W0,
        f"{found('W0', '0.5', 7, HUNT)} beside {found('W0', '0.5', 7, 'W0')}, {said(pairs[('W0', '0.5', 7, HUNT)])}",
        diff < 0 and abs(diff + 15) <= DIFF_TOLERANCE)
    matched = {cue: found(cue, *HEAD, cue) for cue in NEW_WORLDS}
    text = ", ".join(f"{cue} {k}" for cue, k in matched.items())
    add("7", "Matched counts between the ends", Q_BETWEEN, text, all(384 < k < 683 for k in matched.values()))
    add("7", "75 above 50", Q_ORDER, text,
        min(matched["L75a"], matched["L75b"]) > max(matched["L50a"], matched["L50b"]))
    return rows


# ---------------------------------------------------------------- the tables


def md(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + " --- |" * len(headers)]
    out.extend("| " + " | ".join(str(value) for value in row) + " |" for row in rows)
    return out


def p_text(p):
    return "below 0.000001" if p < 0.000001 else f"{p:.6f}"


def beside(cell):
    """A found count is never printed without its null count."""
    return f"{cell['found']}/{N} (null {cell['null']}/{NULL_N} {null_word(cell['null'])})"


def reading(cell):
    low, high = wilson(cell["found"], N)
    return f"{beside(cell)}, {100 * low:.2f}-{100 * high:.2f}%, {power_mark(cell['null'])}"


NAMES = {HUNT: "hunt number", CLOCK: "clock"}
PAIR_HEAD = (
    "Cue world", "Reference", "Found", "Matched", "More", "Fewer", "Difference", "p", "Word", "Mark",
)


def pair_row(cells, pairs, key):
    cue, share, size, ref = key
    pair = pairs[key]
    strict = ", also at .05/40" if pair["strict"] else ""
    return (
        cue, NAMES[ref], beside(cells[key]), beside(cells[(cue, share, size, cue)]), pair["more"],
        pair["fewer"], f"{pair['diff']:+d}", p_text(pair["p"]), pair["word"] + strict,
        power_mark(cells[key]["null"]),
    )


def sign(value):
    return (value > 0) - (value < 0)


def null_rows(cells, pairs):
    """Every hunt-number pair the plan's word tells apart, with the gap of the null counts."""
    rows = []
    for key, pair in pairs.items():
        cue, share, size, ref = key
        if ref != HUNT or pair["word"] == "not-told-apart":
            continue
        null, matched = cells[key]["null"], cells[(cue, share, size, cue)]["null"]
        same = "the same" if sign(null - matched) == sign(pair["diff"]) else "not the same"
        rows.append((cue, share, size, f"{pair['diff']:+d} of {N}", null, matched, f"{null - matched:+d} of {NULL_N}", same))
    return rows


def render(cells, pairs, compared, recounted):
    """Ordered (title, lines). test_table.py looks for every table on the page."""
    out = []

    def add(title, headers, rows):
        out.append((title, md(headers, rows)))

    add("Headline: hunt number against matched, size 7, share 0.2", PAIR_HEAD,
        [pair_row(cells, pairs, (cue,) + HEAD + (HUNT,)) for cue in NEW_WORLDS])
    add("Headline: clock against matched, size 7, share 0.2", PAIR_HEAD,
        [pair_row(cells, pairs, (cue,) + HEAD + (CLOCK,)) for cue in NEW_WORLDS])
    add("The two draws of a level, size 7, share 0.2", ("Level", "Reference", "Draw a", "Draw b", "Reading"),
        [(level, NAMES[ref], *level_of(pairs, ref, level)) for ref in (HUNT, CLOCK) for level in (50, 75)])
    for share, size in (("0.5", 7), ("0.2", 29), ("0.5", 29)):
        add(f"The four worlds between, size {size}, share {share}", PAIR_HEAD,
            [pair_row(cells, pairs, (cue, share, size, ref)) for ref in (HUNT, CLOCK) for cue in NEW_WORLDS])
    add("Cue world W0 against hunt number", ("Share", "Size") + PAIR_HEAD,
        [(share, size) + pair_row(cells, pairs, ("W0", share, size, HUNT)) for share in SHARES for size in SIZES])
    add("Cue world W1 against the clock", ("Share", "Size") + PAIR_HEAD,
        [(share, size) + pair_row(cells, pairs, ("W1", share, size, CLOCK)) for share in SHARES for size in SIZES])
    for size in SIZES:
        for share in SHARES:
            rows = []
            for cue in CUES:
                row = [cue, reading(cells[(cue, share, size, cue)])]
                for ref in (HUNT, CLOCK):
                    row.append("the matched cell" if ref == cue else reading(cells[(cue, share, size, ref)]))
                rows.append(row)
            add(f"Every cell, size {size}, share {share}", ("Cue world", "Matched", "Hunt number", "Clock"), rows)
    add("Cells that are not power", ("Cue world", "Reference", "Share", "Size", "Found", "Mark"),
        [(cue, NAMES[ref], share, size, beside(cell), NOT_POWER)
         for (cue, share, size, ref), cell in cells.items() if power_mark(cell["null"]) == NOT_POWER])
    rows = []
    for ref in (HUNT, CLOCK):
        for size in SIZES:
            words = [pair["word"] for key, pair in pairs.items() if key[2:] == (size, ref)]
            rows.append((NAMES[ref], size, *(words.count(w) for w in ("fewer", "more", "not-told-apart")), len(words)))
    add("How many pairs have each word", ("Reference", "Size", "fewer", "more", "not-told-apart", "Pairs"), rows)
    add("Found gap and null gap, hunt-number pairs that are told apart",
        ("Cue world", "Share", "Size", "Found gap", "Null, hunt number", "Null, matched", "Null gap", "Sign of the two gaps"),
        null_rows(cells, pairs))
    predictions = prediction_rows(cells, pairs)
    add("Predictions", ("In the plan", "Subject", "The plan's words", "Printed", "Verdict"), predictions)
    tally = [row[4] for row in predictions]
    add("Predictions counted", ("right", "wrong", "cannot be told", "All"),
        [(tally.count("right"), tally.count("wrong"), tally.count("cannot be told"), len(tally))])
    add("Checks and the second count", ("What", "Result"), [
        ("Check A, published matched counts", "8 of 8 the same"),
        ("Check B, groups where only Rf differs", "24 of 24"),
        ("Check B, records compared", f"{compared:,}, 0 differ"),
        ("recount.txt, counts of Rf", f"{recounted} of {recounted} cells the same"),
    ])
    return out


def build(directory):
    texts = {}
    for name in ("power.txt", "checks.txt", "recount.txt"):
        path = Path(directory) / name
        if not path.exists():
            fail(f"{name} is missing")
        texts[name] = path.read_text()
    cells, pairs = parse_power(texts["power.txt"])
    compared = parse_checks(texts["checks.txt"], cells)
    recounted = parse_recount(texts["recount.txt"], cells)
    lines = ["# Tables", "", "Printed by `table.py` from `power.txt`, `checks.txt` and `recount.txt`."]
    for title, table in render(cells, pairs, compared, recounted):
        lines += ["", f"## {title}", ""] + table
    return "\n".join(lines) + "\n"


def main(argv, directory=HERE):
    if argv not in ([], ["--check"]):
        raise SystemExit("usage: table.py [--check]")
    text = build(directory)
    path = Path(directory) / "tables.md"
    if argv:
        if not path.exists() or path.read_text() != text:
            fail("tables.md is not the print of table.py")
        print("tables.md is the print of table.py")
        return 0
    path.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
