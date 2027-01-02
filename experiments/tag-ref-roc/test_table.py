#!/usr/bin/env python3
"""Parser, rule, verdicts, contradictory lines, and the page. No study is run.

The committed files are only read. A changed output is written to a temporary folder.

    python3 -I experiments/tag-ref-roc/test_table.py
"""

import contextlib
import copy
import io
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import table  # noqa: E402

LOW = ("0.2", 7)
HALF = ("0.5", 7)


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def committed():
    return {path.name: path.read_bytes() for path in sorted(HERE.iterdir()) if path.is_file()}


def real():
    return table.parse_roc((HERE / "roc.txt").read_text())


def message_of(function):
    try:
        function()
    except SystemExit as stop:
        return str(stop)
    return "no stop"


def build_changed(name, edit):
    """table.build on copies of the three outputs, one of them edited. Its message."""
    with tempfile.TemporaryDirectory() as folder:
        for output in table.OUTPUTS:
            text = (HERE / output).read_text()
            if output == name:
                changed = edit(text)
                if changed == text:
                    raise SystemExit(f"FAIL the edit of {name} changed nothing")
                text = changed
            (Path(folder) / output).write_text(text)
        return message_of(lambda: table.build(folder))


def line_number(name, start):
    """The only line of a committed output that starts so, and its number."""
    at = [i for i, line in enumerate((HERE / name).read_text().splitlines()) if line.startswith(start)]
    if len(at) != 1:
        raise SystemExit(f"FAIL {len(at)} lines of {name} start with {start!r}")
    return at[0]


def edit_line(name, start, old, new):
    """An edit of one line, and the number the message has to name."""
    at = line_number(name, start)

    def edit(text):
        lines = text.splitlines()
        if lines[at].count(old) != 1:
            raise SystemExit(f"FAIL {old!r} is not once in {lines[at]!r}")
        lines[at] = lines[at].replace(old, new)
        return "\n".join(lines) + "\n"

    return edit, at + 1


def test_interpolation_and_words():
    check("halfway between two points", table.interpolate((90, 350), (110, 390), 100), (0.5, 370.0))
    check("a lower point at the target has w = 0", table.interpolate((100, 591), (123, 637), 100), (0.0, 591.0))
    check("a quarter of the way", table.interpolate((95, 500), (115, 540), 100), (0.25, 510.0))
    check("the words of an interval", [table.word_of(*pair) for pair in ((-9, -1), (-9, 0.0), (0.0, 9), (1, 9), (-1, 1))],
          [table.FEWER, table.SAME, table.SAME, table.MORE, table.SAME])
    check("the nominal words", [table.nominal_word(*pair) for pair in ((5, 0), (6, 0), (0, 6), (0, 0), (18, 18))],
          ["not-told-apart", "more", "fewer", "not-told-apart", "not-told-apart"])
    check("a level needs one word", (table.level_word("x", "x"), table.level_word("x", "y")), ("x", "the draws disagree"))
    check("where D lies", [table.move_of(*pair) for pair in ((-65, -47), (-30, -61), (28, -66), (0, 10.4))],
          ["towards 0", "away from 0", "changes sign", "away from 0"])
    check("roles", [table.role_of(*pair) for pair in (("W0", "W0"), ("W1", "W1"), ("L50a", "L50a"), ("L50a", "W1"), ("L50a", "W0"))],
          ["matched+clock", "matched+hunt-number", "matched", "hunt-number", "clock"])


def test_parser():
    curves, pairs = real()
    check("34 curves and 21 pairs", (len(curves), len(pairs)), (34, 21))
    pair = pairs[("L50a",) + LOW + (table.HUNT,)]
    check("one pair is read", (round(pair["F100"], 2), round(pair["F100_matched"], 2), round(pair["D"][100], 2), pair["lo"], pair["hi"], pair["word"]),
          (540.5, 587.37, -46.87, -86.0, -3.01, table.FEWER))
    check("its nominal side", [pair[key] for key in ("found", "matched", "more", "fewer", "nominal", "null", "null_matched")],
          [508, 573, 45, 110, "fewer", 87, 93])
    check("one curve is read", curves[(("L75a",) + LOW, "L75a")]["points"][5], (86, 621))
    check("the recount has every pair", table.parse_recount((HERE / "recount.txt").read_text(), pairs), 21)


def test_plan_words():
    plan = (HERE / "plan.md").read_text()
    for quote in table.QUOTES:
        check(f"the plan says: {quote[:50]}", plan.count(quote) >= 1, True)
    for row in table.PLAN_HEADLINE + table.PLAN_HALF + tuple(words for words, _key, _bound in table.BOUNDS):
        check(f"a row of the plan: {row[:40]}", plan.count(row + "\n"), 1)
    limits = (
        "or, at share 0.2, a `D` more than 25 away from the one written, or, at share 0.5, more than 10 away",
        "In 4: a word other than \"more\", or a `D` outside +10 to +30.",
        "In 7: a word that is not the one written, or a `D` more than 10 away.",
        "In 8: one value at 0 or above.",
    )
    check("the limits stand in the plan", [plan.count(text) for text in limits], [1, 1, 1, 1])
    check("the limits of the program", (table.LOW_LIMIT, table.HALF_LIMIT, table.F_LIMIT, table.WIDTHS), (25, 10, 20, (25, 45)))
    check("a bound has the number of its row", [table.number(table.cells_of(words)[1]) for words, _k, _b in table.BOUNDS], [float(b) for _w, _k, b in table.BOUNDS])
    check("the plan's minus sign is read", [table.number(text) for text in ("−55 ± 35", "+9 ± 33", "585")], [-55.0, 9.0, 585.0])
    check("the word without its remark", [table.plan_word(text) for text in ("fewer, barely", "not told apart (a toss-up)", "more")], [table.FEWER, table.SAME, table.MORE])


def verdicts(pairs):
    return {(row[0], row[1]): row[5] for row in table.prediction_rows(pairs)}


def with_pair(key, **changes):
    """The real pairs with one pair changed."""
    pairs = copy.deepcopy(real()[1])
    pairs[key].update(changes)
    return pairs


def test_verdicts():
    """An inverted verdict, a limit that is not applied, or a word that is ignored."""
    check("the three verdicts", [table.verdict(x) for x in (True, False, None)], ["right", "wrong", "cannot be told"])
    pair = {"word": table.FEWER, "D": {100: -75.0}}
    check("25 away is right, more is wrong", [table.judge(dict(pair, D={100: d}), table.FEWER, -50, 25) for d in (-75.0, -75.01, -25.0, -24.99)],
          [True, False, True, False])
    check("another word is wrong", table.judge(pair, table.SAME, -75, 25), False)

    got = verdicts(real()[1])
    wrong = sorted(key for key, value in got.items() if value == "wrong")
    check("the wrong predictions", wrong, sorted([
        ("5", "W0 cues, share 0.5, why the word is lost"), ("7", "L75a, hunt number, share 0.5"), ("7", "L75a, clock, share 0.5"),
        ("table", "L50a, F100 clock"), ("table", "L75b, F100 hunt number"), ("width", "L50a, clock, half width")]))
    check("what cannot be told", sorted(key for key, value in got.items() if value == "cannot be told"),
          [("1", "What the null counts are worth"), ("2", "The side of the clock's false alarms")])
    check("50 predictions", len(got), 50)

    def turned(key, subject, **changes):
        return verdicts(with_pair(key, **changes))[subject]

    hunt_low, clock_low = ("L75b",) + LOW + (table.HUNT,), ("L75a",) + LOW + (table.CLOCK,)
    check("1 fails on another word", turned(hunt_low, ("1", "L75b, hunt number, share 0.2"), word=table.SAME), "wrong")
    check("1: survive needs all three", turned(hunt_low, ("1", "L50a, L75a and L75b, hunt number"), word=table.SAME), "wrong")
    check("2 fails just outside 25", turned(clock_low, ("2", "L75a, clock, share 0.2"), D={80: -60.0, 100: -66.01, 120: -60.0}), "wrong")
    check("2: a change of word needs the old word", turned(clock_low, ("2", "L75a, clock, the change of word"), nominal="fewer"), "wrong")
    check("3: level 75 fails when a draw has another word", turned(hunt_low, ("3", "Level 75, share 0.2"), word=table.SAME), "wrong")
    check("3: level 50 fails when the draws agree", turned(("L50b",) + LOW + (table.HUNT,), ("3", "Level 50, share 0.2"), word=table.FEWER), "wrong")
    large = ("W0", "0.2", 29, table.HUNT)
    subject = ("4", "W0 cues, hunt number, size 29")
    check("4 holds from +10 to +30", [turned(large, subject, D={80: 1.0, 100: d, 120: 1.0}) for d in (9.99, 10.0, 30.0, 30.01)], ["wrong", "right", "right", "wrong"])
    half = ("W0",) + HALF + (table.HUNT,)
    check("5: the reason holds when D has not become smaller", turned(half, ("5", "W0 cues, share 0.5, why the word is lost"), D={80: 1.0, 100: 26.0, 120: 1.0}), "right")
    check("7 turns right with the plan's word", turned(("L75a",) + HALF + (table.HUNT,), ("7", "L75a, hunt number, share 0.5"), word=table.SAME), "right")
    check("8 fails on one value at 0", turned(hunt_low, ("8", "Six headline pairs at 80 and 120"), D={80: -60.0, 100: -48.0, 120: 0.0}), "wrong")
    check("an F100 20 away is right, more is wrong", [turned(hunt_low, ("table", "L75b, F100 hunt number"), F100=f) for f in (651.0, 651.01)], ["right", "wrong"])
    check("a half width of 45 is right, more is wrong", [turned(hunt_low, ("width", "L75b, hunt number, half width"), lo=-90.0, hi=h) for h in (0.0, 0.02)], ["right", "wrong"])
    fixed = {(row[0], row[1]): row[4] for row in table.prediction_rows(real()[1])}
    check("signs fixed before the run", [fixed[key] for key in (
        ("2", "L50a, clock, share 0.2"), ("2", "L75a, clock, share 0.2"), ("4", "W0 cues, hunt number, size 29"), ("8", "Six headline pairs at 80 and 120"))], ["yes", "no", "yes", "-"])


def test_reading_tables():
    pairs = real()[1]
    check("every bound holds", {row[3] for row in table.bound_rows(pairs)}, {"yes"})
    broken = with_pair(("L50a",) + LOW + (table.CLOCK,), D={80: 0.0, 100: -40.0, 120: 0.0})
    check("a D outside its bound is shown", table.bound_rows(broken)[0][3], "NO")
    check("null counts and D", table.direction_rows(pairs), [
        ("hunt number", "above", 4, 4, 0), ("hunt number", "below", 7, 0, 7), ("clock", "above", 10, 10, 0), ("clock", "below", 0, 0, 0)])
    moved = with_pair(("L50a",) + LOW + (table.CLOCK,), D={80: 0.0, 100: -40.0, 120: 0.0})
    check("a D on the other side is counted there", table.direction_rows(moved)[2], ("clock", "above", 10, 9, 1))
    rows = table.centre_rows(pairs)
    check("centres: W0 cues with hunt number, and all", (rows[0][2:5], rows[0][6], rows[-1][-1]), (("−0.000155", "+0.002772", "above"), "2 of 3", "19 of 21"))
    turned = with_pair(("W1",) + LOW + (table.CLOCK,), D={80: 1.0, 100: 1.0, 120: 1.0})
    check("centres: a sign the other way is not counted", table.centre_rows(turned)[-1][-1], "18 of 21")


def test_contradictory_lines():
    """One line of an output at a time no longer follows. The program stops and names it."""
    curve = "cue=L50a share=0.2 size=7 ref=W1 role=hunt-number"
    cases = (
        ("a changed point inside the brackets", "roc.txt", f"POINT {curve}: t=5", "f=508", "f=509", 1),
        ("a changed null count of a point", "roc.txt", f"POINT {curve}: t=6", "a=101", "a=102", None),
        ("a point with another p", "roc.txt", f"POINT {curve}: t=6", "p=0.059701", "p=0.059702", 0),
        ("a changed F", "roc.txt", f"F {curve} A=100", "F=540.50", "F=540.51", 0),
        ("a changed w", "roc.txt", f"F {curve} A=80", "w=", "w=1", 0),
        ("a changed D", "roc.txt", f"D {curve}", "D=-46.87", "D=-46.86", 0),
        ("a changed D at 120", "roc.txt", f"D {curve}", "D120=-39.79", "D120=-39.78", 0),
        ("a changed word alone", "roc.txt", f"D {curve}", "[fewer at an equal false-alarm rate]", "[not told apart]", 0),
        ("an interval that contradicts the word", "roc.txt", f"D {curve}", "..-3.01", "..+3.01", 0),
        ("a changed nominal word", "roc.txt", f"D {curve}", "fewer=110 [fewer]", "fewer=110 [not-told-apart]", 0),
        ("a split that misses the counts", "roc.txt", f"D {curve}", "more=45", "more=46", 0),
        ("a changed headline", "roc.txt", f"HEADLINE D {curve}", "D=-46.87", "D=-46.88", 0),
        ("a changed level line", "roc.txt", "LEVEL 50 share=0.2 size=7 ref=W1", ": the draws disagree", ": not told apart", 0),
        ("a level line with another draw", "roc.txt", "LEVEL 75 share=0.5 size=7 ref=W1", "b=[not told apart]", "b=[fewer at an equal false-alarm rate]", 0),
        ("a failed check", "checks.txt", "CHECK N cue=L75a", "PASS", "FAIL", 0),
        ("another published count", "checks.txt", "CHECK P cue=L75a share=0.2", "591/591", "591/592", 0),
        ("a recount that differs", "recount.txt", "R cue=L50a share=0.2 size=7 ref=W1", "interval=-86.00", "interval=-86.01", 0),
        ("a recount that counts fewer", "recount.txt", "recount: ", "21 of 21", "20 of 21", 0),
    )
    for name, output, start, old, new, later in cases:
        edit, at = edit_line(output, start, old, new)
        message = build_changed(output, edit)
        named = re.match(rf"table\.py stops: {re.escape(output)} line (\d+)", message)
        if not named:
            raise SystemExit(f"FAIL {name}: {message!r}")
        if later == 0 and int(named[1]) != at:
            raise SystemExit(f"FAIL {name}: line {at} was changed, the message is {message!r}")
        if later != 0 and not (int(named[1]) > at and " A=" in message):
            raise SystemExit(f"FAIL {name}: no F line is named after line {at}: {message!r}")
        print(f"ok {name} stops the program")


def test_missing_and_extra():
    def drop(start):
        at = line_number("roc.txt", start)
        return lambda text: "\n".join(line for i, line in enumerate(text.splitlines()) if i != at) + "\n"

    def drop_group(text):
        a, b = text.index("GROUP cue=L75b share=0.5"), text.index("GROUP cue=W1 share=0.2")
        return text[:a] + text[b:]

    check("a missing pair stops", "'D cue=L75b share=0.5 size=7 ref=W0 ' is due" in build_changed("roc.txt", drop("D cue=L75b share=0.5 size=7 ref=W0")), True)
    check("a missing group stops", "'GROUP cue=L75b share=0.5" in build_changed("roc.txt", drop_group), True)
    check("a missing point stops", "does not follow the point before it" in build_changed("roc.txt", drop("POINT cue=L75b share=0.5 size=7 ref=W0 role=clock: t=5")), True)
    check("a missing headline stops", "HEADLINE" in build_changed("roc.txt", drop("HEADLINE D cue=L75b")), True)
    check("a missing last line stops", "roc.txt ends where a line 'LEVEL' is due" in build_changed("roc.txt", drop("LEVEL 75 share=0.5 size=7 ref=W0")), True)
    for name in table.OUTPUTS:
        check(f"a line too many in {name} stops", f"{name} line" in build_changed(name, lambda text: text + "one more\n"), True)

    def other_nulls(text):
        # The same made-up change in every line of one share, so each line still follows from the others.
        old, new = "ref=W1 role=matched+hunt-number: t=8", " a="
        lines = text.splitlines()
        at = next(i for i, line in enumerate(lines) if line.startswith("POINT cue=W1 share=0.5") and old in line)
        head, rest = lines[at].split(new)
        count, found = rest.split(" ", 1)
        lines[at] = f"{head}{new}{int(count) + 1} {found}"
        return "\n".join(lines) + "\n"

    check("two shares with other null counts stop", "differ between the two shares" in build_changed("roc.txt", other_nulls), True)
    with tempfile.TemporaryDirectory() as folder:
        check("a missing file stops", message_of(lambda: table.build(folder)), "table.py stops: roc.txt is missing")


def test_command():
    with tempfile.TemporaryDirectory() as folder:
        for name in table.OUTPUTS:
            (Path(folder) / name).write_bytes((HERE / name).read_bytes())
        with contextlib.redirect_stdout(io.StringIO()):
            check_missing = message_of(lambda: table.main(["--check"], folder))
        check("--check without tables.md fails and writes nothing", ("not the print" in check_missing, (Path(folder) / "tables.md").exists()), (True, False))
        table.main([], folder)
        first = (Path(folder) / "tables.md").read_bytes()
        table.main([], folder)
        check("the same bytes twice", (Path(folder) / "tables.md").read_bytes(), first)
        check("the committed tables are this print", first == (HERE / "tables.md").read_bytes(), True)
        with contextlib.redirect_stdout(io.StringIO()):
            check_ok = table.main(["--check"], folder)
        check("--check passes", check_ok, 0)
        (Path(folder) / "tables.md").write_bytes(first + b"\n")
        check("--check fails on one byte more, and leaves it", (message_of(lambda: table.main(["--check"], folder)), (Path(folder) / "tables.md").read_bytes() == first + b"\n"),
              ("table.py stops: tables.md is not the print of table.py", True))
        check("another argument is refused", message_of(lambda: table.main(["--jobs"], folder)), "usage: table.py [--check]")


def blocks(text):
    """The tables of a page: each run of lines that start with a bar."""
    out, run = [], []
    for line in text.splitlines() + [""]:
        if line.startswith("|"):
            run.append(line)
        elif run:
            out.append("\n".join(run))
            run = []
    return out


def test_page():
    page, printed = blocks((HERE / "README.md").read_text()), blocks((HERE / "tables.md").read_text())
    check("every table of tables.md is on the page", [block.splitlines()[0] for block in printed if block not in page], [])
    check("every table of the page is a print", [block.splitlines()[0] for block in page if block not in printed], [])
    text = (HERE / "README.md").read_text()
    check("no link to the two pull requests that are not on this branch", re.findall(r"\]\([^)]*(?:tag-bench-plants|5645|5737)[^)]*\)", text), [])
    local = [target for target in re.findall(r"\]\(([^)#]+)\)", text) if "://" not in target]
    check("every relative link has its file", [target for target in local if not (HERE / target).exists()], [])


def main():
    before = committed()
    test_interpolation_and_words()
    test_parser()
    test_plan_words()
    test_verdicts()
    test_reading_tables()
    test_contradictory_lines()
    test_missing_and_extra()
    test_command()
    test_page()
    check("the committed files have the bytes they had at the start", committed() == before, True)
    print("all ok")


if __name__ == "__main__":
    main()
