"""The table program on hand-made counts and on copies of the outputs with one line changed.

    python3 -I experiments/tag-lock-draws/test_table.py

No committed file is written, moved or deleted: changed outputs go to a temporary folder,
and the last check compares the folder's bytes with those at the start.
"""

import contextlib
import hashlib
import io
import math
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import table  # noqa: E402

INPUTS = ("locks.txt", "checks.txt", "recount.txt", "worlds.txt")


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def texts():
    return {name: (HERE / name).read_text() for name in INPUTS}


def folder_bytes():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.iterdir()) if p.is_file()}


def test_words():
    check("words at the edges", [table.word(k) for k in (80, 81, 119, 120)], ["too-strict", "holds", "holds", "too-generous"])
    check("marks of a count", [table.shown(k) for k in (80, 100, 120)], ["*80*", "100", "**120**"])
    found = table.headline([120, 119, 130, 80, 120, 90, 90, 90], [120, 120, 119, 81, 300, 90, 90, 90])
    check("headline", found, {"both": 2, "A": 1, "B": 1, "neither": 4})
    sides = [table.side({"both": b, "A": 8 - b - n, "B": 0, "neither": n}) for b, n in ((5, 3), (4, 4), (3, 5))]
    check("headline words", sides, ["mostly-too-generous", "split", "mostly-not-too-generous"])


def test_f():
    # Sums 2, 4, 6 and differences 0, 2, 0: spreads 8 and 8/3 about their means, so F = 3.
    check("F by hand", table.f_ratio([1, 3, 3], [1, 1, 3]), 3.0)
    check("F does not depend on which set is A", table.f_ratio([1, 1, 3], [1, 3, 3]), 3.0)
    a = [100, 110, 120, 130, 140, 150, 160, 170]
    check("equal columns cross and have no ratio", (table.crosses(a, a), table.f_ratio(a, a)), (True, None))
    mirror = [300 - k for k in a]
    check("mirrored columns do not cross", (table.crosses(a, mirror), table.f_ratio(a, mirror)), (False, 0.0))
    check("no spread does not cross", table.crosses([5] * 8, [9] * 8), False)

    def pair(x, y):
        s = [2000 + x, 2000 - x] + [2000] * 6
        d = [0, 0, y, -y, 0, 0, 0, 0]
        return [(i + j) // 2 for i, j in zip(s, d)], [(i - j) // 2 for i, j in zip(s, d)]

    check("the line", [table.crosses(*pair(x, 1000)) for x in (1944, 1948)], [False, True])
    got = table.reading(*pair(1948, 1000))
    # Variance of the sums 2x²/7, of the differences 2y²/7; the lock variance is a quarter of the gap.
    check("lock spread", math.isclose(got["lock"] ** 2, (1948**2 - 1000**2) / 14), True)
    check("seed spread left", math.isclose(got["seed"] ** 2, 1000**2 / 7), True)
    check("limit", math.isclose(1 + 2 * got["limit"] ** 2, 3.787 * 1.948**2), True)
    check("the unseen draws leave out a and b", got["F_unseen"], 0.0)


def test_gap():
    gap, lock, seed = table.split_gap([133, 192], [141, 189])
    check("the two parts of a gap", (gap, lock, seed), (-56, -53.5, -2.5))
    check("they add up", lock + seed, gap)
    check("only the locks", table.split_gap([150, 100], [150, 100]), (50, 50.0, 0.0))
    check("only the seeds", table.split_gap([150, 150], [100, 100]), (50, 0.0, 50.0))
    check("ranks count from the smallest", [table.rank_of([30, 10, 20, 10], d) for d in range(4)], [4, 1, 3, 1])


def test_orders():
    counts = {(50, comp): ([100] * 8, [100] * 8) for comp in table.ORDER}
    a = [100, 110, 120, 130, 140, 150, 160, 170]
    counts[50, "In"] = (a, a)
    total = table.crossings_by_order(counts, 50)
    check("40,320 orders, the true one first", (len(total), total[0]), (40320, 1))
    # The reverse order is the last one. There the sums do not move.
    check("the reverse order does not cross", total[-1], 0)
    check("the orders agree with the rule", total[1], int(table.crosses(a, a[:6] + [a[7], a[6]])))


def test_orders_of():
    check("orders behind a share", [table.orders_of(f"{k / 40320:.6f}") for k in (1, 8, 17, 18, 40320)], [1, 8, 17, 18, 40320])
    check("names are counted", table.counted(["Ck", "In"]), "2: Ck, In")


def test_parser():
    counts, orders = table.read_locks(texts()["locks.txt"])
    check("a count from its cell", (counts[75, "Ck"][0][0], counts[75, "Ck"][1][1]), (120, 97))
    check("30 readings of 8 by 2", {(len(a), len(b)) for a, b in counts.values()}, {(8, 8)})
    check("30 keys", len(counts), 30)
    check("three lines of orders", [table.fields(x)["observed"] for x in orders], ["10", "10", "20"])
    return counts


def find(rows, name):
    return next(row for row in rows if row[0] == name)


def test_verdicts(counts):
    check("the three verdicts", [table.verdict(x) for x in (True, False, None)], ["right", "wrong", "cannot be told"])
    medians = table.read_worlds(texts()["worlds.txt"])
    rows = table.predictions(counts, medians)
    got = {row[0]: row[3] for row in rows}
    for name, want in {
        "In crosses the line at 50": "right", "Zs crosses the line at 50": "wrong", "Zb crosses the line at 75": "right",
        "how many cross": "wrong", "Ck at 75, on both seed sets": "wrong", "Ck at 75, on neither": "wrong",
        "Ck at 50, on both seed sets": "wrong", "Ck at 50, the word": "wrong", "Rf, no draw on both sets": "right",
        "In, too generous on both sets": "right", "S20, set A runs higher at 75": "right",
        "L50e median position": "right", "L50f median position": "wrong", "L50h median position": "wrong",
        "size of the lock spread": "wrong", "size of the seed spread": "cannot be told", "In has more": "right",
    }.items():
        check(f"verdict: {name}", got[name], want)

    # The opposite outcome has to turn each kind of verdict round.
    flat = [100, 101, 100, 101, 100, 101, 100, 101]
    other = dict(counts)
    for level in table.LEVELS:
        for comp in table.ORDER:
            other[level, comp] = (flat, flat[::-1])
    other[75, "Mr"] = ([150] * 8, flat)
    for comp in ("Rf", "Zf", "Zt", "Zs"):
        other[50, comp] = ([130] + flat[1:], [130] + flat[1:])
    other[50, "Ck"] = ([130] * 3 + [90] * 4 + [130], [130] * 3 + [90] * 5)
    other[75, "S20"] = ([100] * 8, [103] * 8)
    turned = {row[0]: row[3] for row in table.predictions(other, dict(medians, L50e=("0.400000", "0", "1"), L50f=("0.500000", "0", "1")))}
    for name, want in {
        "In crosses the line at 50": "wrong", "Zs crosses the line at 75": "right", "Mr crosses the line at 75": "wrong",
        "Ck at 75, on both seed sets": "right", "Ck at 75, on neither": "right",
        "Ck at 50, on both seed sets": "right", "Ck at 50, the word": "right",
        "Rf, no draw on both sets": "wrong", "Zs, no draw on both sets": "wrong",
        "In, too generous on both sets": "wrong", "Zb, too generous on both sets": "wrong",
        "S20, set A runs higher at 75": "wrong", "L50e median position": "wrong", "L50f median position": "right",
        "In has more": "wrong",
    }.items():
        check(f"turned round: {name}", turned[name], want)
    check("verdicts by group", table.tally(rows), [
        ("crossings of the line", 13, 17, 0, 30), ("how many cross", 0, 1, 0, 1), ("Ck", 0, 4, 0, 4),
        ("Rf, Zf, Zt, Zs and the other ten", 14, 0, 0, 14), ("seed sets at 75", 4, 0, 0, 4),
        ("median positions", 14, 2, 0, 16), ("sizes", 1, 1, 1, 3), ("all", 46, 25, 1, 72),
    ])
    # Five crossings is inside 2 to 8.
    check("how many cross, inside the range", find(table.predictions(other, medians), "how many cross")[2:], ("5 of 30", "right"))


def test_plan_words(counts):
    """Every quotation is in the plan, and the plan's table says what the program judges."""
    plan = (HERE / "plan.md").read_text()
    for row in table.predictions(counts, table.read_worlds(texts()["worlds.txt"])):
        if row[1] not in plan:
            raise SystemExit(f"FAIL not in the plan: {row[1]!r}")
    print("ok every quotation is in the plan")
    said = {}
    for line in plan[plan.index("| Comparison | Crosses the line at 50"):].splitlines()[2:17]:
        comp, at50, at75 = [x.strip() for x in line.split("|")[1:4]]
        said[50, comp], said[75, comp] = at50, at75
    check("the plan names 30 readings", set(said), set(counts))
    check("its yes are the program's", {key for key, x in said.items() if x == "**yes**"}, table.PREDICTED_CROSS)
    check("the rest are no", {x for key, x in said.items() if key not in table.PREDICTED_CROSS}, {"no"})


def stopped(name, old, new, *names, after=""):
    """One change in a copy of an output stops the program, with a message that names it."""
    changed = texts()
    source = changed[name]
    start = source.index(after) if after else 0
    at = source.find(old, start)
    if at < 0:
        raise SystemExit(f"FAIL {name} does not hold {old!r}")
    changed[name] = source[:at] + new + source[at + len(old):]
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        for key, text in changed.items():
            (temp / key).write_text(text)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                table.main([], temp)
        except SystemExit as stop:
            message = str(stop.code)
        else:
            raise SystemExit(f"FAIL {name} with {new!r} was accepted")
        if (temp / "tables.md").exists():
            raise SystemExit("FAIL tables.md was written from a contradictory output")
    for part in names:
        if part not in message:
            raise SystemExit(f"FAIL the message does not name {part!r}: {message}")
    print(f"ok stopped: {message[:110]}")


def test_contradictions():
    stopped("locks.txt", "DRAW L50a A 171/2000", "DRAW L50a A 172/2000", "locks.txt line", "DRAW L50a A 172/2000")
    stopped("locks.txt", "Zb 171/2000", "Zb 172/2000", "L50a on set A", "Zb 172/2000")
    stopped("locks.txt", table.count_line("Zb", 171), table.count_line("Zb", 172), "DRAW L50a A 171/2000")
    stopped("locks.txt", "B 107/2000 holds", "B 107/2000 too-generous", "DRAW L75a", "too-generous", after="READ level=75")
    stopped("locks.txt", "SEEDS Zb mean_difference=-9.750", "SEEDS Zb mean_difference=9.750", "SEEDS Zb")
    stopped("locks.txt", "LOCKS Zf set=B mean=97.500 sd=8.332", "LOCKS Zf set=B mean=97.500 sd=8.333", "LOCKS Zf set=B")
    stopped("locks.txt", "F=3.036 line=3.787 not-shown", "F=3.036 line=3.787 the-locks-move-it", "TWOWAY Ck")
    stopped("locks.txt", "UNSEEN Zt draws=c-h F=2.005 line=5.050 under", "UNSEEN Zt draws=c-h F=2.005 line=5.050 over", "UNSEEN Zt")
    stopped("locks.txt", "Ck both=3 A_only=3", "Ck both=4 A_only=2", "HEADLINE level=75 Ck both=4")
    stopped("locks.txt", "neither=2 split", "neither=2 mostly-too-generous", "HEADLINE level=75 Ck")
    stopped("locks.txt", "CROSS level=50 10/15 Zs", "CROSS level=50 10/15 Zb", "CROSS level=50")
    stopped("locks.txt", "share_at_least=0.000198", "share_at_least=0.000199", "ORDERS level=75")
    stopped("locks.txt", "CELL world=L50c", "CELL world=L50z", "missing cell", "L50c on set A")
    stopped("recount.txt", "found=119/2000", "found=118/2000", "recount.txt differs", "L50c")
    stopped("recount.txt", "same=2296 differ=0", "same=2295 differ=1", "lists of L50a")
    stopped("recount.txt", "32 of 32", "31 of 32", "last line")
    stopped("checks.txt", "Zb 171/171 PASS", "Zb 171/170 FAIL", "checks.txt", "Zb 171/170")
    stopped("worlds.txt", "median=0.551904", "median=0.549904", "worlds.txt", "L50f")


def test_tables_and_page():
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        for name in INPUTS:
            shutil.copyfile(HERE / name, temp / name)
        with contextlib.redirect_stdout(io.StringIO()):
            check("the program writes", table.main([], temp), 0)
            first = (temp / "tables.md").read_bytes()
            table.main([], temp)
            check("the same bytes twice", (temp / "tables.md").read_bytes() == first, True)
            check("--check passes on them", table.main(["--check"], temp), 0)
        check("the committed tables are these", (HERE / "tables.md").read_bytes() == first, True)
        edited = first.replace(b"10 of 15", b"11 of 15", 1)
        (temp / "tables.md").write_bytes(edited)
        try:
            table.main(["--check"], temp)
        except SystemExit as stop:
            check("--check fails on an edited table", "tables.md" in str(stop.code), True)
        else:
            raise SystemExit("FAIL --check accepted an edited table")
        check("--check writes nothing", (temp / "tables.md").read_bytes() == edited, True)

    def blocks(text):
        out, block = [], []
        for line in text.splitlines() + [""]:
            if line.startswith("|"):
                block.append(line)
            elif block:
                out.append("\n".join(block))
                block = []
        return out

    printed = blocks(first.decode())
    page = blocks((HERE / "README.md").read_text())
    check("every table is on the page", [x.splitlines()[0] for x in printed if x not in page], [])
    check("the page has no other table", [x.splitlines()[0] for x in page if x not in printed], [])


def main():
    before = folder_bytes()
    test_words()
    test_f()
    test_gap()
    test_orders()
    test_orders_of()
    counts = test_parser()
    test_verdicts(counts)
    test_plan_words(counts)
    test_contradictions()
    test_tables_and_page()
    check("the task folder has the bytes it had at the start", folder_bytes() == before, True)
    print("all tests passed")


if __name__ == "__main__":
    main()
