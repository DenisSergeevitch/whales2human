"""Made-up records and made-up counts for the lock draws at 7 encounters. No extract.

    python3 -I experiments/tag-draws-seven/test_seven.py

Files are written to a temporary folder only. The committed outputs are compared
before and after, and never written. The made-up records are those of
experiments/tag-ref-locks/test_reflocks.py.
"""

import contextlib
import io
import itertools
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import seven  # noqa: E402  (it sets the thread limits before numpy is loaded)
import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from test_reflocks import check, made_up_data, replaced  # noqa: E402

between, locks, reflocks, runs, tb = seven.between, seven.locks, seven.reflocks, seven.runs, seven.tb
N = runs.NULL_N
ONE_COUNT = runs.ZERO + ("Zt",)
LETTERS = "abcdefgh"


# ---------------------------------------------------------------- the cells


def test_cells():
    cells = locks.all_cells()
    check("32 cells of 7 encounters", (len(cells), {c["size"] for c in cells}, {c["count"] for c in cells}), (32, {7}, {2000}))
    check("the seed sets of the plan", {(c["world"][:3], c["set"], c["base"]) for c in cells},
          {("L50", "A", 308000), ("L50", "B", 312000), ("L75", "A", 316000), ("L75", "B", 320000)})
    published = {(c["world"], c["base"]) for c in between.new_cells() if c["size"] == 7}
    check("the published cells are those of between.py", {(c["world"], c["base"]) for c in locks.published_cells()} - published, set())
    check("no published cell runs twice", len({locks.key_of(c) for c in locks.published_cells() + locks.new_cells()}), 32)


# ---------------------------------------------------------------- one study


def rf_by_hand(data, cue, ref, seed):
    """Rf of a study of size 7 written out from the plan: streams 0 and 13, list means, the nearer side."""
    def stream(branch):
        return np.random.Generator(np.random.PCG64((1000003 * seed + 9176 * branch) % 2**32))

    def score(listener, stranger, world):
        cues = data["cache"][(listener, stranger, world, "buzz", False)]
        count = data["tags"][listener].buzz_count
        return sum(count[j + 1:j + 121].sum() - count[j - 120:j].sum() for j in cues.tolist()) / len(cues)

    pool = "stuvwxy"
    rng = stream(0)
    places = ["pqr"[i] for i in rng.integers(0, 3, size=7)]
    drawn = [pool[int(rng.integers(0, 7))] for _name in places]
    observed = sum(score(name, s, cue) for name, s in zip(places, drawn)) / 7
    rng = stream(13)
    picks = [rng.integers(0, 7, size=200) for _name in places]
    lists = {(name, s): score(name, s, ref) for name in "pqr" for s in pool}
    sets = [sum(lists[(name, pool[picks[i][m]])] for i, name in enumerate(places)) / 7 for m in range(200)]
    low = sum(x <= observed + 1e-12 for x in sets)
    high = sum(x >= observed - 1e-12 for x in sets)
    return min(1.0, 2 * (min(low, high) + 1) / 201)


def test_one_study():
    """Three encounters, seven places: every study holds a listener more than once."""
    data = made_up_data()
    kept_band, kept_runner = tb.band_p, runs.one_study
    cells = [dict(locks.cell(50, "a", "A"), count=3), dict(locks.cell(50, "e", "B"), count=2), dict(locks.cell(75, "c", "B"), count=3)]
    with replaced((tb, "ensure", lambda: data), (tb, "band_p", kept_band)), contextlib.redirect_stderr(io.StringIO()):
        got = reflocks.execute(cells, 1)
        differ = 0
        for cell, readings in zip(cells, got):
            for i in range(cell["count"]):
                want = {"matched": cell["world"], "W0": "W0", "W1": "W1"}
                want = {ref: rf_by_hand(data, cell["world"], world, cell["base"] + i) for ref, world in want.items()}
                have = {ref: readings[ref].p["buzz"]["Rf"]["rank"][i] for ref in seven.REFS}
                if any(abs(have[ref] - want[ref]) > 1e-12 for ref in want):
                    raise SystemExit(f"FAIL Rf of {cell['world']} study {i}: got {have}, want {want}")
                differ += len({round(p, 9) for p in want.values()}) == 3
        # Without this, a swap of two references could pass.
        check("Rf at 7 encounters is the plan's count, and the references differ in some study", differ > 0, True)
        check("the fourteen others do not read the reference", [reflocks.check_s(r)[0] for r in got], [True] * 3)
    check("the runner and the band are back", (runs.one_study is kept_runner, tb.band_p is kept_band), (True, True))


# ---------------------------------------------------------------- ranks and sizes


def test_ranks():
    check("ranks with a tie, doubled", seven.double_ranks([30, 10, 30, 20]).tolist(), [7, 2, 7, 4])
    check("the same order", seven.rank_relation([1, 2, 3, 4], [10, 20, 30, 40]), (1.0, 2 / 24))
    check("the opposite order", seven.rank_relation([1, 2, 3, 4], [9, 7, 5, 3]), (-1.0, 2 / 24))
    check("no spread", seven.rank_relation([5, 5, 5], [1, 2, 3]), (None, None))
    for x, y in (([3, 1, 4, 1, 5, 9], [2, 7, 1, 8, 2, 8]), ([5, 3, 8, 1, 2, 9], [4, 4, 9, 2, 1, 7])):
        rho, p = seven.rank_relation(x, y)
        want = spearmanr(x, y).statistic
        every = [abs(spearmanr(x, [y[i] for i in order]).statistic) for order in itertools.permutations(range(6))]
        check(f"rho and p of {x}", (math.isclose(rho, want), math.isclose(p, np.mean(np.array(every) >= abs(want) - 1e-9))), (True, True))
    # Eight draws without ties: rho = 1 - 6 * sum of squares / 504. 22 gives .738, 24 gives .714.
    eight = list(range(8))
    for order, rho, word in (([2, 0, 1, 5, 3, 4, 7, 6], 1 - 14 * 6 / 504, "runs-the-same-way"),
                             ([3, 0, 1, 2, 4, 5, 7, 6], 1 - 14 * 6 / 504, "runs-the-same-way")):
        got = seven.rank_relation(eight, order)
        check(f"rho of {order}", (math.isclose(got[0], rho), seven.relation_word(*got)), (True, word))
    for squares, over in ((22, True), (24, False)):
        order = next(o for o in itertools.permutations(eight) if sum((i - j) ** 2 for i, j in enumerate(o)) == squares)
        rho, p = seven.rank_relation(eight, order)
        check(f"the smallest rho the plan names, {squares}", (p <= 0.05, seven.relation_word(rho, p) != "not-shown"), (over, over))
    check("an opposite order has its own word", seven.relation_word(-0.9, 0.002), "runs-the-opposite-way")


def test_published_files():
    """The committed files give the program every number the checks and the table of sizes need."""
    text = seven.PUBLISHED_29.read_text()
    counts = seven.read_29(text)
    published = seven.read_f29(text, seven.PUBLISHED_LOCKS.read_text())
    check("96 counts and six F", (len(counts), len(published)), (96, 6))
    check("the F at 29 of the plan", [published[(level, ref)] for ref in seven.REFS for level in (50, 75)],
          ["1.112", "0.232", "4.783", "9.384", "7.329", "8.561"])
    check("check P passes on them", seven.check_p(counts, published)[0], True)
    a, b = seven.columns_29(counts, 50, "W0")
    check("the draw means at 29 of the plan", [(x + y) / 2 for x, y in zip(a, b)],
          [128.5, 110.5, 134.0, 102.5, 145.5, 120.5, 118.0, 124.5])
    one_off = dict(counts)
    one_off[("L50c", "B", "W1")] += 1
    check("one count off by one fails check P", seven.check_p(one_off, published)[0], False)
    lost = {key: k for key, k in counts.items() if key != ("L75h", "A", "matched")}
    check("a lost count fails check P", seven.check_p(lost, published)[0], False)
    swap = {"W0": "W1", "W1": "W0", "matched": "matched"}
    check("swapped references fail check P", seven.check_p({(w, s, swap[r]): k for (w, s, r), k in counts.items()}, published)[0], False)
    matched = reflocks.published_matched(seven.PUBLISHED_BETWEEN.read_text())
    got = [matched[(c["world"], c["base"])] for c in locks.published_cells()]
    check("fifteen counts in each published cell", [len(c) for c in got], [15] * 4)
    check("the matched Rf counts of the plan", [c["Rf"] for c in got], [93, 109, 86, 85])
    check("the Zb and Mr counts of the plan", [(c["Zb"], c["Mr"]) for c in got], [(277, 268), (283, 299), (273, 282), (259, 298)])
    other = reflocks.published_other(seven.PUBLISHED_MISMATCH.read_text())
    check("the eight counts of the plan", [other[(c["world"], ref, c["base"])] for c in locks.published_cells() for ref in ("W0", "W1")],
          [110, 87, 124, 97, 129, 100, 101, 83])


# ---------------------------------------------------------------- the full command


WOBBLE = [0, 9, -7, 4, -9, 6, -3, 2]


def made_up_counts():
    """Counts of the 32 cells: Rf under three references, and the fourteen others.

    Clock at 50 follows the locks. Clock at 75 follows the seeds. Of the others, Ta at 50
    follows the locks, Me is always near 250, Zs always near 60, and the rest sit at 100.
    Ck at 75 is 130 in one draw on set B. The hunt-number count equals the matched one in
    one cell (L50c on A), so that "0 is not above 0" is tested.
    """
    out = {}
    for cell in locks.all_cells():
        d = LETTERS.index(cell["world"][-1])
        half = cell["world"].startswith("L50")
        sign = 1 if cell["set"] == "A" else -1
        noise = sign * WOBBLE[d] // 3
        found = {comp: {"Me": 250, "Zs": 60}.get(comp, 100) + noise for comp in seven.FOURTEEN}
        if half:
            found["Ta"] = 130 + 5 * d + sign * (-1) ** d
        if locks.key_of(cell) == ("L75d", "B"):
            found["Ck"] = 130
        found["matched"] = 100 + noise
        found["W0"] = 100 + 5 * d + sign * (-1) ** d if half else 115 + 10 * sign + noise
        found["W1"] = 89 + sign + noise
        if locks.key_of(cell) == ("L50c", "A"):
            found["W1"] = found["matched"]  # one cell with an excess of exactly 0
        out[locks.key_of(cell)] = found
    return out


def study_of(i, counts):
    """Study i of a cell as (bench's other count, nearer side) per comparison.

    The other count finds seven studies more. Reading it must fail a check. Under the clock
    and the hunt-number reference Rf misses ten of the matched studies.
    """
    p = {}
    for ref in seven.REFS:
        p[ref] = {}
        for comp in runs.ORDER:
            if comp == "Rf":
                found = i < counts["matched"] if ref == "matched" else 10 <= i < 10 + counts[ref]
            else:
                found = i < counts[comp]
            rank = 0.01 if found else 0.9
            p[ref][comp] = (rank, rank) if comp in ONE_COUNT else (0.01 if found or i >= N - 7 else 0.9, rank)
    return p


SET_OF = {base: s for (_level, s), base in seven.SEED_BASE.items()}


def fake_runner(counts, ran, jobs, spoil=None):
    def run_list(specs, used_jobs):
        if runs.one_study is not reflocks.one_study:
            raise SystemExit("FAIL the runner was called without the study of three references")
        if used_jobs != jobs or {spec["size"] for spec in specs} != {7}:
            raise SystemExit("FAIL the runner did not get the jobs or the size")
        out = []
        for spec in specs:
            base = spec["seed"] // 2000 * 2000
            key = (spec["world"], SET_OF[base])
            if not ran or ran[-1] != key:
                ran.append(key)
            p = study_of(spec["seed"] - base, counts[key])
            if spoil and spoil(key, spec["seed"] - base):
                p["W1"]["Oh"] = (0.9, 0.5)
            out.append({"seed": spec["seed"], "p": p})
        return out
    return run_list


def between_text(counts):
    """Published cells at 7, with cells at 29 and a reading around them that must not be taken."""
    lines = ["tag-world-between", "CHECK A PASS"]
    for size, off in ((29, 50), (7, 0)):
        for cell in locks.published_cells():
            found = counts[locks.key_of(cell)]
            lines += [between._banner(dict(cell, size=size)), "SCORE buzz"]
            lines += [f"{comp} {found['matched' if comp == 'Rf' else comp] + off}/2000   5.00% made up" for comp in runs.ORDER]
    return "\n".join(lines + ["READ size=29", "Rf 1/2000 made up", ""])


def mismatch_text(counts):
    lines = ["tag-ref-mismatch"]
    for size, off in ((7, 0), (29, 50)):
        for group, ref in (("clock", "W0"), ("hunt", "W1"), ("other", "L50b")):
            for cell in locks.published_cells():
                k = counts[locks.key_of(cell)].get(ref, 77) + off
                lines += [f"CELL group={group} cue={cell['world']} ref={ref} size={size} gap=none how=- share=- studies=2000 "
                          f"sets=200 seeds={cell['base']}-{cell['base'] + 1999}", "SCORE buzz", f"Rf {k}/2000   5.00% made up"]
    return "\n".join(lines + ["READ group=clock size=29", ""])


def run_full(folder, published, counts, jobs=1, lists_ok=True, spoil=None, text_29=None):
    """The full command on a stubbed runner, writing to `folder`. An older result is there."""
    ran = []
    (folder / "between.txt").write_text(between_text(published))
    (folder / "mismatch.txt").write_text(mismatch_text(published))
    (folder / "reflocks.txt").write_text(text_29 or seven.PUBLISHED_29.read_text())
    (folder / "seven.txt").write_text("an older result\n")
    (folder / "checks.txt").write_text("an older check\n")
    with replaced(
        (seven, "CHECKS_TXT", folder / "checks.txt"),
        (seven, "RESULT_TXT", folder / "seven.txt"),
        (seven, "PUBLISHED_BETWEEN", folder / "between.txt"),
        (seven, "PUBLISHED_MISMATCH", folder / "mismatch.txt"),
        (seven, "PUBLISHED_29", folder / "reflocks.txt"),
        (locks, "install", lambda data: (lists_ok, ["CHECK W made-up"])),
        (tb, "ensure", lambda: {}),
        (runs, "run_list", fake_runner(counts, ran, jobs, spoil)),
    ), contextlib.redirect_stdout(io.StringIO()):
        code = seven.main(["--jobs", str(jobs)])
    made = folder / "seven.txt"
    return code, ran, (folder / "checks.txt").read_text(), made.read_text() if made.exists() else None


def with_change(counts, key, name, step=1):
    out = {k: dict(v) for k, v in counts.items()}
    out[key][name] += step
    return out


def test_result(body, counts):
    lines = body.splitlines()

    def line(start):
        found = [x for x in lines if x.startswith(start)]
        if len(found) != 1:
            raise SystemExit(f"FAIL {len(found)} lines start with {start!r}")
        return found[0]

    check("the older result is replaced by 32 cells", (lines[0], body.count("CELL ")), ("tag-draws-seven", 32))
    order = [(x.split("world=")[1].split()[0], x[-1]) for x in lines if x.startswith("CELL ")]
    check("the cells are in the order level, letter, set", order, [locks.key_of(c) for c in locks.all_cells()])
    at = next(i for i, x in enumerate(lines) if x.startswith("CELL world=L75d size=7 ") and x.endswith("set=B"))
    want = counts[("L75d", "B")]
    check("a cell has three counts of Rf and fourteen others", [x.split("/")[0] for x in lines[at + 1:at + 18]],
          [f"Rf ref={ref} {want[ref]}" for ref in seven.REFS] + [f"{comp} {want[comp]}" for comp in seven.FOURTEEN])
    check("the next cell follows", lines[at + 18][:16], "CELL world=L75e ")

    check("matched is read as a reference", line("READ level=50 ref=matched"), "READ level=50 ref=matched reference=matched size=7 studies=2000")
    check("a matched count does not follow the locks", line("TWOWAY level=75 ref=matched").split()[5], "not-shown")
    check("a clock count that follows the locks", line("ANSWER level=50").split()[-1], "the-lock-draw")
    check("a clock count that follows the seeds", line("ANSWER level=75").split()[-1], "the-seeds")
    # At 50 the clock counts are 101/99, 104/106, 111/109, 114/116, 121/119, 124/126, 131/129, 134/136.
    check("headline of the clock at 50", line("HEADLINE level=50 ref=W0"),
          "HEADLINE level=50 ref=W0 both=3 A_only=1 B_only=0 neither=4 split the-locks-move-this-count mean_difference=+0.000")
    check("headline of matched", line("HEADLINE level=50 ref=matched").split()[3:9],
          ["both=0", "A_only=0", "B_only=0", "neither=8", "mostly-not-too-generous", "not-shown"])
    check("one headline for each reading", body.count("HEADLINE "), 6 + 28)
    # No cell has a clock excess of 0. One cell has a hunt-number excess of 0 (L50c on A).
    every = [found["W0"] - found["matched"] for found in counts.values()]
    check("cells above the matched reference", line("ABOVE ref=W0").split()[3:],
          [f"above_0={sum(e > 0 for e in every)}", f"at_0={sum(e == 0 for e in every)}", f"below_0={sum(e < 0 for e in every)}", "of=32"])
    check("hunt number is below, and 0 is not above 0", line("ABOVE ref=W1").split()[3:6], ["above_0=0", "at_0=1", "below_0=31"])
    clock = [found["W0"] for found in counts.values()]
    check("words of the clock cells", line("WORDS level=50+75 ref=W0"),
          f"WORDS level=50+75 ref=W0 too_generous={sum(k >= 120 for k in clock)} holds={sum(80 < k < 120 for k in clock)} "
          f"too_strict={sum(k <= 80 for k in clock)} of=32")

    check("one of the fourteen has its own table", line("DRAW L75d comp=Ck"),
          "DRAW L75d comp=Ck A 101/2000 holds B 130/2000 too-generous difference=-29")
    check("its headline keeps the sets apart", line("HEADLINE level=75 comp=Ck").split()[3:7], ["both=0", "A_only=0", "B_only=1", "neither=7"])
    check("the words of the others", [line(f"WORDS level=50+75 comp={c}").split()[3:6] for c in ("Me", "Zs", "Ck", "In")],
          [["too_generous=32", "holds=0", "too_strict=0"], ["too_generous=0", "holds=0", "too_strict=32"],
           ["too_generous=1", "holds=31", "too_strict=0"], ["too_generous=0", "holds=32", "too_strict=0"]])
    check("one of 14 crosses at 50", line("CROSS level=50 "), "CROSS level=50 crossed=1 of=14 by_chance=0.7 Ta@50")
    check("none at 75", line("CROSS level=75 "), "CROSS level=75 crossed=0 of=14 by_chance=0.7 none")
    check("one of 28, and Rf is not among them", line("CROSS level=50+75"), "CROSS level=50+75 crossed=1 of=28 by_chance=1.4 Ta@50")
    check("the orders see the same number", [line(f"ORDERS level={x} comps=14").split()[3] for x in ("50", "75", "50+75")],
          ["observed=1", "observed=0", "observed=1"])

    sizes = line("SIZES level=75 ref=W1")
    check("F at 29 is the published one", sizes.split("F_at_29=")[1], "8.561 the-locks-move-this-count line=3.787")
    f_7 = line("TWOWAY level=75 ref=W1").split("F=")[1].split()[0]
    check("F at 7 is this run's", sizes.split("F_at_7=")[1].split()[0], f_7)
    means = line("MEANS level=50 ref=W0")
    check("both rows of draw means", means, "MEANS level=50 ref=W0 draws=a-h at_7=100.0,105.0,110.0,115.0,120.0,125.0,130.0,135.0 "
          "at_29=128.5,110.5,134.0,102.5,145.5,120.5,118.0,124.5")
    rho = spearmanr(range(8), [128.5, 110.5, 134.0, 102.5, 145.5, 120.5, 118.0, 124.5]).statistic
    check("the rank relation between the sizes", line("RANKS level=50 ref=W0").split()[3], f"rho={rho:+.4f}")
    check("six rank relations", body.count("RANKS "), 6)


def test_full_command(folder):
    counts = made_up_counts()
    first = [("L50a", "A"), ("L50b", "B"), ("L75a", "A"), ("L75b", "B")]
    code, ran, checks, body = run_full(folder, counts, counts)
    check("a run that passes", (code, len(ran), ran[:4]), (0, 32, first))
    check("the checks are counted", checks.splitlines()[-3:], ["CHECK B 60/60 PASS", "CHECK A 8/8 PASS", "CHECK S 896/896 PASS"])
    check("checks A and B are made on the published cells only", (checks.count("CHECK A cue="), checks.count("CHECK B cue=")), (8, 4))
    check("check S is made on every cell", checks.count("CHECK S cue="), 32)
    test_result(body, counts)
    check("the same bytes for other jobs", run_full(folder, counts, counts, jobs=5)[2:], (checks, body))

    for name, key, what, cells in (
        ("matched Rf of a published cell", ("L50a", "A"), "matched", 1),
        ("another comparison of a published cell", ("L50b", "B"), "Oh", 2),
        ("clock count of a published cell", ("L75a", "A"), "W0", 3),
        ("hunt-number count of a published cell", ("L75b", "B"), "W1", 4),
    ):
        code, ran, checks, body = run_full(folder, with_change(counts, key, what), counts)
        check(f"{name} off by one: an error, no further cell, no result file", (code, len(ran), body), (2, cells, None))
        check(f"{name} off by one: the checks say so", ("FAIL" in checks, "STOP" in checks, "an older" in checks), (True, True, False))
    # The bench's other count is seven higher. A program that read it would pass here.
    plan = {key: {name: k if name in ONE_COUNT else k + 7 for name, k in found.items()} for key, found in counts.items()}
    check("the other count is not the one compared", run_full(folder, plan, counts)[0::3], (2, None))
    swapped = {key: dict(found, W0=found["W1"], W1=found["W0"]) for key, found in counts.items()}
    check("clock and hunt number swapped fail check A", run_full(folder, swapped, counts)[0::3], (2, None))
    code, ran, checks, body = run_full(folder, counts, counts, spoil=lambda key, i: key == ("L50a", "B") and i == 1500)
    check("one p of one study of another comparison moves in a new cell: stop", (code, len(ran), body), (2, 5, None))
    check("check S names it", "MISMATCH S cue=L50a set=B ref=W1 Oh" in checks, True)
    code, ran, checks, body = run_full(folder, counts, counts, lists_ok=False)
    check("lists that differ: no cell at all, no result file", (code, ran, body), (2, [], None))
    text = seven.PUBLISHED_29.read_text().replace("Rf ref=W0 125/2000", "Rf ref=W0 126/2000", 1)
    code, ran, checks, body = run_full(folder, counts, counts, text_29=text)
    check("a count at 29 misread: no cell at all, no result file", (code, ran, body), (2, [], None))
    check("check P names the table", "CHECK P level=50 ref=W0" in checks and checks.count("FAIL") == 1, True)

    def dies(key, i):
        raise RuntimeError("the run dies in its first cell")

    try:
        run_full(folder, counts, counts, spoil=dies)
    except RuntimeError:
        check("a run that dies leaves no older file", [(folder / name).exists() for name in ("seven.txt", "checks.txt")], [False, False])
    else:
        raise SystemExit("FAIL the run did not die")


def test_smoke(folder):
    counts = made_up_counts()
    with replaced((locks, "install", lambda data: (True, ["CHECK W made-up"])), (tb, "ensure", lambda: {}),
                  (runs, "run_list", fake_runner(counts, [], 1))), contextlib.redirect_stdout(io.StringIO()):
        code = seven.main(["--smoke", "5", str(folder / "run")])
    text = (folder / "run" / "smoke.txt").read_text()
    check("the smoke runs the first five studies of 32 cells", (code, text.count("size=7 gap=none how=- share=- studies=5 sets=200")), (0, 32))
    check("the smoke writes one file", [p.name for p in (folder / "run").iterdir()], ["smoke.txt"])


def test_bare_call():
    with contextlib.redirect_stderr(io.StringIO()):
        for argv in ([], ["--jobs", "0"]):
            try:
                seven.main(argv)
            except SystemExit as stop:
                check(f"arguments {argv} are refused", stop.code, 2)
            else:
                raise SystemExit(f"FAIL arguments {argv} were accepted")


def committed():
    return {path: path.read_bytes() if path.exists() else None
            for path in (seven.CHECKS_TXT, seven.RESULT_TXT, seven.PUBLISHED_BETWEEN, seven.PUBLISHED_MISMATCH,
                         seven.PUBLISHED_29, seven.PUBLISHED_LOCKS, reflocks.CHECKS_TXT)}


def main():
    before = committed()
    test_cells()
    test_one_study()
    test_ranks()
    test_published_files()
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        test_full_command(folder)
        test_smoke(folder)
    test_bare_call()
    check("the temporary folder is gone", folder.exists(), False)
    check("no committed file changed", committed() == before, True)
    print("all tests passed")


if __name__ == "__main__":
    main()
