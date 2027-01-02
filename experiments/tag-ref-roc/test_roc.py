"""Tests of roc.py on made-up records. The extract is not read and no cell is counted.

    python3 -I experiments/tag-ref-roc/test_roc.py

Each test calls the functions the run uses and names the defect it fails on. The made-up
bench and the small helpers are those of experiments/tag-ref-power/test_power.py.
"""

import os
import sys
import tempfile
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parent))

import roc  # noqa: E402
import numpy as np  # noqa: E402
from test_power import check, fake_bench, made_up_data, must_raise, nearer_side_by_hand, quiet  # noqa: E402

power = roc.power
runs = roc.runs
tb = roc.tb

REFS = ("L50a", "W1", "W0")
OUTPUTS = (roc.CHECKS_TXT, roc.ROC_TXT, roc.PVALUES_TXT)


def group_of(groups, cue, share, size):
    return next(g for g in groups if (g["world"], g["share"], g["size"]) == (cue, share, size))


def made_up_null(base, count):
    return dict(group_of(roc.null_groups(), "L50a", None, 7), base=base, count=count)


def test_null_study():
    """A reference that is ignored, swapped with the cue world, or read from the plan count."""
    data = made_up_data()
    swapped = other_count = 0
    with fake_bench(data):
        calls = []
        build = tb.build_study
        tb.build_study = lambda *args: calls.append(1) or build(*args)
        for seed in range(40, 60):
            spec = power.specs_of(made_up_null(seed, 1))[0]
            payload = roc.null_study(spec)
            rows = build(data, spec)
            for row in rows:
                if row.buzz is not data["tags"][row.name].buzz:
                    raise SystemExit("FAIL a null study has a planted record")
            want = {ref: nearer_side_by_hand(data, rows, seed, ref, planted=False) for ref in REFS}
            if any(abs(payload["rank"][ref] - want[ref]) > 1e-12 for ref in REFS):
                raise SystemExit(f"FAIL p of seed {seed}: {payload['rank']} {want}")
            steps = roc.steps_of([payload], REFS)
            if any(abs(roc.p_of(steps[ref][0]) - want[ref]) > 1e-12 for ref in REFS):
                raise SystemExit(f"FAIL the kept p of seed {seed} is not the nearer side")
            other_count += sum(abs(payload["plan"][ref] - want[ref]) > 1e-9 for ref in REFS)
            turned = roc.null_study(dict(spec, world="W1", refs=("W1", "L50a")))
            swapped += abs(turned["rank"]["L50a"] - want["W1"]) > 1e-12
            if payload["differs"] or payload["looked"] != 2 * 2 * 14:
                raise SystemExit(f"FAIL something but Rf changed: {payload['differs']} {payload['looked']}")
        tb.build_study = build
        check("a null study is built once for its references", len(calls), 40)
        check("a swap of cue and reference world would be seen", swapped > 5, True)
        check("keeping the other count would be seen", other_count > 5, True)

        for group in (made_up_null(40, 6), dict(power.make_group("L50a", 0.2, 7, REFS), base=40, count=6)):
            kind = "planted" if group["how"] else "null"
            one = quiet(lambda group=group: roc.run_group(group, 1))
            check(f"{kind}: any number of processes gives the same studies", quiet(lambda group=group: roc.run_group(group, 3)) == one, True)
            check(f"{kind}: seed order", [p["seed"] for p in one], list(range(40, 46)))
            check(f"{kind}: check B passes, and fails when a study is missing",
                  (roc.check_b(group, one)[0], roc.check_b(group, one[:-1])[0]), (True, False))
            check(f"{kind}: the study function of T-5632 is put back", runs.one_study.__module__, "runs")
        score = runs.score_study
        turn = []

        def moved(rows, seed, n_sets):
            out = score(rows, seed, n_sets)
            turn.append(1)
            if len(turn) == 2:
                out["click"]["In"]["rank"] += 0.25
            return out

        runs.score_study = moved
        bad = roc.null_study(power.specs_of(made_up_null(40, 1))[0])
        runs.score_study = score
        ok, line = roc.check_b(made_up_null(40, 1), [bad])
        check("null: check B fails when another comparison moves", (ok, line.startswith("CHECK B cue=L50a share=- size=7 refs="), line.endswith("W1:click:In")), (False, True, True))


def test_grid():
    check("every step comes back from its p", [roc.step_of(min(1.0, 2 * t / 201)) for t in range(1, 102)], list(range(1, 102)))
    for p in (0.0, 0.05, 1 / 201, 3 / 201):
        must_raise(f"p {p:.6f} is not on the grid", lambda p=p: roc.step_of(p), RuntimeError)
    check("the nominal cut is step 5", [roc.nominal_count([t]) for t in (1, 5, 6, 101)], [1, 1, 0, 0])


def plan_table(first_cell, columns):
    """Rows of the plan's table whose header starts with these words."""
    lines = (roc.HERE / "plan.md").read_text().splitlines()
    at = [i for i, line in enumerate(lines) if line.startswith(first_cell)]
    check(f"the plan has one table {first_cell}", len(at), 1)
    out = []
    for line in lines[at[0] + 2:]:
        if not line.startswith("|"):
            break
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        check(f"columns of {cells[0]}", len(cells), columns)
        out.append(cells)
    return out


def test_cells_seeds_and_published():
    nulls, planted = roc.null_groups(), roc.planted_groups()
    check("7 null groups with 18 cells, 13 planted groups with 34 cells",
          (len(nulls), sum(len(g["refs"]) for g in nulls), len(planted), sum(len(g["refs"]) for g in planted)), (7, 18, 13, 34))
    check("21 pairs", sum(len(g["refs"]) - 1 for g in planted), 21)
    seeds = {}
    for g in nulls + planted:
        seeds.setdefault((g["world"], str(g["size"])), []).append(f"{g['base']:,} to {g['base'] + g['count'] - 1:,}")
    rows = plan_table("| Cue world | Size | References |", 6)
    check("the seeds of the plan", {(r[0], r[1]): [c for c in r[3:] if c != "not run"] for r in rows}, seeds)
    check("no plant on a null group, a silence on a planted one",
          ({(g["how"], g["share"], g["count"]) for g in nulls}, {(g["how"], g["count"]) for g in planted}), ({(None, None, 2000)}, {("silence", 1000)}))
    settings = {(g["gap"], g["cue"], g["exposure"], g["n_sets"]) for g in nulls + planted}
    check("no gap, buzz, full tag, 200 sets", settings, {(None, "buzz", False, 200)})
    want = {("W0", 0.2, 7): 0, ("W0", 0.5, 7): 1, ("L50a", 0.2, 7): 2, ("L50a", 0.5, 7): 3, ("L50b", 0.2, 7): 4, ("L50b", 0.5, 7): 5,
            ("L75a", 0.2, 7): 6, ("L75a", 0.5, 7): 7, ("L75b", 0.2, 7): 8, ("L75b", 0.5, 7): 9, ("W1", 0.2, 7): 10, ("W1", 0.5, 7): 11, ("W0", 0.2, 29): 12}
    check("the plan's table of g", {(g["world"], g["share"], g["size"]): roc.resample_seed(g) for g in planted}, {k: [830011, g] for k, g in want.items()})

    null_counts, found = roc.load_published()

    def cells_of(row, at):
        """Matched, hunt number, clock. A repeat of the matched cell is written in words."""
        cue = row[0]
        for ref, cell in zip((cue, "W1", "W0"), row[at:], strict=True):
            if cell != "the matched cell":
                yield ref, int(cell)

    rows = plan_table("| Cue world | Size | Matched | Hunt number | Clock |", 5)
    table = {(r[0], ref, int(r[1])): k for r in rows for ref, k in cells_of(r, 2)}
    check("check N: the plan's table is the published files", table, {(g["world"], ref, g["size"]): null_counts[(g["world"], ref, g["size"])] for g in nulls for ref in g["refs"]})
    rows = plan_table("| Cue world | Size | Share | Matched |", 6)
    table = {(r[0], float(r[2]), int(r[1]), ref): k for r in rows for ref, k in cells_of(r, 3)}
    check("check P: the plan's table is power.txt", table, {(g["world"], g["share"], g["size"], ref): found[(g["world"], g["share"], g["size"], ref)] for g in planted for ref in g["refs"]})


def spread(counts, n, rest=50):
    """A list of steps with `counts[t]` studies at step t and the others at `rest`."""
    out = [t for t, k in counts.items() for _ in range(k)]
    return np.array(out + [rest] * (n - len(out)))


def test_equal_rate_by_hand():
    nulls = spread({1: 30, 3: 40, 4: 20, 5: 20, 6: 30}, 2000)
    plants = spread({1: 200, 2: 50, 4: 100, 5: 40, 6: 30}, 1000)
    e = roc.equal_rate(nulls, plants, 100)
    check("between step 4 (90 nulls) and step 5 (110), halfway", (e["F"], e["w"], e["lower"], e["upper"]), (370.0, 0.5, (4, 90, 350), (5, 110, 390)))
    check("another target uses other brackets", roc.equal_rate(nulls, plants, 120)["F"], 390 + 30 * 10 / 30)
    check("lower bracket over a step without nulls", [roc.equal_rate(nulls, plants, 40)[k] for k in ("F", "lower", "upper")], [250.0, (2, 30, 250), (3, 70, 250)])
    exact = spread({4: 100, 7: 50}, 2000)
    plants = spread({4: 300, 5: 7, 7: 90}, 1000)
    e = roc.equal_rate(exact, plants, 100)
    check("exactly 100 is the found count there, at the largest such step", (e["F"], e["w"], e["lower"]), (307.0, 0.0, (6, 100, 307)))
    e = roc.equal_rate(spread({1: 200}, 2000), spread({1: 400}, 1000), 100)
    check("a first step above the target is read from a test that never finds", (e["F"], e["lower"], e["upper"]), (200.0, (0, 0, 0), (1, 200, 400)))
    check("many rows at once are each row alone", roc.cumulative(np.vstack([nulls, exact])).tolist(), [roc.cumulative(nulls)[0].tolist(), roc.cumulative(exact)[0].tolist()])


def draw(rng, n, shift):
    """Steps of n made-up studies: a two-sided score, normal around `shift`. The tail is approximate."""
    z = np.abs(rng.normal(size=n) + shift)
    tail = 0.5 * np.exp(-0.717 * z - 0.416 * z * z)
    return np.clip(np.ceil(tail * 201), 1, 101).astype(np.int64)


def read(nulls, plants):
    group = group_of(roc.planted_groups(), "W0", 0.2, 7)
    named = dict(zip(group["refs"], nulls)), dict(zip(group["refs"], plants))
    return roc.read_group(group, *named)["diffs"]["W1"]


def test_strictness_and_ability():
    """A reading at the nominal cut fails the first case. A swap of the references fails the rest."""
    rng = np.random.default_rng(11)
    nulls, plants = draw(rng, 2000, 0.0), draw(rng, 1000, 2.1)
    strict = [np.minimum(steps + 1, 101) for steps in (nulls, plants)]
    d = read((nulls, strict[0]), (plants, strict[1]))
    check("one step stricter: the nominal counts differ", d["nominal"][0] < d["nominal"][1] and d["nominal"][4], "fewer")
    check("one step stricter: no difference at an equal rate", (d["D"][100], d["lo"], d["hi"], d["word"]), (0.0, 0.0, 0.0, "not told apart"))

    weak = draw(np.random.default_rng(12), 1000, 1.6)
    own = draw(np.random.default_rng(13), 2000, 0.0)
    d = read((nulls, own), (plants, weak))
    check("a less able reference is fewer", (d["D"][100] < -100, d["word"]), (True, "fewer at an equal false-alarm rate"))
    back = read((own, nulls), (weak, plants))
    check("the other way round is more", (back["word"], back["D"][100]), ("more at an equal false-alarm rate", -d["D"][100]))

    d = read((nulls, own), (plants, plants))
    check("nulls that differ by noise only: not told apart", d["word"], "not told apart")
    check("the noise of the nulls is in the interval", d["hi"] - d["lo"] > 30, True)
    check("the words at the edge", [roc.word_of(*pair) for pair in ((-3, 0.0), (-3, -0.1), (0.0, 3), (0.1, 3))],
          [roc.SAME, roc.FEWER, roc.SAME, roc.MORE])


def test_resampling_by_hand():
    """Other index lists for the second reference, nulls left as they are, or another order of draws."""
    rng = np.random.default_rng(21)
    nulls = {"W0": draw(rng, 2000, 0.0), "W1": draw(rng, 2000, 0.1)}
    plants = {"W0": draw(rng, 1000, 2.0), "W1": draw(rng, 1000, 1.9)}

    def f100(null, plant):
        null, plant = null.tolist(), plant.tolist()
        c = 0
        while sum(t <= c + 1 for t in null) <= 100:
            c += 1
        a0, a1 = (sum(t <= x for t in null) for x in (c, c + 1))
        f0, f1 = (sum(t <= x for t in plant) for x in (c, c + 1))
        return f0 + (100 - a0) / (a1 - a0) * (f1 - f0)

    seed = [830011, 0]
    got = roc.resampled(nulls, plants, seed)
    by_hand = np.random.default_rng(seed)
    for r in range(40):
        pick_null = by_hand.integers(0, 2000, size=2000)
        pick_plant = by_hand.integers(0, 1000, size=1000)
        for ref in nulls:
            if abs(got[ref][r] - f100(nulls[ref][pick_null], plants[ref][pick_plant])) > 1e-9:
                raise SystemExit(f"FAIL resample {r} of {ref}")
    print("ok 40 resamples of two references are the plan's, counted by hand")
    check("2,000 resamples", {len(v) for v in got.values()}, {2000})
    x = np.sort(got["W1"] - got["W0"])
    want = (0.025 * x[49] + 0.975 * x[50], 0.975 * x[1949] + 0.025 * x[1950])
    d = read(nulls.values(), plants.values())
    check("the interval is the plan's percentiles of these D", max(abs(d["lo"] - want[0]), abs(d["hi"] - want[1])) < 1e-9, True)


def payloads_of(group, counts, plan_counts):
    """Made-up payloads on the grid. The nearer-side count and the other count are given apart."""
    looked = 2 * 14 * (len(group["refs"]) - 1)
    out = []
    for i in range(group["count"]):
        rank = {ref: roc.p_of(1 + i % 5 if i < counts[ref] else 6 + i % 96) for ref in group["refs"]}
        plan = {ref: 0.01 if i < plan_counts[ref] else 0.9 for ref in group["refs"]}
        out.append({"seed": group["base"] + i, "plan": plan, "rank": rank, "mean": -0.1, "differs": [], "looked": looked})
    return out


def wanted(group, published):
    nulls, found = published
    if group["how"]:
        return {ref: found[(group["world"], group["share"], group["size"], ref)] for ref in group["refs"]}
    return {ref: nulls[(group["world"], ref, group["size"])] for ref in group["refs"]}


def test_full_command():
    """A failed check: an error, no later group, no result file, not even an older one."""
    published = roc.load_published()
    before = [path.read_bytes() if path.exists() else None for path in OUTPUTS]

    def runner_of(calls, wrong=None):
        def runner(group, jobs):
            calls.append((group["how"], group["world"], group["share"], group["size"]))
            right = wanted(group, published)
            counts, plan = dict(right), {ref: 7 for ref in right}
            if wrong in ("N", "P") and len(calls) == {"N": 3, "P": 10}[wrong]:
                # The other count is the published number. The nearer side of the last reference is not.
                counts[group["refs"][-1]] -= 1
                plan = dict(right)
            payloads = payloads_of(group, counts, plan)
            if wrong == "B" and len(calls) == 2:
                payloads[3]["differs"] = ["W1:buzz:In"]
            return payloads
        return runner

    with tempfile.TemporaryDirectory() as folder:
        paths = [Path(folder) / path.name for path in OUTPUTS]
        checks, result, pvalues = paths

        def full(runner, jobs=1):
            return quiet(lambda: roc.cmd_full(jobs, runner, published, folder))

        for wrong, n_calls in (("N", 3), ("P", 10), ("B", 2)):
            result.write_text("OLD\n")
            pvalues.write_text("OLD\n")
            calls = []
            check(f"a failed check {wrong} returns an error", full(runner_of(calls, wrong)), 2)
            check(f"a failed check {wrong} runs no later group", len(calls), n_calls)
            check(f"a failed check {wrong} leaves no result file", (result.exists(), pvalues.exists()), (False, False))
            tail = [line for line in checks.read_text().splitlines()[-3:] if line.endswith("FAIL") or "FAIL" in line.split()]
            check(f"a failed check {wrong} is written", ([line[:7] for line in tail], checks.read_text().splitlines()[-1][:5]), ([f"CHECK {wrong}"], "STOP "))

        result.write_text("OLD\n")
        pvalues.write_text("OLD\n")

        def broken(group, jobs):
            raise RuntimeError("made-up crash")

        must_raise("a crash is not swallowed", lambda: full(broken), RuntimeError)
        check("a crash leaves no older result", (result.exists(), pvalues.exists()), (False, False))

        calls = []
        check("a passing run returns 0", full(runner_of(calls)), 0)
        check("the null groups run first, then the planted ones", calls,
              [(g["how"], g["world"], g["share"], g["size"]) for g in roc.null_groups() + roc.planted_groups()])
        body = result.read_text()
        check("13 groups, 34 curves with three targets, 21 differences, 4 headline and 8 level lines",
              [body.count(f"\n{word} ") for word in ("GROUP", "F", "D", "HEADLINE", "LEVEL")], [13, 102, 21, 4, 8])
        shown = [int(line.split(" a=")[1].split()[0]) for line in body.splitlines() if line.startswith("POINT ")]
        check("the points shown have 40 to 200 null studies", (min(shown) >= 40, max(shown) <= 200, len(shown) > 100), (True, True, True))
        check("7 checks N, 13 checks P, 20 checks B", [checks.read_text().count(f"CHECK {c} ") for c in "NPB"], [7, 13, 20])
        lines = [line for line in pvalues.read_text().splitlines() if line.startswith("P ")]
        check("one line for each cell", len(lines), 52)
        for line, (group, ref) in zip(lines, [(g, ref) for g in roc.null_groups() + roc.planted_groups() for ref in g["refs"]], strict=True):
            head, steps = line.split(": ")
            got = (f" cue={group['world']} " in head, f" ref={ref} " in head, head.endswith(f"seeds={group['base']}-{group['base'] + group['count'] - 1}"),
                   len(steps.split()), sum(int(t) <= 5 for t in steps.split()))
            if got != (True, True, True, group["count"], wanted(group, published)[ref]):
                raise SystemExit(f"FAIL pvalues line {head}: {got}")
        print("ok the kept steps of each line give the published count again")
        first = [path.read_bytes() for path in paths]
        full(runner_of([]), jobs=5)
        check("the files do not name the number of processes", [path.read_bytes() for path in paths], first)

        smoke = Path(folder) / "smoke"
        seen = []

        def short(group, jobs):
            seen.append((group["base"], group["count"]))
            return payloads_of(group, {ref: 1 for ref in group["refs"]}, {ref: 3 for ref in group["refs"]})

        check("smoke returns 0", quiet(lambda: roc.cmd_smoke(10, smoke, 2, short)), 0)
        check("smoke runs the first studies of every group", seen, [(g["base"], 10) for g in roc.null_groups() + roc.planted_groups()])
        check("smoke writes only its own files", sorted(p.name for p in smoke.iterdir()), ["pvalues.txt", "smoke.txt", "time.txt"])
        check("smoke has every cell, by the nearer side", ((smoke / "smoke.txt").read_text().count(" found=1/10"), (smoke / "pvalues.txt").read_text().count("\nP ")), (52, 52))
    check("no test changed the outputs in the task folder", [path.read_bytes() if path.exists() else None for path in OUTPUTS], before)


def test_headline():
    done = []
    for group in roc.planted_groups():
        points = {ref: {t: {"F": 500.0} for t in (80, 100, 120)} for ref in group["refs"]}
        diffs = {}
        for ref in group["refs"][1:]:
            word = roc.SAME
            if group["share"] == 0.2 and ref == "W1" and group["world"] in ("L50a", "L75a", "L75b"):
                word = roc.FEWER
            if group["share"] == 0.5 and ref == "W0" and group["world"] in ("L50a", "L50b"):
                word = roc.MORE
            diffs[ref] = {"D": {80: 1.0, 100: 2.0, 120: 3.0}, "lo": -1.0, "hi": 4.0, "word": word, "nominal": (5, 4, 3, 2, "more")}
        done.append((group, {"points": points, "diffs": diffs}))
    lines = roc.format_headline(done)
    check("the headline is hunt number in four worlds at size 7, share 0.2", [line.split(" role=")[0] for line in lines[:4]],
          [f"HEADLINE D cue={cue} share=0.2 size=7 ref=W1" for cue in ("L50a", "L50b", "L75a", "L75b")])
    check("a level needs the same word in both draws", [(line.split(" role=")[0], line.split("]: ")[1]) for line in lines[4:]], [
        ("LEVEL 50 share=0.2 size=7 ref=W1", "the draws disagree"), ("LEVEL 75 share=0.2 size=7 ref=W1", roc.FEWER),
        ("LEVEL 50 share=0.2 size=7 ref=W0", roc.SAME), ("LEVEL 75 share=0.2 size=7 ref=W0", roc.SAME),
        ("LEVEL 50 share=0.5 size=7 ref=W1", roc.SAME), ("LEVEL 75 share=0.5 size=7 ref=W1", roc.SAME),
        ("LEVEL 50 share=0.5 size=7 ref=W0", roc.MORE), ("LEVEL 75 share=0.5 size=7 ref=W0", roc.SAME)])


def test_arguments():
    saved = roc.cmd_full, roc.cmd_smoke
    seen = []
    roc.cmd_full = lambda *args: seen.append(("full",) + args) or 0
    roc.cmd_smoke = lambda *args: seen.append(("smoke",) + args) or 0
    try:
        roc.main(["--smoke", "10", "made-up", "--jobs", "4"])
        roc.main(["--jobs", "3"])
        for argv in ([], ["--smoke", "10"], ["--jobs", "0"], ["--jobs"], ["full"]):
            must_raise(f"refused: {argv}", lambda argv=argv: roc.main(argv), SystemExit)
    finally:
        roc.cmd_full, roc.cmd_smoke = saved
    check("the two commands", seen, [("smoke", 10, "made-up", 4), ("full", 3)])


def main():
    test_null_study()
    test_grid()
    test_cells_seeds_and_published()
    test_equal_rate_by_hand()
    test_strictness_and_ability()
    test_resampling_by_hand()
    test_full_command()
    test_headline()
    test_arguments()
    print("all ok")


if __name__ == "__main__":
    main()
