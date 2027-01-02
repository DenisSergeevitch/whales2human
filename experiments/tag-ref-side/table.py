#!/usr/bin/env python3
"""Print the tables of the side of p of the stranger references.

Reads side.txt, checks.txt and recount.txt. Writes tables.md. Standard library only.
No study is run. The same bytes on every run.

Made again by the rule of plan.md, from printed counts: the exact p and the lean of each
null cell from its falls and rises; the tallies per reference; `w` and every `G` from its
two printed bracketing points, and `Dg` from two such `G`; the word of each printed
interval; each of the 12 verdicts from the word and the lean; the counts and the word of
the headline. The found counts are held to checks.txt, and the NULL, DG, PAIR and HEADLINE
lines to recount.txt. The first line that does not follow stops the program with its file
and number.

Not made again: which two points bracket 50 null studies (beyond that they enclose the
target), and the resampled interval of `Dg`. Both need sides.txt and the resampling.
recount.py makes them again. `G40` and `G60` have no second count. The falls and rises of a
PLANTED line are held only to their sum (the found count of checks.txt); recount.txt has no
line for them, though recount.py makes `low` and `high` of those studies again and sides.txt
is held to it there.

    python3 -I experiments/tag-ref-side/test_table.py
    python3 -I experiments/tag-ref-side/table.py
    python3 -I experiments/tag-ref-side/table.py --check
"""

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATE = 0.05
TARGETS = (40, 50, 60)
CUES = ("W0", "L50a", "L50b", "L75a", "L75b", "W1")
HUNT, CLOCK = "W1", "W0"
NULLS = tuple((cue, 7) for cue in CUES) + (("W0", 29),)
GROUPS = tuple((cue, share, 7) for cue in CUES for share in ("0.2", "0.5")) + (("W0", "0.2", 29),)
NAMES = {"matched": "matched", "hunt-number": "hunt number", "clock": "clock"}
FEWER, MORE, SAME = "fewer", "more", "not told apart"
RISE, FALL, NONE = "leans to the rise side", "leans to the fall side", "no lean"
EXPLAINS, FAILS, OPEN = "explains", "fails", "cannot be told"
RIGHT, WRONG, UNKNOWN = "right", "wrong", "cannot be told"

# Words of plan.md, kept as they stand there. test_table.py holds each one against the plan.
Q_SIDE = "In each of the 34 planted cells at most 2% of the studies with `t ≤ 5` are rises."
Q_MATCHED = "leans in none of its 7 null cells."
Q_CLOCK_SIGN = "has more rises than falls in all 5 of its null cells."
Q_CLOCK_LEAN = "It leans to the rise side in 3: `L50a`, `L75a` and W1."
Q_HUNT_RISE = "leans to the rise side in none of its 6 null cells."
Q_HUNT_FALL = "It leans to the fall side in 2, both with W0 cues"
PLAN_LEANS = (
    "| hunt number | W0 | 7 | -0.089 | 44 and 69 | .024 | fall |",
    "| hunt number | `L50a` | 7 | +0.043 | 48 and 39 | .39 | none |",
    "| hunt number | `L50b` | 7 | -0.075 | 40 and 57 | .10 | none |",
    "| hunt number | `L75a` | 7 | +0.026 | 53 and 47 | .62 | none |",
    "| hunt number | `L75b` | 7 | +0.006 | 42 and 41 | 1.00 | none |",
    "| hunt number | W0 | 29 | -0.181 | 27 and 66 | < .001 | fall |",
    "| clock | `L50a` | 7 | +0.130 | 71 and 39 | .003 | rise |",
    "| clock | `L50b` | 7 | +0.011 | 63 and 61 | .93 | none |",
    "| clock | `L75a` | 7 | +0.112 | 80 and 49 | .008 | rise |",
    "| clock | `L75b` | 7 | +0.093 | 61 and 40 | .046 | none (toss-up) |",
    "| clock | W1 | 7 | +0.083 | 85 and 59 | .037 | rise |",
)
PLAN_PAIRS = (
    "| 1 | `L50a` | 0.2 | hunt number | -20 ± 48 | not told apart | none | cannot be told |",
    "| 2 | `L50a` | 0.2 | clock | -10 ± 58 | not told apart | rise | explains |",
    "| 3 | `L50a` | 0.5 | clock | -10 ± 21 | not told apart | rise | explains |",
    "| 4 | `L75a` | 0.2 | hunt number | -48 ± 41 | fewer | none | fails |",
    "| 5 | `L75a` | 0.2 | clock | +4 ± 49 | not told apart | rise | explains |",
    "| 6 | `L75a` | 0.5 | hunt number | -10 ± 12 | not told apart | none | cannot be told |",
    "| 7 | `L75a` | 0.5 | clock | -9 ± 18 | not told apart | rise | explains |",
    "| 8 | `L75b` | 0.2 | hunt number | -47 ± 41 | fewer | none | fails |",
    "| 9 | `L75b` | 0.2 | clock | -26 ± 44 | not told apart | none | cannot be told |",
    "| 10 | `L75b` | 0.5 | clock | -7 ± 12 | not told apart | none | cannot be told |",
    "| 11 | W1 | 0.2 | clock | -32 ± 50 | not told apart | rise | explains |",
    "| 12 | W1 | 0.5 | clock | -13 ± 11 | fewer | rise | fails |",
)
Q_HEADLINE = "The rival explains 5 of 12, fails in 3 and cannot be told in 4."
Q_NEITHER = "It is **not the main story** and is not wrong as the main story either: **neither**."
Q_REASON = "The hunt number lies close to them, so its deficit needs another cause."
Q_BELOW = "With W0 cues the lean of the hunt number helped it in T-5754, so its `Dg` lies below its `D`"
Q_W0_LOW = "-74 ± 48 at share 0.2 and size 7 (\"fewer\", where `D` was not told apart)"
Q_W0_HALF = "-19 ± 36 at share 0.5 (not told apart)"
Q_W0_29 = "0 ± 16 at size 29 (not told apart, where `D` was \"more\")"
Q_SIX = (
    "The other six (`L50a` hunt number at 0.5; `L50b`, both references and shares; `L75b` hunt number at 0.5) "
    "are not told apart."
)
Q_LIMITS = "or a `Dg` more than 30 away at share 0.2 and size 7, or more than 12 away elsewhere."
Q_COUNTS = "another verdict, or a count of 12 that is more than 2 away from the one written."
Q_RULE_LEAN = "another sign, side or number of leans than written, and each lean of the table is scored by itself."
QUOTES = (
    Q_SIDE, Q_MATCHED, Q_CLOCK_SIGN, Q_CLOCK_LEAN, Q_HUNT_RISE, Q_HUNT_FALL, Q_HEADLINE, Q_NEITHER, Q_REASON, Q_BELOW,
    Q_W0_LOW, Q_W0_HALF, Q_W0_29, Q_SIX, Q_LIMITS, Q_COUNTS, Q_RULE_LEAN,
)


def fail(message):
    raise SystemExit(f"STOP {message}")


# ---------------------------------------------------------------- the plan's rules


def refs_of(cue):
    return tuple(dict.fromkeys((cue, HUNT, CLOCK)))


def role_of(cue, ref):
    return "matched" if ref == cue else "hunt-number" if ref == HUNT else "clock"


def split_p(falls, rises):
    """Exact two-sided binomial p of the split against a half."""
    n = falls + rises
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(falls, rises) + 1)) / 2**n)


def lean_of(falls, rises):
    if split_p(falls, rises) > RATE or falls == rises:
        return NONE
    return RISE if rises > falls else FALL


def word_of(lo, hi):
    return FEWER if hi < 0 else MORE if lo > 0 else SAME


def verdict_of(word, lean):
    if word == FEWER:
        return FAILS
    return EXPLAINS if lean == RISE else OPEN


def headline_of(explains, fails):
    if explains >= 9 and fails <= 1:
        return "the rival is the main story"
    if fails >= 6:
        return "the rival is wrong as the main story"
    return "neither"


# ---------------------------------------------------------------- the files

KEY = r"cue=(?P<cue>\S+) share=(?P<share>\S+) size=(?P<size>\d+) ref=(?P<ref>\S+) role=(?P<role>\S+)"
NUM = r"[+-]?\d+\.\d\d"
SIDE_LINES = {
    "NULL": re.compile(
        r"NULL cue=(?P<cue>\S+) size=(?P<size>\d+) ref=(?P<ref>\S+) role=(?P<role>\S+) found=(?P<found>\d+)/2000 "
        r"falls=(?P<falls>\d+) rises=(?P<rises>\d+) split_p=(?P<p>\d\.\d{6}) \[(?P<lean>[^\]]+)\](?: \| (?P<beside>.+))?"
    ),
    "REFERENCE": re.compile(
        r"REFERENCE (?P<role>\S+) cells=(?P<cells>\d+) lean-rise=(?P<rise>\d+) lean-fall=(?P<fall>\d+) "
        r"no-lean=(?P<none>\d+) more-rises=(?P<more>\d+)"
    ),
    "GROUP": re.compile(r"GROUP cue=(?P<cue>\S+) share=(?P<share>\S+) size=(?P<size>\d+) resamples=2000 key=840017,(?P<g>\d+)"),
    "PLANTED": re.compile(r"PLANTED " + KEY + r" found=(?P<found>\d+)/1000 falls=(?P<falls>\d+) rises=(?P<rises>\d+)"),
    "G": re.compile(
        r"G " + KEY + r" A=(?P<target>\d+) G=(?P<G>\d+\.\d\d) w=(?P<w>\d\.\d{4}) "
        r"lower: step=(?P<c0>\d+) p=(?P<p0>\d\.\d{6}) a=(?P<a0>\d+) f=(?P<f0>\d+) "
        r"upper: step=(?P<c1>\d+) p=(?P<p1>\d\.\d{6}) a=(?P<a1>\d+) f=(?P<f1>\d+)"
    ),
    "DG": re.compile(
        r"DG " + KEY + rf" G50=(?P<G>{NUM}) matched=(?P<matched>{NUM}) Dg=(?P<Dg>{NUM}) "
        rf"interval=(?P<lo>{NUM})\.\.(?P<hi>{NUM}) \[(?P<word>[^\]]+)\] Dg40=(?P<Dg40>{NUM}) Dg60=(?P<Dg60>{NUM}) \| "
        rf"published D=(?P<D>{NUM}) interval=(?P<Dlo>{NUM})\.\.(?P<Dhi>{NUM}) \[(?P<Dword>[^\]]+)\] Dg-D=(?P<move>{NUM})"
    ),
    "PAIR": re.compile(
        r"PAIR (?P<n>\d+) " + KEY + r" Dg=\[(?P<word>[^\]]+)\] null=\[(?P<lean>[^\]]+)\] falls=(?P<falls>\d+) "
        r"rises=(?P<rises>\d+): (?P<verdict>.+)"
    ),
    "HEADLINE": re.compile(
        r"HEADLINE of=(?P<of>\d+) explains=(?P<explains>\d+) fails=(?P<fails>\d+) cannot-be-told=(?P<open>\d+): (?P<word>.+)"
    ),
}


def key_of(kind, f):
    if kind == "REFERENCE":
        return f["role"]
    if kind == "HEADLINE":
        return "HEADLINE"
    if kind == "PAIR":
        return int(f["n"])
    key = (f["cue"],) + ((f["share"],) if "share" in f else ()) + (int(f["size"]),)
    if kind != "GROUP":
        key += (f["ref"],)
    return key + ((int(f["target"]),) if kind == "G" else ())


def parse_side(text):
    """Every line by kind and key, with its number. An unknown or repeated line stops."""
    lines = text.splitlines()
    if lines[:4] != ["tag-ref-side", "CHECK B PASS", "CHECK P PASS", "CHECK C PASS"]:
        fail("side.txt line 1: the first four lines are not the title and three passed checks")
    out = {kind: {} for kind in SIDE_LINES}
    for n, line in enumerate(lines[4:], start=5):
        kind = line.split(" ", 1)[0]
        m = SIDE_LINES[kind].fullmatch(line) if kind in SIDE_LINES else None
        if m is None:
            fail(f"side.txt line {n}: not a line this program knows")
        f = m.groupdict()
        key = key_of(kind, f)
        if key in out[kind]:
            fail(f"side.txt line {n}: a second {kind} line for {key}")
        if "ref" in f and f["role"] != role_of(f["cue"], f["ref"]):
            fail(f"side.txt line {n}: the role {f['role']} is not the one of reference {f['ref']}")
        f["line"] = n
        for name in ("found", "falls", "rises", "a0", "a1", "f0", "f1", "c0", "c1"):
            if name in f:
                f[name] = int(f[name])
        out[kind][key] = f
    nulls = [(cue, size, ref) for cue, size in NULLS for ref in refs_of(cue)]
    planted = [group + (ref,) for group in GROUPS for ref in refs_of(group[0])]
    wanted = {
        "NULL": nulls,
        "REFERENCE": list(NAMES),
        "GROUP": list(GROUPS),
        "PLANTED": planted,
        "G": [key + (target,) for key in planted for target in TARGETS],
        "DG": [key for key in planted if key[3] != key[0]],
        "PAIR": list(range(1, 13)),
        "HEADLINE": ["HEADLINE"],
    }
    for kind, keys in wanted.items():
        if list(out[kind]) != keys:
            missing = [key for key in keys if key not in out[kind]]
            fail(f"side.txt: the {kind} lines are not the plan's: missing {missing[:1]}")
    return out


def hold(ok, f, what):
    if not ok:
        fail(f"side.txt line {f['line']}: {what}")


def check_side(s):
    """Make again what the printed counts give. Returns nothing and stops on the first misfit."""
    for key, f in s["NULL"].items():
        hold(f["found"] == f["falls"] + f["rises"], f, f"falls and rises do not add up to the found count of {key}")
        hold(f["p"] == f"{split_p(f['falls'], f['rises']):.6f}", f, f"split_p does not follow from the falls and rises of {key}")
        hold(f["lean"] == lean_of(f["falls"], f["rises"]), f, f"the lean does not follow from the falls and rises of {key}")
        beside = " ".join(f"D({share})={s['DG'][(key[0], share, key[1], key[2])]['D']}" for share in ("0.2", "0.5") if (key[0], share, key[1], key[2]) in s["DG"])
        hold((f["beside"] or "") == beside, f, f"the D beside {key} is not the published D of the DG lines")
    for role, f in s["REFERENCE"].items():
        mine = [c for c in s["NULL"].values() if c["role"] == role]
        leans = [c["lean"] for c in mine]
        want = [len(mine), leans.count(RISE), leans.count(FALL), leans.count(NONE), sum(c["rises"] > c["falls"] for c in mine)]
        hold([int(f[k]) for k in ("cells", "rise", "fall", "none", "more")] == want, f, f"the tally of the {role} reference does not follow from its null cells")
    for i, f in enumerate(s["GROUP"].values()):
        hold(int(f["g"]) == i, f, "the resampling key is not the plan's")
    for key, f in s["PLANTED"].items():
        hold(f["found"] == f["falls"] + f["rises"], f, f"falls and rises do not add up to the found count of {key}")
    exact = {}
    for key, f in s["G"].items():
        target = key[4]
        hold(f["c1"] == f["c0"] + 1 and f["a0"] <= target < f["a1"] and f["f0"] <= f["f1"], f, f"the two points do not enclose {target} null studies")
        hold((f["p0"], f["p1"]) == tuple(f"{c / 201:.6f}" for c in (f["c0"], f["c1"])), f, "a p is not its step over 201")
        for c, a, found in ((f["c0"], f["a0"], f["f0"]), (f["c1"], f["a1"], f["f1"])):
            if c == 5:
                counts = s["NULL"][(key[0], key[2], key[3])]["falls"], s["PLANTED"][key[:4]]["falls"]
                hold((a, found) == counts, f, "the point at step 5 is not the falls at the nominal cut")
        w = (target - f["a0"]) / (f["a1"] - f["a0"])
        exact[key] = f["f0"] + w * (f["f1"] - f["f0"])
        hold((f["w"], f["G"]) == (f"{w:.4f}", f"{exact[key]:.2f}"), f, "w or G does not follow from its two points")
    for key, f in s["DG"].items():
        own, base = ([exact[key[:3] + (ref, target)] for target in TARGETS] for ref in (key[3], key[0]))
        diffs = [a - b for a, b in zip(own, base)]
        hold((f["G"], f["matched"]) == (f"{own[1]:.2f}", f"{base[1]:.2f}"), f, "G50 is not the one of the G lines")
        hold([f["Dg40"], f["Dg"], f["Dg60"]] == [f"{d:+.2f}" for d in diffs], f, "Dg is not the difference of two G")
        hold(float(f["lo"]) <= float(f["hi"]), f, "the interval is turned round")
        hold(f["word"] == word_of(float(f["lo"]), float(f["hi"])), f, "the word of Dg does not follow from its interval")
        hold(f["Dword"] == word_of(float(f["Dlo"]), float(f["Dhi"])), f, "the word of the published D does not follow from its interval")
        hold(f["move"] == f"{diffs[1] - float(f['D']):+.2f}", f, "Dg-D is not the difference of the two")
    deficits = [key for key, f in s["DG"].items() if f["Dword"] == FEWER]
    for f, key in zip(s["PAIR"].values(), deficits + [None] * 12):
        hold((f["cue"], f["share"], int(f["size"]), f["ref"]) == key, f, "the pair is not the next one with a published word fewer")
        null = s["NULL"][(key[0], key[2], key[3])]
        hold(f["word"] == s["DG"][key]["word"], f, f"the word of Dg of pair {f['n']} is not the one of its DG line")
        hold((f["lean"], f["falls"], f["rises"]) == (null["lean"], null["falls"], null["rises"]), f, f"the null cell of pair {f['n']} is not the one of its NULL line")
        hold(f["verdict"] == verdict_of(f["word"], f["lean"]), f, f"the verdict of pair {f['n']} does not follow from its word and its lean")
    if len(deficits) != 12:
        fail("side.txt: the published words do not give 12 pairs with fewer")
    h = s["HEADLINE"]["HEADLINE"]
    verdicts = [f["verdict"] for f in s["PAIR"].values()]
    counts = [verdicts.count(v) for v in (EXPLAINS, FAILS, OPEN)]
    hold([int(h[k]) for k in ("of", "explains", "fails", "open")] == [12] + counts, h, "the counts of the headline do not follow from the 12 verdicts")
    hold(h["word"] == headline_of(*counts[:2]), h, "the word of the headline does not follow from its counts")


def parse_checks(text, s):
    """60 passed checks. The counts of check C are those of side.txt. Returns what was compared."""
    lines = text.splitlines()
    groups = [(cue, "-", size) for cue, size in NULLS] + list(GROUPS)
    if lines[:1] != ["tag-ref-side checks"] or len(lines) != 1 + 3 * len(groups):
        fail("checks.txt: not a title and 60 checks")
    records = steps = 0
    for i, (cue, share, size) in enumerate(groups):
        refs = refs_of(cue)
        kind, n = ("null", 2000) if share == "-" else ("planted", 1000)
        label = f"cue={cue} share={share} size={size}"
        compared = 28 * (len(refs) - 1) * n
        found = [s["NULL"][(cue, size, ref)] if share == "-" else s["PLANTED"][(cue, share, size, ref)] for ref in refs]
        want = (
            f"CHECK B {label} refs={','.join(refs)} studies={n} compared={compared}/{compared} differ=0 PASS",
            f"CHECK P {kind} {label} refs={','.join(refs)} steps={len(refs) * n} differ=0 PASS",
            f"CHECK C {kind} {label} of={n} " + " ".join(f"{ref} {f['found']}/{f['found']}" for ref, f in zip(refs, found)) + " PASS",
        )
        for j, line in enumerate(want):
            at = 1 + 3 * i + j
            if lines[at] != line:
                fail(f"checks.txt line {at + 1}: not the passed check {line.split()[1]} of {label} with the counts of side.txt")
        records += compared
        steps += len(refs) * n
    return {"records": records, "steps": steps}


def parse_recount(text, s):
    """Every line says `same`, and repeats the numbers of side.txt."""
    dashed = {FEWER: "fewer", MORE: "more", SAME: "not-told-apart", EXPLAINS: EXPLAINS, FAILS: FAILS, OPEN: "cannot-be-told"}
    short = {RISE: "rise", FALL: "fall", NONE: "none"}
    want = ["tag-ref-side recount"]
    for cue, share, size in [(cue, "-", size) for cue, size in NULLS] + list(GROUPS):
        n = 2000 if share == "-" else 1000
        want += [f"SIDES cue={cue} share={share} size={size} ref={ref} studies={n} same={n}/{n} same" for ref in refs_of(cue)]
    want.append("recount of sides: 52 of 52 cells the same")
    for f in s["NULL"].values():
        want.append(
            f"NULL cue={f['cue']} size={f['size']} ref={f['ref']} falls={f['falls']} rises={f['rises']} split_p={f['p']} "
            f"lean={short[f['lean']]} run=[{f['lean']}] same"
        )
    want.append("recount of null cells: 18 of 18 the same")
    for f in s["DG"].values():
        want.append(
            f"DG cue={f['cue']} share={f['share']} size={f['size']} ref={f['ref']} G50={f['G']} matched={f['matched']} "
            f"Dg={f['Dg']} interval={f['lo']}..{f['hi']} {dashed[f['word']]} run=[{f['word']}] same"
        )
    want.append("recount of pairs: 21 of 21 the same")
    for f in s["PAIR"].values():
        want.append(
            f"PAIR {f['n']} cue={f['cue']} share={f['share']} ref={f['ref']} Dg={dashed[f['word']]} null={short[f['lean']]}: "
            f"{dashed[f['verdict']]} run=[{f['verdict']}] same"
        )
    want.append("recount of verdicts: 12 of 12 the same")
    h = s["HEADLINE"]["HEADLINE"]
    want.append(f"HEADLINE of=12 explains={h['explains']} fails={h['fails']} cannot-be-told={h['open']}: {h['word']} run=[{h['word']}] same")
    lines = text.splitlines()
    for n, (line, mine) in enumerate(zip(lines, want), start=1):
        if "DIFFERENT" in line:
            fail(f"recount.txt line {n}: the second count is different from the run")
        if line != mine:
            fail(f"recount.txt line {n}: not the second count of the same line of side.txt")
    if len(lines) != len(want):
        fail("recount.txt: a line is missing or there is one too many")


# ---------------------------------------------------------------- the predictions


def cells_of(row):
    return [cell.strip().strip("`") for cell in row.strip("|").split("|")]


def verdict(ok):
    return RIGHT if ok else WRONG


def pair_of(key, s):
    f = s["DG"][key]
    return float(f["Dg"]), f["word"]


def judge_pair(key, d, word, s):
    """The plan's rule for 5 and 7: the word, and 30 or 12 studies. Returns (printed, verdict)."""
    got, got_word = pair_of(key, s)
    if d is None:
        return f"Dg {got:+.2f}, {got_word}", verdict(got_word == word)
    limit = 30 if (key[1], key[2]) == ("0.2", 7) else 12
    away = abs(got - d)
    return f"Dg {got:+.2f}, {away:.2f} from it (limit {limit}), {got_word}", verdict(got_word == word and away <= limit)


def prediction_rows(s):
    rows = []

    def add(part, subject, words, printed, result):
        rows.append([part, subject, words, printed, result])

    by_role = {role: [f for f in s["NULL"].values() if f["role"] == role] for role in NAMES}
    worst = max(s["PLANTED"].values(), key=lambda f: f["rises"] / f["found"])
    share = worst["rises"] / worst["found"]
    add("1", "The silence side", Q_SIDE, f"the largest share is {worst['rises']} of {worst['found']}, {100 * share:.2f}%", verdict(share <= 0.02))

    def leaning(role, lean):
        return [f for f in by_role[role] if f["lean"] == lean]

    def names(found):
        return ", ".join(f"{f['cue']} at {f['size']}" for f in found) or "none"

    n = sum(f["lean"] != NONE for f in by_role["matched"])
    add("2", "Matched, leans", Q_MATCHED, f"{n} of 7", verdict(n == 0))
    n = sum(f["rises"] > f["falls"] for f in by_role["clock"])
    add("3", "Clock, more rises than falls", Q_CLOCK_SIGN, f"{n} of 5", verdict(n == 5))
    found = leaning("clock", RISE)
    add("3", "Clock, leans to the rise side", Q_CLOCK_LEAN, f"{len(found)} of 5: {names(found)}", verdict([f["cue"] for f in found] == ["L50a", "L75a", "W1"]))
    found = leaning("hunt-number", RISE)
    add("4", "Hunt number, leans to the rise side", Q_HUNT_RISE, f"{len(found)} of 6: {names(found)}", verdict(not found))
    found = leaning("hunt-number", FALL)
    add("4", "Hunt number, leans to the fall side", Q_HUNT_FALL, f"{len(found)} of 6: {names(found)}", verdict([f["cue"] for f in found] == ["W0", "W0"]))
    for row in PLAN_LEANS:
        name, cue, size, _gap, split, _p, lean = cells_of(row)
        f = s["NULL"][(cue, int(size), HUNT if name == "hunt number" else CLOCK)]
        want = {"rise": RISE, "fall": FALL, "none": NONE}[lean.split()[0]]
        add("4" if name == "hunt number" else "3", f"{cue}, size {size}, {name}", f"table: rises and falls {split}, lean {lean}",
            f"{f['rises']} and {f['falls']}, {f['lean']}", verdict(f["lean"] == want))
    widest = []
    later = []
    for row in PLAN_PAIRS:
        n, cue, share, name, guess, word, _lean, rival = cells_of(row)
        key = (cue, share, 7, HUNT if name == "hunt number" else CLOCK)
        d, half = (float(x) for x in guess.split(" ± "))
        printed, result = judge_pair(key, d, word, s)
        add("5", f"Pair {n}: {cue}, {share}, {name}", f"table: {guess}, {word}", printed, result)
        got = s["PAIR"][int(n)]["verdict"]
        later.append(["5", f"Pair {n}: the rival", f"table: {rival}", got, verdict(got == rival)])
        f = s["DG"][key]
        widest.append(abs((float(f["hi"]) - float(f["lo"])) / 2 - half))
    rows += later
    add("5", "The 12 half widths", "the numbers after ± in the table",
        f"at most {max(widest):.1f} from the printed half widths; the plan gives no distance at which this fails", UNKNOWN)
    h = s["HEADLINE"]["HEADLINE"]
    counts = [int(h[k]) for k in ("explains", "fails", "open")]
    add("6", "The headline", f"{Q_HEADLINE} {Q_NEITHER}", f"{counts[0]}, {counts[1]} and {counts[2]}: {h['word']}; the largest distance is {max(abs(a - b) for a, b in zip(counts, (5, 3, 4)))} (limit 2)",
        verdict(h["word"] == "neither" and all(abs(a - b) <= 2 for a, b in zip(counts, (5, 3, 4)))))
    hunts = [f for f in s["PAIR"].values() if f["role"] == "hunt-number"]
    n = sum(f["verdict"] == EXPLAINS for f in hunts)
    add("6", "The reason, hunt number", Q_REASON, f"the rival explains {n} of its {len(hunts)} pairs", verdict(n == 0))
    w0 = [("W0", "0.2", 7, HUNT), ("W0", "0.5", 7, HUNT), ("W0", "0.2", 29, HUNT)]
    moves = [float(s["DG"][key]["move"]) for key in w0]
    add("7", "W0 cues, hunt number", Q_BELOW, "Dg-D " + ", ".join(f"{m:+.2f}" for m in moves) + f": below in {sum(m < 0 for m in moves)} of 3", verdict(all(m < 0 for m in moves)))
    for key, d, word, words in zip(w0, (-74, -19, 0), (FEWER, SAME, SAME), (Q_W0_LOW, Q_W0_HALF, Q_W0_29)):
        add("7", f"W0, {key[1]}, size {key[2]}, hunt number", words, *judge_pair(key, d, word, s))
    for key in (("L50a", "0.5", 7, HUNT), ("L50b", "0.2", 7, HUNT), ("L50b", "0.2", 7, CLOCK), ("L50b", "0.5", 7, HUNT), ("L50b", "0.5", 7, CLOCK), ("L75b", "0.5", 7, HUNT)):
        add("7", f"{key[0]}, {key[1]}, {NAMES[role_of(key[0], key[3])]}", "one of \"the other six\": not told apart", *judge_pair(key, None, SAME, s))
    return rows


def tally_rows(rows):
    out = []
    for part in sorted({row[0] for row in rows}) + ["all"]:
        mine = [row[4] for row in rows if part in (row[0], "all")]
        out.append([part, len(mine)] + [mine.count(v) for v in (RIGHT, WRONG, UNKNOWN)])
    return out


# ---------------------------------------------------------------- read after the results


def pair_lines(s):
    return [(f, s["DG"][(f["cue"], f["share"], int(f["size"]), f["ref"])]) for f in s["PAIR"].values()]


def inside(d):
    return float(d["lo"]) <= float(d["D"]) <= float(d["hi"])


def wider(d):
    return float(d["hi"]) - float(d["lo"]) > float(d["Dhi"]) - float(d["Dlo"])


def after_rows(s):
    """Tallies over the 12 pairs that the plan does not have. They decide nothing."""
    pairs = pair_lines(s)
    sets = (pairs, [x for x in pairs if x[0]["verdict"] == EXPLAINS], [x for x in pairs if x[0]["verdict"] == OPEN], [x for x in pairs if x[0]["verdict"] == FAILS])
    tests = (
        ("Dg below 0", lambda d: float(d["Dg"]) < 0),
        ("Dg below 0 at 40, at 50 and at 60 null studies", lambda d: all(float(d[k]) < 0 for k in ("Dg40", "Dg", "Dg60"))),
        ("published D inside the interval of Dg", inside),
        ("not told apart, and published D inside the interval of Dg", lambda d: d["word"] == SAME and inside(d)),
        ("Dg above the published D", lambda d: float(d["move"]) > 0),
        ("interval of Dg wider than that of D", wider),
    )
    return [[name] + [f"{sum(test(d) for _f, d in group)} of {len(group)}" for group in sets] for name, test in tests]


def lean_rows(s):
    """How many null cells lean, beside how many a fair split would give at most."""
    cells = list(s["NULL"].values())
    used = {(f["cue"], int(f["size"]), f["ref"]) for f in s["PAIR"].values()}
    groups = (
        ("matched", [f for f in cells if f["role"] == "matched"]),
        ("mismatched", [f for f in cells if f["role"] != "matched"]),
        ("mismatched, used by the 12 pairs", [f for key, f in s["NULL"].items() if key in used]),
    )
    out = []
    for name, mine in groups:
        leans = [f["lean"] for f in mine]
        out.append([name, len(mine), leans.count(RISE), leans.count(FALL), leans.count(NONE), f"{RATE * len(mine):.2f}"])
    return out


def part_rows(s):
    """The word of Dg, the lean and the verdict over the 12 pairs, in all and by reference."""
    pairs = list(s["PAIR"].values())
    groups = (pairs, [f for f in pairs if f["role"] == "hunt-number"], [f for f in pairs if f["role"] == "clock"])
    parts = (("Dg", "word", (FEWER, SAME, MORE)), ("the null cell", "lean", (RISE, NONE, FALL)), ("the rival", "verdict", (EXPLAINS, FAILS, OPEN)))
    return [
        [f"{name}: {value}"] + [f"{sum(f[field] == value for f in group)} of {len(group)}" for group in groups]
        for name, field, values in parts for value in values
    ]


# ---------------------------------------------------------------- printing


def md(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    return lines + ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]


def span(lo, hi):
    return f"{lo} to {hi}"


def render(s, compared):
    out = ["# Tables", "", "Printed by `table.py` from `side.txt`, `checks.txt` and `recount.txt`."]

    def table(title, headers, rows):
        out.extend(["", f"## {title}", ""] + md(headers, rows))

    table("The checks and the second count", ["What", "Result"], [
        ["Check B, groups where only Rf differs", "20 of 20"],
        ["Check B, records compared", f"{compared['records']:,}, 0 differ"],
        ["Check P, two-sided steps equal to those of T-5754", f"{compared['steps']:,} of {compared['steps']:,}"],
        ["Check C, null counts of 2,000 at the nominal cut", "18 of 18 cells the same"],
        ["Check C, found counts of 1,000 at the nominal cut", "34 of 34 cells the same"],
        ["recount.txt, low and high", "52 of 52 cells the same"],
        ["recount.txt, null cells", "18 of 18 the same"],
        ["recount.txt, pairs", "21 of 21 the same"],
        ["recount.txt, verdicts", "12 of 12 the same"],
        ["recount.txt, headline", "the same"],
    ])

    rows = []
    for group in GROUPS:
        row = list(group)
        for ref in (group[0], HUNT, CLOCK):
            f = s["PLANTED"][group + (ref,)]
            row.append("the matched cell" if ref == group[0] and len(row) > 3 else f"{f['falls']} and {f['rises']}")
        rows.append(row)
    table("Planted studies found at the nominal cut, falls and rises", ["Cue world", "Share", "Size", "Matched", "Hunt number", "Clock"], rows)

    table("Reading 1: the false alarms of the 18 null cells", ["Cue world", "Size", "Reference", "Found of 2,000", "Falls", "Rises", "Split p", "Lean"], [
        [f["cue"], f["size"], NAMES[f["role"]], f["found"], f["falls"], f["rises"], f["p"], f["lean"]] for f in s["NULL"].values()
    ])
    table("Reading 1: by reference", ["Reference", "Null cells", "Lean to the rise side", "Lean to the fall side", "No lean", "More rises than falls"], [
        [NAMES[role]] + [f[k] for k in ("cells", "rise", "fall", "none", "more")] for role, f in s["REFERENCE"].items()
    ])
    table("Leans, and how many at most by chance", ["Null cells", "Cells", "Lean to the rise side", "Lean to the fall side", "No lean", "Expected by chance, at most"], lean_rows(s))

    table("Reading 2: the 21 pairs", ["Cue world", "Share", "Size", "Reference", "G50", "G50 matched", "Dg", "95% interval", "Word", "D of T-5754", "95% interval", "Word", "Dg-D"], [
        [f["cue"], f["share"], f["size"], NAMES[f["role"]], f["G"], f["matched"], f["Dg"], span(f["lo"], f["hi"]), f["word"], f["D"], span(f["Dlo"], f["Dhi"]), f["Dword"], f["move"]]
        for f in s["DG"].values()
    ])
    table("The test of the rival: the 12 pairs", ["#", "Cue world", "Share", "Reference", "Dg", "95% interval", "Word of Dg", "D of T-5754", "95% interval", "Falls and rises, null cell", "Lean", "The rival"], [
        [f["n"], f["cue"], f["share"], NAMES[f["role"]], d["Dg"], span(d["lo"], d["hi"]), f["word"], d["D"], span(d["Dlo"], d["Dhi"]), f"{f['falls']} and {f['rises']}", f["lean"], f["verdict"]]
        for f, d in pair_lines(s)
    ])
    table("The parts of the test", ["Pairs with", "All 12", "Hunt number", "Clock"], part_rows(s))
    h = s["HEADLINE"]["HEADLINE"]
    table("The headline", ["The rival", "Pairs of 12", "Main story needs", "Wrong as the main story needs"], [
        ["explains", h["explains"], "at least 9", "-"],
        ["fails", h["fails"], "at most 1", "at least 6"],
        ["cannot be told", h["open"], "-", "-"],
        ["the word", h["word"], "-", "-"],
    ])
    table("Read after the results: the 12 pairs", ["Pairs with", "All 12", "Explained", "Cannot be told", "Failed"], after_rows(s))
    table("Dg of the 12 pairs at 40, 50 and 60 null studies", ["#", "Cue world", "Share", "Reference", "Dg at 40", "Dg at 50", "Dg at 60"], [
        [f["n"], f["cue"], f["share"], NAMES[f["role"]], d["Dg40"], d["Dg"], d["Dg60"]] for f, d in pair_lines(s)
    ])
    used = {(f["cue"], f["share"], int(f["size"]), f["ref"]) for f in s["PAIR"].values()}
    table("The other 9 pairs", ["Cue world", "Share", "Size", "Reference", "D of T-5754", "Word", "Dg", "Word", "Falls and rises, null cell", "Lean"], [
        [f["cue"], f["share"], f["size"], NAMES[f["role"]], f["D"], f["Dword"], f["Dg"], f["word"]]
        + [f"{c['falls']} and {c['rises']}", c["lean"]]
        for key, f in s["DG"].items() if key not in used for c in [s["NULL"][(key[0], key[2], key[3])]]
    ])
    rows = prediction_rows(s)
    table("Predictions one by one", ["In the plan", "Subject", "The plan's words", "Printed", "Verdict"], rows)
    table("Predictions counted", ["In the plan", "Rows", "Right", "Wrong", "Cannot be told"], tally_rows(rows))
    return "\n".join(out) + "\n"


def build(directory):
    texts = {}
    for name in ("side.txt", "checks.txt", "recount.txt"):
        path = Path(directory) / name
        if not path.exists():
            fail(f"{name} is missing")
        texts[name] = path.read_text()
    s = parse_side(texts["side.txt"])
    check_side(s)
    compared = parse_checks(texts["checks.txt"], s)
    parse_recount(texts["recount.txt"], s)
    return render(s, compared)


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
