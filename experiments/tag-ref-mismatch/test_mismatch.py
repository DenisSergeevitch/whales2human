"""Made-up records for a reference world that is not the cue world.

No extract. A row whose reference fields come from the cue world fails, and so
does a row whose cues and reference are swapped. The plan's far-from-zero count
and the nearer-side count are different numbers, so a check that reads the wrong
one fails.
"""

import contextlib
import io
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import mismatch  # noqa: E402
import numpy as np  # noqa: E402

tb = mismatch.tb
runs = mismatch.runs
between = mismatch.between

N = runs.NULL_N


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def p_list(k, n=N):
    if not 0 <= k <= n:
        raise SystemExit(f"bad count {k}")
    return [0.01] * k + [0.9] * (n - k)


def made_up_data():
    """Two listeners, two strangers, four worlds. Each world has its own arrays."""
    data = {
        "encounters": [(0.0, "A", ["A"]), (1.0, "B", ["B"])],
        "pool": {"A": ["S2", "S1"], "B": ["S2", "S1"]},
        "tags": {},
        "prefix": {},
        "cache": {},
        "means": {},
    }
    for name in ("A", "B"):
        zeros = np.zeros(500)
        data["tags"][name] = tb.Tag(name, 0, zeros, zeros.copy(), [(100.0, 300.0)], 0.0)
    n = 0
    for listener in ("A", "B"):
        for world in ("W0", "W1", "L50a", "L25a"):
            n += 1
            buzz = np.array([float(n), float(n) + 0.5], dtype=np.float64)
            click = np.array([float(-n), float(-n) - 0.5], dtype=np.float64)
            data["means"][(listener, world, "buzz", False)] = {"buzz": buzz, "click": click}
            for j, stranger in enumerate(data["pool"][listener]):
                data["cache"][(listener, stranger, world, "buzz", False)] = np.array(
                    [n * 100 + j, 7 + j], dtype=np.int64
                )
    return data


def spec_of(world, ref, seed=3):
    return {
        "seed": seed,
        "world": world,
        "ref": ref,
        "size": 7,
        "gap": None,
        "cue": "buzz",
        "how": None,
        "share": None,
        "exposure": False,
        "n_sets": runs.SETS,
        "busy": False,
    }


def assert_sources(rows, data, cue, ref):
    """Cues are the cue world's arrays. Both reference fields are the reference world's."""
    if len(rows) != 7:
        raise SystemExit(f"FAIL row count: {len(rows)}")
    for row in rows:
        listener = row.name
        pool = data["pool"][listener]
        cue_arr = data["cache"][(listener, row.stranger, cue, "buzz", False)]
        ref_arr = data["cache"][(listener, row.stranger, ref, "buzz", False)]
        if not np.array_equal(row.cues, cue_arr):
            raise SystemExit(f"FAIL cues are not {cue} for {listener}")
        if np.array_equal(row.cues, ref_arr):
            raise SystemExit(f"FAIL cues of {listener} equal the reference world {ref}")
        if row.alt_mean is not data["means"][(listener, ref, "buzz", False)]:
            raise SystemExit(f"FAIL alt_mean of {listener} is not {ref}")
        if row.alt_mean is data["means"][(listener, cue, "buzz", False)]:
            raise SystemExit(f"FAIL alt_mean of {listener} came from {cue}")
        if len(row.alt_cues) != len(pool):
            raise SystemExit(f"FAIL alt_cues length of {listener}")
        for other, got in zip(pool, row.alt_cues):
            want = data["cache"][(listener, other, ref, "buzz", False)]
            wrong = data["cache"][(listener, other, cue, "buzz", False)]
            if got is not want:
                raise SystemExit(f"FAIL alt_cues of {listener} stranger {other} is not {ref}")
            if got is wrong:
                raise SystemExit(f"FAIL alt_cues of {listener} stranger {other} came from {cue}")
        if row.buzz is not data["tags"][listener].buzz or row.click is not data["tags"][listener].click:
            raise SystemExit(f"FAIL record of {listener} moved")


def assert_same_rows(got, want):
    if len(got) != len(want):
        raise SystemExit(f"FAIL row count {len(got)} != {len(want)}")
    for i, (a, b) in enumerate(zip(got, want)):
        if a.stranger != b.stranger or a.name != b.name:
            raise SystemExit(f"FAIL row {i} listener or stranger")
        if not np.array_equal(a.cues, b.cues):
            raise SystemExit(f"FAIL row {i} cues")
        if len(a.alt_cues) != len(b.alt_cues) or any(x is not y for x, y in zip(a.alt_cues, b.alt_cues)):
            raise SystemExit(f"FAIL row {i} alt_cues")
        if a.alt_mean is not b.alt_mean:
            raise SystemExit(f"FAIL row {i} alt_mean")
        if a.buzz is not b.buzz or a.click is not b.click:
            raise SystemExit(f"FAIL row {i} record")


def result_of(cell, plan_of, rank_of):
    """plan_of and rank_of are counts of studies at or under .05. They can differ."""
    result = runs.CellResult(cell)
    for score in ("buzz", "click"):
        for comp in runs.ORDER:
            result.p[score][comp] = {"plan": p_list(plan_of(comp)), "rank": p_list(rank_of(comp))}
    return result


def published_runs(plan, rank, zero):
    """Both columns. W0 keeps click. W1 is buzz only, as the published file is."""
    out = {}
    for world, size in (("W0", 7), ("W0", 29), ("W1", 7), ("W1", 29)):
        scores = ("buzz", "click") if world == "W0" else ("buzz",)
        for score in scores:
            for comp in runs.ORDER:
                if comp in runs.ZERO or comp == "Zt":
                    out[(world, size, score, comp)] = {"plan": zero, "rank": None}
                else:
                    out[(world, size, score, comp)] = {"plan": plan, "rank": rank}
    return out


def published_between(k):
    out = {}
    for cell in between.new_cells():
        for comp in runs.ORDER:
            out[(cell["world"], cell["size"], "buzz", comp)] = k
    return out


def runs_text(plan, rank, zero):
    lines = []
    for world, size in (("W0", 7), ("W0", 29), ("W1", 7), ("W1", 29)):
        lines.append(f"CELL world={world} size={size} gap=none how=- share=- studies=2000")
        scores = ("buzz", "click") if world == "W0" else ("buzz",)
        for score in scores:
            lines.append("SCORE " + score)
            for comp in runs.ORDER:
                if comp in runs.ZERO or comp == "Zt":
                    lines.append(f"{comp} {zero}/2000 x")
                else:
                    lines.append(f"{comp} plan {plan}/2000 x | rank {rank}/2000 x")
        lines.append(f"CELL world={world} size={size} gap=240 how=- share=- studies=2000")
        lines.append("SCORE buzz")
        lines.append(f"Rf plan {plan + 1}/2000 x | rank {rank + 1}/2000 x")
    return "\n".join(lines) + "\n"


def between_text(k):
    lines = []
    for world, size, _base in (
        (cell["world"], cell["size"], cell["base"]) for cell in between.new_cells()
    ):
        lines.append(f"CELL world={world} size={size} gap=none how=- share=- studies=2000")
        lines.append("SCORE buzz")
        for comp in runs.ORDER:
            lines.append(f"{comp} {k}/2000 holds")
    lines.append("READ size=29")
    lines.append("Rf 1/2000 holds")
    return "\n".join(lines) + "\n"


def score_data():
    """Three made-up listeners. One places no cue. Not the extract."""
    data = {"encounters": [(0.0, "low", ["low"]), (1.0, "high", ["high"]), (2.0, "empty", ["empty"])], "means": {}}
    for world in mismatch.SCORE_WORLDS:
        for exposure in (False, True):
            data["means"][("low", world, "buzz", exposure)] = {"buzz": np.array([1.0, np.nan])}
            data["means"][("high", world, "buzz", exposure)] = {"buzz": np.array([3.0, np.nan, 3.0])}
            data["means"][("empty", world, "buzz", exposure)] = {"buzz": np.array([np.nan, np.nan])}
    return data


def test_rows():
    data = made_up_data()
    cue, ref = "L50a", "W0"
    rows = mismatch.study_rows(data, spec_of(cue, ref))
    assert_sources(rows, data, cue, ref)
    print("ok cues from C and both reference fields from R")
    swapped = mismatch.study_rows(data, spec_of(ref, cue))
    assert_sources(swapped, data, ref, cue)
    print("ok a swap of C and R is not the same rows")
    # The two builds are not mirrors of each other in a way that hides a swap:
    # each is checked against the cache above. Also require that the cue arrays differ.
    if np.array_equal(rows[0].cues, swapped[0].cues):
        raise SystemExit("FAIL the two cue worlds produced the same cues")
    print("ok the two cue worlds differ")

    same = spec_of("W0", "W0", seed=11)
    got = mismatch.study_rows(data, same)
    want = mismatch._ORIG_BUILD(data, same)
    assert_same_rows(got, want)
    print("ok R = C matches the runner's own rows")

    saved = tb.build_study
    try:
        mismatch.install_builder()
        if tb.build_study is not mismatch._wrapped_build:
            raise SystemExit("FAIL install_builder did not point the bench at the wrapper")
        wrapped = tb.build_study(data, spec_of(cue, ref, seed=5))
        direct = mismatch.study_rows(data, spec_of(cue, ref, seed=5))
        assert_sources(wrapped, data, cue, ref)
        assert_same_rows(wrapped, direct)
        print("ok the installed builder retargets")
        matched = tb.build_study(data, spec_of("W1", "W1", seed=5))
        assert_same_rows(matched, mismatch._ORIG_BUILD(data, spec_of("W1", "W1", seed=5)))
        print("ok the installed builder with R = C matches the original")
    finally:
        tb.build_study = saved
    if tb.build_study is not mismatch._ORIG_BUILD:
        raise SystemExit("FAIL the bench builder was not restored")
    restored = tb.build_study(data, spec_of(cue, ref, seed=5))
    for row in restored:
        if row.alt_mean is not data["means"][(row.name, cue, "buzz", False)]:
            raise SystemExit("FAIL the restored builder still retargets")
    print("ok the restored builder keeps the cue world on the reference fields")


def test_cells():
    published = {("W0", 7): 0, ("W0", 29): 2000, ("W1", 7): 4000, ("W1", 29): 6000}
    for world, size, base in (
        ("L25a", 7, 300000),
        ("L25a", 29, 302000),
        ("L25b", 7, 304000),
        ("L25b", 29, 306000),
        ("L50a", 7, 308000),
        ("L50a", 29, 310000),
        ("L50b", 7, 312000),
        ("L50b", 29, 314000),
        ("L75a", 7, 316000),
        ("L75a", 29, 318000),
        ("L75b", 7, 320000),
        ("L75b", 29, 322000),
    ):
        published[(world, size)] = base
    for cell in between.new_cells():
        if published[(cell["world"], cell["size"])] != cell["base"]:
            raise SystemExit(f"FAIL literal base is not between.new_cells for {cell['world']} {cell['size']}")
    for key, base in runs.NULL_BASE.items():
        if published[key] != base:
            raise SystemExit(f"FAIL literal base is not runs.NULL_BASE for {key}")
    print("ok published bases")

    expect = []
    for cue in ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "W1"):
        for size in (7, 29):
            expect.append(("clock", cue, "W0", size))
    for cue in ("W0", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b"):
        for size in (7, 29):
            expect.append(("hunt", cue, "W1", size))
    for cue, ref in (
        ("L25a", "L25b"),
        ("L25b", "L25a"),
        ("L50a", "L50b"),
        ("L50b", "L50a"),
        ("L75a", "L75b"),
        ("L75b", "L75a"),
    ):
        for size in (7, 29):
            expect.append(("other", cue, ref, size))
    check("40 cells", len(expect), 40)
    cells = mismatch.new_cells()
    got = [(c["group"], c["world"], c["ref"], c["size"]) for c in cells]
    check("cell order, groups, worlds and sizes", got, expect)
    for cell in cells:
        base = published[(cell["world"], cell["size"])]
        if cell["base"] != base or cell["base"] != mismatch.published_base(cell["world"], cell["size"]):
            raise SystemExit(f"FAIL seed base of {cell['group']} {cell['world']} {cell['size']}")
        if cell["base"] + cell["count"] - 1 != base + N - 1:
            raise SystemExit(f"FAIL seed end of {cell['world']} {cell['size']}")
        if (cell["count"], cell["n_sets"], cell["gap"], cell["cue"], cell["exposure"], cell["how"], cell["share"]) != (
            N,
            runs.SETS,
            None,
            "buzz",
            False,
            None,
            None,
        ):
            raise SystemExit(f"FAIL cell settings {cell}")
    print("ok each seed range is the published cell's")
    # One cue world, three references, one seed range.
    bases = {c["ref"]: c["base"] for c in cells if c["world"] == "L50a" and c["size"] == 29}
    check("three references of L50a at 29 share the published seeds", bases, {"W0": 310000, "W1": 310000, "L50b": 310000})
    matched = [(c["group"], c["world"], c["ref"], c["size"], c["base"]) for c in mismatch.matched_cells()]
    check(
        "check A cells are the four published cells with R = C",
        matched,
        [
            ("matched", "W0", "W0", 7, 0),
            ("matched", "W0", "W0", 29, 2000),
            ("matched", "W1", "W1", 7, 4000),
            ("matched", "W1", "W1", 29, 6000),
        ],
    )


def test_check_c():
    """The deciding count is the nearer side. The plan's count is a different number."""
    runs_pub = published_runs(plan=130, rank=105, zero=80)
    between_pub = published_between(94)
    w0 = {"group": "hunt", "world": "W0", "ref": "W1", "size": 29}

    def plan_of(comp, rf_plan=50):
        if comp in runs.ZERO or comp == "Zt":
            return 80
        return rf_plan if comp == "Rf" else 130

    def rank_of(comp, rf_rank=180, in_rank=105):
        if comp == "Rf":
            return rf_rank
        if comp == "In":
            return in_rank
        if comp in runs.ZERO or comp == "Zt":
            return 0
        return 105

    ok, compared, lines = mismatch.check_c(result_of(w0, plan_of, rank_of), runs_pub, between_pub)
    check("check C passes when the nearer side matches and the plan's count does not", ok, True)
    check("check C allows Rf to differ", any(line.endswith("Rf 180/105 allowed") for line in lines), True)
    check("check C compared the other comparisons", compared, (len(runs.ORDER) - 1) * 2)

    bad = result_of(w0, plan_of, rank_of)
    bad.p["buzz"]["In"]["rank"] = p_list(106)
    ok, _compared, lines = mismatch.check_c(bad, runs_pub, between_pub)
    check("check C fails when one other nearer-side count differs", ok, False)
    check(
        "check C names that comparison",
        [line for line in lines if " In " in line and line.endswith("FAIL")],
        ["CHECK C group=hunt cue=W0 ref=W1 size=29 score=buzz In 106/105 FAIL"],
    )

    def click_rank(comp):
        return rank_of(comp)

    click_bad = result_of(w0, plan_of, click_rank)
    click_bad.p["click"]["Me"]["rank"] = p_list(106)
    ok, _compared, lines = mismatch.check_c(click_bad, runs_pub, between_pub)
    check("check C fails when the click nearer-side count of W0 differs", ok, False)
    check(
        "check C names the click comparison",
        [line for line in lines if line.endswith("FAIL")],
        ["CHECK C group=hunt cue=W0 ref=W1 size=29 score=click Me 106/105 FAIL"],
    )

    lq = {"group": "clock", "world": "L50a", "ref": "W0", "size": 29}

    def lq_plan(comp):
        # Equal to the published deciding count, and different from the rank of In.
        # Reading the plan's count would pass.
        return 94

    def lq_rank(comp, in_rank=94):
        if comp == "Rf":
            return 150
        if comp == "In":
            return in_rank
        return 94

    ok, compared, lines = mismatch.check_c(result_of(lq, lq_plan, lq_rank), runs_pub, between_pub)
    check("check C on an Lq cell passes on the deciding count and allows Rf", ok, True)
    check("check C on an Lq cell is buzz only", compared, len(runs.ORDER) - 1)
    ok, _compared, lines = mismatch.check_c(
        result_of(lq, lq_plan, lambda comp: lq_rank(comp, in_rank=95)), runs_pub, between_pub
    )
    check("check C on an Lq cell fails when the nearer side differs and the plan's count does not", ok, False)
    # A click difference is not a comparison for an Lq cell: the matched file prints buzz only.
    click_ignored = result_of(lq, lq_plan, lq_rank)
    click_ignored.p["click"]["Me"]["rank"] = p_list(1)
    ok, _compared, _lines = mismatch.check_c(click_ignored, runs_pub, between_pub)
    check("check C does not read click for an Lq cell", ok, True)


def _quiet(function):
    with contextlib.redirect_stdout(io.StringIO()):
        return function()


def test_commands():
    """A failing check returns 2, runs no further cell and leaves no result file."""
    runs_body = runs_text(plan=111, rank=90, zero=80)
    between_body = between_text(90)
    parsed_runs, parsed_between = mismatch.load_published(runs_body, between_body)
    check("fixture plan column", parsed_runs[("W0", 29, "buzz", "Rf")]["plan"], 111)
    check("fixture nearer-side column", parsed_runs[("W0", 29, "buzz", "Rf")]["rank"], 90)
    check("fixture ignores a later gap cell", parsed_runs[("W0", 7, "buzz", "Rf")]["rank"], 90)
    check("fixture between deciding count", parsed_between[("L25a", 7, "buzz", "In")], 90)
    check("fixture between stops at the reading", ("L25a", 7, "buzz", "Rf") in parsed_between, True)
    if any(value == 1 for value in parsed_between.values()):
        raise SystemExit("FAIL the reading section replaced a cell")

    def matched_plan(comp):
        if comp in runs.ZERO or comp == "Zt":
            return 80
        return 130

    def matched_rank(comp):
        if comp in runs.ZERO or comp == "Zt":
            return 0
        return 90

    def new_plan(comp):
        # The deciding count, for both columns' readers that pick the plan's count.
        if comp in runs.ZERO or comp == "Zt":
            return 90
        return 90

    def new_rank(comp, in_rank=90, rf_rank=150):
        if comp in runs.ZERO or comp == "Zt":
            return 0
        if comp == "Rf":
            return rf_rank
        if comp == "In":
            return in_rank
        return 90

    repo_result = mismatch.MISMATCH_TXT
    repo_checks = mismatch.CHECKS_TXT

    before = {path: (path.read_bytes() if path.exists() else None) for path in (repo_result, repo_checks)}

    def assert_repo_untouched():
        # The committed outputs must be as they were: not written, not removed.
        changed = [path for path, was in before.items() if (path.read_bytes() if path.exists() else None) != was]
        if changed:
            raise SystemExit(f"FAIL a test changed {changed}")

    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        try:
            calls = []

            def runner(cells, jobs):
                calls.append([(cell["group"], cell["world"], cell["size"]) for cell in cells])
                return [result_of(cell, matched_plan, matched_rank) for cell in cells]

            result = folder / "mismatch.txt"
            checks = folder / "checks.txt"
            result.write_text("OLD\n")
            code = _quiet(
                lambda: mismatch.cmd_full(
                    1,
                    runner=runner,
                    data=score_data(),
                    runs_text=runs_body,
                    between_text=between_body,
                    checks_path=checks,
                    result_path=result,
                )
            )
            check("a failed check A returns 2", code, 2)
            check("a failed check A runs no new cell", calls, [[("matched", "W0", 7), ("matched", "W0", 29), ("matched", "W1", 7), ("matched", "W1", 29)]])
            check("a failed check A leaves no mismatch.txt", result.exists(), False)
            check("a failed check A writes the check", checks.read_text().splitlines()[0], "tag-ref-mismatch checks")
            check("a failed check A says to stop", checks.read_text().splitlines()[-1].startswith("STOP "), True)
            assert_repo_untouched()

            calls.clear()

            def runner_c(cells, jobs):
                calls.append([(cell["group"], cell["world"], cell["size"]) for cell in cells])
                out = []
                for cell in cells:
                    if cell["group"] == "matched":
                        # Both columns match. Rank is 90 and the plan's count is 111.
                        def plan_ok(comp, _cell=cell):
                            if comp in runs.ZERO or comp == "Zt":
                                return 80
                            return 111

                        def rank_ok(comp):
                            if comp in runs.ZERO or comp == "Zt":
                                return 7
                            return 90

                        out.append(result_of(cell, plan_ok, rank_ok))
                    else:
                        # In: the plan's count equals the deciding count and the nearer side does not.
                        out.append(result_of(cell, new_plan, lambda comp: new_rank(comp, in_rank=91)))
                return out

            result.write_text("OLD\n")
            code = _quiet(
                lambda: mismatch.cmd_full(
                    4,
                    runner=runner_c,
                    data=score_data(),
                    runs_text=runs_body,
                    between_text=between_body,
                    checks_path=checks,
                    result_path=result,
                )
            )
            check("a failed check C returns 2", code, 2)
            check(
                "a failed check C does not start a later cell",
                calls,
                [
                    [("matched", "W0", 7), ("matched", "W0", 29), ("matched", "W1", 7), ("matched", "W1", 29)],
                    [("clock", "L25a", 7)],
                ],
            )
            check("a failed check C leaves no mismatch.txt", result.exists(), False)
            text = checks.read_text()
            check("a failed check C names the comparison", "score=buzz In 91/90 FAIL" in text, True)
            check("a failed check C says to stop", "STOP a comparison other than Rf did not match; no result file" in text, True)
            assert_repo_untouched()

            calls.clear()

            def runner_ok(cells, jobs):
                calls.append(len(cells))
                out = []
                for cell in cells:
                    if cell["group"] == "matched":
                        out.append(
                            result_of(
                                cell,
                                lambda comp: 80 if comp in runs.ZERO or comp == "Zt" else 111,
                                lambda comp: 0 if comp in runs.ZERO or comp == "Zt" else 90,
                            )
                        )
                    else:
                        # Rank matches the deciding count. The plan's count does not, so reading
                        # that column fails. Rf's nearer side differs and is allowed to.
                        # W0 and W1 publish 80 for a comparison against zero; an Lq cell publishes 90.
                        world = cell["world"]

                        def plan_new(comp, world=world):
                            if comp in runs.ZERO or comp == "Zt":
                                return 80 if world in ("W0", "W1") else 90
                            return 50

                        def rank_new(comp):
                            if comp in runs.ZERO or comp == "Zt":
                                return 0
                            if comp == "Rf":
                                return 150
                            return 90

                        out.append(result_of(cell, plan_new, rank_new))
                return out

            code = _quiet(
                lambda: mismatch.cmd_full(
                    3,
                    runner=runner_ok,
                    data=score_data(),
                    runs_text=runs_body,
                    between_text=between_body,
                    checks_path=checks,
                    result_path=result,
                )
            )
            check("a passing run returns 0", code, 0)
            check("a passing run scores the matched cells and then each new cell", calls, [4] + [1] * 40)
            body = result.read_text().splitlines()
            check("result header", body[0], "tag-ref-mismatch")
            check("result records check A", body[1], "CHECK A PASS")
            score_lines = [line for line in body if line.startswith("SCORE world=")]
            check("sixteen made-up score lines", len(score_lines), 16)
            check("made-up score line", score_lines[0], "SCORE world=W0 exposure=no n=2 mean=+2.000000 min=+1.000000 max=+3.000000")
            check("second exposure", score_lines[1].startswith("SCORE world=W0 exposure=yes "), True)
            check("first cell banner", "CELL group=clock cue=L25a ref=W0 size=7 " in body[18], True)
            check(
                "headline uses the new Rf count",
                "HEADLINE size=29 group=clock at=50 word=too-generous too-generous=yes" in body,
                True,
            )
            check("a passing run writes the checks", "CHECK C " in checks.read_text() and "PASS" in checks.read_text(), True)
            result.unlink()
            checks.unlink()
            assert_repo_untouched()

            smoke_calls = []

            def runner_smoke(cells, jobs):
                smoke_calls.append((len(cells), cells[0]["count"], jobs))
                return [result_of(cell, new_plan, new_rank) for cell in cells]

            code = _quiet(lambda: mismatch.cmd_smoke(10, folder, 2, runner=runner_smoke))
            check("smoke returns 0", code, 0)
            check("smoke trims every cell", smoke_calls, [(44, 10, 2)])
            smoke = (folder / "smoke.txt").read_text()
            check("smoke is not a score line", "SCORE world=" in smoke, False)
            check("smoke names the first matched seeds", "seeds=0-9" in smoke, True)
            check("smoke names the first new seeds", "seeds=300000-300009" in smoke, True)
            check("smoke writes no result file", result.exists(), False)
            (folder / "smoke.txt").unlink()
            assert_repo_untouched()
        finally:
            # Put back what a failing test may have changed. Nothing is removed that was there before.
            for path, was in before.items():
                now = path.read_bytes() if path.exists() else None
                if now != was:
                    if was is None:
                        path.unlink()
                    else:
                        path.write_bytes(was)


def test_execute_swaps_the_reference():
    """The real run path: every study spec carries the reference world, and the builder is this file's."""
    cells = mismatch._trimmed(mismatch.new_cells(), 3)
    for cell in cells:
        specs = mismatch.specs_of(cell)
        if [spec["ref"] for spec in specs] != [cell["ref"]] * 3 or [spec["world"] for spec in specs] != [cell["world"]] * 3:
            raise SystemExit(f"FAIL specs_of lost the worlds of {cell['group']} {cell['world']}")
        if [spec["seed"] for spec in specs] != [cell["base"] + i for i in range(3)]:
            raise SystemExit(f"FAIL specs_of seeds of {cell['group']} {cell['world']}")
    check("every new cell has a reference other than its cue world", all(cell["ref"] != cell["world"] for cell in cells), True)

    seen = {}
    real_list, real_accumulate, real_build = runs.run_list, runs._accumulate, tb.build_study
    try:
        tb.build_study = real_build if real_build is not mismatch._wrapped_build else mismatch._ORIG_BUILD

        def run_list(specs, jobs):
            seen["builder"] = tb.build_study
            seen["specs"] = specs
            seen["jobs"] = jobs
            return ["payloads"]

        def accumulate(got_cells, payloads):
            seen["cells"] = got_cells
            return payloads

        runs.run_list, runs._accumulate = run_list, accumulate
        out = mismatch.execute(cells[:2], 5)
    finally:
        runs.run_list, runs._accumulate, tb.build_study = real_list, real_accumulate, real_build
    check("execute installs this file's builder before a study runs", seen["builder"] is mismatch._wrapped_build, True)
    check("execute hands on the reference of every study", [spec["ref"] for spec in seen["specs"]], [cells[0]["ref"]] * 3 + [cells[1]["ref"]] * 3)
    check("execute keeps the cells, the jobs and the result", (seen["cells"], seen["jobs"], out), (cells[:2], 5, ["payloads"]))


def test_reading_and_words():
    check("80 of 2000", mismatch.word_of(80, 2000), "too-strict")
    check("81 of 2000", mismatch.word_of(81, 2000), "holds")
    check("119 of 2000", mismatch.word_of(119, 2000), "holds")
    check("120 of 2000", mismatch.word_of(120, 2000), "too-generous")
    check("either draw too generous", mismatch.level_word(["too-generous", "holds"]), ("too-generous", True))
    check("both draws too generous", mismatch.level_word(["too-generous", "too-generous"]), ("too-generous", False))
    check("words differ and neither is too generous", mismatch.level_word(["holds", "too-strict"]), ("disagree", True))
    check("same word", mismatch.level_word(["holds", "holds"]), ("holds", False))
    check("first of this group's levels", mismatch.first_too_generous((25, 50, 75, 100), ["holds", "too-generous", "holds", "holds"]), "50")
    check("flat series does not rise", mismatch.move_of("clock", {25: 5, 50: 5, 75: 5, 100: 5}), "does-not-rise")
    check("clock rises with the level", mismatch.move_of("clock", {25: 1, 50: 2, 75: 3, 100: 4}), "rise")
    # Distance from W1 grows as the level falls. The values rise along that order.
    check("hunt rises with the distance from W1", mismatch.move_of("hunt", {75: 1, 50: 2, 25: 3, 0: 4}), "rise")
    check("other locks have no level distance", mismatch.move_of("other", {25: 1, 50: 9, 75: 3}), "same-level")

    runs_pub = published_runs(plan=106, rank=105, zero=80)
    between_pub = published_between(94)
    overrides = {
        ("clock", "L50a", 29): 130,
        ("clock", "L50b", 29): 100,
        ("clock", "L75a", 29): 90,
        ("clock", "L75b", 29): 70,
        ("hunt", "W0", 29): 81,
        ("other", "L50a", 29): 120,
        ("other", "L50b", 29): 100,
    }
    results = []
    for cell in mismatch.new_cells():
        k = overrides.get((cell["group"], cell["world"], cell["size"]), 100)

        def plan_of(comp, _k=k):
            return 50

        def rank_of(comp, _k=k):
            return _k if comp == "Rf" else 100

        results.append(result_of(cell, plan_of, rank_of))
    lines = mismatch.format_reading(results, runs_pub, between_pub)
    check(
        "one generous draw makes the level too generous",
        "LEVEL 50 word=too-generous the draws disagree matched=holds L50a 130/2000 too-generous L50b 100/2000 holds | matched L50a 94/2000 holds L50b 94/2000 holds" in lines,
        True,
    )
    check(
        "holds against too strict is disagree",
        "LEVEL 75 word=disagree the draws disagree matched=holds L75a 90/2000 holds L75b 70/2000 too-strict | matched L75a 94/2000 holds L75b 94/2000 holds" in lines,
        True,
    )
    check(
        "the matched side of W0 is the nearer-side count",
        "LEVEL 0 word=holds matched=holds W0 81/2000 holds | matched W0 105/2000 holds" in lines,
        True,
    )
    if any("106/2000" in line for line in lines):
        raise SystemExit("FAIL the reading used the plan's count")
    print("ok the reading does not use the plan's count")
    check(
        "other locks: either draw too generous",
        "LEVEL 50 word=too-generous the draws disagree matched=holds L50a 120/2000 too-generous L50b 100/2000 holds | matched L50a 94/2000 holds L50b 94/2000 holds" in lines,
        True,
    )
    check("first clock level", "FIRST group=clock size=29 50" in lines, True)
    check("hunt did not turn too generous", "FIRST group=hunt size=29 none" in lines, True)
    check("other locks turn at 50", "FIRST group=other size=29 50" in lines, True)
    check("clock move", "MOVE group=clock size=29 does-not-rise" in lines, True)
    check("hunt move follows the distance from W1", "MOVE group=hunt size=29 fall" in lines, True)
    check("other move", "MOVE group=other size=29 same-level" in lines, True)
    check("headline at 50", "HEADLINE size=29 group=clock at=50 word=too-generous too-generous=yes" in lines, True)
    check("headline at 75 is not too generous", "HEADLINE size=29 group=clock at=75 word=disagree too-generous=no" in lines, True)
    check("no size 7 headline", any(line.startswith("HEADLINE size=7") for line in lines), False)


def test_published_files():
    """The published files only. No study is run."""
    runs_pub = between.parse_published(mismatch.RUNS_TXT.read_text())
    rec = runs_pub[("W0", 29, "buzz", "Rf")]
    check("W0 size 29 Rf plan count", rec["plan"], 106)
    check("W0 size 29 Rf nearer-side count", rec["rank"], 105)
    check("the deciding count is the nearer side", between.deciding_count(rec), 105)
    rec7 = runs_pub[("W0", 7, "buzz", "Rf")]
    check("W0 size 7 Rf plan count", rec7["plan"], 105)
    check("W0 size 7 Rf nearer-side count", rec7["rank"], 109)
    check("a gap cell does not replace W0 size 7", rec7["rank"] != 98, True)
    check("W1 has no click block in the deciding table", ("W1", 29, "click", "Rf") in runs_pub, False)
    between_pub = mismatch.parse_between_deciding(mismatch.BETWEEN_TXT.read_text())
    check("L50a size 29 Rf", between_pub[("L50a", 29, "buzz", "Rf")], 94)
    check("L50a size 29 Zb", between_pub[("L50a", 29, "buzz", "Zb")], 171)
    check("the reading section did not replace L50a", between_pub[("L50a", 29, "buzz", "Rf")] != 1, True)


def test_score_shape():
    """Made-up listener means. This is not a SCORE line of the extract."""
    check("a stranger with no cue is left out", mismatch.listener_mean(np.array([np.nan, 4.0, np.nan])), 4.0)
    check("a listener with no cue is left out", mismatch.listener_mean(np.array([np.nan, np.nan])), None)
    lines = mismatch.format_scores(score_data())
    check("eight worlds and both exposures", len(lines), 16)
    check(
        "mean of the listeners that remain",
        lines[0],
        "SCORE world=W0 exposure=no n=2 mean=+2.000000 min=+1.000000 max=+3.000000",
    )
    check("exposure yes is the second line", lines[1].split()[2], "exposure=yes")
    check("last world", lines[-1].startswith("SCORE world=W1 exposure=yes "), True)


def test_argv():
    seen = {}
    saved_smoke = mismatch.cmd_smoke
    saved_full = mismatch.cmd_full

    def fake_smoke(n, directory, jobs, runner=None):
        seen["smoke"] = (n, directory, jobs, runner)
        return 0

    def fake_full(jobs, runner=None, data=None, runs_text=None, between_text=None, checks_path=None, result_path=None):
        seen["full"] = (jobs, runner, data)
        return 7

    try:
        mismatch.cmd_smoke = fake_smoke
        mismatch.cmd_full = fake_full
        code = mismatch.main(["--smoke", "10", "made-up-dir", "--jobs", "4"])
        check("smoke argv", (code, seen["smoke"][:3]), (0, (10, "made-up-dir", 4)))
        code = mismatch.main(["--jobs", "2"])
        check("full argv does not build data itself", (code, seen["full"]), (7, (2, None, None)))
    finally:
        mismatch.cmd_smoke = saved_smoke
        mismatch.cmd_full = saved_full


def main():
    test_rows()
    test_cells()
    test_check_c()
    test_commands()
    test_execute_swaps_the_reference()
    test_reading_and_words()
    test_published_files()
    test_score_shape()
    test_argv()
    print("all ok")


if __name__ == "__main__":
    main()
