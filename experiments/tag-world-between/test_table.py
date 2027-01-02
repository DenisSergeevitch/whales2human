#!/usr/bin/env python3
"""Made-up lines for the parser, the verdicts, the split, and the interval.

No extract. A swapped verdict fails: right stays right, wrong stays wrong,
and an undefined median stays "cannot be told".

    python3 -I experiments/tag-world-between/test_table.py
"""

import re
import sys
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


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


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


def comp_line(name, k):
    word = table.rate_word(k, 2000)
    pct = 100.0 * k / 2000
    lo, hi = table.wilson_pair(k, 2000)
    return f"{name} {k}/2000 {pct:6.2f}% Wilson {lo:>7}-{hi:>7} {word}"


def synthetic_cells(drop=None, worlds=None):
    lines = ["tag-world-between", "CHECK A PASS"]
    used = worlds if worlds is not None else table.EXPECTED_CELLS
    for world, size in used:
        lines.append(
            f"CELL world={world} size={size} gap=none how=- share=- "
            f"studies=2000 sets=200 seeds=300000-301999"
        )
        lines.append("SCORE buzz")
        for comp in table.ORDER:
            if drop == (world, size, comp):
                continue
            lines.append(comp_line(comp, 100))
    return "\n".join(lines) + "\n"


def synthetic_reading(drop=None):
    lines = []
    for size in (29, 7):
        lines.append(f"READ size={size}")
        for comp in table.ORDER:
            lines.append(f"COMP {comp}")
            for level in table.LEVELS:
                if drop == (size, comp, level):
                    continue
                if level in (0, 100):
                    world = "W0" if level == 0 else "W1"
                    lines.append(f"LEVEL {level} word=holds mean=100.0 {world} 100/2000 holds")
                else:
                    lines.append(
                        f"LEVEL {level} word=holds mean=100.0 "
                        f"L{level}a 100/2000 holds L{level}b 100/2000 holds"
                    )
            lines.append(f"FIRST {comp} none")
            lines.append(f"MOVE {comp} does-not-rise")
    names = " ".join(table.ORDER)
    lines.append(f"HEADLINE size=29 at=50 not-too-generous {names}")
    lines.append(f"HEADLINE size=29 at=75 not-too-generous {names}")
    return "\n".join(lines) + "\n"


def flat(k):
    return {
        0: k, "25a": k, "25b": k, "50a": k, "50b": k,
        "75a": k, "75b": k, 100: k,
    }


def by_name(rows):
    found = {}
    for row in rows:
        if row[0] in found:
            raise SystemExit(f"repeated prediction {row[0]}")
        found[row[0]] = row
    return found


def test_parser():
    parsed = table.parse_cells(synthetic_cells())
    check("parsed cells", len(parsed), 12)
    check("parsed count", parsed[("L25a", 7)]["Zb"]["k"], 100)
    check("parsed word", parsed[("L50b", 29)]["Rf"]["word"], "holds")
    reading, headlines = table.parse_reading(synthetic_reading())
    check("parsed level", reading[29]["Tn"]["levels"][50]["draws"][1][1], 100)
    check("parsed headline", headlines[75][0], "Zb")


def test_missing_line():
    raises(
        "missing comparison",
        lambda: table.parse_cells(synthetic_cells(drop=("L50a", 29, "Mr"))),
    )
    raises(
        "missing cell",
        lambda: table.parse_cells(synthetic_cells(worlds=table.EXPECTED_CELLS[:-1])),
    )
    raises(
        "missing level",
        lambda: table.parse_reading(synthetic_reading(drop=(29, "Zb", 50))),
    )


def test_verdicts():
    """Inverting a verdict fails one of these checks."""
    ladder = {comp: table.row_from_slots(flat(100)) for comp in table.ORDER}
    ck = flat(100)
    ck["50a"] = 150
    ck["75a"] = 160
    ladder["Ck"] = table.row_from_slots(ck)
    tn = {0: 100, "25a": 130, "25b": 140, "50a": 150, "50b": 155, "75a": 160, "75b": 170, 100: 180}
    ladder["Tn"] = table.row_from_slots(tn)
    medians = {world: None for world in table.NEW_WORLDS}
    rows = by_name(table.prediction_rows(ladder, medians))
    check("holds is right", rows["Zf word at 50"][3], "right")
    check("too generous against holds is wrong", rows["Zb word at 50"][3], "wrong")
    check("undefined median cannot be told", rows["L25a median"][3], "cannot be told")
    check("a shared word that splits is wrong", rows["the two draws share a word"][3], "wrong")
    check("Tn rise is right", rows["Tn how the counts move"][3], "right")
    check("flat Zb does not fall", rows["Zb how the counts move"][3], "wrong")
    check("Tn first level is right", rows["Tn first too-generous level"][3], "right")
    check("Ck word at 50 is wrong", rows["Ck word at 50"][3], "wrong")

    medians["L25a"] = "0.297510"
    medians["L25b"] = "0.300000"
    medians["L50a"] = "0.560000"
    rows = by_name(table.prediction_rows(ladder, medians))
    check("median inside 0.05 is right", rows["L25a median"][3], "right")
    check("median on the 0.05 line is right", rows["L25b median"][3], "right")
    check("median past 0.05 is wrong", rows["L50a median"][3], "wrong")

    # The headline is right only when the five names and Zt's word at 75 match.
    good = {}
    for comp in table.ORDER:
        good[comp] = table.row_from_slots(flat(150))
    good["Zf"] = table.row_from_slots(flat(100))
    good["Rf"] = table.row_from_slots(flat(100))
    good["Ck"] = table.row_from_slots(flat(100))
    zs = flat(40)
    good["Zs"] = table.row_from_slots(zs)
    zt = flat(40)
    zt[0] = 100
    zt["25a"] = zt["25b"] = 100
    zt["50a"] = zt["50b"] = 100
    good["Zt"] = table.row_from_slots(zt)
    rows = by_name(table.prediction_rows(good, {world: "0.250000" for world in table.NEW_WORLDS}))
    # L25 medians are on 0.25. L50 and L75 are not, so those four are wrong.
    check("headline can be right", rows["headline"][3], "right")
    check("L50a median off the level is wrong", rows["L50a median"][3], "wrong")


def test_split():
    ladder = {comp: table.row_from_slots(flat(100)) for comp in table.ORDER}
    ta = flat(100)
    ta["50a"] = 150
    ta["50b"] = 160
    ladder["Ta"] = table.row_from_slots(ta)
    ck = flat(100)
    ck["50a"] = 150
    ladder["Ck"] = table.row_from_slots(ck)
    zt = flat(100)
    zt["50a"] = 40
    ladder["Zt"] = table.row_from_slots(zt)
    groups = table.split_level(ladder, 50)
    check("both draws", [item["comp"] for item in groups["both"]], ["Ta"])
    check("one draw", [item["comp"] for item in groups["one"]], ["Ck"])
    not_names = [item["comp"] for item in groups["not"]]
    check("Zt disagree is not too generous", "Zt" in not_names, True)
    check("Ck is not in the not-too-generous list", "Ck" in not_names, False)
    check("Ta is not in the not-too-generous list", "Ta" in not_names, False)
    check("Zf stays not too generous", "Zf" in not_names, True)


def test_interval():
    """Three Wilson pairs from experiments/tag-bench-runs/output.txt."""
    lines = PUBLISHED.read_text().splitlines()
    for number, k, n in PUBLISHED_LINES:
        line = lines[number - 1]
        if f"{k}/{n}" not in line.split(" at10 ")[0]:
            raise SystemExit(f"FAIL line {number} is not {k}/{n}: {line}")
        match = re.search(r"Wilson\s+([\d.]+)-\s*([\d.]+)", line)
        if not match:
            raise SystemExit(f"FAIL line {number} has no Wilson pair: {line}")
        got = table.wilson_pair(k, n)
        check(f"Wilson line {number}", got, match.groups())
    check("80 is too strict", table.rate_word(80, 2000), "too-strict")
    check("81 holds", table.rate_word(81, 2000), "holds")
    check("119 holds", table.rate_word(119, 2000), "holds")
    check("120 is too generous", table.rate_word(120, 2000), "too-generous")


def test_move_and_largest():
    check("rise", table.move_word([100, 110, 120, 130, 140]), "rise")
    check("fall", table.move_word([140, 130, 120, 110, 100]), "fall")
    check("flat does not rise", table.move_word([100, 100, 100, 100, 100]), "does-not-rise")
    check("a step back does not rise", table.move_word([100, 90, 110, 120, 130]), "does-not-rise")
    ladder = {comp: table.row_from_slots(flat(100)) for comp in table.ORDER}
    me = flat(100)
    me["25a"] = 110
    me["25b"] = 180
    ladder["Me"] = table.row_from_slots(me)
    found = table.largest_differences(ladder)
    check("largest at 25", found[0][1], [("Me", 110, 180, 70)])


def test_quotes_are_the_plan():
    plan = (HERE / "plan.md").read_text()
    for quote in (table.SHARE_PLAN, table.MEDIAN_PLAN, table.HEADLINE_PLAN):
        if quote not in plan:
            raise SystemExit(f"FAIL plan quote is not in plan.md: {quote}")
    print("ok plan quotes")


def test_real_output_verdicts():
    """The committed outputs. Inverting the judge fails these."""
    assembled = table.load_dir(HERE)
    rows = by_name(assembled["predictions"])
    check("real predictions", len(rows), 68)
    wrong = [name for name, row in rows.items() if row[3] == "wrong"]
    right = [name for name, row in rows.items() if row[3] == "right"]
    unknown = [name for name, row in rows.items() if row[3] == "cannot be told"]
    check("real wrong count", len(wrong), 14)
    check("real right count", len(right), 54)
    check("real cannot be told", unknown, [])
    check("real Ck at 50", rows["Ck word at 50"][3], "wrong")
    check("real Zt at 75", rows["Zt word at 75"][3], "wrong")
    check("real Tn move", rows["Tn how the counts move"][3], "right")
    check("real Rf word at 50", rows["Rf word at 50"][3], "right")
    check("real headline", rows["headline"][3], "wrong")
    text = table.render(assembled)
    check("render is stable", table.render(assembled), text)
    check("tables.md is the print", (HERE / "tables.md").read_text(), text)
    blocks = _blocks(text)
    check("table count", len(blocks), 20)
    page = (HERE / "README.md").read_text()
    for index, block in enumerate(blocks):
        if block not in page:
            raise SystemExit(f"FAIL table {index} is not on the page:\n{block.splitlines()[0]}")
    print("ok page has the tables")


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


def main():
    test_parser()
    test_missing_line()
    test_verdicts()
    test_split()
    test_interval()
    test_move_and_largest()
    test_quotes_are_the_plan()
    test_real_output_verdicts()
    test_contradictions_stop()
    print("all ok")


def stops(name, fn, needle):
    try:
        fn()
    except SystemExit as exc:
        if needle not in str(exc):
            raise SystemExit(f"FAIL {name}: stopped with another message: {exc}")
        print(f"ok {name}")
        return
    raise SystemExit(f"FAIL {name}: did not stop")


def test_contradictions_stop():
    """The real outputs with one line changed: table.py has to stop, not print a table."""
    import tempfile

    def changed(old, new):
        """Load the outputs with one passage of between.txt changed. The copy is removed afterwards."""
        with tempfile.TemporaryDirectory() as made:
            folder = Path(made)
            for name in ("between.txt", "checks.txt", "worlds.txt", "recount.txt"):
                text = (HERE / name).read_text()
                if name == "between.txt":
                    if text.count(old) != 1:
                        raise SystemExit(f"FAIL the line to change is not there once: {old}")
                    text = text.replace(old, new)
                (folder / name).write_text(text)
            return table.load_dir(folder)

    headline = "HEADLINE size=29 at=50 not-too-generous Zf Zs Zt Rf"
    stops("a headline that lists a too-generous comparison stops",
          lambda: (changed(headline, headline.replace("Zt Rf", "Zt Ck Rf"))), "headline at 50")
    stops("a headline that drops a comparison stops",
          lambda: (changed(headline, headline.replace(" Rf", ""))), "headline at 50")
    level = "LEVEL 50 word=too-generous the draws disagree mean=124.0 L50a 134/2000 too-generous L50b 114/2000 holds"
    stops("a level count that is not the cell's count stops",
          lambda: (changed(level, level.replace("L50a 134/2000", "L50a 135/2000"))), "does not match the cell")
    stops("a level word that is not the rule's word stops",
          lambda: (changed(level, level.replace("word=too-generous the draws disagree", "word=holds the draws disagree"))), "word holds does not match")
    stops("a level without the mark that the draws disagree stops",
          lambda: (changed(level, level.replace("word=too-generous the draws disagree", "word=too-generous"))), "does not match")
    stops("a move that is not the rule's move stops",
          lambda: (changed("MOVE Tn rise\nCOMP S2\nLEVEL 0 word=too-generous mean=129.0", "MOVE Tn fall\nCOMP S2\nLEVEL 0 word=too-generous mean=129.0")), "READ MOVE Tn")


if __name__ == "__main__":
    main()
