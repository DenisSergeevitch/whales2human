#!/usr/bin/env python3
"""Parser, verdicts, the Wilson interval, a missing line, and a bad line.

A swapped verdict fails: right stays right, wrong stays wrong, and a missing
score stays "cannot be told". The real outputs are read. No study is run.

    python3 -I experiments/tag-ref-mismatch/test_table.py
"""

import re
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import table  # noqa: E402

# experiments/tag-bench-runs/output.txt, the published null cells of T-5632.
PUBLISHED = HERE.parent / "tag-bench-runs" / "output.txt"
PUBLISHED_LINES = (
    (65, 288, 2000),
    (67, 79, 2000),
    (69, 81, 2000),
)

WORLDS = ("W0", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "W1")


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def by_name(rows):
    found = {}
    for row in rows:
        if row[0] in found:
            raise SystemExit(f"repeated prediction {row[0]}")
        found[row[0]] = row
    return found


def built_from(overrides):
    """Level readings from made-up counts. Matched counts sit at 100 of 2,000."""
    matched = {world: 100 for world in WORLDS}
    out = {}
    for size in table.SIZES:
        for group in table.GROUPS:
            counts = {world: 100 for world in WORLDS}
            counts.update(overrides.get((group, size), {}))
            out[(group, size)] = table.group_reading(group, counts, matched)
    return out


def verdict(built, name, scores):
    return by_name(table.prediction_rows(built, scores))[name][3]


def positive_scores():
    return {
        ("W0", "no"): {"mean": Decimal("-0.001")},
        ("W1", "no"): {"mean": Decimal("0.002")},
    }


def test_parser():
    text = (HERE / "mismatch.txt").read_text()
    cells = table.parse_cells(text)
    check("parsed cells", len(cells), 40)
    got = cells[("clock", "L50a", "W0", 29)]
    check("parsed L50a size 29 count", got["k"], 125)
    check("parsed L50a size 29 word", got["word"], "too-generous")
    reading, headlines = table.parse_reading(text)
    check("parsed level word", reading[("clock", 29)]["levels"][50]["word"], "too-generous")
    check("parsed headline word", headlines[("clock", 50)]["word"], "too-generous")
    check("parsed headline flag", headlines[("clock", 50)]["flag"], "yes")
    check("parsed move", reading[("hunt", 7)]["move"], "rise")


def test_verdicts():
    """Inverting a verdict fails one of these checks. The counts are made up."""
    scores = positive_scores()
    flat = built_from({})
    check("flat level 50 is right", verdict(flat, "Clock, size 29, level 50", scores), "right")
    check("flat headline is right", verdict(flat, "Headline", scores), "right")
    check("flat draws share a word", verdict(flat, "The two draws share a word", scores), "right")
    check("flat hunt move is right", verdict(flat, "Hunt-number, size 7, move", scores), "right")
    check("flat sign is right", verdict(flat, "Sign of the gap", scores), "right")

    high = built_from({("clock", 29): {"L50a": 150}})
    check("150 of 2000 at level 50 is wrong", verdict(high, "Clock, size 29, level 50", scores), "wrong")
    check("level 25 stays right", verdict(high, "Clock, size 29, level 25", scores), "right")
    check("headline turns wrong", verdict(high, "Headline", scores), "wrong")
    check("draws that split are wrong", verdict(high, "The two draws share a word", scores), "wrong")
    check("first level turns wrong", verdict(high, "Clock, size 29, first too-generous level", scores), "wrong")

    rise = built_from({
        ("hunt", 7): {
            "L75a": 90, "L75b": 90,
            "L50a": 95, "L50b": 95,
            "L25a": 100, "L25b": 100,
            "W0": 110,
        },
    })
    check("a rise is wrong", verdict(rise, "Hunt-number, size 7, move", scores), "wrong")
    check("a rise that still holds is right", verdict(rise, "Hunt-number, size 7, holds at 0, 25, 50 and 75", scores), "right")

    negative = {
        ("W0", "no"): {"mean": Decimal("0.002")},
        ("W1", "no"): {"mean": Decimal("-0.001")},
    }
    check("a negative gap is wrong", verdict(flat, "Sign of the gap", negative), "wrong")
    check("a missing score cannot be told", verdict(flat, "Sign of the gap", None), "cannot be told")


def test_interval():
    """Three Wilson pairs from experiments/tag-bench-runs/output.txt, lines 65, 67 and 69."""
    lines = PUBLISHED.read_text().splitlines()
    for number, k, n in PUBLISHED_LINES:
        line = lines[number - 1]
        if f"{k}/{n}" not in line.split(" at10 ")[0]:
            raise SystemExit(f"FAIL line {number} is not {k}/{n}: {line}")
        match = re.search(r"Wilson\s+([\d.]+)-\s*([\d.]+)", line)
        if not match:
            raise SystemExit(f"FAIL line {number} has no Wilson pair: {line}")
        check(f"Wilson line {number}", table.wilson_pair(k, n), match.groups())
    check("80 is too strict", table.rate_word(80, 2000), "too-strict")
    check("81 holds", table.rate_word(81, 2000), "holds")
    check("119 holds", table.rate_word(119, 2000), "holds")
    check("120 is too generous", table.rate_word(120, 2000), "too-generous")


def test_quotes_are_the_plan():
    plan = (HERE / "plan.md").read_text()
    for quote in table.QUOTES:
        if quote not in plan:
            raise SystemExit(f"FAIL plan quote is not in plan.md: {quote}")
    print("ok plan quotes")


def _blocks(text):
    blocks = []
    current = []
    for line in text.splitlines():
        if line.startswith("|"):
            current.append(line)
        elif current:
            blocks.append("\n".join(current))
            current = []
    if current:
        blocks.append("\n".join(current))
    return blocks


def test_real_output():
    """The committed outputs. Inverting the judge fails these."""
    assembled = table.load_dir(HERE)
    rows = by_name(assembled["predictions"])
    check("real predictions", len(rows), 27)
    wrong = [name for name, row in rows.items() if row[3] == "wrong"]
    right = [name for name, row in rows.items() if row[3] == "right"]
    unknown = [name for name, row in rows.items() if row[3] == "cannot be told"]
    check("real wrong count", len(wrong), 14)
    check("real right count", len(right), 13)
    check("real cannot be told", unknown, [])
    check("real headline", rows["Headline"][3], "wrong")
    check("real clock size 29 level 50", rows["Clock, size 29, level 50"][3], "wrong")
    check("real clock size 29 level 25", rows["Clock, size 29, level 25"][3], "right")
    check("real clock size 29 level 100", rows["Clock, size 29, level 100"][3], "right")
    check("real hunt size 29 level 25", rows["Hunt-number, size 29, level 25"][3], "wrong")
    check("real hunt size 29 level 0", rows["Hunt-number, size 29, level 0"][3], "right")
    check("real hunt size 7 move", rows["Hunt-number, size 7, move"][3], "wrong")
    check("real other size 7 holds", rows["Other locks, size 7, holds at 25, 50 and 75"][3], "wrong")
    check("real other size 29 distance", rows["Other locks, size 29, no level distance"][3], "right")
    check("real sign", rows["Sign of the gap"][3], "right")
    text = table.render(assembled)
    check("render is stable", table.render(assembled), text)
    check("tables.md is the print", (HERE / "tables.md").read_text(), text)
    before = (HERE / "tables.md").read_bytes()
    check("check mode", table.main(["--check"]), 0)
    check("check mode writes nothing", (HERE / "tables.md").read_bytes(), before)
    page = (HERE / "README.md").read_text()
    for index, block in enumerate(_blocks(text)):
        if block not in page:
            raise SystemExit(f"FAIL table {index} is not on the page:\n{block.splitlines()[0]}")
    print("ok page has the tables")


def raises(name, fn):
    try:
        fn()
    except SystemExit as exc:
        text = str(exc)
        if "missing" not in text:
            raise SystemExit(f"FAIL {name}: SystemExit without 'missing': {text}")
        print(f"ok {name}")
        return
    raise SystemExit(f"FAIL {name}: no SystemExit")


def test_missing_line():
    mismatch = (HERE / "mismatch.txt").read_text()
    header = "CELL group=clock cue=L50a ref=W0 size=29 "
    if mismatch.count(header) != 1:
        raise SystemExit("FAIL the cell to drop is not there once")
    lines = mismatch.splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    end = start + 1
    while end < len(lines) and not lines[end].startswith("CELL ") and not lines[end].startswith("READ "):
        end += 1
    dropped = "".join(lines[:start] + lines[end:])
    raises("missing cell", lambda: _load_mismatch(dropped))

    level = "LEVEL 100 word=holds matched=holds W1 117/2000 holds | matched W1 90/2000 holds\n"
    if mismatch.count(level) != 1:
        raise SystemExit("FAIL the level line to drop is not there once")
    raises("missing LEVEL", lambda: _load_mismatch(mismatch.replace(level, "")))


def stops(name, fn, needle):
    try:
        fn()
    except SystemExit as exc:
        if needle not in str(exc):
            raise SystemExit(f"FAIL {name}: stopped with another message: {exc}")
        print(f"ok {name}")
        return
    raise SystemExit(f"FAIL {name}: did not stop")


def _load_texts(mismatch, recount, paired):
    with tempfile.TemporaryDirectory() as made:
        folder = Path(made)
        (folder / "mismatch.txt").write_text(mismatch)
        (folder / "checks.txt").write_text((HERE / "checks.txt").read_text())
        (folder / "recount.txt").write_text(recount)
        (folder / "paired.txt").write_text(paired)
        return table.load_dir(folder)


def _load_mismatch(mismatch):
    return _load_texts(
        mismatch,
        (HERE / "recount.txt").read_text(),
        (HERE / "paired.txt").read_text(),
    )


def _once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"FAIL the line to change is not there once: {old}")
    return text.replace(old, new)


def test_contradictions_stop():
    """The real outputs with one line changed. The copy is removed afterwards."""
    mismatch = (HERE / "mismatch.txt").read_text()
    recount = (HERE / "recount.txt").read_text()
    paired = (HERE / "paired.txt").read_text()

    count_old = "L50a 125/2000 too-generous"
    count_new = "L50a 126/2000 too-generous"
    stops(
        "a level count that is not the cell's count stops",
        lambda: _load_mismatch(_once(mismatch, count_old, count_new)),
        "count 126",
    )

    word_old = "LEVEL 50 word=too-generous the draws disagree matched=holds L50a 125/2000"
    word_new = "LEVEL 50 word=holds the draws disagree matched=holds L50a 125/2000"
    stops(
        "a level word that is not the rule's word stops",
        lambda: _load_mismatch(_once(mismatch, word_old, word_new)),
        "word holds",
    )

    head_old = "HEADLINE size=29 group=clock at=50 word=too-generous too-generous=yes"
    head_new = "HEADLINE size=29 group=clock at=50 word=holds too-generous=no"
    stops(
        "a headline that is not the rule's word stops",
        lambda: _load_mismatch(_once(mismatch, head_old, head_new)),
        "headline size 29 group clock at 50 word holds",
    )

    move_old = "MOVE group=hunt size=7 rise"
    move_new = "MOVE group=hunt size=7 does-not-rise"
    stops(
        "a move that is not the rule's move stops",
        lambda: _load_mismatch(_once(mismatch, move_old, move_new)),
        "MOVE hunt size 7 does-not-rise",
    )

    recount_old = "NEW group=clock cue=L50a ref=W0 size=29 found=125/2000 run=125 same"
    recount_new = "NEW group=clock cue=L50a ref=W0 size=29 found=126/2000 run=126 same"
    stops(
        "a recount count that is not the cell's count stops",
        lambda: _load_texts(mismatch, _once(recount, recount_old, recount_new), paired),
        "recount count 126",
    )

    paired_old = "PAIR group=clock cue=L50a ref=W0 size=29 matched=94/2000 other=125/2000"
    paired_new = "PAIR group=clock cue=L50a ref=W0 size=29 matched=94/2000 other=126/2000"
    stops(
        "a paired count that is not the cell's count stops",
        lambda: _load_texts(mismatch, recount, _once(paired, paired_old, paired_new)),
        "paired count 126",
    )


def main():
    test_parser()
    test_verdicts()
    test_interval()
    test_quotes_are_the_plan()
    test_missing_line()
    test_real_output()
    test_contradictions_stop()
    print("all ok")


if __name__ == "__main__":
    main()
