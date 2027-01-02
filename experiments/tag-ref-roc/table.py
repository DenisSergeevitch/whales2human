#!/usr/bin/env python3
"""Print the tables of the stranger references read at an equal false-alarm rate.

Reads roc.txt, checks.txt and recount.txt. Writes tables.md. Standard library only.
No study is run. The same bytes on every run.

Every F, w and D of roc.txt (at 80, 100 and 120 null studies), the word of each printed
interval, the nominal word of each printed split, and the HEADLINE and LEVEL lines are
made again by the rule of plan.md from the POINT lines and the bracketing points. The
first line that does not follow stops the program with its number.

The interval cannot be made again without the studies. This program checks its form and
its word only. recount.py makes it again from pvalues.txt.

    python3 -I experiments/tag-ref-roc/test_table.py
    python3 -I experiments/tag-ref-roc/table.py
    python3 -I experiments/tag-ref-roc/table.py --check
"""

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUTS = ("roc.txt", "checks.txt", "recount.txt")
N = 1000
NULL_N = 2000
RATE = 0.05
NOMINAL = 5  # p <= .05 is step 5
TARGETS = (80, 100, 120)
SHOWN = (40, 200)
NEW_WORLDS = ("L50a", "L50b", "L75a", "L75b")
HUNT = "W1"
CLOCK = "W0"
GROUPS = tuple((cue, share, 7) for cue in ("W0",) + NEW_WORLDS + ("W1",) for share in ("0.2", "0.5")) + (("W0", "0.2", 29),)
NULL_GROUPS = tuple((cue, 7) for cue in ("W0",) + NEW_WORLDS + ("W1",)) + (("W0", 29),)
FEWER = "fewer at an equal false-alarm rate"
MORE = "more at an equal false-alarm rate"
SAME = "not told apart"
DISAGREE = "the draws disagree"
NAMES = {HUNT: "hunt number", CLOCK: "clock"}

# Words of plan.md, kept as they stand there. test_table.py holds each one against the plan.
PLAN_HEADLINE = (
    "| `L50a` | 585 | 530 | −55 ± 35 | fewer | 515 | −70 ± 39 | fewer |",
    "| `L50b` | 546 | 555 | +9 ± 33 | not told apart | 537 | −9 ± 38 | not told apart |",
    "| `L75a` | 644 | 591 | −53 ± 31 | fewer | 603 | −41 ± 37 | fewer, barely |",
    "| `L75b` | 694 | 631 | −63 ± 31 | fewer | 646 | −48 ± 37 | fewer |",
)
PLAN_HALF = (
    "| `L50a` | −12 ± 15 | not told apart | −31 ± 16 | fewer |",
    "| `L50b` | +6 ± 14 | not told apart | −1 ± 13 | not told apart |",
    "| `L75a` | −11 ± 10 | not told apart (a toss-up) | −20 ± 14 | fewer |",
    "| `L75b` | −3 ± 7 | not told apart | −13 ± 11 | fewer |",
)
Q_SURVIVE = "All three \"fewer\" of T-5741 survive."
Q_REASON = (
    "the null counts of the two references differ by 6, 14 and 2 of 2,000, which is worth 10, 23 and 3 planted studies"
)
Q_L75A = "\"More\" in `L75a` turns into \"fewer\""
Q_L75B = "`L75b` turns from not told apart into fewer."
Q_SIDE = (
    "If the clock's extra false alarms are mostly rises, removing them costs fewer planted studies than the "
    "arithmetic says, and `D` lies nearer 0."
)
Q_LEVEL_50 = "Level 50: the draws disagree, for both references."
Q_LEVEL_75 = "Level 75: fewer, for both."
Q_29 = "It keeps \"more\": 961 against 942, `D` = +19 ± 11."
Q_W0_LOW = "Share 0.2: 340 against 369, `D` = −29 ± 37, not told apart."
Q_W0_HALF = "Share 0.5: 853 against 830, `D` = +23 ± 25, not told apart,"
Q_W0_WHY = "so the \"more\" of T-5741 is lost to the wider interval and not to a smaller difference."
Q_W1_LOW = "Share 0.2: 634 against 709, `D` = −75 ± 38, fewer."
Q_W1_HALF = "Share 0.5: 981 against 995, `D` = −14 ± 8, fewer."
Q_SIDES = "`D` at `A` = 80 and at `A` = 120 is below 0 too."
Q_F = "An `F100` in the headline table fails when it is more than 20 away."
Q_WIDTH = "A half width (half the length of the interval) at the headline fails outside 25 to 45."
# Published by T-5734 and copied by the plan: the mean score of a cue list with nothing planted.
Q_MEANS = (
    "W0 −0.000155, `L50a` +0.004220, `L50b` +0.000206, `L75a` +0.003675, `L75b` +0.002966, W1 +0.002772."
)
QUOTES = (
    Q_SURVIVE, Q_REASON, Q_L75A, Q_L75B, Q_SIDE, Q_LEVEL_50, Q_LEVEL_75, Q_29, Q_W0_LOW, Q_W0_HALF,
    Q_W0_WHY, Q_W1_LOW, Q_W1_HALF, Q_SIDES, Q_F, Q_WIDTH, Q_MEANS,
)
# Pairs whose sign of D was fixed by published counts before the run: the plan's words, the pair, the bound.
BOUNDS = (
    ("| `L50a`, clock, share 0.2 | −41 or lower |", ("L50a", "0.2", 7, CLOCK), -41),
    ("| `L75b`, clock, share 0.2 | −23 or lower |", ("L75b", "0.2", 7, CLOCK), -23),
    (
        "| `L75a`, hunt number, share 0.2 | −30 or lower, if some null study sits at step 6 under hunt number "
        "(its null count at step 5 is exactly 100) |", ("L75a", "0.2", 7, HUNT), -30,
    ),
    ("| `L50a`, clock, share 0.5 | −22 or lower |", ("L50a", "0.5", 7, CLOCK), -22),
    ("| `L75a`, hunt number, share 0.5 | −6 or lower, on the same condition |", ("L75a", "0.5", 7, HUNT), -6),
    ("| `L75a`, clock, share 0.5 | −5 or lower |", ("L75a", "0.5", 7, CLOCK), -5),
    ("| `L75b`, clock, share 0.5 | −9 or lower |", ("L75b", "0.5", 7, CLOCK), -9),
    ("| W1, clock, share 0.5 | −7 or lower |", ("W1", "0.5", 7, CLOCK), -7),
    ("| `L50b`, hunt number, share 0.5 | 0 or higher |", ("L50b", "0.5", 7, HUNT), 0),
    ("| W0, hunt number, size 29, share 0.2 | +14 or higher |", ("W0", "0.2", 29, HUNT), 14),
)
LOW_LIMIT = 25
HALF_LIMIT = 10
F_LIMIT = 20
WIDTHS = (25, 45)


def fail(message):
    raise SystemExit(f"table.py stops: {message}")


# ---------------------------------------------------------------- the plan's rule


def refs_of(cue):
    return [cue] + [ref for ref in (HUNT, CLOCK) if ref != cue]


def role_of(cue, ref):
    roles = ["matched"] if ref == cue else []
    if ref in NAMES:
        roles.append("hunt-number" if ref == HUNT else "clock")
    return "+".join(roles)


def p_text(step):
    return f"{min(1.0, 2 * step / 201):.6f}"


def interpolate(lower, upper, target):
    """w and F from two bracketing points (a, f)."""
    w = (target - lower[0]) / (upper[0] - lower[0])
    return w, lower[1] + w * (upper[1] - lower[1])


def word_of(lo, hi):
    if hi < 0:
        return FEWER
    return MORE if lo > 0 else SAME


def nominal_word(more, fewer):
    """Exact two-sided binomial p of the split at one half, at .05."""
    n = more + fewer
    tail = sum(math.comb(n, i) for i in range(min(more, fewer) + 1))
    if min(1.0, 2 * tail / 2**n) > RATE:
        return "not-told-apart"
    return "more" if more > fewer else "fewer"


def level_word(a, b):
    return a if a == b else DISAGREE


# ---------------------------------------------------------------- the files


class Lines:
    """The lines of one file in order, with their numbers for a message."""

    def __init__(self, name, text):
        self.name = name
        self.lines = text.splitlines()
        self.at = 0

    def peek(self, start):
        return self.at < len(self.lines) and self.lines[self.at].startswith(start)

    def take(self, start):
        if self.at >= len(self.lines):
            fail(f"{self.name} ends where a line '{start}' is due")
        line = self.lines[self.at]
        self.at += 1
        if not line.startswith(start):
            fail(f"{self.name} line {self.at}: '{start}' is due, the file has '{line}'")
        return line

    def exact(self, want):
        line = self.take(want.split(" ", 1)[0])
        if line != want:
            fail(f"{self.name} line {self.at} does not follow: '{line}' should be '{want}'")

    def end(self):
        if self.at != len(self.lines):
            fail(f"{self.name} line {self.at + 1} is not expected: '{self.lines[self.at]}'")


def label(cue, share, size):
    return f"cue={cue} share={share} size={size}"


POINT = re.compile(r"t=(\d+) p=(\S+) a=(\d+) f=(\d+)$")


def parse_points(file, name):
    """The curve between 40 and 200 null studies: step by step, never falling."""
    points = {}
    while file.peek("POINT "):
        line = file.take(f"POINT {name}: ")
        found = POINT.search(line)
        if not found:
            fail(f"{file.name} line {file.at} has no point: '{line}'")
        t, a, f = int(found[1]), int(found[3]), int(found[4])
        if line != f"POINT {name}: t={t} p={p_text(t)} a={a} f={f}":
            fail(f"{file.name} line {file.at} is not a point of the grid: '{line}'")
        if not SHOWN[0] <= a <= SHOWN[1] or f > N:
            fail(f"{file.name} line {file.at} is outside 40 to 200 null studies: '{line}'")
        if points:
            last = max(points)
            if t != last + 1 or a < points[last][0] or f < points[last][1]:
                fail(f"{file.name} line {file.at} does not follow the point before it: '{line}'")
        points[t] = (a, f)
    if NOMINAL not in points:
        fail(f"{file.name} line {file.at}: no point at step {NOMINAL} for {name}")
    return points


def parse_bracket(file, name, target, points):
    """One F line, made again from its two points. Each has to be a point of the curve."""
    line = file.take(f"F {name} A={target} ")
    found = re.search(r" lower: t=(\d+) p=\S+ a=(\d+) f=(\d+) upper: t=(\d+) p=\S+ a=(\d+) f=(\d+)$", line)
    if not found:
        fail(f"{file.name} line {file.at} has no two points: '{line}'")
    t0, a0, f0, t1, a1, f1 = (int(piece) for piece in found.groups())
    if t1 != t0 + 1 or not a0 <= target < a1:
        fail(f"{file.name} line {file.at}: the two points do not bracket {target}: '{line}'")
    for t, point in ((t0, (a0, f0)), (t1, (a1, f1))):
        shown = SHOWN[0] <= point[0] <= SHOWN[1]
        if points.get(t) != (point if shown else None):
            fail(f"{file.name} line {file.at}: step {t} is not the POINT line of that step: '{line}'")
    w, value = interpolate((a0, f0), (a1, f1), target)
    want = (
        f"F {name} A={target} F={value:.2f} w={w:.4f} "
        f"lower: t={t0} p={p_text(t0)} a={a0} f={f0} upper: t={t1} p={p_text(t1)} a={a1} f={f1}"
    )
    if line != want:
        fail(f"{file.name} line {file.at} does not follow: '{line}' should be '{want}'")
    return {"F": value, "w": w, "lower": (t0, a0, f0), "upper": (t1, a1, f1)}


def parse_diff(file, key, ref, curves):
    """One D line, made again from the two curves, its printed interval and its printed split."""
    cue = key[0]
    line = file.take(f"D {label(*key)} ref={ref} ")
    found = re.search(r" interval=([+-]\d+\.\d\d)\.\.([+-]\d+\.\d\d) \[.* more=(\d+) fewer=(\d+) \[", line)
    if not found or float(found[1]) > float(found[2]):
        fail(f"{file.name} line {file.at} has no interval or no split of the plan's form: '{line}'")
    lo, hi, more, fewer = float(found[1]), float(found[2]), int(found[3]), int(found[4])
    mine, base = curves[(key, ref)], curves[(key, cue)]
    d = {target: mine["F"][target]["F"] - base["F"][target]["F"] for target in TARGETS}
    hit, matched = mine["points"][NOMINAL][1], base["points"][NOMINAL][1]
    if more - fewer != hit - matched or more > hit or fewer > matched:
        fail(f"{file.name} line {file.at}: the split does not give the two found counts at step 5: '{line}'")
    pair = {
        "D": d, "lo": lo, "hi": hi, "word": word_of(lo, hi), "found": hit, "matched": matched,
        "more": more, "fewer": fewer, "nominal": nominal_word(more, fewer),
        "null": mine["points"][NOMINAL][0], "null_matched": base["points"][NOMINAL][0],
        "F100": mine["F"][100]["F"], "F100_matched": base["F"][100]["F"],
    }
    body = (
        f"F100={pair['F100']:.2f} matched={pair['F100_matched']:.2f} D={d[100]:+.2f} "
        f"interval={lo:+.2f}..{hi:+.2f} [{pair['word']}] D80={d[80]:+.2f} D120={d[120]:+.2f} | "
        f"nominal found={hit} matched={matched} diff={more - fewer:+d} more={more} fewer={fewer} [{pair['nominal']}]"
    )
    pair["line"] = f"D {label(*key)} ref={ref} role={role_of(cue, ref)} {body}"
    pair["recount"] = f"R {label(*key)} ref={ref} {body}"
    if line != pair["line"]:
        fail(f"{file.name} line {file.at} does not follow: '{line}' should be '{pair['line']}'")
    return pair


def parse_roc(text):
    """(curves by (group, reference), pairs by (cue, share, size, reference))."""
    file = Lines("roc.txt", text)
    for line in ("tag-ref-roc", "CHECK B PASS", "CHECK N PASS", "CHECK P PASS"):
        file.exact(line)
    curves, pairs = {}, {}
    for g, key in enumerate(GROUPS):
        cue = key[0]
        file.exact(f"GROUP {label(*key)} nulls={NULL_N} plants={N} resamples=2000 key=830011,{g}")
        for ref in refs_of(cue):
            name = f"{label(*key)} ref={ref} role={role_of(cue, ref)}"
            points = parse_points(file, name)
            curves[(key, ref)] = {
                "points": points,
                "F": {target: parse_bracket(file, name, target, points) for target in TARGETS},
            }
        for ref in refs_of(cue)[1:]:
            pairs[key + (ref,)] = parse_diff(file, key, ref, curves)
    for cue in NEW_WORLDS:
        file.exact("HEADLINE " + pairs[(cue, "0.2", 7, HUNT)]["line"])
    for share in ("0.2", "0.5"):
        for ref in (HUNT, CLOCK):
            for level in (50, 75):
                a, b = (pairs[(f"L{level}{draw}", share, 7, ref)]["word"] for draw in "ab")
                role = role_of(None, ref)
                file.exact(f"LEVEL {level} share={share} size=7 ref={ref} role={role} a=[{a}] b=[{b}]: {level_word(a, b)}")
    file.end()
    # The two shares of a cue world are read on the same null studies.
    for cue in ("W0",) + NEW_WORLDS + ("W1",):
        for ref in refs_of(cue):
            low, half = ({t: a for t, (a, _f) in curves[((cue, share, 7), ref)]["points"].items()} for share in ("0.2", "0.5"))
            if low != half:
                fail(f"roc.txt: the null counts of cue={cue} ref={ref} differ between the two shares")
    return curves, pairs


def parse_checks(text, curves):
    """Every check passed, and the counts are those of step 5 on the curves. Returns records compared."""
    file = Lines("checks.txt", text)
    file.exact("tag-ref-roc checks")
    compared = 0

    def check_b(cue, share, size, count):
        refs = refs_of(cue)
        records = 2 * 14 * (len(refs) - 1) * count
        file.exact(
            f"CHECK B {label(cue, share, size)} refs={','.join(refs)} studies={count} "
            f"compared={records}/{records} differ=0 PASS"
        )
        return records

    for cue, size in NULL_GROUPS:
        compared += check_b(cue, "-", size, NULL_N)
        counts = [(ref, curves[((cue, "0.2", size), ref)]["points"][NOMINAL][0]) for ref in refs_of(cue)]
        file.exact(f"CHECK N {label(cue, '-', size)} of={NULL_N} " + " ".join(f"{r} {k}/{k}" for r, k in counts) + " PASS")
    for key in GROUPS:
        compared += check_b(*key, N)
        counts = [(ref, curves[(key, ref)]["points"][NOMINAL][1]) for ref in refs_of(key[0])]
        file.exact(f"CHECK P {label(*key)} of={N} " + " ".join(f"{r} {k}/{k}" for r, k in counts) + " PASS")
    file.end()
    return compared


def parse_recount(text, pairs):
    """Each R line is its D line. Returns how many."""
    file = Lines("recount.txt", text)
    for pair in pairs.values():
        file.exact(pair["recount"])
    file.exact(f"recount: {len(pairs)} of {len(pairs)} D lines the same; lines of roc.txt without a recount: 0")
    file.end()
    return len(pairs)


# ---------------------------------------------------------------- the predictions


def number(text):
    """The first number of a plan's cell. The plan writes a true minus sign."""
    return float(re.match(r"[+−]?\d+", text)[0].replace("−", "-"))


def cells_of(row):
    return [cell.strip().strip("`") for cell in row.strip("|").split("|")]


def verdict(right):
    return "cannot be told" if right is None else "right" if right else "wrong"


def plan_word(cell):
    """The word of a plan's cell without its remark."""
    for start, word in (("fewer", FEWER), ("more", MORE), ("not told apart", SAME)):
        if cell.startswith(start):
            return word
    return fail(f"no word in '{cell}'")


def judge(pair, word, d, limit):
    """The plan's rule for a pair: the same word, and D not more than `limit` away."""
    return pair["word"] == word and abs(pair["D"][100] - d) <= limit


def said(pair, d):
    return f"D {pair['D'][100]:+.2f}, {abs(pair['D'][100] - d):.2f} from it, {pair['word']}"


def prediction_rows(pairs):
    """One row per prediction: number in the plan, subject, the plan's words, the print, whether
    published counts had fixed the sign of its D before the run, and the verdict."""
    rows = []
    fixed = {key for _words, key, _bound in BOUNDS}

    def add(number_, subject, words, got, right, keys=()):
        known = [key in fixed for key in keys]
        sign = "-" if not keys else "yes" if all(known) else "no" if not any(known) else f"{sum(known)} of {len(known)}"
        rows.append((number_, subject, words, got, sign, verdict(right)))

    def pair_row(number_, subject, words, key, word, d, limit):
        add(number_, subject, words, said(pairs[key], d), judge(pairs[key], word, d, limit), [key])

    head = {cells_of(row)[0]: cells_of(row) for row in PLAN_HEADLINE}
    half = {cells_of(row)[0]: cells_of(row) for row in PLAN_HALF}

    for cue, cells in head.items():
        pair_row("1", f"{cue}, hunt number, share 0.2", f"table: {cells[3]}, {cells[4]}", (cue, "0.2", 7, HUNT),
                 plan_word(cells[4]), number(cells[3]), LOW_LIMIT)
    three = [pairs[(cue, "0.2", 7, HUNT)] for cue in ("L50a", "L75a", "L75b")]
    add("1", "L50a, L75a and L75b, hunt number", Q_SURVIVE, f"{sum(p['word'] == FEWER for p in three)} of 3 are fewer",
        all(p["word"] == FEWER for p in three), [(cue, "0.2", 7, HUNT) for cue in ("L50a", "L75a", "L75b")])
    moved = ", ".join(f"{p['D'][100] - (p['more'] - p['fewer']):+.2f}" for p in three)
    add("1", "What the null counts are worth", Q_REASON,
        f"D minus the nominal difference: {moved}; the plan gives no distance at which this fails", None)
    for cue, cells in head.items():
        pair_row("2", f"{cue}, clock, share 0.2", f"table: {cells[6]}, {cells[7]}", (cue, "0.2", 7, CLOCK),
                 plan_word(cells[7]), number(cells[6]), LOW_LIMIT)
    for cue, words, before in (("L75a", Q_L75A, "more"), ("L75b", Q_L75B, "not-told-apart")):
        pair = pairs[(cue, "0.2", 7, CLOCK)]
        add("2", f"{cue}, clock, the change of word", words, f"{pair['nominal']} at the nominal cut, {pair['word']}",
            pair["nominal"] == before and pair["word"] == FEWER, [(cue, "0.2", 7, CLOCK)])
    add("2", "The side of the clock's false alarms", Q_SIDE, "no program keeps the side of a study", None)

    def level(n, share, ref):
        return level_word(*(pairs[(f"L{n}{draw}", share, 7, ref)]["word"] for draw in "ab"))

    for n, words, want in ((50, Q_LEVEL_50, DISAGREE), (75, Q_LEVEL_75, FEWER)):
        got = [level(n, "0.2", ref) for ref in (HUNT, CLOCK)]
        add("3", f"Level {n}, share 0.2", words, f"hunt number: {got[0]}; clock: {got[1]}", got == [want, want],
            [(f"L{n}{draw}", "0.2", 7, ref) for ref in (HUNT, CLOCK) for draw in "ab"])
    pair = pairs[("W0", "0.2", 29, HUNT)]
    add("4", "W0 cues, hunt number, size 29", Q_29, said(pair, 19), pair["word"] == MORE and 10 <= pair["D"][100] <= 30,
        [("W0", "0.2", 29, HUNT)])
    pair_row("5", "W0 cues, hunt number, share 0.2", Q_W0_LOW, ("W0", "0.2", 7, HUNT), SAME, -29, LOW_LIMIT)
    pair_row("5", "W0 cues, hunt number, share 0.5", Q_W0_HALF, ("W0", "0.5", 7, HUNT), SAME, 23, HALF_LIMIT)
    pair = pairs[("W0", "0.5", 7, HUNT)]
    diff = pair["more"] - pair["fewer"]
    add("5", "W0 cues, share 0.5, why the word is lost", Q_W0_WHY, f"D {pair['D'][100]:+.2f} beside {diff:+d} at the nominal cut",
        pair["nominal"] == "more" and pair["word"] == SAME and pair["D"][100] >= diff)
    pair_row("6", "W1 cues, clock, share 0.2", Q_W1_LOW, ("W1", "0.2", 7, CLOCK), FEWER, -75, LOW_LIMIT)
    pair_row("6", "W1 cues, clock, share 0.5", Q_W1_HALF, ("W1", "0.5", 7, CLOCK), FEWER, -14, HALF_LIMIT)
    for at, ref in ((1, HUNT), (3, CLOCK)):
        for cue, cells in half.items():
            pair_row("7", f"{cue}, {NAMES[ref]}, share 0.5", f"table: {cells[at]}, {cells[at + 1]}", (cue, "0.5", 7, ref),
                     plan_word(cells[at + 1]), number(cells[at]), HALF_LIMIT)
    six = [pairs[(cue, "0.2", 7, ref)] for cue, ref in
           (("L50a", HUNT), ("L75a", HUNT), ("L75b", HUNT), ("L50a", CLOCK), ("L75a", CLOCK), ("L75b", CLOCK))]
    values = [p["D"][target] for p in six for target in (80, 120)]
    add("8", "Six headline pairs at 80 and 120", Q_SIDES, f"{sum(v < 0 for v in values)} of 12 below 0, the highest {max(values):+.2f}",
        all(v < 0 for v in values))
    for cue, cells in head.items():
        for at, name, value in (
            (1, "matched", pairs[(cue, "0.2", 7, HUNT)]["F100_matched"]),
            (2, "hunt number", pairs[(cue, "0.2", 7, HUNT)]["F100"]),
            (5, "clock", pairs[(cue, "0.2", 7, CLOCK)]["F100"]),
        ):
            away = abs(value - number(cells[at]))
            add("table", f"{cue}, F100 {name}", f"table: {cells[at]}", f"{value:.2f}, {away:.2f} from it", away <= F_LIMIT)
    for cue in NEW_WORLDS:
        for ref in (HUNT, CLOCK):
            pair = pairs[(cue, "0.2", 7, ref)]
            width = (pair["hi"] - pair["lo"]) / 2
            add("width", f"{cue}, {NAMES[ref]}, half width", "25 to 45", f"{width:.2f}", WIDTHS[0] <= width <= WIDTHS[1])
    return rows


# ---------------------------------------------------------------- the tables


def md(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        if len(row) != len(headers):
            fail(f"a row of {len(row)} cells under {len(headers)} headers: {row}")
        lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
    return lines


def interval(pair):
    return f"{pair['lo']:+.2f} to {pair['hi']:+.2f}"


def nominal(pair):
    return f"{pair['found']} against {pair['matched']}, {pair['nominal'].replace('-', ' ')}"


def move_of(diff, d):
    """Where D lies, seen from the nominal difference."""
    if diff * d < 0:
        return "changes sign"
    return "towards 0" if abs(d) < abs(diff) else "away from 0"


def plain(word):
    """The equal-rate word in the spelling of the nominal one."""
    return {FEWER: "fewer", MORE: "more", SAME: "not-told-apart"}[word]


def bound_rows(pairs):
    rows = []
    for words, key, bound in BOUNDS:
        d = pairs[key]["D"][100]
        kept = d >= bound if bound >= 0 else d <= bound
        rows.append(tuple(cell.strip() for cell in words.strip("|").split("|")) + (f"{d:+.2f}", "yes" if kept else "NO", pairs[key]["word"]))
    return rows


def direction_rows(pairs):
    """By reference: is the null count at step 5 above or below the matched one, and where does D lie."""
    rows = []
    for ref in (HUNT, CLOCK):
        for side, sign in (("above", 1), ("below", -1)):
            chosen = [p for k, p in pairs.items() if k[3] == ref and (p["null"] - p["null_matched"]) * sign > 0]
            lower = sum(p["D"][100] < p["more"] - p["fewer"] for p in chosen)
            higher = sum(p["D"][100] > p["more"] - p["fewer"] for p in chosen)
            rows.append((NAMES[ref], side, len(chosen), lower, higher))
    return rows


def centre_rows(pairs):
    """The plan's published mean scores beside the sign of D. Below the cue world's mean should go with fewer."""
    means = {name.strip("`"): number_text.rstrip(".") for name, number_text in (part.split() for part in Q_MEANS.split(", "))}
    value = {name: float(text.replace("−", "-")) for name, text in means.items()}
    rows = []
    agree = total = 0
    for ref in (HUNT, CLOCK):
        for cue in ("W0",) + NEW_WORLDS + ("W1",):
            keys = [k for k in pairs if k[0] == cue and k[3] == ref]
            if not keys:
                continue
            below = value[ref] < value[cue]
            same = [(pairs[k]["D"][100] < 0) == below for k in keys]
            agree += sum(same)
            total += len(same)
            shown = ", ".join(f"{pairs[k]['D'][100]:+.2f} ({k[1]}, {k[2]})" for k in keys)
            rows.append((cue, NAMES[ref], means[cue], means[ref], "below" if below else "above", shown, f"{sum(same)} of {len(same)}"))
    rows.append(("all", "both", "-", "-", "-", "-", f"{agree} of {total}"))
    return rows


def render(curves, pairs, compared, recounted):
    """(title, lines of a table), in the order of the page."""
    out = []

    def add(title, headers, rows):
        out.append((title, md(headers, rows)))

    def read(title, keys):
        add(title, ("Cue world", "Share", "Size", "Reference", "F100", "F100 matched", "D", "95% interval", "Word", "At the nominal cut"), [
            (k[0], k[1], k[2], NAMES[k[3]], f"{p['F100']:.2f}", f"{p['F100_matched']:.2f}", f"{p['D'][100]:+.2f}", interval(p), p["word"], nominal(p))
            for k, p in ((k, pairs[k]) for k in keys)
        ])

    read("Headline", [(cue, "0.2", 7, HUNT) for cue in NEW_WORLDS])
    rows = []
    for cue in NEW_WORLDS:
        for ref in refs_of(cue):
            e = curves[((cue, "0.2", 7), ref)]["F"][100]
            (t0, a0, f0), (t1, a1, f1) = e["lower"], e["upper"]
            rows.append((cue, "matched" if ref == cue else NAMES[ref], t0, a0, f0, t1, a1, f1, f"{e['w']:.4f}", f"{e['F']:.2f}"))
    add("The two cuts around 100 null studies, share 0.2",
        ("Cue world", "Reference", "Lower step", "a", "f", "Upper step", "a", "f", "w", "F100"), rows)
    for cue in NEW_WORLDS:
        points = {ref: curves[((cue, "0.2", 7), ref)]["points"] for ref in refs_of(cue)}
        add(f"Operating points, {cue}, 7 encounters, share 0.2", (
            "Step t", "p", "a matched", "f matched", "a hunt number", "f hunt number", "a clock", "f clock"), [
            (t, p_text(t)) + tuple(cell for ref in refs_of(cue) for cell in points[ref].get(t, ("not printed", "not printed")))
            for t in sorted({t for curve in points.values() for t in curve})
        ])
    read("The clock reference, share 0.2", [(cue, "0.2", 7, CLOCK) for cue in NEW_WORLDS])
    read("Share 0.5", [(cue, "0.5", 7, ref) for ref in (HUNT, CLOCK) for cue in NEW_WORLDS])
    read("W0 and W1 cues", [key for key in pairs if key[0] in ("W0", "W1")])

    def both(title, keys):
        add(title, ("Cue world", "Share", "Size", "Reference", "Null at step 5", "Null, matched", "Nominal difference", "Nominal word", "D", "95% interval", "Word", "D from the nominal difference"), [
            (k[0], k[1], k[2], NAMES[k[3]], p["null"], p["null_matched"], f"{p['more'] - p['fewer']:+d}", p["nominal"].replace("-", " "),
             f"{p['D'][100]:+.2f}", interval(p), p["word"], move_of(p["more"] - p["fewer"], p["D"][100]))
            for k, p in ((k, pairs[k]) for k in keys)
        ])

    ordered = [k for ref in (HUNT, CLOCK) for k in pairs if k[3] == ref]
    both("Nominal against equal rate, all pairs", ordered)
    both("Pairs whose word changes", [k for k in ordered if plain(pairs[k]["word"]) != pairs[k]["nominal"]])
    add("Words counted", ("Reference", "Reading", "fewer", "more", "told apart", "not told apart", "Pairs"), [
        (name, reading, words.count("fewer"), words.count("more"), len(words) - words.count("not-told-apart"),
         words.count("not-told-apart"), len(words))
        for name, refs in (("hunt number", (HUNT,)), ("clock", (CLOCK,)), ("both", (HUNT, CLOCK)))
        for reading, words in (
            ("nominal cut", [p["nominal"] for k, p in pairs.items() if k[3] in refs]),
            ("equal rate", [plain(p["word"]) for k, p in pairs.items() if k[3] in refs]),
        )
    ])
    add("Null counts and where D lies", ("Reference", "Null count at step 5 against the matched one", "Pairs", "D below the nominal difference", "D above it"),
        direction_rows(pairs))
    add("The centre of the chance scores and the sign of D", (
        "Cue world", "Reference", "Mean score, cue world", "Mean score, reference", "The reference lies", "D (share, size)", "D below 0 where the reference lies below, above 0 where above"),
        centre_rows(pairs))
    add("D at 80, 100 and 120 null studies", ("Cue world", "Share", "Size", "Reference", "D at 80", "D at 100", "D at 120", "Same sign", "Word at 100"), [
        (k[0], k[1], k[2], NAMES[k[3]]) + tuple(f"{pairs[k]['D'][t]:+.2f}" for t in TARGETS)
        + ("yes" if len({pairs[k]["D"][t] > 0 for t in TARGETS}) == 1 else "no", pairs[k]["word"])
        for k in ordered
    ])
    add("The two draws", ("Level", "Share", "Reference", "Draw a", "Draw b", "Reading"), [
        (n, share, NAMES[ref], a, b, level_word(a, b))
        for share in ("0.2", "0.5") for ref in (HUNT, CLOCK) for n in (50, 75)
        for a, b in [[pairs[(f"L{n}{draw}", share, 7, ref)]["word"] for draw in "ab"]]
    ])
    predictions = prediction_rows(pairs)
    add("Predictions", ("In the plan", "Subject", "The plan's words", "Printed", "Sign of D fixed before the run", "Verdict"), predictions)
    tally = [row[5] for row in predictions]
    known = sum(row[4] == "yes" and row[5] == "right" for row in predictions)
    add("Predictions counted", ("right", "of these, on a D whose sign was fixed before", "wrong", "cannot be told", "All"),
        [(tally.count("right"), known, tally.count("wrong"), tally.count("cannot be told"), len(tally))])
    add("Signs fixed before the run", ("Pair", "Bound on `D`", "D", "Inside the bound", "Word"), bound_rows(pairs))
    add("Checks and the recount", ("What", "Result"), [
        ("Check N, published null counts", f"{sum(len(refs_of(cue)) for cue, _size in NULL_GROUPS)} of 18 cells the same"),
        ("Check P, published found counts", f"{len(curves)} of 34 cells the same"),
        ("Check B, groups where only Rf differs", f"{len(NULL_GROUPS) + len(GROUPS)} of 20"),
        ("Check B, records compared", f"{compared:,}, 0 differ"),
        ("recount.txt, D lines", f"{recounted} of {len(pairs)} the same"),
    ])
    return out


def build(directory):
    texts = {}
    for name in OUTPUTS:
        path = Path(directory) / name
        if not path.exists():
            fail(f"{name} is missing")
        texts[name] = path.read_text()
    curves, pairs = parse_roc(texts["roc.txt"])
    compared = parse_checks(texts["checks.txt"], curves)
    recounted = parse_recount(texts["recount.txt"], pairs)
    lines = ["# Tables", "", "Printed by `table.py` from `roc.txt`, `checks.txt` and `recount.txt`."]
    for title, table in render(curves, pairs, compared, recounted):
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
