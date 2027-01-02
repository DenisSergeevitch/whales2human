"""Tests of the table program: the rules on made-up counts, and the real outputs with one false line.

    python3 -I -B experiments/tag-draws-seven/test_table.py

Standard library only. It works on copies in a temporary folder. The committed files are
compared with their bytes at the start, and never written.
"""

import contextlib
import io
import math
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import table  # noqa: E402

HERE = table.HERE
rules, refs = table.rules, table.refs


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
    check("two errors", [refs.beyond([m + (7 if i % 2 else -7) for i in range(8)]) for m in (5, 6, -5, -6)], [False, True, False, True])
    check("the answers", [refs.answer(c, far) for c in (True, False) for far in (False, True)],
          ["the-lock-draw", "both", "not-separated", "the-seeds"])
    check("the published gaps and their parts", [refs.gap((110, 107), (126, 124)), refs.gap((129, 122), (124, 101))],
          [(-14, 2.5, -16.5), (28, 15.0, 13.0)])
    check("binomial p", [round(refs.split_p(*pair), 4) for pair in ((57, 26), (26, 57), (28, 27), (0, 0), (0, 6))],
          [0.0009, 0.0009, 1.0, 1.0, 0.0312])
    check("share of orders, the best order of 24", refs.orders_share((1, 2, 4, 8), (1, 2, 4, 8)), 1 / 24)
    check("the headline sides", [rules.side(dict(both=x, neither=y)) for x, y in ((5, 3), (4, 4), (3, 5))],
          ["mostly-too-generous", "split", "mostly-not-too-generous"])


def test_ranks():
    check("equal values share their rank", table.double_ranks((5, 1, 5, 9)), [5, 2, 5, 8])
    check("four in the same order", table.rank_relation((1, 2, 3, 4), (10, 20, 30, 40)), (1.0, 2 / 24))
    check("four in the opposite order", table.rank_relation((1, 2, 3, 4), (4, 3, 2, 1)), (-1.0, 2 / 24))
    rho, p = table.rank_relation(tuple(range(8)), (1, 0, 2, 3, 4, 5, 6, 7))  # one swap: 1 - 6 * 2 / 504
    # Only the true order (rho 1) and the 7 swaps of neighbours reach it, and as many the other way.
    check("one swap of neighbours in eight", (round(rho, 6), p), (round(1 - 12 / 504, 6), 16 / 40320))
    check("no spread", table.rank_relation((3, 3, 3), (1, 2, 3)), (None, None))
    check("the rank words", [table.relation_word(*pair) for pair in ((0.9, 0.01), (-0.9, 0.01), (0.9, 0.05), (0.5, 0.06), (None, None))],
          ["runs-the-same-way", "runs-the-opposite-way", "runs-the-same-way", "not-shown", "not-shown"])


def test_chance():
    # The binomial terms worked out another way, each from the one before.
    term, sums = 0.95**2000, {"too-strict": 0.0, "holds": 0.0, "too-generous": 0.0}
    for k in range(400):
        sums["too-strict" if k <= 80 else "holds" if k <= 119 else "too-generous"] += term
        term *= (2000 - k) / (k + 1) / 19
    for word, want in sums.items():
        check(f"chance of {word} at a true 5%", math.isclose(table.chance_of(word), want, rel_tol=1e-9), True)
    check("32 cells at a true 5%", [round(32 * table.chance_of(w), 2) for w in ("too-generous", "too-strict")], [0.8, 0.64])
    # Student's t with 7 degrees of freedom beyond 2, in closed form.
    angle = math.atan(2 / math.sqrt(7))
    c = math.cos(angle)
    inside = 2 / math.pi * (angle + math.sin(angle) * (c + 2 / 3 * c**3 + 8 / 15 * c**5))
    check("beyond two standard errors with no shift", round(1 - inside, 3), table.BEYOND_BY_CHANCE)


def planned():
    """Made-up counts under which every prediction of the plan is right."""
    rows = {
        (50, "matched"): ((93, 95, 91, 92, 94, 97, 98, 99), (94, 95, 91, 93, 99, 99, 94, 97)),
        (75, "matched"): ((95, 97, 97, 95, 98, 92, 93, 93), (99, 91, 98, 91, 98, 94, 97, 99)),
        (50, "W0"): ((115, 112, 115, 111, 114, 118, 121, 123), (118, 104, 112, 118, 127, 120, 126, 124)),
        (75, "W0"): ((129, 125, 122, 129, 129, 117, 108, 102), (125, 126, 106, 110, 94, 112, 112, 121)),
        (50, "W1"): ((98, 96, 94, 94, 93, 99, 100, 96), (95, 101, 96, 101, 99, 101, 98, 96)),
        (75, "W1"): ((96, 98, 94, 98, 93, 100, 93, 95), (95, 97, 100, 93, 101, 94, 99, 94)),
    }
    flat = {"Zb": 250, "Me": 250, "Mp": 180, "Mr": 250, "Zs": 40}
    for level in table.LEVELS:
        for comp in table.FOURTEEN:
            base = flat.get(comp, 130)
            # In moves with the lock draw alone, the others with the seed set alone.
            a = [base + (10 * i if comp == "In" else i % 2) for i in range(8)]
            rows[level, comp] = (a, [x + (i % 3 if comp == "In" else 1 - 2 * (i % 2)) for i, x in enumerate(a)])
    counts, splits, then = {}, {}, {}
    for level, letter, s in table.CELLS:
        i, j = table.LETTERS.index(letter), table.SETS.index(s)
        found = {name: rows[level, name][j][i] for name in table.REFS + table.FOURTEEN}
        counts[level, letter, s] = found
        splits[level, letter, s] = {ref: (40 + found[ref] - found["matched"], 40) for ref in table.OTHER}
    for ref, level in table.READINGS:
        now = [x + y for x, y in zip(*rows[level, ref])]
        order = sorted(range(8), key=lambda i: now[i])
        old = [0] * 8
        for place, i in enumerate(order):  # a weak relation: rho near 0.5
            old[i] = (3, 2, 1, 0, 7, 6, 5, 4)[place]
        then[level, ref] = tuple(old)
    return counts, splits, then


def judge(counts, splits, then):
    return table.predictions(counts, splits, then, table.crossings(counts))


def test_verdicts():
    check("the three verdicts", table.VERDICT, {True: "right", False: "wrong", None: "cannot be told"})
    counts, splits, then = planned()
    judged = judge(counts, splits, then)
    check("counts made as the plan says: every prediction is right", [r for r in judged if r[3] != "right"], [])

    def change(*cells, old=None):
        c = {key: dict(v) for key, v in counts.items()}
        p = {key: dict(v) for key, v in splits.items()}
        for level, letter, s, name, k in cells:
            c[level, letter, s][name] = k
            if name in table.OTHER:
                p[level, letter, s][name] = (40 + k - c[level, letter, s]["matched"], 40)
        return {r[0]: r[3] for r in judge(c, p, dict(then, **(old or {}))) if r[3] != "right"}

    check("one hunt-number cell at 120", {"Hunt number cells", "Hunt number, 75, draws too generous on B"} <= set(change((75, "d", "B", "W1", 120))), True)
    check("one hunt-number cell at 119", "Hunt number cells" in change((75, "d", "B", "W1", 119)), False)
    check("one matched cell at 120", "Matched cells" in change((50, "a", "A", "matched", 120)), True)
    low = [cell for cell in table.CELLS if counts[cell]["W0"] <= counts[cell]["matched"]]
    check("made-up cells with no excess by the clock", low, [(75, "e", "B")])
    check("the clock above in all 32", "Excess, clock, not in every cell" in change((75, "e", "B", "W0", 99)), True)
    under = [(level, letter, s, "W0", 80) for level, letter, s in table.CELLS[:4]]
    check("the clock above in 27", "Excess, clock, most cells" in change(*under), True)
    check("In under the line at 75", "The fourteen others, In" in change(*((75, x, "B", "In", 110) for x in "efgh")), True)
    check("one comparison that holds in all 32", "The fourteen others, holding" in change(*((lv, x, s, "Ck", 100) for lv, x, s in table.CELLS)), True)
    check("Zs holds once", list(change((50, "a", "A", "Zs", 90))), ["The fourteen others, too strict"])
    check("Mr holds once", "The fourteen others, too generous" in change((50, "a", "A", "Mr", 119)), True)
    lost = judge(counts, splits, {**then, (50, "W0"): (1,) * 8})
    check("no spread at 29 cannot be told", [r[0] for r in lost if r[3] == "cannot be told"], ["Clock, 50, sign of the rank correlation with 29"])
    lost = judge(counts, splits, {**then, (50, "W0"): tuple(-x for x in then[50, "W0"])})
    check("the opposite order is wrong", [r[0] for r in lost if r[3] == "wrong"], ["Clock, 50, sign of the rank correlation with 29"])


WRONG = [
    "Clock, 50, F", "Clock, 75, F", "Hunt number, 50, F", "Hunt number, 75, F", "Hunt number cells", "Matched cells",
    "Matched, 75, draws too generous on A", "Clock, 50, draws too generous on A", "Clock, 75, draws too generous on A",
    "Hunt number, 50, draws too generous on A", "Hunt number, 75, draws too generous on A", "Clock, 50, draws too generous on B",
    "Clock, 75, draws too generous on B", "Clock, 75, headline word", "Matched, 50, sign of the rank correlation with 29",
    "Rank correlations, p", "Clock, 50, answer", "Clock, 75, answer", "Clock, mean of D against two standard errors",
    "Excess, clock, not in every cell", "Excess, F", "The fourteen others, In",
]


def test_real_verdicts():
    judged = judge(*table.parse((HERE / "seven.txt").read_text()))
    check("the wrong predictions of the run", [r[0] for r in judged if r[3] == "wrong"], WRONG)
    check("the others are right", (len(judged), sum(r[3] == "right" for r in judged)), (46, 24))
    check("F is judged first, then the two kinds of cells", [r[0].split(", ")[-1] for r in judged[:8]], ["F"] * 6 + ["Hunt number cells", "Matched cells"])
    # Before the notes, so a later note cannot supply the words.
    plan = (HERE / "plan.md").read_text().split("\n## Note")[0].split("## Predictions")[1]
    check("the plan's words are in its predictions", [r[1] for r in judged if r[1] not in plan], [])


def test_parser():
    counts, splits, then = table.parse((HERE / "seven.txt").read_text())
    check("32 cells, 17 counts, two splits, six rows at 29", (len(counts), {len(c) for c in counts.values()}, {len(s) for s in splits.values()}, len(then)),
          (32, {17}, {2}, 6))
    check("a cell read by eye", ({k: counts[75, "h", "A"][k] for k in table.REFS}, splits[75, "h", "A"]),
          ({"matched": 102, "W0": 173, "W1": 143}, {"W0": (94, 23), "W1": (52, 11)}))
    check("set B is not set A", (counts[75, "h", "B"]["W1"], splits[75, "h", "B"]["W1"]), (110, (38, 14)))
    check("a count of another comparison", (counts[50, "a", "A"]["Zb"], counts[50, "a", "A"]["Mr"]), (277, 268))


def test_published():
    """What table.py takes as given from earlier pages, held against their committed outputs."""
    _, _, then = table.parse((HERE / "seven.txt").read_text())
    f29 = table.read_f29((HERE / "checks.txt").read_text())
    old, key = {}, None
    for line in (HERE.parent / "tag-ref-locks" / "reflocks.txt").read_text().splitlines():
        if line.startswith("READ "):
            break
        if line.startswith("CELL "):
            m = re.match(r"CELL world=L(\d+)(\w) size=29 .* set=(\w)$", line)
            key = int(m[1]), m[2], m[3]
        elif m := re.match(r"Rf ref=(\w+) (\d+)/", line):
            old[key + (m[1],)] = int(m[2])
    check("96 counts at 29", len(old), 96)
    for ref, level in table.READINGS:
        a, b = (tuple(old[level, letter, s, ref] for letter in table.LETTERS) for s in table.SETS)
        check(f"means and F at 29, {ref} at {level}", (then[level, ref], f29[level, ref]),
              (tuple((x + y) / 2 for x, y in zip(a, b)), f"{rules.f_ratio(a, b):.3f}"))
    lines = (HERE.parent / "tag-bench-runs" / "output.txt").read_text().splitlines()
    for world in ("W0", "W1"):
        at = [i for i, line in enumerate(lines) if line.startswith(f"CELL world={world} size=7 gap=none how=- ")]
        block = lines[at[0] + 2:at[0] + 18]  # fifteen comparisons and Zb-read
        found = {line.split()[0]: int(re.search(r"(?:\| rank |^\w+ )(\d+)/2000", line)[1]) for line in block if "-read" not in line}
        check(f"T-5632's nearer-side counts at 7, {world}", (len(at), found), (1, table.ENDS[world]))


# ---------------------------------------------------------------- the real outputs, one false line at a time


def test_false_lines(folder):
    def copies():
        for name in table.INPUTS:
            shutil.copyfile(HERE / name, folder / name)

    copies()
    check("the true outputs give the tables", run(folder), 0)
    check("the same bytes as the committed tables", (folder / "tables.md").read_bytes(), (HERE / "tables.md").read_bytes())
    check("--check agrees", run(folder, ["--check"]), 0)
    (folder / "tables.md").write_text((folder / "tables.md").read_text().replace("| 175 |", "| 174 |", 1))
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

    result = "seven.txt"
    false("a count changed in the table", result, "DRAW L75f ref=W1 A 135/", "DRAW L75f ref=W1 A 134/", "DRAW L75f ref=W1")
    false("a count changed in its cell", result, "Rf ref=W1 143/2000", "Rf ref=W1 142/2000", "PAIR L75h ref=W1 on set A", "142 less 102")
    false("a count of another comparison changed in its cell", result, "Zb 277/2000", "Zb 276/2000", "Zb 276/2000")
    false("a word alone", result, "A 143/2000 too-generous B 110/2000 holds", "A 143/2000 holds B 110/2000 holds", "DRAW L75h ref=W1")
    false("a headline count", result, "both=6 A_only=2", "both=7 A_only=1", "HEADLINE level=75 ref=W0")
    false("a headline word", result, "ref=W0 both=3 A_only=0 B_only=5 neither=0 split", "ref=W0 both=3 A_only=0 B_only=5 neither=0 mostly-too-generous",
          "HEADLINE level=50 ref=W0")
    false("the answer", result, "ANSWER level=75 ref=W0 both", "ANSWER level=75 ref=W0 the-lock-draw", "ANSWER level=75 ref=W0")
    false("a gap part", result, "seed_part=+13.0", "seed_part=+3.0", "GAP level=75 ref=W0")
    false("one side of a split", result, "A +71 more=94 fewer=23", "A +71 more=93 fewer=23", "PAIR L75h ref=W0 on set A")
    false("both sides of a split", result, "A +1 more=45 fewer=44 p=1.0000", "A +1 more=46 fewer=45 p=1.0000", "recount.txt line", "L75b")
    false("a binomial p", result, "more=45 fewer=44 p=1.0000", "more=45 fewer=44 p=0.0400", "PAIR L75b ref=W0")
    false("a seed word", result, "standard_error=3.116 more-than-two-errors-from-0", "standard_error=3.116 within-two-errors-of-0", "SEEDS level=50 ref=W0")
    false("a word of F", result, "F=1.436 line=3.787 not-shown lock_spread=4.377", "F=1.436 line=3.787 the-locks-move-this-count lock_spread=4.377",
          "TWOWAY level=50 ref=matched")
    false("a share of orders", result, "share_at_least=0.026389", "share_at_least=0.056389", "ORDERS level=50 ref=W0")
    false("a tally of words", result, "ref=W1 too_generous=4 holds=28", "ref=W1 too_generous=3 holds=29", "WORDS level=50+75 ref=W1")
    false("the cells above", result, "above_0=32 at_0=0", "above_0=31 at_0=1", "ABOVE ref=W0")
    false("a crossing", result, "crossed=1 of=14", "crossed=2 of=14", "CROSS level=75")
    false("the share of the crossings", result, "share_at_least=0.414732", "share_at_least=0.014732", "ORDERS level=75 comps=14")
    false("a rank word", result, "rho=+0.4762 p=0.243056 not-shown", "rho=+0.4762 p=0.243056 runs-the-same-way", "RANKS level=50 ref=W0")
    false("a rank p", result, "rho=+0.8024 p=0.021528", "rho=+0.8024 p=0.121528", "RANKS level=75 ref=W1")
    false("a mean at 29", result, "at_29=131.5,110.5", "at_29=101.5,110.5", "RANKS level=75 ref=W0")
    copies()
    text = (folder / result).read_text()
    start = text.index("CELL world=L75c ")
    (folder / result).write_text(text[:start] + text[text.index("CELL world=L75d "):])
    check("a missing cell is named", "no matched count for L75c on set A" in str(run(folder)), True)
    false("a check that failed", "checks.txt", "CHECK S cue=L50g set=B 28/28 PASS", "CHECK S cue=L50g set=B 27/28 FAIL", "checks.txt line", "L50g")
    false("an F at 29 in the checks alone", "checks.txt", "F_at_29 9.384/9.384", "F_at_29 9.385/9.385", "SIZES level=75 ref=W0")
    line = next(x for x in (HERE / "recount.txt").read_text().splitlines() if "L75h set=A ref=W1" in x)
    false("a recount that differs", "recount.txt", line, line.replace("143", "142", 1), "recount.txt line", "L75h set=A ref=W1")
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
    test_ranks()
    test_chance()
    test_verdicts()
    test_real_verdicts()
    test_parser()
    test_published()
    with tempfile.TemporaryDirectory() as name:
        test_false_lines(Path(name))
    test_page()
    check("the committed files have the bytes they had", committed() == before, True)
    print("all tests passed")


if __name__ == "__main__":
    main()
