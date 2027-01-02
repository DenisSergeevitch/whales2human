"""Rf with its strangers placed three ways, held to the same false-alarm rate.

The rules are in experiments/tag-ref-roc/plan.md. This file imports the bench and the
programs of T-5632, T-5690, T-5734 and T-5741 and calls their functions. It does not
change them. Three bodies here are close copies of power.py (T-5741): `null_study` is
`power.one_study` for a study with nothing planted, the null branch of `run_group` is its
swap of the builder, and `main` is the same. A change to the scoring loop of power.py
reaches the planted studies here and not the null ones.

    python3 -I experiments/tag-ref-roc/test_roc.py
    python3 -I experiments/tag-ref-roc/roc.py --smoke N DIR [--jobs K]
    python3 -I experiments/tag-ref-roc/roc.py --jobs K

One study is a function of its seed. checks.txt, roc.txt and pvalues.txt do not depend on
the number of workers. A failed check leaves no roc.txt and no pvalues.txt.
"""

import os

# Before numpy. The imported programs set the same limits, which is too late if numpy is
# already loaded.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "tag-ref-power"))

import power  # noqa: E402  (it puts the folders of the other programs on the path)
import numpy as np  # noqa: E402

between = power.between
mismatch = power.mismatch
runs = power.runs
tb = power.tb

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
ROC_TXT = HERE / "roc.txt"
PVALUES_TXT = HERE / "pvalues.txt"
POWER_TXT = ROOT / "experiments" / "tag-ref-power" / "power.txt"

RATE = power.RATE
KIND = power.KIND
HUNT = power.HUNT
CLOCK = power.CLOCK
NULL_N = runs.NULL_N
PLANT_N = runs.PLANT_N

GRID = runs.SETS + 1  # p = 2 t / 201
TOP = 101  # the step of p = 1
TARGET = 100
SIDE_TARGETS = (80, 120)
SHOWN = (40, 200)
RESAMPLES = 2000
RESAMPLE_KEY = 830011
LIMITS = (2.5, 97.5)
FEWER = "fewer at an equal false-alarm rate"
MORE = "more at an equal false-alarm rate"
SAME = "not told apart"


# ---------------------------------------------------------------- the cells


def null_groups():
    """Seven cue worlds and sizes, 2,000 studies each on the published seeds."""
    out = []
    for cue, size in [(cue, 7) for cue in power.CUE_WORLDS] + [("W0", 29)]:
        group = dict(mismatch._cell("null", cue, cue, size), refs=power.refs_of(cue))
        del group["ref"], group["group"]
        out.append(group)
    return out


def planted_groups():
    """Thirteen groups of T-5741, in the order of the plan's table of g."""
    keys = [(cue, share, 7) for cue in power.CUE_WORLDS for share in power.SHARES]
    keys.append(("W0", 0.2, 29))
    return [power.make_group(cue, share, size, power.refs_of(cue)) for cue, share, size in keys]


def resample_seed(group):
    """[830011, g]. `g` is the position of the group in the plan's table."""
    keys = [(g["world"], g["share"], g["size"]) for g in planted_groups()]
    return [RESAMPLE_KEY, keys.index((group["world"], group["share"], group["size"]))]


def label(group):
    share = "-" if group["share"] is None else f"{group['share']:.1f}"
    return f"cue={group['world']} share={share} size={group['size']}"


# ---------------------------------------------------------------- one study


def null_study(spec):
    """Build once in the cue world, then score the same rows once for each reference world.

    The payload is the one power.one_study returns, so check B reads both kinds.
    """
    data = tb.ensure()
    rows = tb.build_study(data, spec)
    first = None
    plan, rank, differs = {}, {}, []
    looked = 0
    for ref in spec["refs"]:
        scored = runs.score_study(mismatch.retarget(rows, data, spec, ref), spec["seed"], spec["n_sets"])
        rf = scored[KIND]["Rf"]
        plan[ref] = rf["plan"]
        rank[ref] = rf["rank"]
        if first is None:
            first = scored
        else:
            names, n = power.differing(first, scored)
            differs.extend(f"{ref}:{name}" for name in names)
            looked += n
    return {
        "seed": spec["seed"],
        "plan": plan,
        "rank": rank,
        "mean": first[KIND]["Rf"]["mean"],
        "differs": differs,
        "looked": looked,
    }


def run_group(group, jobs):
    """Payloads in seed order. A planted group is T-5741's own run."""
    if group["how"]:
        return power.run_group(group, jobs)
    saved = runs.one_study, tb.band_p
    runs.one_study = null_study
    try:
        payloads = runs.run_list(power.specs_of(group), jobs)
    finally:
        runs.one_study, tb.band_p = saved
    return sorted(payloads, key=lambda payload: payload["seed"])


# ---------------------------------------------------------------- the kept p


def p_of(step):
    return min(1.0, 2 * int(step) / GRID)


def step_of(p):
    """The step t of p = 2t/201, and 101 for p = 1. Any other p stops the program."""
    step = TOP if p >= 1.0 else int(round(p * GRID / 2))
    if not 1 <= step <= TOP or abs(p_of(step) - p) > 1e-9:
        raise RuntimeError(f"p {p!r} is not on the grid of 200 chance sets")
    return step


def steps_of(payloads, refs):
    """The kept value of every study, by reference: the nearer-side p of Rf, as its step."""
    return {
        ref: np.array([step_of(payload["rank"][ref]) for payload in payloads], dtype=np.int64)
        for ref in refs
    }


def nominal_count(steps):
    return int(runs._hits([p_of(step) for step in steps], RATE))


# ---------------------------------------------------------------- checks


def load_found(text=None):
    """Found counts of 1,000 in power.txt, by (cue world, share, size, reference)."""
    out = {}
    for line in (POWER_TXT.read_text() if text is None else text).splitlines():
        if line.startswith("CELL "):
            parts = dict(piece.split("=", 1) for piece in line.split() if "=" in piece)
            key = (parts["cue"], float(parts["share"]), int(parts["size"]), parts["ref"])
            out[key] = int(parts["found"].split("/")[0])
    return out


def load_published():
    """(null counts by (cue, reference, size), found counts by (cue, share, size, reference))."""
    return power.load_nulls(), load_found()


def check_counts(group, steps, published):
    """Check N on a null group, check P on a planted one. Every reference has to match."""
    nulls, found = published
    planted = bool(group["how"])
    pieces = []
    ok = True
    for ref in group["refs"]:
        if planted:
            want = found[(group["world"], group["share"], group["size"], ref)]
        else:
            want = nulls[(group["world"], ref, group["size"])]
        got = nominal_count(steps[ref])
        ok = ok and got == want and len(steps[ref]) == group["count"]
        pieces.append(f"{ref} {got}/{want}")
    name = "P" if planted else "N"
    return ok, f"CHECK {name} {label(group)} of={group['count']} {' '.join(pieces)} {'PASS' if ok else 'FAIL'}"


def check_b(group, payloads):
    """T-5741's check B. Its label has no form for a null group, so the line starts here."""
    ok, line = power.check_b(dict(group, share=group["share"] or 0.0), payloads)
    return ok, f"CHECK B {label(group)} " + line.split(" ", 5)[5]


# ---------------------------------------------------------------- the operating curve


def cumulative(steps):
    """Studies with t <= c, for c = 0 to 101, on the last axis."""
    steps = np.atleast_2d(steps)
    rows = len(steps)
    flat = steps + (TOP + 1) * np.arange(rows)[:, None]
    counts = np.bincount(flat.ravel(), minlength=rows * (TOP + 1)).reshape(rows, TOP + 1)
    return np.cumsum(counts, axis=1)


def found_at(a, f, target):
    """F at `target` null studies, for each row. Returns F, the lower cut and the weight w."""
    rows = np.arange(len(a))
    low = np.sum(a <= target, axis=1) - 1
    a0, a1 = a[rows, low], a[rows, low + 1]
    f0, f1 = f[rows, low], f[rows, low + 1]
    w = (target - a0) / (a1 - a0)
    return f0 + w * (f1 - f0), low, w


def equal_rate(null_steps, plant_steps, target):
    """F of the studies as they are, with its two bracketing points."""
    a, f = cumulative(null_steps), cumulative(plant_steps)
    value, low, w = found_at(a, f, target)
    c = int(low[0])
    return {
        "F": float(value[0]),
        "w": float(w[0]),
        "lower": (c, int(a[0, c]), int(f[0, c])),
        "upper": (c + 1, int(a[0, c + 1]), int(f[0, c + 1])),
    }


def resampled(nulls, plants, seed):
    """F100 of each reference in each resample. One pair of index lists serves them all."""
    rng = np.random.default_rng(seed)
    refs = list(nulls)
    n_null, n_plant = len(nulls[refs[0]]), len(plants[refs[0]])
    pick_null = np.empty((RESAMPLES, n_null), dtype=np.int64)
    pick_plant = np.empty((RESAMPLES, n_plant), dtype=np.int64)
    for r in range(RESAMPLES):
        pick_null[r] = rng.integers(0, n_null, size=n_null)
        pick_plant[r] = rng.integers(0, n_plant, size=n_plant)
    return {
        ref: found_at(cumulative(nulls[ref][pick_null]), cumulative(plants[ref][pick_plant]), TARGET)[0]
        for ref in refs
    }


def word_of(lo, hi):
    if hi < 0:
        return FEWER
    if lo > 0:
        return MORE
    return SAME


def read_group(group, nulls, plants):
    """Everything the plan reads in one group. `nulls` and `plants` are steps by reference."""
    matched = group["world"]
    refs = group["refs"]
    points = {
        ref: {target: equal_rate(nulls[ref], plants[ref], target) for target in (TARGET,) + SIDE_TARGETS}
        for ref in refs
    }
    draws = resampled({ref: nulls[ref] for ref in refs}, plants, resample_seed(group))
    diffs = {}
    for ref in refs[1:]:
        lo, hi = (float(v) for v in np.percentile(draws[ref] - draws[matched], LIMITS))
        hit, base = plants[ref], plants[matched]
        a = np.array([runs._hits([p_of(t)], RATE) == 1 for t in hit])
        b = np.array([runs._hits([p_of(t)], RATE) == 1 for t in base])
        more, fewer = int(np.sum(a & ~b)), int(np.sum(b & ~a))
        diffs[ref] = {
            "D": {target: points[ref][target]["F"] - points[matched][target]["F"] for target in points[ref]},
            "lo": lo,
            "hi": hi,
            "word": word_of(lo, hi),
            "nominal": (int(a.sum()), int(b.sum()), more, fewer, power.pair_word(more, fewer)[0]),
        }
    return {"points": points, "diffs": diffs}


# ---------------------------------------------------------------- the files


def _point(name, point):
    c, a, f = point
    return f"{name}: t={c} p={p_of(c):.6f} a={a} f={f}"


def diff_line(group, reading, ref):
    d = reading["diffs"][ref]
    found, matched, more, fewer, nominal = d["nominal"]
    return (
        f"D {label(group)} ref={ref} role={power.role_of(group['world'], ref)} "
        f"F100={reading['points'][ref][TARGET]['F']:.2f} "
        f"matched={reading['points'][group['world']][TARGET]['F']:.2f} "
        f"D={d['D'][TARGET]:+.2f} interval={d['lo']:+.2f}..{d['hi']:+.2f} [{d['word']}] "
        f"D80={d['D'][80]:+.2f} D120={d['D'][120]:+.2f} | "
        f"nominal found={found} matched={matched} diff={more - fewer:+d} more={more} fewer={fewer} [{nominal}]"
    )


def format_group(group, nulls, plants, reading):
    key = resample_seed(group)
    lines = [
        f"GROUP {label(group)} nulls={len(nulls[group['world']])} plants={len(plants[group['world']])} "
        f"resamples={RESAMPLES} key={key[0]},{key[1]}"
    ]
    for ref in group["refs"]:
        name = f"{label(group)} ref={ref} role={power.role_of(group['world'], ref)}"
        a, f = cumulative(nulls[ref])[0], cumulative(plants[ref])[0]
        for c in range(TOP + 1):
            if SHOWN[0] <= a[c] <= SHOWN[1]:
                lines.append(f"{_point(f'POINT {name}', (c, int(a[c]), int(f[c])))}")
        for target in (SIDE_TARGETS[0], TARGET, SIDE_TARGETS[1]):
            e = reading["points"][ref][target]
            lines.append(
                f"F {name} A={target} F={e['F']:.2f} w={e['w']:.4f} "
                f"{_point('lower', e['lower'])} {_point('upper', e['upper'])}"
            )
    for ref in group["refs"][1:]:
        lines.append(diff_line(group, reading, ref))
    return lines


def format_headline(done):
    """Size 7, share 0.2, the four worlds between, hunt number. Then the level lines."""
    by_key = {(g["world"], g["share"], g["size"]): (g, reading) for g, reading in done}
    lines = []
    for cue in power.NEW_WORLDS:
        group, reading = by_key[(cue, 0.2, 7)]
        lines.append("HEADLINE " + diff_line(group, reading, HUNT))
    for share in power.SHARES:
        for ref in (HUNT, CLOCK):
            for level in (50, 75):
                a, b = (by_key[(f"L{level}{d}", share, 7)][1]["diffs"][ref]["word"] for d in "ab")
                word = a if a == b else "the draws disagree"
                lines.append(
                    f"LEVEL {level} share={share:.1f} size=7 ref={ref} "
                    f"role={'hunt-number' if ref == HUNT else 'clock'} a=[{a}] b=[{b}]: {word}"
                )
    return lines


def format_pvalues(kept):
    """One line for each group, reference and kind. `kept` is (group, steps by reference)."""
    lines = [
        "tag-ref-roc kept p of Rf, buzz score, nearer side, as the step t: p = min(1, 2t/201). In seed order."
    ]
    for group, steps in kept:
        kind = "planted" if group["how"] else "null"
        last = group["base"] + group["count"] - 1
        for ref in group["refs"]:
            lines.append(
                f"P kind={kind} {label(group)} ref={ref} seeds={group['base']}-{last}: "
                + " ".join(str(int(step)) for step in steps[ref])
            )
    return lines


# ---------------------------------------------------------------- commands


_write = power._write


def _load_data():
    between.install_worlds(tb.ensure())


def cmd_smoke(n, directory, jobs, runner=None):
    """The first n studies of every cell. A test that the program runs, not a count of a cell."""
    if not 1 <= n <= PLANT_N:
        raise SystemExit(f"smoke N lies from 1 to {PLANT_N}")
    times = []
    started = time.perf_counter()
    if runner is None:
        _load_data()
    times.append(f"load wall_s={time.perf_counter() - started:.3f}")
    lines = ["tag-ref-roc smoke", f"The first {n} studies of each cell. Not a count of a cell."]
    kept = []
    failed = False
    for group in null_groups() + planted_groups():
        short = dict(group, count=n)
        started = time.perf_counter()
        payloads = (runner or run_group)(short, jobs)
        times.append(
            f"{label(group)} refs={len(group['refs'])} studies={n} of={group['count']} jobs={jobs} "
            f"wall_s={time.perf_counter() - started:.3f}"
        )
        ok, line = check_b(short, payloads)
        failed = failed or not ok
        lines.append(line)
        steps = steps_of(payloads, group["refs"])
        kept.append((short, steps))
        for ref in group["refs"]:
            lines.append(f"SMOKE {label(group)} ref={ref} found={nominal_count(steps[ref])}/{n}")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    _write(directory / "smoke.txt", lines)
    _write(directory / "pvalues.txt", format_pvalues(kept))
    _write(directory / "time.txt", times)
    print("\n".join(lines), flush=True)
    return 2 if failed else 0


def cmd_full(jobs, runner=None, published=None, folder=None):
    checks_path, roc_path, pvalues_path = (
        path if folder is None else Path(folder) / path.name for path in (CHECKS_TXT, ROC_TXT, PVALUES_TXT)
    )
    # An older result must not survive a run that stops, also one that stops by an exception.
    roc_path.unlink(missing_ok=True)
    pvalues_path.unlink(missing_ok=True)
    published = load_published() if published is None else published
    if runner is None:
        _load_data()
    checks = ["tag-ref-roc checks"]
    kept = []
    for group in null_groups() + planted_groups():
        payloads = (runner or run_group)(group, jobs)
        steps = steps_of(payloads, group["refs"])
        results = [check_b(group, payloads), check_counts(group, steps, published)]
        checks.extend(line for _ok, line in results)
        print("\n".join(line for _ok, line in results), flush=True)
        failed = not all(ok for ok, _line in results)
        if failed:
            checks.append("STOP a check failed; no later group was run and there is no roc.txt and no pvalues.txt")
        _write(checks_path, checks)
        if failed:
            return 2
        kept.append((group, steps))

    nulls = {(g["world"], g["size"]): steps for g, steps in kept if not g["how"]}
    body = ["tag-ref-roc", "CHECK B PASS", "CHECK N PASS", "CHECK P PASS"]
    done = []
    for group, plants in kept:
        if not group["how"]:
            continue
        null = nulls[(group["world"], group["size"])]
        reading = read_group(group, null, plants)
        body.extend(format_group(group, null, plants, reading))
        done.append((group, reading))
    body.extend(format_headline(done))
    _write(pvalues_path, format_pvalues(kept))
    _write(roc_path, body)
    print("\n".join(body), flush=True)
    return 0


USAGE = "usage: roc.py --smoke N DIR [--jobs K] | roc.py --jobs K"


def main(argv):
    """`--jobs` or `--smoke` has to be given, so a bare call never starts the full run."""
    jobs = None
    smoke = None
    rest = list(argv)
    try:
        while rest:
            word = rest.pop(0)
            if word == "--jobs":
                jobs = int(rest.pop(0))
            elif word == "--smoke":
                smoke = (int(rest.pop(0)), rest.pop(0))
            else:
                raise SystemExit(USAGE)
    except (IndexError, ValueError):
        raise SystemExit(USAGE) from None
    if (jobs is None and smoke is None) or (jobs is not None and jobs < 1):
        raise SystemExit(USAGE)
    if smoke is not None:
        return cmd_smoke(smoke[0], smoke[1], jobs or 1)
    return cmd_full(jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
