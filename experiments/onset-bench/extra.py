"""The runs that tools/onset-bench.md cites beside its table, each with fixed seeds.

    python3 -I experiments/onset-bench/extra.py              all of them, in the order below (10 minutes on eighteen cores)
    python3 -I experiments/onset-bench/extra.py band         the band of 200 sets: 12 or 10 places in 201
    python3 -I experiments/onset-bench/extra.py rounded      the responses put in from the rounded step
    python3 -I experiments/onset-bench/extra.py gate         why the score of E2 lies below zero with nothing there
    python3 -I experiments/onset-bench/extra.py shared       how often two recordings of a study carry the same bouts
    python3 -I experiments/onset-bench/extra.py pairs        both programs on the same studies, value by value
    python3 -I experiments/onset-bench/extra.py seeds        the second program with the seeds of the plan against output.txt
    python3 -I experiments/onset-bench/extra.py apart        the two cells where the programs lay apart, 20,000 studies each
    python3 -I experiments/onset-bench/extra.py larger       40,000 studies with nothing there in the second program

Run from the repository root. Standard library only. Reads the tables of T-2038 through the two programs, which
check them by SHA-256. Written on 28 December 2026 after review: every run here was made after the table was seen.
The saved output is extra.txt. The second program writes its p values as out-*.json beside itself; they are not kept.
"""
import contextlib
import io
import math
import os
import random
import re
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent.parent / "tools"), str(HERE)]
import onset_bench as ob        # noqa: E402  the first program
import recount as rc            # noqa: E402  the second program

PROCS = os.cpu_count()
PAIRS = (("A", "pA"), ("B", "pB"), ("C", "pC"), ("D", "pD"), ("E", "pE"), ("E2", "pE2"), ("FA", "pFA"), ("FE", "pFE"))
SETS = {"test": "test", "development": "dev"}       # the names of a set of records in the first and the second program


def share(k, n):
    return f"{k}/{n} = {ob.cell(k, n).strip()}"


# ------------------------------------------------------------------ band
def band():
    """201 values in a random order: the score and 200 fair sets. How often each reading says p <= .05."""
    found = {"as the plan counts, 2 x nearer side / 200": lambda m: min(1.0, 2 * m / 200) <= 0.05,
             "the score as one more set, 2 x (nearer side + 1) / 201": lambda m: min(1.0, 2 * (m + 1) / 201) <= 0.05}
    print("band: the place of the score among 201 values without ties, 1 the lowest")
    for name, rule in found.items():
        places = [r for r in range(1, 202) if rule(min(r - 1, 201 - r))]
        print(f"  {name}: found at places {places}, {len(places)} of 201 = {100 * len(places) / 201:.2f}%")
    rng, trials, hits = random.Random(1), 400000, [0, 0]
    for _ in range(trials):
        v = [rng.random() for _ in range(201)]
        below = sum(1 for x in v[1:] if x <= v[0])
        for k, rule in enumerate(found.values()):
            hits[k] += rule(min(below, 200 - below))
    print(f"  {trials} trials with Random(1): {100 * hits[0] / trials:.2f}% as the plan counts, {100 * hits[1] / trials:.2f}% with the score as one more set")


# ------------------------------------------------------------------ rounded
def planted(job):
    how, start, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn")
    ob.plant(study, how, rng, start=start)
    return ob.compare(study, rng)


def rounded(pool):
    """The table puts a response in from the step that holds the first slow click. A, B and D round the onset to the
    nearest step, so that step can be the last one they read as before. Here the response starts with their step."""
    marks = [ob.marks(r, r.seconds) for r in ob.records_of("test").values()]
    early = sum(f == i - 1 for m in marks for f, i in zip(m.floor, m.at))
    same = sum(f == i for m in marks for f, i in zip(m.floor, m.at))
    print(f"rounded: of {sum(len(m.at) for m in marks)} beginnings of the test set, the step with the first slow click is the rounded step at {same} "
          f"and the step before it at {early}")
    for how in ob.PLANT:
        for start in ("floor", "rounded"):
            res = pool.map(planted, [(how, start, s) for s in range(10000, 15000)], chunksize=10)
            n = len(res)
            print(f"  {how} at {ob.PLANT[how]:.0%}, from the {start} step, test set, weeks redrawn, seeds 10000 to 14999: found at p <= .05, per cent (95% limits)")
            for key in ("A", "B", "B+", "C", "D", "D+", "E", "E2"):
                print(f"    {ob.NAMES[key]:49s}| {ob.cell(sum(r[key] <= 0.05 for r in res), n)}", flush=True)


# ------------------------------------------------------------------ gate
def gate():
    """E and E2 at every step where a beginning of T-2748 could lie, on the tables as they are: no bouts, no drawing.
    A listener passes the gate of E2 at the first step with 30 clicks or more before it."""
    print("gate: |after - before| - |before - a minute earlier|, in shares of a minute, at every step from "
          f"{ob.FIRST} with a whole minute after it. Tables as they are, every listener at every such step")
    bins = ("0 to 25 s", "30 to 55 s", "60 to 85 s", "90 to 115 s", "120 to 145 s", "150 s or more")
    for records in ob.RECORDS:
        tot = {k: [0, 0] for k in ("all", "passed", "not passed") + bins}
        mid = {k: [0, 0, 0] for k in ("passed", "not passed") + bins}      # active steps: a minute earlier, before, after
        for rec in ob.records_of(records).values():
            for s in rec.steps:
                on, clicks = [0], [0]
                for c in s:
                    on.append(on[-1] + (c >= 2))
                    clicks.append(clicks[-1] + c)
                first = next((k for k in range(len(s) + 1) if clicks[k] >= ob.ENOUGH), None)
                for i in range(ob.FIRST, len(s) - ob.MINUTE):
                    if (i + ob.MINUTE + 1) * ob.BIN > rec.seconds:
                        continue
                    e, b, a = on[i - ob.MINUTE - 1] - on[i - 2 * ob.MINUTE - 1], on[i] - on[i - ob.MINUTE], on[i + ob.MINUTE + 1] - on[i + 1]
                    v = abs(a - b) - abs(b - e)
                    keys = ["all", "passed" if clicks[i] >= ob.ENOUGH else "not passed"]
                    if clicks[i] >= ob.ENOUGH:
                        keys.append(bins[min((i - first) // 6, 5)])
                    for k in keys:
                        tot[k][0] += v
                        tot[k][1] += 1
                    for k in keys[1:]:
                        for j, x in enumerate((e, b, a)):
                            mid[k][j] += x
        print(f"  {records} set")
        for k in ("all", "passed", "not passed"):
            print(f"    {k + ' the gate' if k != 'all' else 'every listener':28s} {tot[k][0] / tot[k][1] / ob.MINUTE:+.4f}  ({tot[k][1]} listener-steps)")
        for k in ("passed", "not passed"):
            n = tot[k][1]
            print(f"    {k + ', active steps of 12':28s} a minute earlier {mid[k][0] / n:.2f}, before {mid[k][1] / n:.2f}, after {mid[k][2] / n:.2f}")
        for k in bins:
            n = tot[k][1]
            print(f"    passed the gate {k + ' ago':20s} {tot[k][0] / n / ob.MINUTE:+.4f}  ({n}; active steps a minute earlier {mid[k][0] / n:.2f}, "
                  f"before {mid[k][1] / n:.2f}, after {mid[k][2] / n:.2f})")


# ------------------------------------------------------------------ shared
def shared():
    """With weeks redrawn, a recording drawn twice gets the bouts of the recording two places on in its ring, which can be
    the bouts that another recording of the study has. Counted over the first 300 studies of the table."""
    recs = ob.records_of("test")
    units = own = copies = twice = 0
    for seed in range(300):
        study = ob.make_study(recs, random.Random(seed), "redrawn")
        by_rec, by_source = {}, {}
        for u in study.units:
            units += 1
            if u.source is None:
                continue
            own += u.source is u.rec
            by_rec.setdefault(u.rec.name, []).append(u.source.name)
            by_source.setdefault(u.source.name, []).append(u.rec.name)
        copies += sum(len(v) != len(set(v)) for v in by_rec.values())
        twice += sum(len(v) for v in by_source.values() if len(v) > 1)
    print(f"shared: test set, weeks redrawn, seeds 0 to 299: {units} recordings in the studies; {own} kept their own bouts; "
          f"{copies} recordings had two copies with the same bouts; {twice} ({100 * twice / units:.1f}%) had bouts that another recording "
          "of the same study had too")


# ------------------------------------------------------------------ pairs
def pairs():
    """The same study in both programs: the seeds of the plan, every p value compared as it is"""
    rc.PLAN_SEEDS = True
    world = rc.World("test")
    for how, seeds in ((None, range(60)), ("silence", range(10000, 10030)), ("exchange", range(10000, 10030))):
        differ = values = 0
        for seed in seeds:
            a, b = ob.one(("test", "redrawn", how, seed)), rc.one_study(world, seed, "redrawn", how)
            for x, y in PAIRS:
                values += 1
                differ += a[x] != b[y]
            values += 2
            differ += (a["rule C"] != b["C_rule"]) + (abs(a["score C"] - b["C_score"]) > 1e-9)
        print(f"pairs: {'nothing there' if how is None else how}, test set, weeks redrawn, seeds {seeds[0]} to {seeds[-1]}: "
              f"{differ} of {values} values differ between the two programs")
    rc.PLAN_SEEDS = False


# ------------------------------------------------------------------ seeds
def quiet(*args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return rc.run(*args, **kwargs)


def seeds():
    """The second program with the seeds of the plan against the counts at p <= .05 in output.txt"""
    out = (HERE / "output.txt").read_text()
    heads = re.findall(r"^Nothing there: (\w+) set, ([\w ]+), \d+ studies$", out, re.M)
    lines = re.findall(r"^Added after the first run\. Studies at p <= \.05: (.*)$", out, re.M)
    for (records, world), line in zip(heads, lines):
        world = "redrawn" if "redrawn" in world else "fixed"
        want = {k: int(v) for k, v in re.findall(r"(?:^|, )(\w+|rule of T-\d+) (\d+)", line)}
        res = quiet(SETS[records], world, None, 2000, PROCS, plan_seeds=True)
        got = {k: sum(r[key] <= 0.05 for r in res) for k, key in PAIRS}
        got["rule of T-2038"], got["rule of T-3274"] = sum(bool(r["rule_reaction"]) for r in res), sum(bool(r["C_rule"]) for r in res)
        same = got == want
        print(f"seeds: nothing there, {records} set, {world}, 2,000 studies: " + ", ".join(f"{k} {v}" for k, v in got.items())
              + (" - the same as output.txt" if same else f" - NOT THE SAME, output.txt has {want}"), flush=True)
    for how in ob.PLANT:
        block = re.search(rf"^Planted, {how} at .*?(?=^Added after the first run)", out, re.M | re.S).group(0)
        res = quiet("test", "redrawn", how, 500, PROCS, plan_seeds=True)
        got, want = {}, {}
        for k, key in PAIRS:
            got[k] = round(100 * sum(r[key] <= 0.05 for r in res) / len(res), 1)
            want[k] = float(re.search(rf"^{re.escape(ob.NAMES[k])}\s*\|\s*([\d.]+) \|", block, re.M).group(1))
        same = got == want
        print(f"seeds: {how}, test set, weeks redrawn, 500 studies, per cent found: " + ", ".join(f"{k} {v}" for k, v in got.items())
              + (" - the same as output.txt" if same else f" - NOT THE SAME, output.txt has {want}"), flush=True)


# ------------------------------------------------------------------ apart
def apart(pool):
    """At p <= .10 two cells of 2023 with weeks redrawn lay 3.1 and 2.7 standard errors apart between the programs,
    with 2,000 studies in each. Here 20,000 in each, as the plan counts a band."""
    first = ob.run("development", "redrawn", None, range(20000, 40000), pool)
    second = quiet("dev", "redrawn", None, 20000, PROCS, first_seed=7_100_000)
    print("apart: nothing there, development set, weeks redrawn, 20,000 studies in each program, found at p <= .10\n"
          "  first program, seeds 20000 to 39999; second program, seeds 7100000 to 7119999")
    for name, x, y in (("B", "B", "pB"), ("F for the score of A", "FA", "pFA")):
        k1, k2, n = sum(r[x] <= 0.10 for r in first), sum(r[y] <= 0.10 for r in second), 20000
        p = (k1 + k2) / (2 * n)
        z = (k1 - k2) / n / math.sqrt(p * (1 - p) * 2 / n)
        print(f"  {name}: first {share(k1, n)}, second {share(k2, n)}, {abs(z):.1f} standard errors apart")


# ------------------------------------------------------------------ larger
def larger():
    """The rates with nothing there from 40,000 studies of the second program, its own seeds"""
    res = quiet("test", "redrawn", None, 40000, PROCS)
    n = len(res)
    print("larger: nothing there, test set, weeks redrawn, 40,000 studies of the second program, seeds 7000000 to 7039999, "
          "bands as the plan counts\n  found at p <= .05: "
          + "; ".join(f"{k} {share(sum(r[key] <= 0.05 for r in res), n)}" for k, key in PAIRS))
    print("  rule of T-2038, 'a reaction': " + share(sum(bool(r["rule_reaction"]) for r in res), n)
          + "; rule of T-3274, 'a drop is seen': " + share(sum(bool(r["C_rule"]) for r in res), n))
    print(f"  mean score of E2: {sum(r['E2_score'] for r in res if r['E2_score'] is not None) / n:+.4f}")


RUNS = {"band": band, "rounded": rounded, "gate": gate, "shared": shared, "pairs": pairs, "seeds": seeds, "apart": apart, "larger": larger}


def main(argv):
    asked = argv or list(RUNS)
    if any(a not in RUNS for a in asked):
        sys.exit(__doc__)
    ok, _ = ob.published()
    if not ok:
        sys.exit("The counts of the pages do not come out. Nothing was run.")
    with Pool(PROCS) as pool:
        for a in asked:
            RUNS[a](pool) if a in ("rounded", "apart") else RUNS[a]()
            print(flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
