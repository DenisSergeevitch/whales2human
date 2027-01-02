"""Tests of power.py on made-up records. The extract is not read and no cell is counted.

    python3 -I experiments/tag-ref-power/test_power.py

Each test calls the functions the run uses and names the defect it fails on.
"""

import contextlib
import io
import os
import sys
import tempfile
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parent))

import power  # noqa: E402
import numpy as np  # noqa: E402

tb = power.tb
runs = power.runs
between = power.between
mismatch = power.mismatch

WORLDS = ("W0", "L50a", "W1")


def check(name, got, want):
    if got != want:
        raise SystemExit(f"FAIL {name}: got {got!r}, want {want!r}")
    print(f"ok {name}")


def quiet(function):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return function()


def must_raise(name, function, kinds):
    try:
        function()
    except kinds:
        print(f"ok {name}")
        return
    raise SystemExit(f"FAIL {name}: nothing was raised")


@contextlib.contextmanager
def fake_bench(data):
    """The bench's own functions on made-up data. Everything replaced is put back."""
    saved = (tb.DATA, tb.band_p, tb.build_study, runs.one_study, runs.score_study)
    tb.DATA = data
    runs.install_band()
    try:
        yield
    finally:
        tb.DATA, tb.band_p, tb.build_study, runs.one_study, runs.score_study = saved


def made_up_data():
    """Three listeners, five strangers. Each world has its own cue lists. Not the extract."""
    rng = np.random.default_rng(5)
    data = {"encounters": [], "pool": {}, "tags": {}, "prefix": {}, "cache": {}, "means": {}}
    strangers = ["S1", "S2", "S3", "S4", "S5"]
    for i, name in enumerate(("A", "B", "C")):
        buzz = (rng.random(6000) < 0.03).astype(float)
        click = (rng.random(6000) < 0.5).astype(float)
        data["tags"][name] = tb.Tag(name, 0, buzz, click, [(300.0, 2500.0), (3200.0, 5600.0)], float(i))
        data["encounters"].append((float(i), name, (name,)))
        data["pool"][name] = strangers
        for world in WORLDS:
            lists = [np.sort(rng.integers(200, 5800, size=25)).astype(np.int32) for _ in strangers]
            for other, cues in zip(strangers, lists):
                data["cache"][(name, other, world, "buzz", False)] = cues
            tag = data["tags"][name]
            data["means"][(name, world, "buzz", False)] = {
                "buzz": tb.alt_means_of(tag.buzz, lists),
                "click": tb.alt_means_of(tag.click, lists),
            }
    return data


def spec_of(cue, refs, seed):
    # One cue in five: at one in two most made-up studies sit at the smallest p there is,
    # and a wrong reference would give the same number.
    group = dict(power.make_group(cue, 0.2, 7, refs), base=seed, count=1)
    return power.specs_of(group)[0]


def nearer_side_by_hand(data, rows, seed, ref, planted=True):
    """Rf from the plan's text: branch 13, 200 draws for each encounter, the nearer side."""
    rng = np.random.Generator(np.random.PCG64((seed * 1000003 + 13 * 9176) % 2**32))
    columns = []
    for row in rows:
        arr = row.buzz if planted else data["tags"][row.name].buzz
        pool = data["pool"][row.name]
        scores = np.array([arr[data["cache"][(row.name, other, ref, "buzz", False)]].mean() for other in pool])
        columns.append(scores[rng.integers(0, len(pool), size=200)])
    sets = np.vstack(columns).mean(axis=0)
    observed = float(np.mean([row.buzz[row.cues].mean() for row in rows]))
    low = int(np.sum(sets <= observed + 1e-12))
    high = int(np.sum(sets >= observed - 1e-12))
    return min(1.0, 2 * (min(low, high) + 1) / 201)


def test_where_the_reference_enters():
    data = made_up_data()
    cue, refs = "L50a", ("L50a", "W1", "W0")
    with fake_bench(data):
        spec = spec_of(cue, refs, 41)
        rows = power.build_once(data, spec)
        records = [(row.buzz, row.click, row.cues) for row in rows]
        check("the record is planted", any(not np.array_equal(r.buzz, data["tags"][r.name].buzz) for r in rows), True)
        for ref in refs:
            power.point_at(rows, data, spec, ref)
            for row in rows:
                for other, got in zip(data["pool"][row.name], row.alt_cues, strict=True):
                    if got is not data["cache"][(row.name, other, ref, "buzz", False)]:
                        raise SystemExit(f"FAIL reference list of {row.name} {other} is not {ref}")
                if row.alt_mean is not None:
                    raise SystemExit("FAIL means made before the plant are on a planted row")
                if not np.array_equal(row.cues, data["cache"][(row.name, row.stranger, cue, "buzz", False)]):
                    raise SystemExit("FAIL the cues left the cue world")
            same = all(a is row.buzz and b is row.click and c is row.cues for (a, b, c), row in zip(records, rows))
            check(f"reference {ref}: its lists, no old means, the same record and cues", same, True)
        must_raise("a planted record cannot be written", lambda: rows[0].buzz.__setitem__(0, 9.0), ValueError)
        mismatch.retarget(rows, data, spec, "W1")
        must_raise("means made before the plant are refused", lambda: power.point_at(rows, data, spec, "W1"), RuntimeError)

        matched = power.point_at(power.build_once(data, spec), data, spec, cue)
        bench = tb.build_study(data, spec)
        same = all(
            np.array_equal(a.buzz, b.buzz) and np.array_equal(a.cues, b.cues) and a.stranger == b.stranger
            and all(x is y for x, y in zip(a.alt_cues, b.alt_cues, strict=True))
            for a, b in zip(matched, bench, strict=True)
        )
        check("the matched reference is the bench's own row", same, True)


def test_scores_by_hand():
    """A swap of the two worlds, or means made before the plant, give other p values."""
    data = made_up_data()
    cue, refs = "L50a", ("L50a", "W1", "W0")
    swapped = unplanted = 0
    with fake_bench(data):
        for seed in range(40, 60):
            spec = spec_of(cue, refs, seed)
            payload = power.one_study(spec)
            rows = power.build_once(data, spec)
            for ref in refs:
                want = nearer_side_by_hand(data, rows, seed, ref)
                if abs(payload["rank"][ref] - want) > 1e-12:
                    raise SystemExit(f"FAIL p of seed {seed} ref {ref}: {payload['rank'][ref]} {want}")
                unplanted += abs(want - nearer_side_by_hand(data, rows, seed, ref, planted=False)) > 1e-12
            turned = power.one_study(spec_of("W1", ("W1", cue), seed))
            swapped += abs(turned["rank"][cue] - payload["rank"]["W1"]) > 1e-12
            if payload["differs"] or payload["looked"] != 2 * 2 * 14:
                raise SystemExit(f"FAIL something but Rf changed: {payload['differs']} {payload['looked']}")
    print("ok each p is the plan's Rf on the planted record, 20 studies by 3 references")
    print(f"ok of 20 and of 60 made-up p values, a swap moves {swapped} and a reference before the plant {unplanted}")
    check("a swap of cue and reference world would be seen", swapped > 5, True)
    check("a reference scored before the plant would be seen", unplanted > 5, True)


def test_one_build_and_check_b():
    data = made_up_data()
    with fake_bench(data):
        calls = []
        build = tb.build_study
        tb.build_study = lambda *args: calls.append(1) or build(*args)
        power.one_study(spec_of("L50a", ("L50a", "W1", "W0"), 41))
        tb.build_study = build
        check("a study is built and planted once for three references", len(calls), 1)

        group = dict(power.make_group("L50a", 0.5, 7, ("L50a", "W1", "W0")), base=40, count=6)
        good = quiet(lambda: power.run_group(group, 1))
        check("check B passes on real scorings", power.check_b(group, good)[0], True)
        check("any number of processes gives the same studies", quiet(lambda: power.run_group(group, 3)) == good, True)
        check("the study function of T-5632 is put back", runs.one_study is not power.one_study, True)
        check("check B fails when a study is missing", power.check_b(group, good[:-1])[0], False)

        score = runs.score_study
        for where, comp, field in (("buzz", "In", "rank"), ("click", "Zb", "plan"), ("buzz", "Rf", "mean")):
            turn = []

            def moved(rows, seed, n_sets, where=where, comp=comp, field=field, turn=turn):
                out = score(rows, seed, n_sets)
                turn.append(1)
                if len(turn) == 2:
                    out[where][comp][field] += 0.25
                return out

            runs.score_study = moved
            bad = [power.one_study(power.specs_of(group)[0])] + good[1:]
            runs.score_study = score
            ok, line = power.check_b(group, bad)
            check(f"check B fails when {where} {comp} {field} moves", (ok, line.endswith(f"seed=40 W1:{where}:{comp}")), (False, True))


def test_cells_and_seeds():
    groups = power.groups()
    check("24 groups and 64 cells", (len(groups), sum(len(g["refs"]) for g in groups)), (24, 64))
    check("references of W0, L50b and W1", [power.refs_of(c) for c in ("W0", "L50b", "W1")], [("W0", "W1"), ("L50b", "W1", "W0"), ("W1", "W0")])
    check("roles", [power.role_of("W0", "W0"), power.role_of("W1", "W1"), power.role_of("L75a", "W1"), power.role_of("L75a", "W0")],
          ["matched+clock", "matched+hunt-number", "hunt-number", "clock"])
    bases = {(g["world"], g["share"], g["size"]): g["base"] for g in groups}
    want = {
        ("W0", 0.2, 7): 100000, ("W0", 0.2, 29): 102000, ("W0", 0.5, 7): 108000, ("W0", 0.5, 29): 110000,
        ("L50a", 0.2, 7): 764000, ("L50a", 0.2, 29): 765000, ("L50a", 0.5, 7): 766000, ("L50a", 0.5, 29): 767000,
        ("L50b", 0.2, 7): 768000, ("L50b", 0.2, 29): 769000, ("L50b", 0.5, 7): 770000, ("L50b", 0.5, 29): 771000,
        ("L75a", 0.2, 7): 772000, ("L75a", 0.2, 29): 773000, ("L75a", 0.5, 7): 774000, ("L75a", 0.5, 29): 775000,
        ("L75b", 0.2, 7): 776000, ("L75b", 0.2, 29): 777000, ("L75b", 0.5, 7): 778000, ("L75b", 0.5, 29): 779000,
        ("W1", 0.2, 7): 104000, ("W1", 0.2, 29): 106000, ("W1", 0.5, 7): 112000, ("W1", 0.5, 29): 114000,
    }
    check("the plan's seed table, in the plan's order", list(bases.items()), list(want.items()))
    used = between.OCCUPIED + ((200000, 215999), (220000, 255999), (300000, 323999), (700000, 701999), (4000000, 4104999))
    new = [(g["base"], g["base"] + g["count"] - 1) for g in groups if g["world"] in power.NEW_WORLDS]
    check("no new seed is an earlier seed", any(between.ranges_overlap(a, b) for a in new for b in used), False)
    spans = sorted((g["base"], g["base"] + g["count"] - 1) for g in groups)
    check("no two groups share a seed", any(a[1] >= b[0] for a, b in zip(spans, spans[1:])), False)
    settings = {(g["how"], g["gap"], g["cue"], g["exposure"], g["count"], g["n_sets"]) for g in groups}
    check("silence, no gap, buzz, full tag, 1,000 studies, 200 sets", settings, {("silence", None, "buzz", False, 1000, 200)})
    published = power.published_groups()
    check("check A runs the matched reference only", [g["refs"] for g in published], [(g["world"],) for g in published])
    # The plan's eight published counts, written out here and not read from the program.
    plan_counts = {
        ("W0", 0.2, 7): 384, ("W0", 0.2, 29): 944, ("W1", 0.2, 7): 683, ("W1", 0.2, 29): 1000,
        ("W0", 0.5, 7): 839, ("W0", 0.5, 29): 1000, ("W1", 0.5, 7): 994, ("W1", 0.5, 29): 1000,
    }
    check("the program holds the plan's eight published counts", power.PUBLISHED, plan_counts)
    check("check A runs the eight published cells", [(g["world"], g["share"], g["size"]) for g in published], list(plan_counts))


def payloads_of(group, counts, plan_counts=None):
    """Made-up payloads. The nearer-side count and the other count are given apart."""
    looked = 2 * 14 * (len(group["refs"]) - 1)
    out = []
    for i in range(group["count"]):
        rank = {ref: 0.01 if i < counts[ref] else 0.9 for ref in group["refs"]}
        plan = {ref: 0.01 if i < (plan_counts or {}).get(ref, 500) else 0.9 for ref in group["refs"]}
        out.append({"seed": group["base"] + i, "plan": plan, "rank": rank, "mean": -0.1, "differs": [], "looked": looked})
    return out


def test_check_a():
    group = power.published_groups()[0]
    check("check A reads the nearer side", power.check_a(group, payloads_of(group, {"W0": 384}, {"W0": 399}))[0], True)
    ok, line = power.check_a(group, payloads_of(group, {"W0": 383}, {"W0": 384}))
    check("check A does not read the other count", (ok, line), (False, "CHECK A cue=W0 share=0.2 size=7 Rf 383/384 FAIL"))


def test_nulls_and_words():
    nulls = power.load_nulls()
    want = {
        ("W0", "W0"): (109, 105), ("W0", "W1"): (113, 93),
        ("L50a", "L50a"): (93, 94), ("L50a", "W1"): (87, 85), ("L50a", "W0"): (110, 125),
        ("L50b", "L50b"): (109, 103), ("L50b", "W1"): (97, 93), ("L50b", "W0"): (124, 104),
        ("L75a", "L75a"): (86, 102), ("L75a", "W1"): (100, 110), ("L75a", "W0"): (129, 136),
        ("L75b", "L75b"): (85, 96), ("L75b", "W1"): (83, 87), ("L75b", "W0"): (101, 101),
        ("W1", "W1"): (83, 90), ("W1", "W0"): (144, 117),
    }
    flat = {(c, r, size): k for (c, r), pair in want.items() for size, k in zip((7, 29), pair)}
    check("the plan's null table is the published files", nulls, flat)
    check("119 is power, 120 is not", [power.power_mark(k) for k in (80, 119, 120)], ["power", "power", "null too generous: not power"])
    must_raise("a missing null count stops the program", lambda: power.load_nulls(mismatch_text="READ group=clock size=29\n"), SystemExit)
    check("6 against 0 is told apart, 5 against 0 is not", [power.pair_word(6, 0), power.pair_word(5, 0)], [("more", 2 / 64), ("not-told-apart", 2 / 32)])
    check("the other way is fewer", power.pair_word(0, 6), ("fewer", 2 / 64))
    check("no split", power.pair_word(0, 0), ("not-told-apart", 1.0))


def test_reading():
    nulls = power.load_nulls()
    group = power.make_group("L75a", 0.2, 7, power.refs_of("L75a"))
    payloads = payloads_of(group, {"L75a": 600, "W1": 570, "W0": 610})
    # One study found under the hunt-number reference only, so the split is not one-sided.
    payloads[999]["rank"]["W1"] = 0.01
    lines = power.format_group(group, payloads, nulls)
    check("group line", lines[0], "GROUP cue=L75a share=0.2 size=7 how=silence gap=none studies=1000 sets=200 seeds=772000-772999 mean=-0.100000")
    check("matched line", lines[1].endswith("ref=L75a role=matched found=600/1000 60.0% Wilson 56.93-62.99 null=86/2000 holds [power]"), True)
    check("a reference with a generous null is not power", lines[3].endswith("null=129/2000 too-generous [null too generous: not power]"), True)
    check("found under the reference only is more, the reverse is fewer",
          lines[4].startswith("PAIR cue=L75a share=0.2 size=7 ref=W1 role=hunt-number found=571 matched=600 of=1000 diff=-29 both=570 more=1 fewer=30 p="), True)
    check("the word and the strict mark", lines[4].endswith(" fewer marked-at-.05/40 [power]"), True)
    check("the clock pair", ("diff=+10 both=600 more=10 fewer=0" in lines[5], " more [null" in lines[5]), (True, True))

    done = []
    for g in power.groups():
        counts = {ref: 500 for ref in g["refs"]}
        if g["world"] in ("L50a", "L75a", "L75b") and (g["share"], g["size"]) == (0.2, 7):
            counts["W1"] = 450
        if (g["share"], g["size"]) != (0.2, 7):
            counts["W1"] = 900
        done.append((g, payloads_of(g, counts)))
    lines = power.format_headline(done, nulls)
    check("the headline is four worlds by two references at size 7, share 0.2",
          [line.split(" role=")[0] for line in lines[:8]],
          [f"HEADLINE cue={c} share=0.2 size=7 ref={r}" for c in power.NEW_WORLDS for r in ("W1", "W0")])
    check("a level needs the same word in both draws", lines[8:10],
          ["LEVEL 50 ref=W1 a=fewer b=not-told-apart: the draws disagree", "LEVEL 75 ref=W1 a=fewer b=fewer: fewer"])


def test_full_command_stops():
    """A failed check: an error, no later group, no result file, not even an older one."""
    nulls = power.load_nulls()
    before = [path.read_bytes() if path.exists() else None for path in (power.CHECKS_TXT, power.POWER_TXT)]

    def runner_of(calls, wrong=None):
        def runner(group, jobs):
            key = (group["world"], group["share"], group["size"])
            calls.append((key, group["refs"]))
            k = power.PUBLISHED.get(key, 500)
            counts, plan = {ref: k for ref in group["refs"]}, {ref: 7 for ref in group["refs"]}
            if wrong == "A" and len(calls) == 3:
                # The other count is the published number. The nearer side is not.
                counts, plan = {ref: k - 1 for ref in group["refs"]}, {ref: k for ref in group["refs"]}
            payloads = payloads_of(group, counts, plan)
            if wrong == "B" and len(calls) == 10:
                payloads[3]["differs"] = ["W1:buzz:In"]
            return payloads
        return runner

    with tempfile.TemporaryDirectory() as folder:
        checks, result = Path(folder) / "checks.txt", Path(folder) / "power.txt"

        def full(calls, wrong=None, jobs=1):
            return quiet(lambda: power.cmd_full(jobs, runner_of(calls, wrong), nulls, checks, result))

        for wrong, n_calls in (("A", 3), ("B", 10)):
            result.write_text("OLD\n")
            calls = []
            check(f"a failed check {wrong} returns an error", full(calls, wrong), 2)
            check(f"a failed check {wrong} runs no later group", len(calls), n_calls)
            check(f"a failed check {wrong} leaves no result file", result.exists(), False)
            tail = checks.read_text().splitlines()[-2:]
            check(f"a failed check {wrong} is written", (tail[0].startswith(f"CHECK {wrong} "), "FAIL" in tail[0], tail[1][:5]), (True, True, "STOP "))

        result.write_text("OLD\n")

        def broken(group, jobs):
            raise RuntimeError("made-up crash")

        must_raise("a crash is not swallowed", lambda: quiet(lambda: power.cmd_full(1, broken, nulls, checks, result)), RuntimeError)
        check("a crash leaves no older result", result.exists(), False)

        calls = []
        check("a passing run returns 0", full(calls), 0)
        check("a passing run is the eight published groups, then the 24", [refs for _key, refs in calls],
              [g["refs"] for g in power.published_groups() + power.groups()])
        body = result.read_text()
        check("a passing run prints 64 cells and 40 pairs", (body.count("\nCELL "), body.count("\nPAIR ")), (64, 40))
        first = (checks.read_bytes(), result.read_bytes())
        full([], jobs=5)
        check("the files do not name the number of processes", (checks.read_bytes(), result.read_bytes()), first)

        smoke = Path(folder) / "smoke"
        seen = []

        def short(group, jobs):
            seen.append((group["base"], group["count"]))
            return payloads_of(group, {ref: 1 for ref in group["refs"]})

        check("smoke returns 0", quiet(lambda: power.cmd_smoke(10, smoke, 2, short)), 0)
        check("smoke runs the first studies of every group", seen, [(g["base"], 10) for g in power.groups()])
        check("smoke writes only its own files", sorted(p.name for p in smoke.iterdir()), ["smoke.txt", "time.txt"])
        check("smoke has every cell", (smoke / "smoke.txt").read_text().count("\nSMOKE "), 64)
    check("no test changed the outputs in the task folder", [path.read_bytes() if path.exists() else None for path in (power.CHECKS_TXT, power.POWER_TXT)], before)


def test_arguments():
    saved = power.cmd_full, power.cmd_smoke
    seen = []
    power.cmd_full = lambda *args: seen.append(("full",) + args) or 0
    power.cmd_smoke = lambda *args: seen.append(("smoke",) + args) or 0
    try:
        power.main(["--smoke", "10", "made-up", "--jobs", "4"])
        power.main(["--jobs", "3"])
        for argv in ([], ["--smoke", "10"], ["--jobs", "0"], ["--jobs"], ["full"]):
            must_raise(f"refused: {argv}", lambda argv=argv: power.main(argv), SystemExit)
    finally:
        power.cmd_full, power.cmd_smoke = saved
    check("the two commands", seen, [("smoke", 10, "made-up", 4), ("full", 3)])


def main():
    test_where_the_reference_enters()
    test_scores_by_hand()
    test_one_build_and_check_b()
    test_cells_and_seeds()
    test_check_a()
    test_nulls_and_words()
    test_reading()
    test_full_command_stops()
    test_arguments()
    print("all ok")


if __name__ == "__main__":
    main()
