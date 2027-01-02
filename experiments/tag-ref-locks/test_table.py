"""Tests of the table program: the rules on made-up counts, and the real outputs with one false line.

    python3 -I experiments/tag-ref-locks/test_table.py

Standard library only. It works on copies in a temporary folder. The committed files are
compared with their bytes at the start, and never written.
"""

import contextlib
import io
import math
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import table  # noqa: E402

HERE = table.HERE
rules = table.rules


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def committed():
    return {path.name: path.read_bytes() for path in sorted(HERE.iterdir()) if path.is_file()}


def run(folder, argv=()):
    """The program on a folder: the code it returns, or the message it stops with."""
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            return table.main(list(argv), folder)
        except SystemExit as stopped:
            return stopped.code


# ---------------------------------------------------------------- rules on made-up counts


def test_rules():
    check("words", [rules.word(k) for k in (80, 81, 119, 120)], ["too-strict", "holds", "holds", "too-generous"])
    a, b = (134, 120, 151, 118, 140, 129, 133, 125), (120, 114, 139, 121, 128, 131, 117, 119)
    # F from the two means and the two sums of squares, worked out here another way.
    t, d = [x + y for x, y in zip(a, b)], [x - y for x, y in zip(a, b)]
    want = sum((x - sum(t) / 8) ** 2 for x in t) / sum((x - sum(d) / 8) ** 2 for x in d)
    check("F", math.isclose(rules.f_ratio(a, b), want), True)
    for spread, over in ((1946, False), (1947, True)):  # 1000 * sqrt(3.787) is 1946.02
        x = [1000 + spread, 1000 - spread, 1000, 1000, 1000, 1000, 1000, 1000]
        y = [1000 + spread, 1000 - spread, 1000, 1000, 1000, 1000, 1000, 1000]
        x[2:4], y[2:4] = [1000 + 1000, 1000 - 1000], [1000 - 1000, 1000 + 1000]
        check(f"the line with sums of {spread} against differences of 1000", rules.crosses(x, y), over)
    check("two errors", [table.beyond([m + (7 if i % 2 else -7) for i in range(8)]) for m in (5, 6, -5, -6)],
          [False, True, False, True])
    check("no difference is within", table.beyond([0] * 8), False)
    check("the answers", [table.answer(c, far) for c in (True, False) for far in (False, True)],
          ["the-lock-draw", "both", "not-separated", "the-seeds"])
    check("the gap and its parts", table.gap((125, 117), (132, 104)), (21, 18.0, 3.0))
    check("binomial p", [round(table.split_p(*pair), 4) for pair in ((57, 26), (26, 57), (28, 27), (0, 0), (0, 6))],
          [0.0009, 0.0009, 1.0, 1.0, 0.0312])
    check("share of orders, the best order of 24", table.orders_share((1, 2, 4, 8), (1, 2, 4, 8)), 1 / 24)
    check("share of orders, the worst order", table.orders_share((1, 2, 4, 8), (8, 4, 2, 1)), 1.0)
    check("the headline sides", [rules.side(dict(both=x, neither=y)) for x, y in ((5, 3), (4, 4), (3, 5))],
          ["mostly-too-generous", "split", "mostly-not-too-generous"])


def planned():
    """Made-up counts under which every prediction of the plan is right. Matched is 100 everywhere."""
    rows = {
        (50, "W0"): ((125, 105, 122, 104, 121, 110, 106, 117), (106, 111, 128, 109, 126, 104, 123, 105)),
        (75, "W0"): ((126, 105, 124, 137, 108, 131, 123, 149), (125, 109, 115, 130, 112, 133, 121, 146)),
        (50, "W1"): ((95, 98, 103, 97, 101, 99, 96, 104), (99, 101, 96, 98, 95, 102, 97, 94)),
        (75, "W1"): ((95, 98, 103, 97, 101, 99, 96, 104), (99, 101, 96, 98, 95, 102, 97, 94)),
    }
    counts, splits = {}, {}
    for level, letter, s in table.CELLS:
        i, j = table.LETTERS.index(letter), table.SETS.index(s)
        found = {ref: rows[level, ref][j][i] for ref in table.OTHER}
        counts[level, letter, s] = dict(found, matched=100)
        splits[level, letter, s] = {ref: (k - 60, 40) for ref, k in found.items()}
    return counts, splits


def test_verdicts():
    check("the three verdicts", table.VERDICT, {True: "right", False: "wrong", None: "cannot be told"})
    counts, splits = planned()
    judged = table.predictions(counts, splits)
    check("counts made as the plan says: every prediction is right", [r[0] for r in judged if r[3] != "right"], [])

    def change(level, letter, s, ref, k):
        c = {key: dict(v) for key, v in counts.items()}
        p = {key: dict(v) for key, v in splits.items()}
        c[level, letter, s][ref], p[level, letter, s][ref] = k, (k - 60, 40)
        return {r[0] for r in table.predictions(c, p) if r[3] == "wrong"}

    wrong = change(75, "d", "B", "W1", 120)
    check("one hunt-number cell at 120", "Hunt number, the 32 cells" in wrong, True)
    check("one hunt-number cell at 119", "Hunt number, the 32 cells" in change(75, "d", "B", "W1", 119), False)
    wrong = change(50, "b", "A", "W0", 120)
    check("one clock draw more on A at 50", {"Clock, 50, too generous on set A", "Clock, 50, on both, on one, on neither",
                                             "Clock, 50, the draws on A"} <= wrong, True)
    check("and nothing at 75", [x for x in wrong if "75" in x], [])


def test_real_verdicts():
    counts, splits = table.parse((HERE / "reflocks.txt").read_text())
    judged = table.predictions(counts, splits)
    wrong = [
        "Hunt number, the 32 cells", "Hunt number, F", "Clock, 75, too generous on set A", "Clock, 50, too generous on set B",
        "Clock, 50, on both, on one, on neither", "Clock, 75, on both, on one, on neither",
        "Clock, 75, mean of D against two standard errors", "Clock, 50, F", "Clock, 50, answer", "Clock, 75, answer",
        "Clock, 50, the draws on B", "Clock, 75, the draws on A", "Excess, hunt number, F",
    ]
    check("the wrong predictions of the run", [r[0] for r in judged if r[3] == "wrong"], wrong)
    check("the others are right", (len(judged), sum(r[3] == "right" for r in judged)), (31, 18))
    check("the hunt-number reference is judged first", [r[0][:11] for r in judged[:4]], ["Hunt number"] * 4)
    # Before the notes, so a later note cannot supply the words.
    plan = (HERE / "plan.md").read_text().split("\n## Note")[0].split("## Predictions")[1]
    check("the plan's words are in its predictions", [r[1] for r in judged if r[1] not in plan], [])


def test_parser():
    text = (HERE / "reflocks.txt").read_text()
    counts, splits = table.parse(text)
    check("32 cells, three references, two splits", (len(counts), {len(c) for c in counts.values()}, {len(s) for s in splits.values()}),
          (32, {3}, {2}))
    check("a cell read by eye", (counts[75, "h", "A"], splits[75, "h", "A"]),
          ({"matched": 105, "W0": 152, "W1": 134}, {"W0": (59, 12), "W1": (36, 7)}))
    check("set B is not set A", (counts[75, "h", "B"]["W1"], splits[75, "h", "B"]["W1"]), (108, (24, 10)))


# ---------------------------------------------------------------- the real outputs, one false line at a time


def test_false_lines(folder):
    def copies():
        for name in table.INPUTS:
            shutil.copyfile(HERE / name, folder / name)

    copies()
    check("the true outputs give the tables", run(folder), 0)
    check("the same bytes as the committed tables", (folder / "tables.md").read_bytes(), (HERE / "tables.md").read_bytes())
    check("--check agrees", run(folder, ["--check"]), 0)
    (folder / "tables.md").write_text((folder / "tables.md").read_text().replace("| 153 |", "| 154 |", 1))
    before = (folder / "tables.md").read_bytes()
    check("--check sees a changed table", "tables.md is not" in str(run(folder, ["--check"])), True)
    check("--check writes nothing", (folder / "tables.md").read_bytes(), before)

    def false(name, file, old, new, *told):
        copies()
        (folder / "tables.md").unlink(missing_ok=True)
        text = (folder / file).read_text()
        if text.count(old) != 1:
            raise SystemExit(f"FAIL {name}: {old!r} is in {file} {text.count(old)} times")
        (folder / file).write_text(text.replace(old, new))
        message = str(run(folder))
        check(f"{name}: stops and names it", (message[:5], [x for x in told if x not in message]), ("STOP ", []))
        check(f"{name}: writes no table", (folder / "tables.md").exists(), False)

    result = "reflocks.txt"
    false("a count changed in the table", result, "DRAW L50e ref=W1 A 126/", "DRAW L50e ref=W1 A 125/", "DRAW L50e ref=W1")
    false("a count changed in its cell", result, "Rf ref=W1 126/2000", "Rf ref=W1 127/2000", "Rf ref=W1 127/2000")
    false("a word alone", result, "A 126/2000 too-generous B 109/2000 holds", "A 126/2000 holds B 109/2000 holds", "DRAW L50e ref=W1")
    false("a headline count", result, "both=5 A_only=2", "both=6 A_only=1", "HEADLINE level=75 ref=W0")
    false("a headline word", result, "neither=3 split", "neither=3 mostly-too-generous", "HEADLINE level=50 ref=W0")
    false("the answer", result, "ANSWER level=75 ref=W0 both", "ANSWER level=75 ref=W0 the-lock-draw", "ANSWER level=75 ref=W0")
    false("a gap part", result, "seed_part=+14.0", "seed_part=+4.0", "GAP level=75 ref=W0")
    false("one side of a split", result, "A +52 more=67 fewer=15", "A +52 more=66 fewer=15", "PAIR L50e ref=W0 on set A")
    false("both sides of a split", result, "A +52 more=67 fewer=15 p=0.0000", "A +52 more=97 fewer=45 p=0.0000", "recount.txt line", "L50e")
    false("the sign of an excess", result, "A +52 more=67", "A -52 more=67", "PAIR L50e ref=W0")
    false("a binomial p", result, "fewer=33 p=0.6353", "fewer=33 p=0.0353", "PAIR L75b ref=W0")
    false("the signs", result, "above_0=6 at_0=0 below_0=10", "above_0=10 at_0=0 below_0=6", "SIGNS level=50 ref=W1")
    false("a seed word", result, "standard_error=3.459 more-than-two-errors-from-0", "standard_error=3.459 within-two-errors-of-0",
          "SEEDS level=75 ref=W0")
    false("a word of F", result, "F=2.357 line=3.787 not-shown", "F=2.357 line=3.787 the-locks-move-this-excess", "TWOWAY excess level=50 ref=W0")
    false("a share of orders", result, "share_at_least=0.022173", "share_at_least=0.052173", "ORDERS level=50 ref=W0")
    false("the unseen draws", result, "F=5.506 line=5.050 over", "F=5.506 line=5.050 under", "UNSEEN level=50 ref=W0")
    copies()
    text = (folder / result).read_text()
    start = text.index("CELL world=L75c ")
    (folder / result).write_text(text[:start] + text[text.index("CELL world=L75d "):])
    check("a missing cell is named", "no matched count for L75c on set A" in str(run(folder)), True)
    false("a check that failed", "checks.txt", "CHECK M cue=L50g set=B 15/15 PASS", "CHECK M cue=L50g set=B 14/15 FAIL", "checks.txt line", "L50g")
    false("a recount that differs", "recount.txt", "L75h set=A ref=W1 found=134/2000", "L75h set=A ref=W1 found=133/2000",
          "recount.txt line", "L75h set=A ref=W1")
    copies()
    (folder / "recount.txt").unlink()
    check("a missing file is named", str(run(folder)), "STOP recount.txt is missing")


# ---------------------------------------------------------------- the page


def tables_of(text):
    out, block = [], []
    for line in text.splitlines() + [""]:
        if line.startswith("|"):
            block.append(line)
        elif block:
            out.append("\n".join(block))
            block = []
    return out


def test_page():
    made, page = (tables_of((HERE / name).read_text()) for name in ("tables.md", "README.md"))
    check("every table is on the page", [t.splitlines()[0] for t in made if t not in page], [])
    check("every table of the page is a print of the program", [t.splitlines()[0] for t in page if t not in made], [])


def main():
    before = committed()
    test_rules()
    test_verdicts()
    test_real_verdicts()
    test_parser()
    with tempfile.TemporaryDirectory() as name:
        test_false_lines(Path(name))
    test_page()
    check("the committed files have the bytes they had", committed() == before, True)
    print("all tests passed")


if __name__ == "__main__":
    main()
