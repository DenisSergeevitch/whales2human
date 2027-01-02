#!/usr/bin/env python3
"""Parser, rule, verdicts, contradictory lines, and the page. No study is run.

The committed files are only read. A changed output is written to a temporary folder.

    python3 -I experiments/tag-ref-power/test_table.py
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

OUTPUTS = ("power.txt", "checks.txt", "recount.txt")


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def committed():
    return {path.name: path.read_bytes() for path in sorted(HERE.iterdir()) if path.is_file()}


def real():
    return table.parse_power((HERE / "power.txt").read_text())


def build_changed(name, old, new):
    """table.build on copies of the three outputs, one text replaced once. Its message."""
    with tempfile.TemporaryDirectory() as folder:
        for output in OUTPUTS:
            text = (HERE / output).read_text()
            if output == name:
                if text.count(old) != 1:
                    raise SystemExit(f"FAIL the text to change is not there once: {old!r}")
                text = text.replace(old, new)
            (Path(folder) / output).write_text(text)
        try:
            table.build(folder)
        except SystemExit as stop:
            return str(stop)
    return "no stop"


def line_of(name, start):
    lines = [line for line in (HERE / name).read_text().splitlines() if line.startswith(start)]
    if len(lines) != 1:
        raise SystemExit(f"FAIL {len(lines)} lines start with {start!r}")
    return lines[0]


def test_rule():
    check("no split is p = 1", table.split_p(0, 0), 1.0)
    check("an even split is p = 1", table.split_p(3, 3), 1.0)
    check("0 of 5", table.split_p(0, 5), 0.0625)
    check("0 of 6", table.split_p(6, 0), 0.03125)
    check("1 of 9 on either side", (table.split_p(1, 8), table.split_p(8, 1)), (0.0390625, 0.0390625))
    check("5 on one side is not told apart", table.pair_word(5, 0), "not-told-apart")
    check("6 more", table.pair_word(6, 0), "more")
    check("6 fewer", table.pair_word(0, 6), "fewer")
    check("the .05/40 mark", [table.make_pair(0, k, 0)["strict"] for k in (10, 11)], [False, True])
    words = [table.null_word(k) for k in (80, 81, 119, 120)]
    check("the null words at their edges", words, ["too-strict", "holds", "holds", "too-generous"])
    marks = [table.power_mark(k) for k in (80, 119, 120)]
    check("the power mark", marks, ["power", "power", "null too generous: not power"])
    check("one word in both draws", table.level_reading("fewer", "fewer"), "fewer")
    check("two words", table.level_reading("fewer", "not-told-apart"), "the draws disagree")


def test_parser():
    cells, pairs = real()
    check("cells and pairs", (len(cells), len(pairs)), (64, 40))
    check("one cell", cells[("L50a", "0.2", 7, "W1")], {"found": 508, "null": 87})
    pair = pairs[("L50a", "0.2", 7, "W1")]
    check("one pair", (pair["both"], pair["more"], pair["fewer"], pair["diff"], pair["word"]), (463, 45, 110, -65, "fewer"))
    check("one level", table.level_of(pairs, "W1", 50), ("fewer", "not-told-apart", "the draws disagree"))


def as_planned():
    """Made-up cells and pairs on which every prediction of the plan holds."""
    cells, pairs = real()
    cells, pairs = copy.deepcopy(cells), copy.deepcopy(pairs)

    def put(cue, share, size, ref, diff, word):
        matched = cells[(cue, share, size, cue)]["found"]
        cells[(cue, share, size, ref)]["found"] = matched + diff
        pairs[(cue, share, size, ref)].update(diff=diff, word=word)

    for cue, (matched, hunt, clock) in table.PLAN_TABLE.items():
        cells[(cue, "0.2", 7, cue)]["found"] = matched
        put(cue, "0.2", 7, "W1", *hunt[1:])
        put(cue, "0.2", 7, "W0", *clock[1:])
        cells[(cue, "0.5", 7, cue)]["found"] = 960
        for ref in ("W1", "W0"):
            put(cue, "0.5", 7, ref, -5, "not-told-apart")
    put("W0", "0.2", 7, "W1", -19, "not-told-apart")
    put("W0", "0.2", 29, "W1", 3, "not-told-apart")
    put("W0", "0.5", 7, "W1", -14, "not-told-apart")
    put("W1", "0.2", 7, "W0", 20, "more")
    return cells, pairs


def verdicts(cells, pairs):
    out = {}
    for row in table.prediction_rows(cells, pairs):
        if row[1] in out:
            raise SystemExit(f"FAIL two predictions named {row[1]}")
        out[row[1]] = row[4]
    return out


def test_verdicts():
    """Made-up counts on which all hold, then one change for each prediction."""
    check("the three verdicts", [table.verdict(v) for v in (True, False, None)], ["right", "wrong", "cannot be told"])
    open_one = "Hunt-number and clock counts themselves"
    good = verdicts(*as_planned())
    check("all as planned", {k for k, v in good.items() if v != "right"}, {open_one})
    check("the one with no way to fail", good[open_one], "cannot be told")

    def found(key, value):
        return lambda cells, pairs: cells[key].update(found=value)

    def null(key, value):
        return lambda cells, pairs: [cells[(key[0], s, 7, key[1])].update(null=value) for s in table.SHARES]

    def pair(key, **values):
        return lambda cells, pairs: pairs[key].update(values)

    changes = [(f"{cue}, matched count", found((cue, "0.2", 7, cue), table.PLAN_TABLE[cue][0] + 51)) for cue in table.NEW_WORLDS]
    for ref, name, at in (("W1", "hunt number", 1), ("W0", "clock", 2)):
        for cue in table.NEW_WORLDS:
            subject, key = f"{cue}, {name} against matched", (cue, "0.2", 7, ref)
            changes.append((subject, pair(key, diff=table.PLAN_TABLE[cue][at][1] - 26)))
            word = "not-told-apart" if table.PLAN_TABLE[cue][at][2] != "not-told-apart" else "fewer"
            changes.append((subject, pair(key, word=word)))
    changes += [
        ("Where the clock finds more", pair(("L75a", "0.2", 7, "W0"), word="more")),
        ("Clock cells that are not power", null(("L75a", "W0"), 119)),
        ("W0 cues, hunt number, size 7", pair(("W0", "0.2", 7, "W1"), word="fewer")),
        ("W0 cues, hunt number, size 29", found(("W0", "0.2", 29, "W1"), 955)),
        ("W1 cues, clock, size 7", pair(("W1", "0.2", 7, "W0"), word="not-told-apart")),
        ("W1 cues, clock, the mark", null(("W1", "W0"), 110)),
        ("Size 29, share 0.2, Lq cells", found(("L50a", "0.2", 29, "W0"), 979)),
        ("Size 29, share 0.2, differences", pair(("L50a", "0.2", 29, "W0"), diff=-11)),
        ("Size 29, share 0.5, every cell", found(("W0", "0.5", 29, "W1"), 994)),
        ("Share 0.5, size 7, Lq cells", found(("L50b", "0.5", 7, "W1"), 939)),
        ("Share 0.5, size 7, differences", pair(("L50b", "0.5", 7, "W1"), diff=16)),
        ("Share 0.5, size 7, W0 cues, hunt number", pair(("W0", "0.5", 7, "W1"), diff=5)),
        ("Matched counts between the ends", found(("L75b", "0.2", 7, "L75b"), 683)),
        ("75 above 50", found(("L75a", "0.2", 7, "L75a"), 579)),
    ]
    check("every prediction that can fail has a change", {s for s, _ in changes}, set(good) - {open_one})
    for subject, change in changes:
        cells, pairs = as_planned()
        change(cells, pairs)
        if verdicts(cells, pairs)[subject] != "wrong":
            raise SystemExit(f"FAIL a broken prediction is not wrong: {subject}")
    print(f"ok {len(changes)} broken predictions, each wrong")


def test_plan_words():
    plan = (HERE / "plan.md").read_text()
    for quote in table.QUOTES:
        if quote not in plan:
            raise SystemExit(f"FAIL not in plan.md: {quote}")
    for cue, (matched, hunt, clock) in table.PLAN_TABLE.items():
        def cell(part):
            diff = "0" if part[1] == 0 else f"{part[1]:+d}".replace("-", "\u2212")
            return f"{part[0]} | {diff} | {part[2]}"
        row = f"| `{cue}` | {matched} | {cell(hunt)} | {cell(clock)} |"
        if row not in plan:
            raise SystemExit(f"FAIL not in plan.md: {row}")
    for rule in ("more than 25 of 1,000 away", "more than 50 away"):
        check(f"the plan says {rule}", rule in plan, True)
    print("ok the quotes and the table of predictions are the plan's")


def test_contradictions():
    cell = line_of("power.txt", "CELL cue=L50a share=0.2 size=7 ref=W1 ")
    pair = line_of("power.txt", "PAIR cue=L50a share=0.2 size=7 ref=W1 ")
    head = line_of("power.txt", "HEADLINE cue=L50a share=0.2 size=7 ref=W1 ")
    level = line_of("power.txt", "LEVEL 75 ref=W1 ")
    generous = line_of("power.txt", "CELL cue=L50b share=0.2 size=7 ref=W0 ")
    bad_pair = line_of("power.txt", "PAIR cue=L50b share=0.2 size=7 ref=W0 ")
    group = line_of("power.txt", "GROUP cue=L50a share=0.2 size=7 ")
    recount = line_of("recount.txt", "RF cue=L50a share=0.2 size=7 ref=W1 ")
    check_a = line_of("checks.txt", "CHECK A cue=W0 share=0.2 size=7 ")
    check_b = line_of("checks.txt", "CHECK B cue=W0 share=0.2 size=7 ")
    agreed = cell.replace("found=508/1000 50.8% Wilson 47.70-53.89", "found=509/1000 50.9% Wilson 47.80-53.99")
    swapped = pair.replace("more=45 fewer=110", "more=46 fewer=111")
    swapped = swapped.replace("p=0.000000", f"p={table.split_p(46, 111):.6f}")
    cases = [
        ("a changed count", "power.txt", cell, cell.replace("found=508", "found=509"), cell[:35]),
        ("a changed count with its share", "power.txt", cell, agreed, pair[:35]),
        ("a changed null count", "power.txt", cell, cell.replace("null=87", "null=88"), "null count differs"),
        ("a changed null word", "power.txt", cell, cell.replace(" holds ", " too-strict "), cell[:35]),
        ("a power mark on a too-generous null", "power.txt", generous, generous.replace(table.NOT_POWER, "power"), generous[:35]),
        ("a power mark on that pair", "power.txt", bad_pair, bad_pair.replace(table.NOT_POWER, "power"), bad_pair[:35]),
        ("a changed word alone", "power.txt", pair, pair.replace(" fewer marked", " more marked"), pair[:35]),
        ("a dropped .05/40 mark", "power.txt", pair, pair.replace(" marked-at-.05/40", ""), pair[:35]),
        ("a changed difference", "power.txt", pair, pair.replace("diff=-65", "diff=-64"), pair[:35]),
        ("a changed p", "power.txt", pair, pair.replace("p=0.000000", "p=0.000001"), pair[:35]),
        ("a split that does not add up", "power.txt", pair, swapped, "does not add up"),
        ("a changed headline", "power.txt", head, head.replace("found=508", "found=598"), head[:39]),
        ("a changed level", "power.txt", level, level.replace(": fewer", ": the draws disagree"), level),
        ("changed seeds", "power.txt", group, group.replace("764000", "764001"), group[:35]),
        ("a missing cell", "power.txt", cell + "\n", "", cell[:35]),
        ("another count in recount.txt", "recount.txt", recount, recount.replace("found=508", "found=507"), recount),
        ("another run count in recount.txt", "recount.txt", recount, recount.replace("run=508", "run=507"), recount[:33]),
        ("a cell missing in recount.txt", "recount.txt", recount + "\n", "", "recount.txt line"),
        ("another count in check A", "checks.txt", check_a, check_a.replace("384/384", "385/384"), check_a[:33]),
        ("a failed check B", "checks.txt", check_b, check_b.replace("differ=0 PASS", "differ=1 FAIL"), check_b[:33]),
    ]
    for name, output, old, new, named in cases:
        if old == new:
            raise SystemExit(f"FAIL {name}: nothing was changed")
        message = build_changed(output, old + "\n" if not old.endswith("\n") else old,
                                new + "\n" if new and not new.endswith("\n") else new)
        if output not in message or named not in message:
            raise SystemExit(f"FAIL {name}: the message is {message!r}")
        print(f"ok {name} stops, and the message names it")


def table_blocks(text):
    return re.findall(r"(?:^\|.*\n)+", text, flags=re.M)


def test_page():
    printed = table_blocks((HERE / "tables.md").read_text())
    page = table_blocks((HERE / "README.md").read_text())
    missing = [block.splitlines()[0] for block in printed if block not in page]
    other = [block.splitlines()[0] for block in page if block not in printed]
    check("tables of tables.md that are not on the page", missing, [])
    check("tables on the page that table.py does not print", other, [])
    check("some tables were compared", len(printed) > 10, True)


def test_print():
    """The same bytes twice, --check passes on them and fails on a changed copy."""
    text = table.build(HERE)
    check("the same text twice", table.build(HERE) == text, True)
    check("tables.md is that text", (HERE / "tables.md").read_text() == text, True)
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        for output in OUTPUTS:
            (folder / output).write_bytes((HERE / output).read_bytes())

        def stops():
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    table.main(["--check"], folder)
            except SystemExit as stop:
                return "tables.md is not the print" in str(stop)
            return False

        check("--check stops without tables.md", stops(), True)
        check("--check wrote nothing", (folder / "tables.md").exists(), False)
        table.main([], folder)
        check("the written file is the text", (folder / "tables.md").read_text() == text, True)
        check("--check passes", stops(), False)
        (folder / "tables.md").write_text(text.replace("508", "509"))
        check("--check stops on a changed table", stops(), True)


def main():
    before = committed()
    test_rule()
    test_parser()
    test_verdicts()
    test_plan_words()
    test_contradictions()
    test_page()
    test_print()
    check("the committed files have the bytes they had at the start", committed() == before, True)
    print("all ok")


if __name__ == "__main__":
    main()
