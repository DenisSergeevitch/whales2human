"""Made-up records for the lock, the placement, and the reading.

No extract. A swapped lock fails the placement checks: a locked buzz must land
where place_hunt puts it, and an unlocked buzz where place_clock puts it.
"""

import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import between  # noqa: E402
import numpy as np  # noqa: E402
import tag_onset_bench as tb  # noqa: E402


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def listener():
    length = 30000
    zeros = np.zeros(length)
    return tb.Tag("listener", 0, zeros, zeros.copy(), [(1000, 7000), (9000, 16000)], 0.0)


def short_listener():
    length = 20000
    zeros = np.zeros(length)
    return tb.Tag("short", 0, zeros, zeros.copy(), [(1000, 7000), (9000, 16000)], 0.0)


def stranger():
    """Three hunts. The last buzz clocks to an early index, so a missing sort is visible."""
    tag = tb.Tag(
        "stranger",
        100000,
        np.zeros(100),
        np.zeros(100),
        [(101000, 105000), (108000, 114000), (120000, 126000)],
        100000.0,
    )
    tag.events = [
        (103000, 103000, -1),
        (102000, 102000, 0),
        (110000, 110000, 1),
        (110000, 40000, 1),
        (121000, 121000, 2),
        (5000, 1000, 0),
    ]
    return tag


def main():
    u = np.array([0.10, 0.40, 0.80])
    check("locked at 0", between.locked_mask(u, 0).tolist(), [False, False, False])
    check("locked at 25", between.locked_mask(u, 25).tolist(), [True, False, False])
    check("locked at 50", between.locked_mask(u, 50).tolist(), [True, True, False])
    check("locked at 75", between.locked_mask(u, 75).tolist(), [True, True, False])
    check("locked at 100", between.locked_mask(u, 100).tolist(), [True, True, True])
    # u == q/100 is not locked. A hunt locked at 25 stays locked at 50 and 75.
    edge = np.array([0.25, 0.0, 0.249999])
    check("u equal to 0.25 is unlocked at 25", between.locked_mask(edge, 25).tolist(), [False, True, True])
    nested = between.locked_mask(u, 25)
    check("nested 25 into 50", bool(np.all(np.logical_or(~nested, between.locked_mask(u, 50)))), True)
    check("nested 25 into 75", bool(np.all(np.logical_or(~nested, between.locked_mask(u, 75)))), True)

    drawn = between.draw_u(30, 0, 2, 4)
    again = between.draw_u(30, 0, 2, 4)
    other = between.draw_u(30, 1, 2, 4)
    expect = np.random.default_rng([770077, 0, 2, 4]).random(30)
    check("draw matches the seed", drawn.tolist(), expect.tolist())
    check("draw repeats", again.tolist(), drawn.tolist())
    check("draw b differs", other.tolist() == drawn.tolist(), False)
    masks = [between.locked_mask(drawn, q) for q in (0, 25, 50, 75, 100)]
    for left, right in zip(masks, masks[1:]):
        if not np.all(np.logical_or(~left, right)):
            raise SystemExit("FAIL nested draws")
    print("ok nested draws")
    check("draw at 0 locks nothing", bool(np.any(masks[0])), False)
    check("draw at 100 locks all", bool(np.all(masks[-1])), True)

    hear = listener()
    other_tag = stranger()
    hunt0 = tb.place_hunt(102000, 0, other_tag, hear)
    clock0 = tb.place_clock(102000, hear)
    hunt1 = tb.place_hunt(110000, 1, other_tag, hear)
    clock1 = tb.place_clock(110000, hear)
    clock_early = tb.place_clock(1000, hear)
    check("hunt image of the first buzz", hunt0, 2500)
    check("clock image of the first buzz", clock0, 15600)
    check("the two images differ", hunt0 != clock0, True)
    check("hunt image of the second buzz", hunt1, 11333)
    check("clock image of the second buzz", clock1, 23600)
    check("early clock image", clock_early, 1000)

    at25 = between.place_buzzes(other_tag, hear, u, 25)
    # Hunt 0 is locked, hunt 1 is not. The early clock buzz is on hunt 0, so it is dropped.
    check("quarter locks hunt 0 only", at25.tolist(), [hunt0, clock1])
    check("quarter keeps the clock of the unlocked hunt", clock1 in at25.tolist(), True)
    check("quarter does not keep the hunt image of the unlocked hunt", hunt1 in at25.tolist(), False)
    check("quarter does not keep the clock of the locked hunt", clock0 in at25.tolist(), False)

    at50 = between.place_buzzes(other_tag, hear, u, 50)
    check("half locks the first two hunts", at50.tolist(), [hunt0, hunt1, hunt1])

    at0 = between.place_buzzes(other_tag, hear, u, 0)
    at100 = between.place_buzzes(other_tag, hear, u, 100)
    check("q 0 equals W0", at0.tolist(), tb.cue_indices(other_tag, hear, "W0", "buzz").tolist())
    check("q 100 equals W1", at100.tolist(), tb.cue_indices(other_tag, hear, "W1", "buzz").tolist())
    other_u = np.array([0.9, 0.1, 0.3])
    check(
        "q 0 ignores u",
        between.place_buzzes(other_tag, hear, other_u, 0).tolist(),
        tb.cue_indices(other_tag, hear, "W0", "buzz").tolist(),
    )
    check(
        "q 100 ignores u",
        between.place_buzzes(other_tag, hear, other_u, 100).tolist(),
        tb.cue_indices(other_tag, hear, "W1", "buzz").tolist(),
    )
    check("q 0 is sorted", at0.tolist(), sorted(at0.tolist()))
    check("q 0 starts with the early clock", at0.tolist()[0], clock_early)

    only_out = stranger()
    only_out.events = [(103000, 103000, -1)]
    check("a buzz outside a hunt is dropped", between.place_buzzes(only_out, hear, u, 50).tolist(), [])

    short = short_listener()
    check(
        "short grid drops the clock that falls outside",
        between.place_buzzes(other_tag, short, u, 0).tolist(),
        tb.cue_indices(other_tag, short, "W0", "buzz").tolist(),
    )
    check(
        "short grid keeps the hunt image",
        between.place_buzzes(other_tag, short, u, 100).tolist(),
        tb.cue_indices(other_tag, short, "W1", "buzz").tolist(),
    )
    # 23600 does not fit a record of length 20000. The unlocked hunt loses that buzz.
    check("clock of hunt 1 does not fit the short grid", tb.place_clock(110000, short), None)
    check("hunt image of hunt 1 fits the short grid", tb.place_hunt(110000, 1, other_tag, short), 11333)

    try:
        between.place_buzzes(other_tag, hear, np.array([0.2]), 25)
    except ValueError:
        print("ok short u raises")
    else:
        raise SystemExit("FAIL short u raises: no error")
    bad = stranger()
    bad.events = [(102000, 102000, 5)]
    try:
        between.place_buzzes(bad, hear, u, 25)
    except ValueError:
        print("ok hunt outside u raises")
    else:
        raise SystemExit("FAIL hunt outside u raises: no error")

    on = np.array([2500], dtype=np.int32)
    off = np.array([23600], dtype=np.int32)
    empty = np.zeros(0, dtype=np.int32)
    check("empty stranger is left out", between.mean_share(between.cue_shares(hear, [on, empty])), 1.0)
    both = between.cue_shares(hear, [np.array([2500, 23600], dtype=np.int32)])
    check("one cue on a hunt and one off", both, [0.5])
    w0 = tb.cue_indices(other_tag, hear, "W0", "buzz")
    w1 = tb.cue_indices(other_tag, hear, "W1", "buzz")
    s0 = between.mean_share(between.cue_shares(hear, [w0, empty]))
    s1 = between.mean_share(between.cue_shares(hear, [w1, empty]))
    check("position at 0", between.position(s0, s0, s1), 0.0)
    check("position at 1", between.position(s1, s0, s1), 1.0)
    check("position undefined", between.position(0.4, 0.4, 0.4), None)
    check("position halfway", between.position(1.0, 0.0, 2.0), 0.5)
    stats = between.summarize([0.0, None, 1.0, 0.5])
    check("summary leaves undefined out", (stats["n"], stats["median"], stats["min"], stats["max"]), (3, 0.5, 0.0, 1.0))
    check("median of 29 is the middle", between.summarize(list(range(29)))["median"], 14.0)

    check("80 of 2000", between.word_of(80, 2000), "too-strict")
    check("81 of 2000", between.word_of(81, 2000), "holds")
    check("119 of 2000", between.word_of(119, 2000), "holds")
    check("120 of 2000", between.word_of(120, 2000), "too-generous")

    check("same word", between.combine_level(["holds", "holds"]), ("holds", False))
    check("either draw too generous", between.combine_level(["too-generous", "holds"]), ("too-generous", True))
    check("both too generous", between.combine_level(["too-generous", "too-generous"]), ("too-generous", False))
    check("both too strict", between.combine_level(["too-strict", "too-strict"]), ("too-strict", False))
    mixed = between.combine_level(["holds", "too-strict"])
    check("draws disagree and neither is too generous", mixed, ("disagree", True))
    check("first level 0", between.first_too_generous(["too-generous", "holds", "holds", "holds", "holds"]), "0")
    check("first level 25", between.first_too_generous(["holds", "too-generous", "holds", "holds", "holds"]), "25")
    check("first level none", between.first_too_generous(["holds", "disagree", "too-strict", "holds", "too-strict"]), "none")
    check("rise", between.move_word([117, 120.5, 130.0, 140.5, 163]), "rise")
    check("fall", between.move_word([150, 140.0, 130.5, 125.0, 123]), "fall")
    check("flat does not rise", between.move_word([100, 100, 100, 100, 100]), "does-not-rise")
    check("a down step does not rise", between.move_word([100, 130, 120, 140, 150]), "does-not-rise")

    fixture = "\n".join([
        "CELL world=W0 size=29 gap=none how=- share=- studies=2000 sets=200 seeds=2000-3999 cues=1.0",
        "SCORE buzz",
        "Zb 150/2000   7.50% Wilson  6.4253- 8.7376 too-generous at10 270/2000  13.50% Wilson too-generous mean=0 entered=1",
        "Zb-read score=buzz size=29 999/2000 Wilson z=1.96 ignore",
        "Zf 98/2000   4.90% Wilson holds at10 195/2000",
        "Ta plan 124/2000   6.20% Wilson too-generous at10 229/2000 | rank 121/2000   6.05% Wilson too-generous at10 221/2000 mean=0 entered=1",
        "CELL world=W0 size=29 gap=240 how=- share=- studies=2000 sets=200 seeds=2000-3999",
        "SCORE buzz",
        "Zb 1/2000   0.05% Wilson too-strict at10 1/2000",
        "CELL world=W1 size=7 gap=none how=- share=- studies=2000 sets=200 seeds=4000-5999",
        "SCORE buzz",
        "Zt 75/2000   3.75% Wilson too-strict at10 1/2000",
        "Ck plan 90/2000   4.50% Wilson holds at10 1/2000 | rank 103/2000   5.15% Wilson holds at10 1/2000 mean=0 entered=1",
    ])
    parsed = between.parse_published(fixture)
    check("fixture Zb ignores the read line and the thinned cell", parsed[("W0", 29, "buzz", "Zb")], {"plan": 150, "rank": None})
    check("fixture Zf", parsed[("W0", 29, "buzz", "Zf")]["plan"], 98)
    check("fixture Ta plan", parsed[("W0", 29, "buzz", "Ta")]["plan"], 124)
    check("fixture Ta rank", parsed[("W0", 29, "buzz", "Ta")]["rank"], 121)
    check("deciding count of Zb is the only count", between.deciding_count(parsed[("W0", 29, "buzz", "Zb")]), 150)
    check("deciding count of Ta is the rank", between.deciding_count(parsed[("W0", 29, "buzz", "Ta")]), 121)
    check("fixture W1 Zt", parsed[("W1", 7, "buzz", "Zt")]["plan"], 75)
    check("fixture W1 Ck rank", parsed[("W1", 7, "buzz", "Ck")]["rank"], 103)
    check("thinned cell is absent", ("W0", 29, "buzz", "Zb") in parsed and parsed[("W0", 29, "buzz", "Zb")]["plan"] != 1, True)

    check("tag order is sorted", between.tag_positions(["b", "a", "c"]), {"a": 0, "b": 1, "c": 2})

    want = [
        ("L25a", 7, 300000, 301999),
        ("L25a", 29, 302000, 303999),
        ("L25b", 7, 304000, 305999),
        ("L25b", 29, 306000, 307999),
        ("L50a", 7, 308000, 309999),
        ("L50a", 29, 310000, 311999),
        ("L50b", 7, 312000, 313999),
        ("L50b", 29, 314000, 315999),
        ("L75a", 7, 316000, 317999),
        ("L75a", 29, 318000, 319999),
        ("L75b", 7, 320000, 321999),
        ("L75b", 29, 322000, 323999),
    ]
    got = between.new_seed_ranges()
    check("twelve seed ranges", got, want)
    for i, left in enumerate(got):
        for right in got[i + 1:]:
            if between.ranges_overlap(left[2:], right[2:]):
                raise SystemExit(f"FAIL seed ranges overlap: {left} {right}")
    print("ok seed ranges do not overlap each other")
    for row in got:
        for occupied in between.OCCUPIED:
            if between.ranges_overlap(row[2:], occupied):
                raise SystemExit(f"FAIL seed range meets an occupied range: {row} {occupied}")
    print("ok seed ranges meet no occupied range")
    check("inclusive ends overlap", between.ranges_overlap((300000, 301999), (301999, 302000)), True)
    check("adjacent ranges do not overlap", between.ranges_overlap((300000, 301999), (302000, 303999)), False)
    for lo, hi in between.OCCUPIED:
        if lo <= 0 and hi >= 300000:
            raise SystemExit(f"FAIL occupied range covers 0 and 300000: {(lo, hi)}")
    print("ok no occupied range runs from 0 through 300000")
    check("onset-flip block is present", (10000000, 15704999) in between.OCCUPIED, True)

    cells = between.new_cells()
    check("new cell count", len(cells), 12)
    check("new cell is buzz, no gap, 200 sets", (cells[0]["cue"], cells[0]["gap"], cells[0]["n_sets"], cells[0]["exposure"], cells[0]["count"]), ("buzz", None, 200, False, 2000))
    published = between.published_cells()
    check(
        "published seeds",
        [(c["world"], c["size"], c["base"]) for c in published],
        [("W0", 7, 0), ("W0", 29, 2000), ("W1", 7, 4000), ("W1", 29, 6000)],
    )
    test_reading()
    test_check_a_stops()
    test_check_w_stops()
    test_full_command_stops()


class _Result:
    """A made-up cell result: k studies found at .05 for each comparison.

    A pair (plan, rank) gives the two counts of one comparison different values.
    """

    def __init__(self, world, size, found):
        self.cell = {"world": world, "size": size}
        self.p = {"buzz": {}}
        for comp in between.runs.ORDER:
            k = found.get(comp, 100)
            if isinstance(k, tuple):
                plan_k, rank_k = k
            else:
                plan_k = rank_k = k
            self.p["buzz"][comp] = {
                "plan": [0.01] * plan_k + [0.9] * (between.runs.NULL_N - plan_k),
                "rank": [0.01] * rank_k + [0.9] * (between.runs.NULL_N - rank_k),
            }


def test_reading():
    """The headline the run prints, on made-up cells: Ck too generous in one draw at 50."""
    published = {}
    for world in ("W0", "W1"):
        for size in (7, 29):
            for comp in between.runs.ORDER:
                zero = comp in between.runs.ZERO or comp == "Zt"
                published[(world, size, "buzz", comp)] = {"plan": 100, "rank": None if zero else 100}
    results = []
    for world in between.NEW_WORLDS:
        for size in (7, 29):
            found = {}
            if (world, size) == ("L50a", 29):
                # Ck: the plan's count holds and the nearer-side count does not. The run reads the second.
                # Zt has one count, kept under "plan"; a wrong "rank" list must not be read.
                found = {"Ck": (100, 134), "Zt": (75, 100)}
            if (world, size) == ("L75a", 29):
                found = {"Ta": 150}
            if (world, size) == ("L75b", 29):
                found = {"Ta": 150}
            results.append(_Result(world, size, found))
    lines = between.format_reading(published, results)
    names = list(between.runs.ORDER)
    at50 = [name for name in names if name != "Ck"]
    at75 = [name for name in names if name != "Ta"]
    check("headline at 50 leaves out the comparison with one generous draw",
          [line for line in lines if line.startswith("HEADLINE size=29 at=50")],
          ["HEADLINE size=29 at=50 not-too-generous " + " ".join(at50)])
    check("headline at 75 leaves out the comparison with two generous draws",
          [line for line in lines if line.startswith("HEADLINE size=29 at=75")],
          ["HEADLINE size=29 at=75 not-too-generous " + " ".join(at75)])
    start = lines.index("READ size=29")
    ck = lines.index("COMP Ck", start)
    check("one generous draw: the level is too generous and the draws disagree",
          lines[ck + 3], "LEVEL 50 word=too-generous the draws disagree mean=117.0 L50a 134/2000 too-generous L50b 100/2000 holds")
    zt = lines.index("COMP Zt", start)
    check("too strict against holds: the level word is disagree, and Zt stays in the headline",
          lines[zt + 3], "LEVEL 50 word=disagree the draws disagree mean=87.5 L50a 75/2000 too-strict L50b 100/2000 holds")
    check("first level of Ck", lines[ck + 6], "FIRST Ck 50")


def test_check_a_stops():
    """A published count that does not come back is a FAIL with a STOP line."""
    published = {}
    for comp in between.runs.ORDER:
        zero = comp in between.runs.ZERO or comp == "Zt"
        published[("W1", 7, "buzz", comp)] = {"plan": 100, "rank": None if zero else 100}
    ok, lines = between.check_a([_Result("W1", 7, {})], published)
    check("check A passes when every count comes back", (ok, lines[-1]), (True, "CHECK A 15/15 PASS"))
    ok, lines = between.check_a([_Result("W1", 7, {"Rf": (100, 101)})], published)
    check("check A fails when only the nearer-side count is off", ok, False)
    check("check A names the comparison", [line for line in lines if line.endswith("FAIL") and " Rf " in line],
          ["CHECK A world=W1 size=7 score=buzz Rf plan 100/100 rank 101/100 FAIL"])
    ok, plan_lines = between.check_a([_Result("W1", 7, {"Rf": (101, 100)})], published)
    check("check A fails when only the plan's count is off", (ok, plan_lines[-2]), (False, "CHECK A 14/15 FAIL"))
    ok, zero_lines = between.check_a([_Result("W1", 7, {"Zf": (101, 100)})], published)
    check("check A reads the only count of a reading against zero", (ok, zero_lines[-2]), (False, "CHECK A 14/15 FAIL"))
    ok, zero_lines = between.check_a([_Result("W1", 7, {"Zf": (100, 101)})], published)
    check("check A does not read a second count of a reading against zero", ok, True)
    check("check A counts the matches", lines[-2], "CHECK A 14/15 FAIL")
    check("check A says the new cells were not run", lines[-1].startswith("STOP "), True)
    missing = dict(published)
    del missing[("W1", 7, "buzz", "Zf")]
    ok, lines = between.check_a([_Result("W1", 7, {})], missing)
    check("check A fails on a missing published count", (ok, lines[-2]), (False, "CHECK A 14/15 FAIL"))


def test_check_w_stops():
    """One cue list that differs at an endpoint stops the report before any position."""
    cache = {}
    for exposure in (False, True):
        cache[("hear", "other", "W0", "buzz", exposure)] = np.asarray([10, 20], dtype=np.int32)
        cache[("hear", "other", "W1", "buzz", exposure)] = np.asarray([30], dtype=np.int32)
        cache[("hear", "other", "L0a", "buzz", exposure)] = np.asarray([10, 20], dtype=np.int32)
        cache[("hear", "other", "L0b", "buzz", exposure)] = np.asarray([10, 20], dtype=np.int32)
        cache[("hear", "other", "L100a", "buzz", exposure)] = np.asarray([30], dtype=np.int32)
        cache[("hear", "other", "L100b", "buzz", exposure)] = np.asarray([30], dtype=np.int32)
    cache[("hear", "other", "L100b", "buzz", True)] = np.asarray([31], dtype=np.int32)
    data = {"encounters": [(0, "hear", ["hear"])], "pool": {"hear": ["other"]}, "cache": cache}
    ok, lines = between.endpoint_report(data)
    check("check W fails on one list", (ok, lines[2]), (False, "CHECK W 7/8 FAIL"))
    check("check W names the list", lines[3], "MISMATCH listener=hear stranger=other exposure=1 world=L100b mapping=W1 got=1 want=1")
    check("check W prints no position after a mismatch", [line for line in lines if line.startswith(("POSITION", "SUMMARY"))], [])
    check("same values in another type are not the same list", between.same_cues(np.asarray([30], dtype=np.int64), np.asarray([30], dtype=np.int32)), False)


def test_full_command_stops():
    """When check A fails, the full command writes the checks, runs no new cell and writes no between.txt."""
    import contextlib
    import io
    import tempfile

    kept = {name: getattr(between, name) for name in ("CHECKS_TXT", "BETWEEN_TXT", "install_worlds", "parse_published", "check_a", "format_reading")}
    kept_ensure = tb.ensure
    kept_execute = between.runs._execute
    ran = []

    def execute(cells, jobs):
        ran.append([cell["world"] for cell in cells])
        return []

    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        stale = folder / "between.txt"
        stale.write_text("an older result\n")
        try:
            between.CHECKS_TXT = folder / "checks.txt"
            between.BETWEEN_TXT = stale
            between.install_worlds = lambda data: data
            between.parse_published = lambda text: {}
            tb.ensure = lambda: {}
            between.runs._execute = execute
            between.check_a = lambda results, published: (False, ["CHECK A 0/1 FAIL", "STOP made-up"])
            with contextlib.redirect_stdout(io.StringIO()):
                code = between.cmd_full(1)
            check("a failed check A returns 2", code, 2)
            check("a failed check A runs the published cells and no new cell", ran, [["W0", "W0", "W1", "W1"]])
            check("a failed check A writes the checks", (folder / "checks.txt").read_text().splitlines()[-1], "STOP made-up")
            check("a failed check A leaves no between.txt, not even an older one", stale.exists(), False)
            ran.clear()
            between.check_a = lambda results, published: (True, ["CHECK A 1/1 PASS"])
            between.format_reading = lambda published, results: ["READ made-up"]
            with contextlib.redirect_stdout(io.StringIO()):
                code = between.cmd_full(1)
            check("a passed check A goes on to the new cells", (code, [len(x) for x in ran]), (0, [4, 12]))
            check("a passed check A writes between.txt", stale.read_text().splitlines()[:2], ["tag-world-between", "CHECK A PASS"])
        finally:
            for name, value in kept.items():
                setattr(between, name, value)
            tb.ensure = kept_ensure
            between.runs._execute = kept_execute


if __name__ == "__main__":
    main()
