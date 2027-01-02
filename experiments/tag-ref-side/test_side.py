"""Tests of side.py on made-up records and numbers. The extract is not read and no cell is counted.

    python3 -I experiments/tag-ref-side/test_side.py

Each test calls the functions the run uses and names the defect it fails on. The made-up
bench is that of experiments/tag-ref-power/test_power.py.
"""

import contextlib
import copy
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

import side  # noqa: E402
import numpy as np  # noqa: E402
import test_roc  # noqa: E402
from test_power import check, fake_bench, made_up_data, must_raise, quiet  # noqa: E402

roc = side.roc
power = side.power
runs = side.runs
tb = side.tb

REFS = ("L50a", "W1", "W0")
OUTPUTS = (side.CHECKS_TXT, side.SIDE_TXT, side.SIDES_TXT)


def made_up_group(share, base, count):
    if share is None:
        return dict(test_roc.group_of(roc.null_groups(), "L50a", None, 7), base=base, count=count)
    return dict(power.make_group("L50a", share, 7, REFS), base=base, count=count)


# ---------------------------------------------------------------- what is kept


def counts_by_hand(data, spec, ref):
    """low and high from the plan's text, one chance set at a time."""
    rows = tb.build_study(data, spec)
    rng = np.random.Generator(np.random.PCG64((spec["seed"] * 1000003 + 13 * 9176) % 2**32))
    picks = [rng.integers(0, len(data["pool"][row.name]), size=200) for row in rows]
    observed = np.mean([row.buzz[row.cues].mean() for row in rows])
    low = high = 0
    for s in range(200):
        scores = []
        for row, pick in zip(rows, picks):
            other = data["pool"][row.name][pick[s]]
            scores.append(row.buzz[data["cache"][(row.name, other, ref, "buzz", False)]].mean())
        low += np.mean(scores) <= observed + 1e-12
        high += np.mean(scores) >= observed - 1e-12
    return int(low), int(high)


def test_kept_counts():
    """low and high swapped, the counts of another comparison, or those of another reference."""
    data = made_up_data()
    before = runs.rank_p, runs.score_study, runs.one_study, tb.band_p
    lopsided = other_ref = 0
    with fake_bench(data):
        inside = runs.rank_p, runs.score_study, runs.one_study, tb.band_p
        for share in (None, 0.2):
            group = made_up_group(share, 40, 8)
            one = quiet(lambda group=group: side.run_group(group, 1))
            for payload, spec in zip(one, power.specs_of(group), strict=True):
                want = {ref: counts_by_hand(data, spec, ref) for ref in REFS}
                if payload["sides"] != want:
                    raise SystemExit(f"FAIL counts of seed {spec['seed']}: {payload['sides']} {want}")
                lopsided += sum(low != high for low, high in want.values())
                other_ref += want["W1"] != want["W0"]
            name = side.kind_of(group)
            print(f"ok {name}: low and high of 8 studies under 3 references, counted by hand")
            check(f"{name}: any number of processes gives the same counts", quiet(lambda group=group: side.run_group(group, 3)) == one, True)
            check(f"{name}: T-5754's own run gives the same payloads apart from the counts",
                  quiet(lambda group=group: roc.run_group(group, 1)), [{k: v for k, v in p.items() if k != "sides"} for p in one])
            check(f"{name}: what was replaced is put back", (runs.rank_p, runs.score_study, runs.one_study, tb.band_p), inside)
        check("a swap of low and high, or of two references, would be seen", (lopsided > 30, other_ref > 10), (True, True))
        must_raise("a study outside the recording is refused", lambda: side.side_study(power.specs_of(made_up_group(None, 40, 1))[0]), (AttributeError, ValueError, TypeError))
    check("the bench is put back", (runs.rank_p, runs.score_study, runs.one_study, tb.band_p), before)


def test_which_call():
    """The counts of a neighbouring band, when Mp makes no call."""
    calls = [(0.1 * n, n, 200 - n) for n in range(1, 21)]
    scored = {"buzz": {"Mp": {"entered": 12}, "Rf": {"rank": 0.1 * 10}}}
    check("Rf is the tenth call", side.rf_counts(scored, calls), (10, 190))
    scored = {"buzz": {"Mp": {"entered": 0}, "Rf": {"rank": 0.1 * 9}}}
    check("and the ninth without a cue for Mp", side.rf_counts(scored, calls), (9, 191))
    scored["buzz"]["Mp"]["entered"] = 1
    must_raise("another call is refused", lambda: side.rf_counts(scored, calls), RuntimeError)
    must_raise("counts that do not give the p are refused", lambda: side._hold(roc.p_of(4), 4, 196, "made-up"), RuntimeError)


def test_counts_and_sides():
    """A tie or a missing set counted once, and a side turned round."""
    sets = np.array([-3.0] * 4 + [0.0] * 6 + [np.nan] * 2 + [5.0] * 188)
    check("ties and missing sets count in both", side.counts_of(0.0, sets), (12, 196))
    check("an observed score under all sets but the missing ones", side.counts_of(-9.0, sets), (2, 200))
    check("no observed score: every set in both", [side.counts_of(x, sets) for x in (None, float("nan"))], [(200, 200)] * 2)
    for observed in (0.0, -9.0, 9.0, 4.0, None):
        side._hold(runs.rank_p(observed, sets), *side.counts_of(observed, sets), "made-up")
    print("ok the counts give the p of rank_p")
    counts = np.array([(0, 200), (4, 196), (5, 195), (196, 4), (200, 3), (100, 100), (200, 200), (30, 170)])
    check("two-sided steps", side.two_sided(counts).tolist(), [1, 5, 6, 5, 4, 101, 101, 31])
    check("steps on the silence side", side.fall_steps(counts).tolist(), [1, 5, 6, 101, 101, 101, 101, 31])
    check("falls and rises at the nominal cut", side.split_of(counts), (2, 2))
    check("only the low side is a fall", side.split_of(counts[:3]), (2, 0))


def test_silence_is_a_fall():
    """The name of the silence side turned round anywhere between the plant and the count."""
    with fake_bench(made_up_data()):
        group = made_up_group(0.5, 40, 30)
        sides = side.sides_of(quiet(lambda: side.run_group(group, 1)), REFS)
    for ref in REFS:
        falls, rises = side.split_of(sides[ref])
        check(f"a planted silence is found as a fall, reference {ref}", (falls > 20, rises), (True, 0))


# ---------------------------------------------------------------- the plan and the published files


def test_plan_and_published():
    saved = test_roc.roc.HERE
    test_roc.roc.HERE = side.HERE
    try:
        rows = test_roc.plan_table("| # | Cue world | Share | Reference | `D` |", 6)
        pairs = tuple((r[1], float(r[2]), 7, {"hunt number": "W1", "clock": "W0"}[r[3]]) for r in rows)
        check("the plan's 12 pairs", pairs, side.DEFICITS)
        differences = side.load_differences()
        check("their D and intervals in the plan", [(float(r[4]), r[5]) for r in rows],
              [(d["D"], f"{d['lo']:.2f} to {d['hi']:.2f}") for d in (differences[key] for key in pairs)])
        seeds = {}
        for g in side.all_groups():
            seeds.setdefault((g["world"], str(g["size"])), []).append(f"{g['base']:,} to {g['base'] + g['count'] - 1:,}")
        rows = test_roc.plan_table("| Cue world | Size | References |", 6)
        check("the seeds of the plan", {(r[0], r[1]): [c for c in r[3:] if c != "not run"] for r in rows}, seeds)
        rows = {r[0]: r[1:] for r in test_roc.plan_table("| Group | W0 |", 7)}
    finally:
        test_roc.roc.HERE = saved
    planted = roc.planted_groups()
    order = ("W0",) + power.NEW_WORLDS + ("W1",)
    for g in planted:
        row = rows[f"size {g['size']}, share {g['share']}"]
        if side.resample_seed(g) != [840017, int(row[order.index(g["world"])])]:
            raise SystemExit(f"FAIL the plan's g of {roc.label(g)}")
    print("ok the plan's table of g")

    steps = side.load_steps()
    check("52 lines of kept steps", len(steps), 52)
    nulls = {(g["world"], g["size"]): g for g in roc.null_groups()}
    for g in planted:
        null = nulls[(g["world"], g["size"])]
        value = {ref: roc.equal_rate(steps[("null", roc.label(null), ref)][1], steps[("planted", roc.label(g), ref)][1], 100)["F"] for ref in g["refs"]}
        for ref in g["refs"][1:]:
            if f"{value[ref] - value[g['world']]:+.2f}" != f"{differences[side._pair_key(g, ref)]['D']:+.2f}":
                raise SystemExit(f"FAIL the published steps do not give the published D of {roc.label(g)} {ref}")
    print("ok the published steps, as read here, give T-5754's 21 D")
    text = roc.ROC_TXT.read_text()
    must_raise("another list of pairs is refused", lambda: side.load_differences(text.replace("[not told apart]", f"[{roc.FEWER}]", 1)), SystemExit)


# ---------------------------------------------------------------- the readings


def test_lean():
    check("40 falls and 60 rises: no lean", side.lean_of(40, 60)[0], side.NO_LEAN)
    check("39 and 61: rise", side.lean_of(39, 61)[0], "rise")
    check("61 and 39: fall", side.lean_of(61, 39)[0], "fall")
    check("the exact p of 1 and 7", side.lean_of(1, 7)[1], 2 * 9 / 256)
    check("nothing found", side.lean_of(0, 0), (side.NO_LEAN, 1.0))
    group = test_roc.group_of(roc.null_groups(), "W1", None, 7)
    low = np.array([(0, 200)] * 10 + [(200, 0)] * 40 + [(90, 110)] * 50)
    cells = side.read_nulls([(group, {"W1": low[:, ::-1], "W0": low})])
    lines = side.format_nulls(cells, side.load_differences())
    check("a cell line", (lines[1].split(" | ")), [
        f"NULL cue=W1 size=7 ref=W0 role=clock found=50/100 falls=10 rises=40 split_p={side.lean_of(10, 40)[1]:.6f} [leans to the rise side]",
        "D(0.2)=-68.55 D(0.5)=-19.39"])
    check("the reference lines", lines[2:], [
        "REFERENCE matched cells=1 lean-rise=0 lean-fall=1 no-lean=0 more-rises=0",
        "REFERENCE hunt-number cells=0 lean-rise=0 lean-fall=0 no-lean=0 more-rises=0",
        "REFERENCE clock cells=1 lean-rise=1 lean-fall=0 no-lean=0 more-rises=1"])
    check("matched cells by reference in the run", [[side.role_of(g, ref) for g in roc.null_groups() for ref in g["refs"]].count(r) for r in ("matched", "hunt-number", "clock")], [7, 6, 5])


def made_up_reference(shift, noise):
    """Two references on the same 3,000 made-up studies: matched, and the same chance sets moved.

    `shift` moves every chance set of every study. `noise` moves those of one study together.
    """
    rng = np.random.default_rng(31)
    sides = {"null": {"W0": [], "W1": []}, "planted": {"W0": [], "W1": []}}
    for kind, n, centre in (("null", 2000, 0.0), ("planted", 1000, -2.1)):
        for _ in range(n):
            observed = float(rng.normal() + centre)
            sets = rng.normal(size=200)
            sides[kind]["W0"].append(side.counts_of(observed, sets))
            sides[kind]["W1"].append(side.counts_of(observed, sets + shift + noise * rng.normal()))
    return [{ref: np.array(c) for ref, c in by_ref.items()} for by_ref in sides.values()]


def test_shift_and_noise():
    """A reading of the wrong side, or of both sides together, fails the first case. A reading that
    calls everything explained fails the second."""
    group = test_roc.group_of(roc.planted_groups(), "W0", 0.2, 7)
    null_group = test_roc.group_of(roc.null_groups(), "W0", None, 7)
    for name, shift, noise, want in (("shifted down", -0.3, 0.0, side.EXPLAINS), ("with noise per study", 0.0, 0.7, side.FAILS)):
        nulls, plants = made_up_reference(shift, noise)
        both = roc.read_group(group, *({ref: side.two_sided(c) for ref, c in s.items()} for s in (nulls, plants)))["diffs"]["W1"]
        one = side.read_group(group, *({ref: side.fall_steps(c) for ref, c in s.items()} for s in (nulls, plants)))["diffs"]["W1"]
        cells = side.read_nulls([(null_group, nulls)])
        lean = cells[("W0", 7, "W1")]
        print(f"   {name}: D {both['D'][100]:+.1f}, Dg {one['Dg'][50]:+.1f} ({one['lo']:+.1f} to {one['hi']:+.1f}), falls {lean['falls']} rises {lean['rises']}")
        check(f"{name}: fewer when both sides are held together", both["word"], roc.FEWER)
        check(f"{name}: the matched reference does not lean", cells[("W0", 7, "W0")]["lean"], side.NO_LEAN)
        check(f"{name}: the rival", side.verdict_of(one["word"], lean["lean"]), want)
        if want == side.EXPLAINS:
            # 0 within its noise, which is about 20 studies here, and a small part of D.
            check("shifted down: leans to the rise side, and Dg is near 0", (lean["lean"], abs(one["Dg"][50]) < abs(both["D"][100]) / 4, one["word"]), ("rise", True, roc.SAME))
        else:
            check("with noise per study: still fewer on the silence side", (one["word"], one["Dg"][50] < -50), (roc.FEWER, True))
    nulls, plants = made_up_reference(0.3, 0.0)
    both = roc.read_group(group, *({ref: side.two_sided(c) for ref, c in s.items()} for s in (nulls, plants)))["diffs"]["W1"]
    lean = side.read_nulls([(null_group, nulls)])[("W0", 7, "W1")]["lean"]
    check("shifted up: more when both sides are held together, and a lean to the fall side", (both["word"], lean), (roc.MORE, "fall"))


def test_resampling_by_hand():
    """T-5754's target or key, other lists for the second reference, or another order of draws."""
    nulls, plants = made_up_reference(-0.2, 0.4)
    nulls, plants = ({ref: side.fall_steps(c) for ref, c in s.items()} for s in (nulls, plants))

    def g50(null, plant):
        null, plant = null.tolist(), plant.tolist()
        c = 0
        while sum(t <= c + 1 for t in null) <= 50:
            c += 1
        a0, a1 = (sum(t <= x for t in null) for x in (c, c + 1))
        f0, f1 = (sum(t <= x for t in plant) for x in (c, c + 1))
        return f0 + (50 - a0) / (a1 - a0) * (f1 - f0)

    group = test_roc.group_of(roc.planted_groups(), "W0", 0.5, 7)
    got = side.resampled(nulls, plants, side.resample_seed(group))
    check("T-5754's target is put back", roc.TARGET, 100)
    rng = np.random.default_rng([840017, 1])
    for r in range(40):
        pick_null, pick_plant = rng.integers(0, 2000, size=2000), rng.integers(0, 1000, size=1000)
        for ref in nulls:
            if abs(got[ref][r] - g50(nulls[ref][pick_null], plants[ref][pick_plant])) > 1e-9:
                raise SystemExit(f"FAIL resample {r} of {ref}")
    print("ok 40 resamples of two references are the plan's, counted by hand")
    reading = side.read_group(group, nulls, plants)
    check("G50 of the studies as they are", [round(reading["points"][ref][50]["F"], 9) for ref in nulls], [round(g50(nulls[ref], plants[ref]), 9) for ref in nulls])
    x = np.sort(got["W1"] - got["W0"])
    want = (0.025 * x[49] + 0.975 * x[50], 0.975 * x[1949] + 0.025 * x[1950])
    d = reading["diffs"]["W1"]
    check("the interval is the plan's percentiles of these Dg", (len(x), max(abs(d["lo"] - want[0]), abs(d["hi"] - want[1])) < 1e-9), (2000, True))


def test_rival():
    """A lean to the wrong side, or none, taken as an explanation. A limit of the headline off by one."""
    words = (roc.FEWER, roc.SAME, roc.MORE)
    got = {lean: [side.verdict_of(word, lean) for word in words] for lean in ("rise", "fall", side.NO_LEAN)}
    check("the verdicts", got, {"rise": ["fails", "explains", "explains"], "fall": ["fails"] + ["cannot be told"] * 2, side.NO_LEAN: ["fails"] + ["cannot be told"] * 2})

    def head(explains, fails):
        return side.headline_of([side.EXPLAINS] * explains + [side.FAILS] * fails + [side.OPEN] * (12 - explains - fails))

    main_story, wrong = "the rival is the main story", "the rival is wrong as the main story"
    check("the headline at its limits", [head(*pair) for pair in ((9, 1), (9, 2), (8, 0), (12, 0), (0, 6), (6, 6), (0, 5))],
          [main_story, "neither", "neither", main_story, wrong, wrong, "neither"])

    readings = {(g["world"], g["share"], g["size"]): {"diffs": {ref: {"word": roc.SAME} for ref in g["refs"][1:]}} for g in roc.planted_groups()}
    readings[("L75a", 0.5, 7)]["diffs"]["W1"]["word"] = roc.FEWER
    cells = {(g["world"], g["size"], ref): {"role": side.role_of(g, ref), "lean": "rise" if ref == "W0" else side.NO_LEAN, "falls": 1, "rises": 2}
             for g in roc.null_groups() for ref in g["refs"]}
    lines = side.format_rival(cells, readings)
    check("each pair takes its own word and its own null cell", [line.split(": ")[1] for line in lines[:12]],
          ["cannot be told", "explains", "explains", "cannot be told", "explains", "fails", "explains", "cannot be told"] + ["explains"] * 4)
    check("the headline line", lines[12:], ["HEADLINE of=12 explains=8 fails=1 cannot-be-told=3: neither"])


# ---------------------------------------------------------------- the commands


def made_up_run():
    """Made-up studies for every group, and published files that agree with them.

    The bench's other count (`plan`) finds 7 studies in every cell, the nearer side another number.
    """
    rng = np.random.default_rng(41)
    made, steps, nulls, found = {}, {}, {}, {}
    for g in side.all_groups():
        sides = {}
        for ref in g["refs"]:
            low = np.clip(rng.integers(-5, 206, size=g["count"]), 0, 200)
            if g["how"]:
                low = np.minimum(low, rng.integers(0, 30, size=g["count"]))
            sides[ref] = np.column_stack([low, 200 - low])
            t = side.two_sided(sides[ref])
            steps[(side.kind_of(g), roc.label(g), ref)] = (f"{g['base']}-{g['base'] + g['count'] - 1}", t)
            if g["how"]:
                found[(g["world"], g["share"], g["size"], ref)] = int(np.sum(t <= 5))
            else:
                nulls[(g["world"], ref, g["size"])] = int(np.sum(t <= 5))
        made[g["base"]] = sides
    return made, {"steps": steps, "counts": (nulls, found), "D": side.load_differences()}


def payloads_of(group, sides, plan_count):
    looked = 2 * 14 * (len(group["refs"]) - 1)
    return [
        {
            "seed": group["base"] + i,
            "plan": {ref: 0.01 if i < plan_count else 0.9 for ref in group["refs"]},
            "rank": {ref: roc.p_of(side.two_sided_step(*sides[ref][i].tolist())) for ref in group["refs"]},
            "sides": {ref: tuple(sides[ref][i].tolist()) for ref in group["refs"]},
            "mean": -0.1, "differs": [], "looked": looked,
        }
        for i in range(group["count"])
    ]


def test_commands():
    """A failed check: an error, no later group, no result file, not even an older one."""
    before = [path.read_bytes() if path.exists() else None for path in OUTPUTS]
    made, published = made_up_run()

    def runner_of(calls, stop_at=None, change=None):
        def runner(group, jobs):
            calls.append((group["base"], group["count"]))
            sides = {ref: c.copy() for ref, c in made[group["base"]].items()}
            payloads = payloads_of(group, sides, 7)
            if len(calls) == stop_at:
                change(payloads)
            return payloads
        return runner

    def another_band(payloads):
        payloads[3]["differs"] = ["W1:buzz:In"]

    def one_step_off(payloads):
        # Far from the cut, so that the count of check C stays.
        payload = next(p for p in payloads if 20 < p["sides"]["W1"][0] < 90)
        low, high = payload["sides"]["W1"]
        payload["sides"]["W1"] = (low + 1, high - 1)

    with tempfile.TemporaryDirectory() as folder:
        paths = [Path(folder) / path.name for path in OUTPUTS]
        checks, result, kept = paths

        def full(runner, published=published, jobs=1):
            return quiet(lambda: side.cmd_full(jobs, runner, published, folder))

        # Check C: the other count has the published number, the nearer side does not.
        wrong_count = copy.deepcopy(published)
        wrong_count["counts"][0][("L50b", "W1", 7)] = 7
        for name, at, change, files in (("B", 2, another_band, published), ("P", 2, one_step_off, published), ("C", 3, lambda payloads: None, wrong_count)):
            result.write_text("OLD\n")
            kept.write_text("OLD\n")
            calls = []
            check(f"a failed check {name} returns an error", full(runner_of(calls, at, change), files), 2)
            check(f"a failed check {name} runs no later group", len(calls), at)
            check(f"a failed check {name} leaves no result file", (result.exists(), kept.exists()), (False, False))
            lines = checks.read_text().splitlines()
            check(f"only check {name} failed, and it is written", ([line[:7] for line in lines if "FAIL" in line.split()], lines[-1][:5]), ([f"CHECK {name}"], "STOP "))

        result.write_text("OLD\n")
        kept.write_text("OLD\n")

        def broken(group, jobs):
            raise RuntimeError("made-up crash")

        must_raise("a crash is not swallowed", lambda: full(broken), RuntimeError)
        check("a crash leaves no older result", (result.exists(), kept.exists()), (False, False))

        calls = []
        check("a passing run returns 0", full(runner_of(calls)), 0)
        check("the null groups run first, then the planted ones", calls, [(g["base"], g["count"]) for g in side.all_groups()])
        body = result.read_text()
        check("18 null cells, 3 references, 13 groups, 34 planted cells with three targets, 21 differences, 12 pairs, one headline",
              [body.count(f"\n{word} ") for word in ("NULL", "REFERENCE", "GROUP", "PLANTED", "G", "DG", "PAIR", "HEADLINE")], [18, 3, 13, 34, 102, 21, 12, 1])
        check("20 checks of each kind", [checks.read_text().count(f"CHECK {c} ") for c in "BPC"], [20, 20, 20])
        g = test_roc.group_of(roc.planted_groups(), "L75b", 0.5, 7)
        null = test_roc.group_of(roc.null_groups(), "L75b", None, 7)
        a, f = made[null["base"]]["W0"][:, 0] + 1, made[g["base"]]["W0"][:, 0] + 1
        line = next(x for x in body.splitlines() if x.startswith("G cue=L75b share=0.5 size=7 ref=W0 role=clock A=50 "))
        c = max(c for c in range(101) if np.sum(a <= c) <= 50)
        check("a group is read with its own nulls, on the silence side", f" lower: step={c} p={c / 201:.6f} a={np.sum(a <= c)} f={np.sum(f <= c)} " in line, True)

        lines = [x for x in kept.read_text().splitlines() if x.startswith("S ")]
        for x, (g, ref) in zip(lines, [(g, ref) for g in side.all_groups() for ref in g["refs"]], strict=True):
            head, values = x.split(": ")
            want = f"S kind={side.kind_of(g)} {roc.label(g)} ref={ref} seeds={g['base']}-{g['base'] + g['count'] - 1}"
            if head != want or [[int(v) for v in pair.split("/")] for pair in values.split()] != made[g["base"]][ref].tolist():
                raise SystemExit(f"FAIL kept line {head}")
        print("ok the 52 kept lines hold low/high of every study in seed order")
        first = [path.read_bytes() for path in paths]
        full(runner_of([]), jobs=5)
        check("the files do not name the number of processes", [path.read_bytes() for path in paths], first)

        smoke = Path(folder) / "smoke"
        seen = []
        load = side.load_steps
        side.load_steps = lambda: published["steps"]
        try:
            check("smoke returns 0", quiet(lambda: side.cmd_smoke(10, smoke, 2, runner_of(seen))), 0)
            check("smoke runs the first studies of every group", seen, [(g["base"], 10) for g in side.all_groups()])
            check("smoke writes only its own files", sorted(p.name for p in smoke.iterdir()), ["sides.txt", "smoke.txt", "time.txt"])
            check("smoke holds every group to checks B and P", [(smoke / "smoke.txt").read_text().count(f"CHECK {c} ") for c in "BPC"], [20, 20, 0])
            check("smoke returns an error when a step differs", quiet(lambda: side.cmd_smoke(1000, smoke, 2, runner_of([], 2, one_step_off))), 2)
        finally:
            side.load_steps = load
    check("no test changed the outputs in the task folder", [path.read_bytes() if path.exists() else None for path in OUTPUTS], before)


def test_check_p_seeds():
    """A group held to the line of other seeds, or with a study missing."""
    made, published = made_up_run()
    g = side.all_groups()[1]
    check("check P passes on its own studies", side.check_p(g, made[g["base"]], published["steps"])[0], True)
    check("check P refuses other seeds", side.check_p(dict(g, base=g["base"] + 1), made[g["base"]], published["steps"])[0], False)
    check("check P refuses a missing study", side.check_p(g, {ref: c[:-1] for ref, c in made[g["base"]].items()}, published["steps"])[0], False)


def test_arguments():
    saved = side.cmd_full, side.cmd_smoke
    seen = []
    side.cmd_full = lambda *args: seen.append(("full",) + args) or 0
    side.cmd_smoke = lambda *args: seen.append(("smoke",) + args) or 0
    try:
        side.main(["--smoke", "10", "made-up", "--jobs", "4"])
        side.main(["--jobs", "3"])
        with contextlib.redirect_stderr(io.StringIO()):
            for argv in ([], ["--smoke", "10"], ["--smoke", "x", "made-up"], ["--jobs", "0"], ["--jobs"], ["full"]):
                must_raise(f"refused: {argv}", lambda argv=argv: side.main(argv), SystemExit)
    finally:
        side.cmd_full, side.cmd_smoke = saved
    check("the two commands", seen, [("smoke", 10, "made-up", 4), ("full", 3)])


def main():
    test_kept_counts()
    test_which_call()
    test_counts_and_sides()
    test_silence_is_a_fall()
    test_plan_and_published()
    test_lean()
    test_shift_and_noise()
    test_resampling_by_hand()
    test_rival()
    test_check_p_seeds()
    test_commands()
    test_arguments()
    print("all ok")


if __name__ == "__main__":
    main()
