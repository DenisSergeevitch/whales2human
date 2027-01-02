#!/usr/bin/env python3
"""Tests of table.py. Standard library only. No study is run.

    python3 -I experiments/tag-ref-side/test_table.py

The committed outputs are read and copied into a temporary folder. No test writes into the
task folder, and the last one holds its files to the bytes they had at the start.
"""

import contextlib
import copy
import io
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import table  # noqa: E402

HERE = Path(__file__).resolve().parent
INPUTS = ("side.txt", "checks.txt", "recount.txt")


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def committed():
    """The files of the task folder. Python's own cache is not one of them."""
    return {path.name: path.read_bytes() for path in HERE.iterdir() if path.is_file()}


def real():
    return table.parse_side((HERE / "side.txt").read_text())


def message_of(function):
    try:
        function()
    except SystemExit as stop:
        return str(stop)
    return "nothing stopped"


def build_changed(name, edit):
    """The program on copies of the real outputs, one of them edited. Returns its message."""
    with tempfile.TemporaryDirectory() as folder:
        for other in INPUTS:
            text = (HERE / other).read_text()
            if other == name:
                changed = edit(text)
                if changed == text:
                    raise SystemExit(f"FAIL the edit of {name} changed nothing")
                text = changed
            (Path(folder) / other).write_text(text)
        return message_of(lambda: table.build(folder))


def line_number(name, start):
    at = [n for n, line in enumerate((HERE / name).read_text().splitlines(), start=1) if line.startswith(start)]
    if len(at) != 1:
        raise SystemExit(f"FAIL {len(at)} lines of {name} start with {start!r}")
    return at[0]


def stops(name, start, old, new, words):
    """One contradictory line. The message must name its file, its number and what is wrong."""
    at = line_number(name, start)

    def edit(text):
        lines = text.split("\n")
        if lines[at - 1].count(old) != 1:
            raise SystemExit(f"FAIL {old!r} is not once in {lines[at - 1]!r}")
        lines[at - 1] = lines[at - 1].replace(old, new)
        return "\n".join(lines)

    got = build_changed(name, edit)
    if not got.startswith(f"STOP {name} line {at}: ") or words not in got:
        raise SystemExit(f"FAIL {start} {old} -> {new}: {got}")
    print(f"ok stops at {name} line {at}: {words}")


# ---------------------------------------------------------------- the rules


def test_rules():
    """A turned side, a limit off by one, or a verdict without its lean."""
    check("the exact p by hand: 1 and 7", table.split_p(1, 7), 2 * 9 / 256)
    check("an even split, and none", (table.split_p(5, 5), table.split_p(0, 0)), (1.0, 1.0))
    check("the lean on hand-made counts", [table.lean_of(*pair) for pair in ((40, 60), (39, 61), (61, 39), (0, 0), (0, 6), (6, 0), (0, 5))],
          [table.NONE, table.RISE, table.FALL, table.NONE, table.RISE, table.FALL, table.NONE])
    check("the word of an interval, also at 0", [table.word_of(*pair) for pair in ((-3, -0.01), (-3, 0.0), (0.0, 3), (0.01, 3))],
          [table.FEWER, table.SAME, table.SAME, table.MORE])
    words, leans = (table.FEWER, table.SAME, table.MORE), (table.RISE, table.FALL, table.NONE)
    check("the verdicts", [[table.verdict_of(word, lean) for word in words] for lean in leans],
          [["fails", "explains", "explains"], ["fails", "cannot be told", "cannot be told"], ["fails", "cannot be told", "cannot be told"]])
    main_story, wrong = "the rival is the main story", "the rival is wrong as the main story"
    check("the headline at its limits", [table.headline_of(*pair) for pair in ((9, 1), (8, 1), (9, 2), (0, 6), (0, 5), (7, 2))],
          [main_story, "neither", "neither", wrong, "neither", "neither"])


def test_parser():
    s = real()
    check("the lines of each kind", {kind: len(found) for kind, found in s.items()},
          {"NULL": 18, "REFERENCE": 3, "GROUP": 13, "PLANTED": 34, "G": 102, "DG": 21, "PAIR": 12, "HEADLINE": 1})
    f = s["DG"][("L50a", "0.2", 7, "W0")]
    check("a DG line", (f["Dg"], f["lo"], f["hi"], f["word"], f["D"], f["Dword"], f["move"]), ("-9.27", "-59.26", "+49.17", "not told apart", "-94.54", "fewer", "+85.27"))
    f = s["NULL"][("W0", 29, "W1")]
    check("a NULL line", (f["role"], f["falls"], f["rises"], f["lean"]), ("hunt-number", 66, 27, table.FALL))
    table.check_side(s)
    print("ok every printed line of side.txt follows from its counts")


def test_plan_words():
    plan = (HERE / "plan.md").read_text()
    for words in table.QUOTES + table.PLAN_LEANS + table.PLAN_PAIRS:
        if words not in plan:
            raise SystemExit(f"FAIL not in plan.md: {words}")
    print("ok every quoted prediction stands in plan.md")


# ---------------------------------------------------------------- the predictions


def verdicts(s):
    return {row[1]: row[4] for row in table.prediction_rows(s)}


def changed(kind, key, **fields):
    s = copy.deepcopy(real())
    for name, value in fields.items():
        if name not in s[kind][key]:
            raise SystemExit(f"FAIL no field {name}")
        s[kind][key][name] = value
    return s


def test_predictions():
    """A verdict turned round, a limit off, or a prediction that reads another cell."""
    now = verdicts(real())
    wrong = {
        "Clock, more rises than falls", "Clock, leans to the rise side", "Hunt number, leans to the rise side", "Hunt number, leans to the fall side",
        "W0, size 7, hunt number", "L50a, size 7, hunt number", "L75a, size 7, hunt number", "W1, size 7, clock",
        "Pair 1: L50a, 0.2, hunt number", "Pair 4: L75a, 0.2, hunt number", "Pair 8: L75b, 0.2, hunt number", "Pair 11: W1, 0.2, clock",
        "Pair 1: the rival", "Pair 4: the rival", "Pair 6: the rival", "Pair 8: the rival", "Pair 11: the rival",
        "The reason, hunt number", "W0 cues, hunt number", "W0, 0.2, size 7, hunt number", "W0, 0.5, size 7, hunt number",
    }
    check("the wrong ones", {name for name, v in now.items() if v == "wrong"}, wrong)
    check("the one without a limit", [name for name, v in now.items() if v == "cannot be told"], ["The 12 half widths"])
    check("54 rows, each with its own subject", (len(now), len(table.prediction_rows(real()))), (54, 54))

    L50A, W1 = ("L50a", "0.2", 7, "W1"), ("W1", "0.2", 7, "W0")
    for name, subject, s, want in (
        ("a share of 2% is right", "The silence side", changed("PLANTED", ("W0", "0.2", 7, "W0"), falls=392, rises=8, found=400), "right"),
        ("a share above 2% is wrong", "The silence side", changed("PLANTED", ("W0", "0.2", 7, "W0"), falls=391, rises=9, found=400), "wrong"),
        ("a matched lean is wrong", "Matched, leans", changed("NULL", ("L50b", 7, "L50b"), lean=table.FALL), "wrong"),
        ("five clock cells with more rises", "Clock, more rises than falls", changed("NULL", ("L50b", 7, "W0"), rises=68), "right"),
        ("the three clock leans", "Clock, leans to the rise side", changed("NULL", ("W1", 7, "W0"), lean=table.RISE), "right"),
        ("the lean of one cell", "W1, size 7, clock", changed("NULL", ("W1", 7, "W0"), lean=table.RISE), "right"),
        ("the two falls of hunt number", "Hunt number, leans to the fall side", changed("NULL", ("W0", 7, "W1"), lean=table.FALL), "right"),
        ("30 away is right", "Pair 1: L50a, 0.2, hunt number", changed("DG", L50A, Dg="+10.00"), "right"),
        ("more than 30 is wrong", "Pair 1: L50a, 0.2, hunt number", changed("DG", L50A, Dg="+10.01"), "wrong"),
        ("the word alone makes it wrong", "Pair 11: W1, 0.2, clock", changed("DG", W1, word=table.SAME), "right"),
        ("12 is the limit at share 0.5", "Pair 12: W1, 0.5, clock", changed("DG", ("W1", "0.5", 7, "W0"), Dg="-25.01"), "wrong"),
        ("12 is the limit at size 29", "W0, 0.2, size 29, hunt number", changed("DG", ("W0", "0.2", 29, "W1"), Dg="+12.01"), "wrong"),
        ("a verdict of a pair", "Pair 8: the rival", changed("PAIR", 8, verdict="fails"), "right"),
        ("a count of the headline 3 away", "The headline", changed("HEADLINE", "HEADLINE", explains="8"), "wrong"),
        ("another headline", "The headline", changed("HEADLINE", "HEADLINE", word="the rival is the main story"), "wrong"),
        ("all three below D", "W0 cues, hunt number", changed("DG", ("W0", "0.2", 7, "W1"), move="-0.01"), "right"),
        ("one of the other six", "L50b, 0.2, clock", changed("DG", ("L50b", "0.2", 7, "W0"), word=table.MORE), "wrong"),
    ):
        check(name, verdicts(s)[subject], want)
    rows = table.tally_rows(table.prediction_rows(real()))
    check("the count of the verdicts", rows[-1], ["all", 54, 32, 21, 1])
    check("the parts add up", [sum(row[i] for row in rows[:-1]) for i in range(1, 5)], rows[-1][1:])


def test_read_after():
    """A tally over other pairs, or with its sign turned."""
    rows = {row[0]: row[1:] for row in table.after_rows(real())}
    check("Dg below 0", rows["Dg below 0"], ["11 of 12", "6 of 7", "3 of 3", "2 of 2"])
    check("published D inside the interval of Dg", rows["published D inside the interval of Dg"], ["9 of 12", "4 of 7", "3 of 3", "2 of 2"])
    check("and not told apart", rows["not told apart, and published D inside the interval of Dg"], ["7 of 12", "4 of 7", "3 of 3", "0 of 2"])
    check("wider intervals", rows["interval of Dg wider than that of D"][0], "9 of 12")
    key = ("L50a", "0.2", 7, "W1")
    s = changed("DG", key, Dg="-0.01", Dg40="-0.01", lo="-46.87", move="-0.01")
    rows = {row[0]: row[1:] for row in table.after_rows(s)}
    check("one changed pair moves each tally it should", [rows[name][0] for name in rows], ["12 of 12", "10 of 12", "10 of 12", "8 of 12", "11 of 12", "9 of 12"])
    parts = {row[0]: row[1:] for row in table.part_rows(real())}
    check("the parts of the test", [parts[name] for name in ("Dg: fewer", "Dg: not told apart", "the null cell: leans to the rise side", "the rival: explains", "the rival: fails")],
          [["2 of 12", "0 of 4", "2 of 8"], ["10 of 12", "4 of 4", "6 of 8"], ["7 of 12", "3 of 4", "4 of 8"], ["7 of 12", "3 of 4", "4 of 8"], ["2 of 12", "0 of 4", "2 of 8"]])
    check("the leans beside chance", [row[1:] for row in table.lean_rows(real())], [[7, 0, 0, 7, "0.35"], [11, 4, 1, 6, "0.55"], [7, 4, 0, 3, "0.35"]])


# ---------------------------------------------------------------- contradictory outputs


def test_contradictory_lines():
    null, dg = "NULL cue=L50a size=7 ref=W1 ", "DG cue=L75a share=0.5 size=7 ref=W0 "
    for args in (
        (null, "falls=32", "falls=33", "falls and rises do not add up"),
        (null, "falls=32 rises=55", "falls=33 rises=54", "split_p does not follow"),
        (null, "leans to the rise side", "no lean", "the lean does not follow"),
        (null, "leans to the rise side", "leans to the fall side", "the lean does not follow"),
        (null, "D(0.2)=-46.87", "D(0.2)=-46.88", "is not the published D"),
        ("REFERENCE clock ", "lean-rise=2", "lean-rise=3", "the tally of the clock reference"),
        ("PLANTED cue=W1 share=0.2 size=7 ref=W0 ", "rises=0", "rises=1", "do not add up"),
        ("G cue=W1 share=0.2 size=7 ref=W0 role=clock A=50 ", "G=640.40", "G=640.41", "does not follow from its two points"),
        ("G cue=W1 share=0.2 size=7 ref=W1 role=matched A=50 ", "a=43 f=683", "a=44 f=683", "the falls at the nominal cut"),
        (dg, "interval=-33.41..+0.04 [not told apart]", "interval=-33.41..+0.04 [fewer]", "the word of Dg does not follow"),
        (dg, "..+0.04", "..-0.04", "the word of Dg does not follow"),
        (dg, "Dg=-15.60", "Dg=-15.61", "Dg is not the difference of two G"),
        (dg, "Dg-D=+15.30", "Dg-D=+15.31", "Dg-D is not the difference"),
        ("DG cue=W0 share=0.2 size=29 ", "[more]", "[fewer]", "the word of the published D"),
        ("PAIR 4 ", ": explains", ": fails", "the verdict of pair 4 does not follow"),
        ("PAIR 9 ", ": cannot be told", ": explains", "the verdict of pair 9 does not follow"),
        ("PAIR 12 ", "Dg=[fewer]", "Dg=[not told apart]", "the word of Dg of pair 12"),
        ("PAIR 2 ", "rises=73", "rises=74", "the null cell of pair 2"),
        ("HEADLINE ", "explains=7", "explains=9", "the counts of the headline do not follow"),
        ("HEADLINE ", ": neither", ": the rival is the main story", "the word of the headline does not follow"),
    ):
        stops("side.txt", *args)
    stops("checks.txt", "CHECK P planted cue=W1 share=0.5 ", "PASS", "FAIL", "not the passed check P")
    stops("checks.txt", "CHECK C null cue=W1 ", "144/144", "143/143", "with the counts of side.txt")
    stops("recount.txt", "PAIR 7 ", "] same", "] DIFFERENT", "the second count is different from the run")
    stops("recount.txt", "NULL cue=W1 size=7 ref=W0 ", "falls=67", "falls=68", "not the second count of the same line")
    stops("recount.txt", "recount of pairs", "21 of 21", "20 of 21", "not the second count of the same line")


def test_missing_and_extra():
    def without(start):
        return lambda text: "\n".join(line for line in text.split("\n") if not line.startswith(start))

    for start, words in (
        ("NULL cue=L75b size=7 ref=W0 ", "the NULL lines are not the plan's: missing [('L75b', 7, 'W0')]"),
        ("DG cue=W1 share=0.5 ", "the DG lines are not the plan's: missing [('W1', '0.5', 7, 'W0')]"),
        ("PAIR 6 ", "the PAIR lines are not the plan's: missing [6]"),
        ("HEADLINE", "the HEADLINE lines are not the plan's"),
    ):
        got = build_changed("side.txt", without(start))
        check(f"a missing line: {start}", words in got, True)
    check("a repeated line", "a second HEADLINE line" in build_changed("side.txt", lambda text: text + text.splitlines()[-1] + "\n"), True)
    check("an unknown line", "not a line this program knows" in build_changed("side.txt", lambda text: text + "NOTE made-up\n"), True)
    check("a failed check in the title lines", "three passed checks" in build_changed("side.txt", lambda text: text.replace("CHECK P PASS", "CHECK P FAIL", 1)), True)
    check("a missing check", "60 checks" in build_changed("checks.txt", without("CHECK B cue=W0 share=0.2 size=29")), True)
    check("a missing recount line", "recount.txt" in build_changed("recount.txt", without("HEADLINE")), True)
    with tempfile.TemporaryDirectory() as folder:
        check("a missing file", message_of(lambda: table.build(folder)), "STOP side.txt is missing")


# ---------------------------------------------------------------- the command and the page


def test_command():
    with tempfile.TemporaryDirectory() as folder:
        for name in INPUTS:
            (Path(folder) / name).write_bytes((HERE / name).read_bytes())
        made = Path(folder) / "tables.md"
        check("--check fails without tables.md", message_of(lambda: table.main(["--check"], folder)), "STOP tables.md is not the print of table.py")
        check("--check writes nothing", made.exists(), False)
        check("the program writes", table.main([], folder), 0)
        first = made.read_bytes()
        table.main([], folder)
        check("the same bytes again", made.read_bytes(), first)
        check("they are the committed bytes", first == (HERE / "tables.md").read_bytes(), True)
        with contextlib.redirect_stdout(io.StringIO()):
            check_code = table.main(["--check"], folder)
        check("--check passes", check_code, 0)
        made.write_bytes(first + b"\n")
        check("--check fails on another byte", message_of(lambda: table.main(["--check"], folder)), "STOP tables.md is not the print of table.py")
    check("another argument is refused", message_of(lambda: table.main(["--chek"])), "usage: table.py [--check]")


def blocks(text):
    """The tables of a page, each as its lines."""
    out, now = [], []
    for line in text.splitlines() + [""]:
        if line.startswith("|"):
            now.append(line)
        elif now:
            out.append("\n".join(now))
            now = []
    return out


def test_page():
    printed = blocks((HERE / "tables.md").read_text())
    page = blocks((HERE / "README.md").read_text())
    check("the printed tables", len(printed), 14)
    check("every printed table is on the page, and the page has no other", sorted(page), sorted(printed))


def main():
    before = committed()
    test_rules()
    test_parser()
    test_plan_words()
    test_predictions()
    test_read_after()
    test_contradictory_lines()
    test_missing_and_extra()
    test_command()
    test_page()
    check("the task folder has the files and bytes it had at the start", committed() == before, True)
    print("all ok")


if __name__ == "__main__":
    main()
