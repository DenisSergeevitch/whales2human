"""Made-up records and made-up counts for the reference over the lock draws. No extract.

    python3 -I experiments/tag-ref-locks/test_reflocks.py

Files are written to a temporary folder only. The committed outputs are compared
before and after, and never written.
"""

import contextlib
import io
import itertools
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import reflocks  # noqa: E402  (it sets the thread limits before numpy is loaded)
import numpy as np  # noqa: E402

between, locks, mismatch, runs, tb = reflocks.between, reflocks.locks, reflocks.mismatch, reflocks.runs, reflocks.tb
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


# ---------------------------------------------------------------- one study


def made_up_data():
    """Three listeners and seven strangers on made-up records, with the 16 worlds, W0 and W1."""
    hunts = [(2000 + 5000 * k, 5000 + 5000 * k) for k in range(8)]
    tags = {}
    for i, name in enumerate("pqrstuvwxy"):
        rng = np.random.default_rng(i)
        shifted = [(a + int(rng.integers(0, 900)), b + int(rng.integers(0, 900))) for a, b in hunts]
        buzz = np.zeros(45000)
        # Buzzing thickens through a hunt, so a place inside a hunt matters to the score.
        for a, b in shifted:
            buzz[a:b] = rng.random(b - a) < np.linspace(0.0, 0.05, b - a)
        tag = tb.Tag(name, 0, buzz, np.zeros(45000), shifted, 0.0)
        tag.events = [(float(t), int(t), k) for k, (a, b) in enumerate(shifted) for t in np.flatnonzero(buzz[a:b])[:9] + a]
        tags[name] = tag
    data = {
        "tags": tags,
        "encounters": [(float(i), name, (name,)) for i, name in enumerate("pqr")],
        "pool": {name: list("stuvwxy") for name in "pqr"},
        "prefix": {}, "cache": {}, "means": {},
    }
    for listener in "pqr":
        for world in ("W0", "W1"):
            lists = [tb.cue_indices(tags[s], tags[listener], world, "buzz") for s in "stuvwxy"]
            for stranger, cues in zip("stuvwxy", lists):
                data["cache"][(listener, stranger, world, "buzz", False)] = cues
            data["means"][(listener, world, "buzz", False)] = {
                "buzz": tb.alt_means_of(tags[listener].buzz, lists), "click": tb.alt_means_of(tags[listener].click, lists)}
    cache, means = locks.build_worlds(data)
    data["cache"].update(cache)
    data["means"].update(means)
    return data


def rf_by_hand(data, cue, ref, seed):
    """Rf of one study written out from the plan: streams 0 and 13, list means, the nearer side."""
    def stream(branch):
        return np.random.Generator(np.random.PCG64((1000003 * seed + 9176 * branch) % 2**32))

    def score(listener, stranger, world):
        cues = data["cache"][(listener, stranger, world, "buzz", False)]
        count = data["tags"][listener].buzz_count
        return sum(count[j + 1:j + 121].sum() - count[j - 120:j].sum() for j in cues.tolist()) / len(cues)

    rng = stream(0)
    drawn = [data["pool"][name][int(rng.integers(0, 7))] for name in "pqr"]
    observed = sum(score(name, s, cue) for name, s in zip("pqr", drawn)) / 3
    rng = stream(13)
    picks = [rng.integers(0, 7, size=200) for _name in "pqr"]
    lists = {(name, s): score(name, s, ref) for name in "pqr" for s in "stuvwxy"}
    sets = [sum(lists[(name, "stuvwxy"[picks[i][m]])] for i, name in enumerate("pqr")) / 3 for m in range(200)]
    low = sum(x <= observed + 1e-12 for x in sets)
    high = sum(x >= observed - 1e-12 for x in sets)
    return min(1.0, 2 * (min(low, high) + 1) / 201)


def spec_of(world, seed):
    cell = dict(locks.cell(int(world[1:3]), world[3], "A"), size=3, base=seed, count=1)
    return runs._specs(cell)[0]


def test_one_study():
    data = made_up_data()
    kept_band = tb.band_p
    with replaced((tb, "ensure", lambda: data), (tb, "band_p", kept_band)):
        runs.install_band()
        differ = 0
        for world, seed in itertools.product(("L50a", "L50e", "L75c"), (11, 12, 13)):
            got = reflocks.one_study(spec_of(world, seed))
            want = {"matched": rf_by_hand(data, world, world, seed),
                    "W0": rf_by_hand(data, world, "W0", seed), "W1": rf_by_hand(data, world, "W1", seed)}
            have = {ref: got["p"][ref]["Rf"][1] for ref in reflocks.REFS}
            if any(abs(have[ref] - want[ref]) > 1e-12 for ref in want):
                raise SystemExit(f"FAIL Rf of {world} seed {seed}: got {have}, want {want}")
            differ += len({round(p, 9) for p in want.values()}) == 3
        # Without this, a swap of the clock and the hunt-number reference could pass.
        check("Rf under each reference is the plan's count, and the three differ in some study", differ > 0, True)
        spec = spec_of("L50a", 11)
        got = reflocks.one_study(spec)
        plain = runs.one_study(spec)["scored"]["buzz"]
        check("the matched reading is the published path", got["p"]["matched"],
              {comp: (plain[comp]["plan"], plain[comp]["rank"]) for comp in runs.ORDER})
        for ref in ("W0", "W1"):
            check(f"no other comparison moves under {ref}", [got["p"][ref][c] for c in reflocks.FOURTEEN],
                  [got["p"]["matched"][c] for c in reflocks.FOURTEEN])
        made = []

        def counted(*args):
            made.append(1)
            return build(*args)

        build = tb.build_study
        with replaced((tb, "build_study", counted)):
            reflocks.one_study(spec)
        check("a study is built once", len(made), 1)
    check("the band function is back", tb.band_p is kept_band, True)


def test_execute():
    """The real runner on two small cells: order, seeds, and the runner put back."""
    data = made_up_data()
    kept = runs.one_study
    kept_band = tb.band_p
    cells = [dict(locks.cell(50, "a", "A"), size=3, count=3), dict(locks.cell(75, "b", "B"), size=3, count=2)]
    with replaced((tb, "ensure", lambda: data), (tb, "band_p", kept_band)), contextlib.redirect_stderr(io.StringIO()):
        got = reflocks.execute(cells, 1)
        want = [reflocks.one_study(spec)["p"]["W0"]["Rf"][1] for spec in runs._specs(cells[1])]
    check("the studies of a cell stay in their cell", [len(r["W1"].p["buzz"]["Rf"]["rank"]) for r in got], [3, 2])
    check("the second cell holds its own studies", got[1]["W0"].p["buzz"]["Rf"]["rank"], want)
    check("the runner is put back", runs.one_study is kept, True)

    def short(specs, _jobs):
        return [{"seed": spec["seed"], "p": {}} for spec in specs[:-1]]

    with replaced((runs, "run_list", short)):
        try:
            reflocks.execute(cells, 1)
        except RuntimeError:
            print("ok a lost study stops the run")
        else:
            raise SystemExit("FAIL a lost study was not noticed")


# ---------------------------------------------------------------- the reading


def readings_of(cell, matched_found, other_found):
    """Readings whose Rf finds the given sets of studies. The plan count is always another number."""
    def study_lists(found):
        return [{comp: ((0.9, 0.01) if i in found else (0.01, 0.9)) for comp in runs.ORDER} for i in range(N)]

    out = {"matched": reflocks.Reading(cell, study_lists(matched_found))}
    for ref, found in other_found.items():
        out[ref] = reflocks.Reading(cell, study_lists(found))
    return out


def test_paired():
    got = readings_of(locks.cell(50, "a", "A"), set(range(0, 100)), {"W0": set(range(40, 170)), "W1": set(range(90))})
    check("more and fewer under the clock", reflocks.paired(got, "W0"), (70, 40))
    check("more and fewer under hunt number", reflocks.paired(got, "W1"), (0, 10))
    check("the count is the nearer-side one", locks.count_of(got["W0"], "Rf"), 130)
    edge = reflocks.Reading(got["W0"].cell, [{c: (0.9, p) for c in runs.ORDER} for p in (0.05, 0.05 + 1e-13, 0.0501)])
    check("p of .05 is found", reflocks.found_flags(edge), [True, True, False])
    for more, fewer in ((57, 26), (28, 27), (3, 3), (0, 6), (1, 0)):
        low = min(more, fewer)
        tail = 2 * sum(math.comb(more + fewer, i) for i in range(low + 1)) / 2 ** (more + fewer)
        check(f"binomial p of {more} against {fewer}", math.isclose(reflocks.split_p(more, fewer), min(1.0, tail)), True)
    check("no study changes", reflocks.split_p(0, 0), 1.0)


def test_rules():
    # Differences of two values: mean m, the eight alternate m + 7 and m - 7. sd = 7 sqrt(8/7), error = sqrt(7).
    def far(mean):
        return reflocks.beyond_two_errors([mean + (7 if i % 2 else -7) for i in range(8)])
    check("two errors are 5.29 here", (far(5), far(6), far(-5), far(-6)), (False, True, False, True))
    check("exactly two errors is within", reflocks.beyond_two_errors([1, 1, 4]), False)
    check("just over two errors is beyond", reflocks.beyond_two_errors([100, 100, 399]), True)
    check("equal differences away from 0", reflocks.beyond_two_errors([3] * 8), True)
    check("no difference at all", reflocks.beyond_two_errors([0] * 8), False)
    check("the answer table", [reflocks.answer_word(c, b) for c in (True, False) for b in (False, True)],
          ["the-lock-draw", "both", "not-separated", "the-seeds"])

    a, b = [3, 1, 4, 9], [2, 0, 5, 9]
    def ratio(x, y):
        return np.var(np.add(x, y)) / np.var(np.subtract(x, y))
    want = np.mean([ratio(a, [b[i] for i in order]) >= ratio(a, b) - 1e-12 for order in itertools.permutations(range(4))])
    check("share of orders", math.isclose(reflocks.orders_share(a, b), float(want)), True)
    check("equal columns have the largest F", reflocks.orders_share([1, 2, 4, 8], [1, 2, 4, 8]), 1 / 24)
    check("columns without spread say nothing", reflocks.orders_share([5] * 4, [9] * 4), 1.0)
    check("the split of a gap", reflocks.gap_line([125, 110], [121, 104], 50),
          "GAP level=50 ref=W0 a_on_A-b_on_B=+21 lock_part=+16.0 seed_part=+5.0")


WOBBLE = [0, 9, -7, 4, -9, 6, -3, 2]


def made_up_counts():
    """Matched, clock and hunt-number Rf counts of the 32 cells.

    Clock at 50 follows the locks. Clock at 75 follows the seeds: set A runs 20 higher.
    Hunt number sits at 90 on set A and 88 on set B, with a wobble that changes sign.
    """
    out = {}
    for cell in locks.all_cells():
        d = locks.LETTERS.index(cell["world"][-1])
        sign = 1 if cell["set"] == "A" else -1
        clock = 100 + 5 * d + sign * (-1) ** d if cell["world"].startswith("L50") else 115 + 10 * sign + sign * WOBBLE[d] // 3
        out[locks.key_of(cell)] = {"matched": 100 + d, "W0": clock, "W1": 89 + sign + sign * WOBBLE[d] // 3}
    return out


def study_of(i, counts):
    """Study i of a cell. Matched finds the first k. Another reference misses ten of them and adds the rest."""
    def pair(found, comp="Rf"):
        return (0.01, 0.01) if found and comp in ONE_COUNT else (0.9, 0.01) if found else (0.9, 0.9)
    k = counts["matched"]
    p = {}
    for ref in reflocks.REFS:
        p[ref] = {comp: pair(i < k + 3, comp) for comp in reflocks.FOURTEEN}
        p[ref]["Rf"] = pair(i < k) if ref == "matched" else pair(10 <= i < 10 + counts[ref])
    # The bench's other count finds seven studies more. Reading it must fail a check.
    for ref in reflocks.REFS:
        for comp in runs.ORDER:
            plan, rank = p[ref][comp]
            if comp not in ONE_COUNT and N - 7 <= i:
                p[ref][comp] = (0.01, rank)
    return p


def fake_runner(counts, ran, jobs, spoil=None):
    def run_list(specs, used_jobs):
        if runs.one_study is not reflocks.one_study:
            raise SystemExit("FAIL the runner was called without this task's study")
        if used_jobs != jobs:
            raise SystemExit("FAIL the runner did not get the jobs")
        out = []
        for spec in specs:
            key = (spec["world"], "A" if spec["seed"] < 312000 or 318000 <= spec["seed"] < 320000 else "B")
            base = locks.SEED_BASE[(int(spec["world"][1:3]), key[1])]
            if not ran or ran[-1] != key:
                ran.append(key)
            p = study_of(spec["seed"] - base, counts[key])
            if spoil and spoil(key, spec["seed"] - base):
                p["W1"]["Ck"] = (0.9, 0.5)
            out.append({"seed": spec["seed"], "p": p})
        return out
    return run_list


def locks_text(counts):
    lines = ["tag-lock-draws", "CHECK A PASS"]
    for cell in locks.all_cells():
        lines += [f"{between._banner(cell)}", "SCORE buzz"]
        k = counts[locks.key_of(cell)]["matched"]
        lines += [f"{comp} {k if comp == 'Rf' else k + 3}/2000   5.00% made up" for comp in runs.ORDER]
    # A line after the reading starts must not replace a cell.
    return "\n".join(lines + ["READ level=50", "Rf 1/2000 made up", ""])


def mismatch_text(counts):
    lines = ["tag-ref-mismatch"]
    for size, off in ((7, 50), (29, 0)):
        for group, ref in (("clock", "W0"), ("hunt", "W1"), ("other", "L50b")):
            for cell in locks.published_cells():
                k = counts[locks.key_of(cell)].get(ref, 77) + off
                lines += [f"CELL group={group} cue={cell['world']} ref={ref} size={size} gap=none how=- share=- studies=2000 "
                          f"sets=200 seeds={cell['base'] - off}-{cell['base'] + 1999}", "SCORE buzz", f"Rf {k}/2000   5.00% made up"]
    return "\n".join(lines + ["READ group=clock size=29", ""])


def run_full(folder, published, counts, jobs=1, lists_ok=True, spoil=None):
    """The full command on a stubbed runner, writing to `folder`. An older result is there."""
    ran = []
    (folder / "locks.txt").write_text(locks_text(published))
    (folder / "mismatch.txt").write_text(mismatch_text(published))
    (folder / "reflocks.txt").write_text("an older result\n")
    with replaced(
        (reflocks, "CHECKS_TXT", folder / "checks.txt"),
        (reflocks, "RESULT_TXT", folder / "reflocks.txt"),
        (reflocks, "PUBLISHED_LOCKS", folder / "locks.txt"),
        (reflocks, "PUBLISHED_MISMATCH", folder / "mismatch.txt"),
        (locks, "install", lambda data: (lists_ok, ["CHECK W made-up"])),
        (tb, "ensure", lambda: {}),
        (runs, "run_list", fake_runner(counts, ran, jobs, spoil)),
    ), contextlib.redirect_stdout(io.StringIO()):
        code = reflocks.main(["--jobs", str(jobs)])
    made = folder / "reflocks.txt"
    return code, ran, (folder / "checks.txt").read_text(), made.read_text() if made.exists() else None


def with_change(counts, key, ref, step=1):
    out = {k: dict(v) for k, v in counts.items()}
    out[key][ref] += step
    return out


def test_full_command(folder):
    counts = made_up_counts()
    first = [("L50a", "A"), ("L50b", "B"), ("L75a", "A"), ("L75b", "B")]
    code, ran, checks, body = run_full(folder, counts, counts)
    check("a run that passes", (code, len(ran), ran[:4]), (0, 32, first))
    check("the checks are counted", [x for x in checks.splitlines()[-3:]],
          ["CHECK M 480/480 PASS", "CHECK S 896/896 PASS", "CHECK A 8/8 PASS"])
    check("check A is made on the published cells only", checks.count("CHECK A cue="), 8)
    lines = body.splitlines()
    check("the older result is replaced by 32 cells", (lines[0], body.count("CELL ")), ("tag-ref-locks", 32))
    order = [(x.split("world=")[1].split()[0], x[-1]) for x in lines if x.startswith("CELL ")]
    check("the cells are in the order level, letter, set", order, [locks.key_of(c) for c in locks.all_cells()])
    at = next(i for i, x in enumerate(lines) if x.startswith("CELL world=L75c ") and x.endswith("set=B"))
    want = counts[("L75c", "B")]
    check("each reference has its own count", [x.split("/")[0] for x in lines[at + 1:at + 4]],
          [f"Rf ref={ref} {want[ref]}" for ref in ("matched", "W0", "W1")])

    def line(start):
        found = [x for x in lines if x.startswith(start)]
        if len(found) != 1:
            raise SystemExit(f"FAIL {len(found)} lines start with {start!r}")
        return found[0]

    check("a row of the table keeps A and B apart", line("DRAW L75a ref=W0"),
          "DRAW L75a ref=W0 A 125/2000 too-generous B 105/2000 holds difference=20")
    check("a clock count that follows the locks", line("ANSWER level=50").split()[-1], "the-lock-draw")
    check("a clock count that follows the seeds", line("ANSWER level=75").split()[-1], "the-seeds")
    check("no answer for the hunt-number reference", [x for x in lines if x.startswith("ANSWER") and "W1" in x], [])
    # At 50 the clock counts are 101/99, 104/106, 111/109, 114/116, 121/119, 124/126, 131/129, 134/136.
    check("headline of the clock at 50", line("HEADLINE level=50 ref=W0"),
          "HEADLINE level=50 ref=W0 both=3 A_only=1 B_only=0 neither=4 split the-locks-move-this-count mean_difference=+0.000")
    check("headline of the clock at 75 is on set A", line("HEADLINE level=75 ref=W0").split()[3:7],
          ["both=0", "A_only=8", "B_only=0", "neither=0"])
    check("headline of hunt number", line("HEADLINE level=75 ref=W1").split()[3:8],
          ["both=0", "A_only=0", "B_only=0", "neither=8", "mostly-not-too-generous"])
    # Draw h at 50: matched 107, clock 134 on A and 136 on B. Ten matched studies are missed each time.
    pair = line("PAIR L50h ref=W0")
    check("the excess and its split", (" A +27 more=37 fewer=10 " in pair, " B +29 more=39 fewer=10 " in pair), (True, True))
    check("the signs of the excess at 50", line("SIGNS level=50 ref=W0").split()[3:7], ["above_0=15", "at_0=0", "below_0=1", "of=16"])
    check("the signs under hunt number", line("SIGNS level=50 ref=W1").split()[3:6], ["above_0=0", "at_0=0", "below_0=16"])
    check("the excess has its own table", line("TWOWAY excess level=50 ref=W0").split()[6], "the-locks-move-this-excess")
    check("the gap of the published draws", line("GAP level=75").split()[3], f"a_on_A-b_on_B={125 - counts[('L75b', 'B')]['W0']:+d}")

    check("the same bytes for other jobs", run_full(folder, counts, counts, jobs=5)[2:], (checks, body))

    for name, key, ref, cells in (
        ("matched count of a published cell", ("L50b", "B"), "matched", 2),
        ("clock count of a published cell", ("L75a", "A"), "W0", 3),
        ("hunt-number count of a published cell", ("L75b", "B"), "W1", 4),
        ("matched count of a new cell", ("L50a", "B"), "matched", 5),
    ):
        code, ran, checks, body = run_full(folder, with_change(counts, key, ref), counts)
        check(f"{name} off by one: an error, no further cell, no result file", (code, len(ran), body), (2, cells, None))
        check(f"{name} off by one: the checks say so", ("FAIL" in checks, "STOP" in checks), (True, True))
    # The bench's other count is seven higher. A program that read it would pass here.
    plan = {key: {ref: k + 7 for ref, k in found.items()} for key, found in counts.items()}
    check("the other count is not the one compared", run_full(folder, plan, counts)[0::3], (2, None))
    swapped = {key: dict(found, W0=found["W1"], W1=found["W0"]) for key, found in counts.items()}
    check("clock and hunt number swapped fail check A", run_full(folder, swapped, counts)[0::3], (2, None))
    code, ran, checks, body = run_full(folder, counts, counts, spoil=lambda key, i: key == ("L50b", "B") and i == 1500)
    check("one p of one study of another comparison moves: stop", (code, len(ran), body), (2, 2, None))
    check("check S names it", "MISMATCH S cue=L50b set=B ref=W1 Ck" in checks, True)
    code, ran, checks, body = run_full(folder, counts, counts, lists_ok=False)
    check("lists that differ: no cell at all, no result file", (code, ran, body), (2, [], None))


def test_published_files():
    """The committed files give the program every number the checks need."""
    matched = reflocks.published_matched(reflocks.PUBLISHED_LOCKS.read_text())
    check("32 cells of fifteen counts", (len(matched), {len(c) for c in matched.values()}), (32, {15}))
    check("every cell of this task is there", all((c["world"], c["base"]) in matched for c in locks.all_cells()), True)
    other = reflocks.published_other(reflocks.PUBLISHED_MISMATCH.read_text())
    got = [other[(c["world"], ref, c["base"])] for c in locks.published_cells() for ref in ("W0", "W1")]
    check("the eight counts in the plan", got, [125, 85, 104, 93, 136, 110, 101, 87])


def test_smoke(folder):
    counts = made_up_counts()
    with replaced((locks, "install", lambda data: (True, ["CHECK W made-up"])), (tb, "ensure", lambda: {}),
                  (runs, "run_list", fake_runner(counts, [], 1))), contextlib.redirect_stdout(io.StringIO()):
        code = reflocks.main(["--smoke", "5", str(folder / "run")])
    text = (folder / "run" / "smoke.txt").read_text()
    check("the smoke runs the first five studies of 32 cells", (code, text.count("studies=5 sets=200")), (0, 32))
    check("the smoke writes one file", [p.name for p in (folder / "run").iterdir()], ["smoke.txt"])


def test_bare_call():
    with contextlib.redirect_stderr(io.StringIO()):
        for argv in ([], ["--jobs", "0"]):
            try:
                reflocks.main(argv)
            except SystemExit as stop:
                check(f"arguments {argv} are refused", stop.code, 2)
            else:
                raise SystemExit(f"FAIL arguments {argv} were accepted")


def committed():
    return {path.name: path.read_bytes() if path.exists() else None
            for path in (reflocks.CHECKS_TXT, reflocks.RESULT_TXT, reflocks.PUBLISHED_LOCKS, reflocks.PUBLISHED_MISMATCH)}


def main():
    before = committed()
    test_one_study()
    test_execute()
    test_paired()
    test_rules()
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
