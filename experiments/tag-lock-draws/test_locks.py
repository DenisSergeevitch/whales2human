"""Made-up records and made-up counts for the lock draws. No extract, no study.

    python3 -I experiments/tag-lock-draws/test_locks.py
"""

import contextlib
import io
import itertools
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import locks  # noqa: E402  (it sets the thread limits before numpy is loaded)
import numpy as np  # noqa: E402

between, runs, tb, draws = locks.between, locks.runs, locks.tb, locks.draws
N = runs.NULL_N
ONE_COUNT = runs.ZERO + ("Zt",)


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


@contextlib.contextmanager
def replaced(*changes):
    """Set attributes for the length of a block and put the old ones back, whatever happens."""
    kept = [(owner, name, getattr(owner, name)) for owner, name, _value in changes]
    try:
        for owner, name, value in changes:
            setattr(owner, name, value)
        yield
    finally:
        for owner, name, value in kept:
            setattr(owner, name, value)


class Result:
    """A cell result with k found studies. The count that must not be read is always another number."""

    def __init__(self, cell, found):
        self.cell = cell
        self.p = {"buzz": {}}
        for comp in runs.ORDER:
            k = found[comp]
            other = k + 7
            plan, rank = (k, other) if comp in ONE_COUNT else (other, k)
            self.p["buzz"][comp] = {
                "plan": [0.01] * plan + [0.9] * (N - plan),
                "rank": [0.01] * rank + [0.9] * (N - rank),
            }


def made_up_data():
    """Two listeners, two strangers with nine hunts each, and a prefix for one listener."""
    def tag(name, g0, hunts, length=40000):
        rng = np.random.default_rng(len(name) + g0)
        return tb.Tag(name, g0, (rng.random(length) < 0.02).astype(float), np.zeros(length), hunts, float(g0))

    hunts = [(1000 + 4000 * k, 3000 + 4000 * k) for k in range(9)]
    tags = {
        "p": tag("p", 0, hunts),
        "q": tag("q", 0, [(a + 500, b + 900) for a, b in hunts]),
        "r": tag("r", 0, [(a + 300, b + 100) for a, b in hunts]),
        "s": tag("s", 0, [(a + 100, b + 700) for a, b in hunts]),
    }
    for name in ("r", "s"):
        tags[name].events = [(a + 10 * i, a + 10 * i, k) for k, (a, b) in enumerate(hunts) for i in range(60, 90, 7)]
    return {
        "tags": tags,
        "encounters": [(0.0, "p", ("p",)), (1.0, "q", ("q",))],
        "pool": {"p": ["r", "s"], "q": ["r", "s"]},
        "prefix": {"q": tb.prefix_tag(tags["q"], 20000)},
        "cache": {},
        "means": {},
    }


def test_worlds():
    data = made_up_data()
    cache, means = locks.build_worlds(data)
    check("16 worlds, 4 pairs, 2 exposures", (len(cache), len(means)), (16 * 4 * 2, 16 * 2 * 2))
    place = {"p": 0, "q": 1, "r": 2, "s": 3}
    # Each list against a list built here from the seed rule. A swapped i and j, a wrong d
    # or a level of the wrong world gives another list.
    for d, letter in enumerate("abcdefgh"):
        for level in (50, 75):
            for listener in ("p", "q"):
                for stranger in ("r", "s"):
                    u = np.random.default_rng([770077, d, place[listener], place[stranger]]).random(9)
                    grid = data["tags"][listener]
                    want = []
                    for raw, second, k in data["tags"][stranger].events:
                        locked = u[k] < level / 100
                        idx = tb.place_hunt(raw, k, data["tags"][stranger], grid) if locked else tb.place_clock(second, grid)
                        if idx is not None:
                            want.append(idx)
                    got = cache[(listener, stranger, f"L{level}{letter}", "buzz", False)].tolist()
                    if got != sorted(want):
                        raise SystemExit(f"FAIL list of L{level}{letter} {listener} {stranger}")
    print("ok every list follows the seed rule of its own draw and level")
    lists = {tuple(cache[("p", "r", f"L50{letter}", "buzz", False)].tolist()) for letter in "abcdefgh"}
    check("the eight draws are not one draw", len(lists) > 4, True)
    full = cache[("q", "r", "L50a", "buzz", False)]
    short = cache[("q", "r", "L50a", "buzz", True)]
    check("the exposure cut uses the shorter record", short.size < full.size and short.max() < 20000, True)
    want = tb._mean_or_nan(data["tags"]["p"].buzz, cache[("p", "s", "L75c", "buzz", False)])
    check("the stored mean is the mean of its own list, in pool order", means[("p", "L75c", "buzz", False)]["buzz"][1], want)
    return data, cache, means


def test_check_w(cache, means):
    four = ("L50a", "L50b", "L75a", "L75b")
    check("the four published worlds", locks.PUBLISHED_WORLDS, four)
    ok, lines = locks.check_w(cache, means, cache, means)
    check("equal lists pass", (ok, lines), (True, ["CHECK W lists 32/32 means 16/16 PASS"]))
    key = ("q", "s", "L75b", "buzz", True)
    other = dict(cache)
    other[key] = cache[key] + np.int32(1)
    ok, lines = locks.check_w(cache, means, other, means)
    check("one list that differs fails", (ok, lines), (False, [
        "CHECK W lists 31/32 means 16/16 FAIL", "MISMATCH list listener=q stranger=s world=L75b exposure=1"]))
    block = means[("p", "L50a", "buzz", False)]
    other = dict(means)
    other[("p", "L50a", "buzz", False)] = {"buzz": block["buzz"] + 1.0, "click": block["click"]}
    ok, lines = locks.check_w(cache, means, cache, other)
    check("one mean that differs fails", (ok, lines[0]), (False, "CHECK W lists 32/32 means 15/16 FAIL"))
    swapped = dict(cache)
    for k in cache:
        if k[2] == "L50a":
            swapped[k] = cache[k[:2] + ("L50b",) + k[3:]]
    check("draws a and b swapped fail", locks.check_w(cache, means, swapped, means)[0], False)
    check("no list at all is not a pass", locks.check_w({}, {}, {}, {})[0], False)


def test_install(data):
    """install compares before it puts the lists in place, and puts its own lists there."""
    def fake(shift):
        def install_worlds(copy):
            cache, means = locks.build_worlds(copy)
            copy["cache"].update({k: v + np.int32(shift) for k, v in cache.items()})
            copy["means"].update(means)
        return install_worlds

    fresh = dict(data, cache={}, means={})
    with replaced((between, "install_worlds", fake(0))):
        check("install passes on equal lists", locks.install(fresh)[0], True)
    check("install fills what a study reads", (len(fresh["cache"]), len(fresh["means"])), (128, 64))
    fresh = dict(data, cache={}, means={})
    with replaced((between, "install_worlds", fake(1))):
        check("install fails on shifted lists", locks.install(fresh)[0], False)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "worlds.txt"
            with replaced((locks, "WORLDS_TXT", out), (tb, "ensure", lambda: dict(data, cache={}, means={}))):
                with contextlib.redirect_stdout(io.StringIO()):
                    code = locks.cmd_worlds()
            text = out.read_text()
    check("worlds returns an error and prints no position", (code, "POSITION" in text, "STOP" in text), (2, False, True))


def test_cells():
    cells = locks.all_cells()
    check("32 cells, no repeat", (len(cells), len({locks.key_of(c) for c in cells})), (32, 32))
    check("28 new cells", len(locks.new_cells()), 28)
    check("the published cells and their seeds", [(c["world"], c["set"], c["base"]) for c in locks.published_cells()],
          [("L50a", "A", 310000), ("L50b", "B", 314000), ("L75a", "A", 318000), ("L75b", "B", 322000)])
    theirs = {(c["world"], c["size"]): c["base"] for c in between.new_cells()}
    for c in locks.published_cells():
        check(f"seeds of {c['world']} are between.py's", c["base"], theirs[(c["world"], 29)])
    both = [c["base"] for c in cells if c["world"] == "L75h"]
    check("a late draw runs on both sets of its own level", both, [318000, 322000])
    check("every cell", {(c["size"], c["gap"], c["how"], c["cue"], c["exposure"], c["n_sets"], c["count"]) for c in cells},
          {(29, None, None, "buzz", False, 200, 2000)})


def test_reading():
    line = 3.787
    # Locks only: both sets give the same eight counts. Seeds only: the sums do not move.
    a = [100, 110, 120, 130, 140, 150, 160, 170]
    check("equal columns cross", bool(locks.crosses(a, a)), True)
    check("equal columns have no ratio", locks.ratio(a, a), None)
    mirror = [300 - k for k in a]
    check("mirrored columns do not cross", (bool(locks.crosses(a, mirror)), locks.ratio(a, mirror)), (False, 0.0))
    check("no spread at all does not cross", bool(locks.crosses([5] * 8, [9] * 8)), False)
    b = [k + 40 for k in a]
    check("a shift shared by every draw is not seed noise", bool(locks.crosses(a, b)), True)
    # Against a two-way table worked out cell by cell.
    a = [134, 120, 151, 118, 140, 129, 133, 125]
    b = [120, 114, 139, 121, 128, 131, 117, 119]
    grid = np.array([a, b], dtype=float)
    rows, cols, mean = grid.mean(axis=0), grid.mean(axis=1), grid.mean()
    between_ms = 2 * ((rows - mean) ** 2).sum() / 7
    left = ((grid - rows[None, :] - cols[:, None] + mean) ** 2).sum() / 7
    check("F is the two-way mean square ratio", math.isclose(locks.ratio(a, b), between_ms / left), True)
    lock, seed, limit = locks.lock_size(a, b)
    check("lock spread is the root of the covariance", math.isclose(lock**2, np.cov(a, b)[0, 1]), True)
    check("seed spread left is the root of the left mean square", math.isclose(seed**2, left), True)
    check("limit", math.isclose(1 + 2 * limit**2, line * between_ms / left), True)
    check("a negative covariance is a lock spread of 0", locks.lock_size(a, [300 - k for k in a])[0], 0.0)
    # Just under and just over the line. Sums spread x, differences spread y.
    def pair(x, y):
        s = np.array([x, -x, 0, 0, 0, 0, 0, 0]) + 2000
        d = np.array([0, 0, y, -y, 0, 0, 0, 0])
        return (s + d) // 2, (s - d) // 2
    for x, want in ((1944, False), (1948, True)):  # 1000 * sqrt(3.787) is 1946.02
        check(f"the line at {x}", bool(locks.crosses(*pair(x, 1000))), want)
    from scipy.stats import f as f_dist
    check("the line is the 5% point of F(7, 7)", round(float(f_dist.ppf(0.95, 7, 7)) * 1000), locks.LINE)
    check("the line of the six unseen draws", round(float(f_dist.ppf(0.95, 5, 5)) * 1000), locks.LINE_UNSEEN)

    found = locks.headline([120, 119, 130, 80, 120, 90, 90, 90], [120, 120, 119, 81, 300, 90, 90, 90], N)
    check("headline", found, {"both": 2, "A": 1, "B": 1, "neither": 4})
    check("split", locks.side(found), "split")
    check("four on both is split", locks.side({"both": 4, "A": 0, "B": 0, "neither": 4}), "split")
    check("five on both", locks.side({"both": 5, "A": 0, "B": 0, "neither": 3}), "mostly-too-generous")
    check("five on neither", locks.side({"both": 3, "A": 0, "B": 0, "neither": 5}), "mostly-not-too-generous")


def test_orders():
    a = np.array([[3, 1, 4, 9], [2, 7, 1, 8]])
    b = np.array([[2, 0, 5, 9], [8, 1, 7, 2]])
    counts = [sum(bool(locks.crosses(a[c], b[c][list(order)])) for c in (0, 1)) for order in itertools.permutations(range(4))]
    observed, mean, share = locks.crossing_orders([(a, b)])
    check("observed is the true order", observed, counts[0])
    check("mean over the orders", math.isclose(mean, sum(counts) / 24), True)
    check("share with at least as many", math.isclose(share, sum(k >= counts[0] for k in counts) / 24), True)
    two = locks.crossing_orders([(a[:1], b[:1]), (a[1:], b[1:])])
    check("two tables share one order", two, (observed, mean, share))


def made_up_counts(bump=None):
    """Counts of 32 cells. In follows the locks, Ck at 75 is known, the rest follow the seeds."""
    out = {}
    wobble = [0, 9, -7, 4, -9, 6, -3, 2]
    for c in locks.all_cells():
        d = locks.LETTERS.index(c["world"][-1])
        sign = 1 if c["set"] == "A" else -1
        found = {comp: 100 + sign * wobble[d] for comp in runs.ORDER}
        found["In"] = 130 + 10 * d + sign * (d % 2)
        if c["world"].startswith("L75"):
            found["Ck"] = 125 if (d < 3 or (d == 3 and c["set"] == "B")) else 90 + d
        out[locks.key_of(c)] = found
    if bump:
        world, seed_set, comp = bump
        out[(world, seed_set)][comp] += 1
    return out


def test_format_reading():
    counts = made_up_counts()
    results = [Result(c, counts[locks.key_of(c)]) for c in locks.all_cells()]
    lines = locks.format_reading(results)
    at75 = lines.index("READ level=75 size=29 studies=2000")
    ck = lines.index("COMP Ck", at75)
    check("a row of the table", lines[ck + 4], "DRAW L75d A 93/2000 holds B 125/2000 too-generous difference=-32")
    check("the headline of Ck at 75", [x for x in lines if x.startswith("HEADLINE level=75 Ck ")],
          ["HEADLINE level=75 Ck both=3 A_only=0 B_only=1 neither=4 split"])
    check("the comparison that follows the locks crosses at 50", [x for x in lines if x.startswith("CROSS level=50")],
          ["CROSS level=50 1/15 In"])
    zb = [x for x in lines if x.startswith("TWOWAY Zb ")]
    check("a comparison that follows the seeds does not", all(" F=0.000 " in x and " not-shown " in x for x in zb), True)
    check("three lines of orders", [x.split()[1] for x in lines if x.startswith("ORDERS")], ["level=50", "level=75", "level=50+75"])
    swapped = [Result(dict(r.cell, set="B" if r.cell["set"] == "A" else "A"), counts[locks.key_of(r.cell)]) for r in results]
    check("swapping the seed sets moves the one-set draw to A",
          [x for x in locks.format_reading(swapped) if x.startswith("HEADLINE level=75 Ck ")],
          ["HEADLINE level=75 Ck both=3 A_only=1 B_only=0 neither=4 split"])


def between_text(counts):
    lines = ["tag-world-between", "CHECK A PASS"]
    for world, seed_set in (("L50a", "A"), ("L50b", "B"), ("L75a", "A"), ("L75b", "B")):
        lines += [f"CELL world={world} size=29 gap=none studies=2000", "SCORE buzz"]
        lines += [f"{comp} {k}/2000 made up" for comp, k in counts[(world, seed_set)].items()]
    return "\n".join(lines + ["READ size=29", ""])


def test_full_command():
    """The full command with a stubbed runner whose two counts differ in every cell."""
    def run(folder, published, counts, lists_ok=True, jobs=1):
        ran = []

        def execute(cells, used_jobs):
            ran.append(len(cells))
            check("the runner gets the jobs", used_jobs, jobs)
            return [Result(c, counts[locks.key_of(c)]) for c in cells]

        (folder / "between.txt").write_text(between_text(published))
        (folder / "locks.txt").write_text("an older result\n")
        with replaced(
            (locks, "CHECKS_TXT", folder / "checks.txt"),
            (locks, "LOCKS_TXT", folder / "locks.txt"),
            (locks, "PUBLISHED_FILE", folder / "between.txt"),
            (locks, "install", lambda data: (lists_ok, ["CHECK W made-up"])),
            (tb, "ensure", lambda: {}),
            (runs, "_execute", execute),
        ), contextlib.redirect_stdout(io.StringIO()):
            code = locks.main(["--jobs", str(jobs)])
        made = folder / "locks.txt"
        return code, ran, (folder / "checks.txt").read_text(), made.read_text() if made.exists() else None

    counts = made_up_counts()
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        code, ran, checks, body = run(folder, counts, counts)
        check("a run that passes", (code, ran, "CHECK A 60/60 PASS" in checks), (0, [4, 28], True))
        check("it replaces the older result with 32 cells", (body.splitlines()[0], body.count("CELL ")), ("tag-lock-draws", 32))
        banner = [x for x in body.splitlines() if x.startswith("CELL world=L50b ")]
        check("cells are in the plan's order, A then B", [x.split("seeds=")[1] for x in banner], ["310000-311999", "314000-315999"])
        check("the same bytes for other jobs", run(folder, counts, counts, jobs=5)[2:], (checks, body))
        for comp in ("Rf", "Zf"):
            code, ran, checks, body = run(folder, made_up_counts(("L75b", "B", comp)), counts)
            check(f"one {comp} count off: an error, no further cell, no result file", (code, ran, body), (2, [4], None))
            check(f"one {comp} count off: the checks say so", ("CHECK A 59/60 FAIL" in checks, "STOP" in checks), (True, True))
        short = {key: dict(found) for key, found in counts.items()}
        del short[("L50a", "A")]["Mr"]
        check("a published count that is missing stops the run", run(folder, short, counts)[0::3], (2, None))
        code, ran, checks, body = run(folder, counts, counts, lists_ok=False)
        check("lists that differ: no cell at all, no result file", (code, ran, body), (2, [], None))
    check("the temporary folder is gone", folder.exists(), False)


def test_check_a_order():
    counts = made_up_counts()
    published = draws.read_cells(between_text(counts))
    results = [Result(c, counts[locks.key_of(c)]) for c in locks.published_cells()]
    check("check A passes", locks.check_a(results, published)[0], True)
    check("check A on too few cells fails", locks.check_a(results[:3], published)[0], False)
    wrong = [Result(dict(results[0].cell, set="B"), counts[("L50a", "A")])] + results[1:]
    check("check A on the wrong seed set fails", locks.check_a(wrong, published)[0], False)


def test_bare_call():
    with contextlib.redirect_stderr(io.StringIO()):
        for argv in ([], ["worlds", "--jobs", "2"], ["--jobs", "0"]):
            try:
                locks.main(argv)
            except SystemExit as stop:
                check(f"arguments {argv} are refused", stop.code, 2)
            else:
                raise SystemExit(f"FAIL arguments {argv} were accepted")


def main():
    data, cache, means = test_worlds()
    test_check_w(cache, means)
    test_install(data)
    test_cells()
    test_reading()
    test_orders()
    test_format_reading()
    test_check_a_order()
    test_full_command()
    test_bare_call()
    print("all tests passed")


if __name__ == "__main__":
    main()
