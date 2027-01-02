"""The side of every p of Rf, and an equal false-alarm rate on the silence side alone.

The rules are in experiments/tag-ref-side/plan.md. This file imports the bench and the
programs of T-5632, T-5734, T-5741 and T-5754 and calls their functions. It changes none
of their files. During a run `recording` wraps three functions of runs.py and puts them
back. Two lines of `rank_p` are repeated in `counts_of`, because rank_p returns only p;
every call is held to the p that rank_p gave.

    python3 -I experiments/tag-ref-side/test_side.py
    python3 -I experiments/tag-ref-side/side.py --smoke N DIR [--jobs K]
    python3 -I experiments/tag-ref-side/side.py --jobs K

One study is a function of its seed. checks.txt, side.txt and sides.txt do not depend on
the number of workers. A failed check leaves no side.txt and no sides.txt.
"""

import os

# Before numpy. The imported programs set the same limits, which is too late if numpy is
# already loaded.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import argparse
import contextlib
import math
import re
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "tag-ref-roc"))

import roc  # noqa: E402  (it puts the folders of the other programs on the path)
import numpy as np  # noqa: E402

power = roc.power
runs = roc.runs
tb = roc.tb
paired = power.paired

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
SIDE_TXT = HERE / "side.txt"
SIDES_TXT = HERE / "sides.txt"

KIND = roc.KIND
SETS = runs.SETS
NOMINAL = 5  # the largest step with p <= .05
TARGET = 50
SENSITIVITY = (40, 60)
RESAMPLE_KEY = 840017
RATE = roc.RATE
FALL, RISE = "fall", "rise"  # a planted silence lies on the fall side
NO_LEAN = "no lean"
EXPLAINS, FAILS, OPEN = "explains", "fails", "cannot be told"
MAIN_EXPLAINS, MAIN_FAILS, WRONG_FAILS = 9, 1, 6

# The plan's 12 pairs: (cue world, share, size, reference).
DEFICITS = (
    ("L50a", 0.2, 7, "W1"),
    ("L50a", 0.2, 7, "W0"),
    ("L50a", 0.5, 7, "W0"),
    ("L75a", 0.2, 7, "W1"),
    ("L75a", 0.2, 7, "W0"),
    ("L75a", 0.5, 7, "W1"),
    ("L75a", 0.5, 7, "W0"),
    ("L75b", 0.2, 7, "W1"),
    ("L75b", 0.2, 7, "W0"),
    ("L75b", 0.5, 7, "W0"),
    ("W1", 0.2, 7, "W0"),
    ("W1", 0.5, 7, "W0"),
)

_TAPE = threading.local()


# ---------------------------------------------------------------- the kept counts


def counts_of(observed, sets):
    """(low, high): chance sets at or below the observed score, and at or above it.

    The two counting lines of rank_p. A tie and a set with no cue count in both. A study
    that rank_p gives p = 1 for want of a score gets every set in both.
    """
    values = np.asarray(sets, dtype=np.float64).ravel()
    if observed is None or math.isnan(observed) or values.size == 0:
        return SETS, SETS
    missing = np.isnan(values)
    low = int(np.count_nonzero(missing | (values <= float(observed) + 1e-12)))
    high = int(np.count_nonzero(missing | (values >= float(observed) - 1e-12)))
    return low, high


def two_sided_step(low, high):
    """T-5754's step t: p = min(1, 2t/201)."""
    return min(roc.TOP, min(low, high) + 1)


def _hold(p, low, high, where):
    if abs(roc.p_of(two_sided_step(low, high)) - p) > 1e-12:
        raise RuntimeError(f"{where}: low {low} and high {high} do not give p {p!r}")


def rf_counts(scored, calls):
    """The counts of Rf on the buzz score: the last buzz band. Mp makes no call without a cue."""
    at = len(runs.BANDS) - 1 - (scored[KIND]["Mp"]["entered"] == 0)
    p, low, high = calls[at]
    if p != scored[KIND]["Rf"]["rank"]:
        raise RuntimeError("the recorded call is not the one of Rf")
    return low, high


@contextlib.contextmanager
def recording():
    """Keep the counts behind each rank_p. Forked workers inherit it. Everything is put back."""
    saved = runs.rank_p, runs.score_study, runs.one_study, tb.band_p
    rank_p, score_study = saved[:2]

    def rank_and_count(observed, sets):
        p = rank_p(observed, sets)
        calls = getattr(_TAPE, "calls", None)
        if calls is not None:
            low, high = counts_of(observed, sets)
            _hold(p, low, high, "rank_p")
            calls.append((p, low, high))
        return p

    def score_and_keep(rows, seed, n_sets):
        _TAPE.calls = []
        try:
            scored = score_study(rows, seed, n_sets)
            calls = _TAPE.calls
        finally:
            _TAPE.calls = None
        _TAPE.sides.append(rf_counts(scored, calls))
        return scored

    runs.rank_p, runs.score_study, runs.one_study = rank_and_count, score_and_keep, side_study
    try:
        yield
    finally:
        runs.rank_p, runs.score_study, runs.one_study, tb.band_p = saved


def side_study(spec):
    """T-5754's study, built once, with (low, high) of Rf for each reference beside its p."""
    _TAPE.sides = []
    payload = (power.one_study if spec["how"] else roc.null_study)(spec)
    payload["sides"] = dict(zip(spec["refs"], _TAPE.sides, strict=True))
    for ref, (low, high) in payload["sides"].items():
        _hold(payload["rank"][ref], low, high, f"seed {spec['seed']} {ref}")
    return payload


def run_group(group, jobs):
    """Payloads of one group in seed order, on T-5632's pool."""
    with recording():
        payloads = runs.run_list(power.specs_of(group), jobs)
    return sorted(payloads, key=lambda payload: payload["seed"])


def sides_of(payloads, refs):
    """(studies, 2) whole numbers by reference: low and high, in seed order."""
    return {ref: np.array([payload["sides"][ref] for payload in payloads], dtype=np.int64) for ref in refs}


def two_sided(counts):
    return np.minimum(counts.min(axis=1) + 1, roc.TOP)


def fall_steps(counts):
    """One-sided step on the silence side: p = (low + 1) / 201."""
    return np.minimum(counts[:, 0] + 1, roc.TOP)


def split_of(counts):
    """(falls, rises) among the studies found at the nominal two-sided cut."""
    found = two_sided(counts) <= NOMINAL
    low, high = counts[:, 0], counts[:, 1]
    return int(np.sum(found & (low < high))), int(np.sum(found & (high < low)))


# ---------------------------------------------------------------- published files


def _fields(text):
    return dict(piece.split("=", 1) for piece in text.split() if "=" in piece)


def kind_of(group):
    return "planted" if group["how"] else "null"


def load_steps(text=None):
    """T-5754's kept steps, by (kind, label of the group, reference): (seeds, steps)."""
    out = {}
    for line in (roc.PVALUES_TXT.read_text() if text is None else text).splitlines():
        if line.startswith("P "):
            head, steps = line.split(": ")
            f = _fields(head)
            key = (f["kind"], f"cue={f['cue']} share={f['share']} size={f['size']}", f["ref"])
            out[key] = (f["seeds"], np.array(steps.split(), dtype=np.int64))
    return out


def load_differences(text=None):
    """T-5754's D lines, by (cue world, share, size, reference), in the order of the file."""
    out = {}
    for line in (roc.ROC_TXT.read_text() if text is None else text).splitlines():
        if line.startswith("D "):
            f = _fields(line.split(" | ")[0])
            lo, hi = f["interval"].split("..")
            key = (f["cue"], float(f["share"]), int(f["size"]), f["ref"])
            out[key] = {"D": float(f["D"]), "lo": float(lo), "hi": float(hi), "word": re.search(r"\[(.+?)\]", line)[1]}
    fewer = tuple(key for key, d in out.items() if d["word"] == roc.FEWER)
    if fewer != DEFICITS:
        raise SystemExit("the pairs with fewer at an equal false-alarm rate are not the plan's 12")
    return out


def load_published():
    return {"steps": load_steps(), "counts": roc.load_published(), "D": load_differences()}


# ---------------------------------------------------------------- checks


def check_p(group, sides, published_steps):
    """Every study's two-sided step is T-5754's. A smoke is held to the first studies."""
    differ = compared = 0
    first = None
    ok = True
    for ref in group["refs"]:
        seeds, want = published_steps[(kind_of(group), roc.label(group), ref)]
        got = two_sided(sides[ref])
        low, high = (int(v) for v in seeds.split("-"))
        ok = ok and low == group["base"] and len(want) == high - low + 1 and len(got) == group["count"] <= len(want)
        bad = np.flatnonzero(got != want[: len(got)]) if len(got) <= len(want) else np.arange(len(got))
        compared += len(got)
        differ += len(bad)
        if len(bad) and first is None:
            first = f" first seed={group['base'] + int(bad[0])} {ref}"
    ok = ok and differ == 0
    line = f"CHECK P {kind_of(group)} {roc.label(group)} refs={','.join(group['refs'])} steps={compared} differ={differ} {'PASS' if ok else 'FAIL'}"
    return ok, line + (first or "")


def check_c(group, sides, counts):
    """T-5754's checks N and P, on the steps made from the kept counts."""
    steps = {ref: two_sided(sides[ref]) for ref in group["refs"]}
    ok, line = roc.check_counts(group, steps, counts)
    return ok, f"CHECK C {kind_of(group)} " + line.split(" ", 2)[2]


# ---------------------------------------------------------------- reading 1


def lean_of(falls, rises):
    """(word, exact two-sided binomial p of the split)."""
    p = paired.split_p(rises, falls)
    if p > RATE or falls == rises:
        return NO_LEAN, p
    return (RISE if rises > falls else FALL), p


def role_of(group, ref):
    """One role for each cell. A matched cell of W0 or W1 cues is matched only."""
    if ref == group["world"]:
        return "matched"
    return "hunt-number" if ref == roc.HUNT else "clock"


def read_nulls(nulls):
    """One record for each null cell. `nulls` is a list of (group, sides)."""
    out = {}
    for group, sides in nulls:
        for ref in group["refs"]:
            falls, rises = split_of(sides[ref])
            word, p = lean_of(falls, rises)
            out[(group["world"], group["size"], ref)] = {
                "role": role_of(group, ref), "falls": falls, "rises": rises, "p": p, "lean": word, "of": len(sides[ref]),
            }
    return out


def _lean_words(word):
    return word if word == NO_LEAN else f"leans to the {word} side"


def format_nulls(cells, differences):
    lines = []
    for (cue, size, ref), c in cells.items():
        beside = " ".join(
            f"D({share:.1f})={d['D']:+.2f}" for (w, share, s, r), d in differences.items() if (w, s, r) == (cue, size, ref)
        )
        lines.append(
            f"NULL cue={cue} size={size} ref={ref} role={c['role']} found={c['falls'] + c['rises']}/{c['of']} "
            f"falls={c['falls']} rises={c['rises']} split_p={c['p']:.6f} [{_lean_words(c['lean'])}]" + (f" | {beside}" if beside else "")
        )
    for role in ("matched", "hunt-number", "clock"):
        mine = [c for c in cells.values() if c["role"] == role]
        leans = [c["lean"] for c in mine]
        lines.append(
            f"REFERENCE {role} cells={len(mine)} lean-rise={leans.count(RISE)} lean-fall={leans.count(FALL)} "
            f"no-lean={leans.count(NO_LEAN)} more-rises={sum(c['rises'] > c['falls'] for c in mine)}"
        )
    return lines


# ---------------------------------------------------------------- reading 2


def resample_seed(group):
    """[840017, g], with T-5754's g."""
    return [RESAMPLE_KEY, roc.resample_seed(group)[1]]


def resampled(nulls, plants, seed):
    """T-5754's resampling at this plan's target."""
    saved = roc.TARGET
    roc.TARGET = TARGET
    try:
        return roc.resampled(nulls, plants, seed)
    finally:
        roc.TARGET = saved


def read_group(group, nulls, plants):
    """G of each reference and Dg with its interval. `nulls` and `plants` are fall steps."""
    matched = group["world"]
    points = {
        ref: {target: roc.equal_rate(nulls[ref], plants[ref], target) for target in (TARGET,) + SENSITIVITY}
        for ref in group["refs"]
    }
    draws = resampled({ref: nulls[ref] for ref in group["refs"]}, plants, resample_seed(group))
    diffs = {}
    for ref in group["refs"][1:]:
        lo, hi = (float(v) for v in np.percentile(draws[ref] - draws[matched], roc.LIMITS))
        diffs[ref] = {
            "Dg": {target: points[ref][target]["F"] - points[matched][target]["F"] for target in points[ref]},
            "lo": lo,
            "hi": hi,
            "word": roc.word_of(lo, hi),
        }
    return {"points": points, "diffs": diffs}


def _short(word):
    return {roc.FEWER: "fewer", roc.MORE: "more", roc.SAME: "not told apart"}[word]


def _point(name, point):
    c, a, f = point
    return f"{name}: step={c} p={c / roc.GRID:.6f} a={a} f={f}"


def _pair_key(group, ref):
    return group["world"], group["share"], group["size"], ref


def dg_line(group, reading, ref, differences):
    d = reading["diffs"][ref]
    old = differences[_pair_key(group, ref)]
    points = reading["points"]
    return (
        f"DG {roc.label(group)} ref={ref} role={role_of(group, ref)} G50={points[ref][TARGET]['F']:.2f} "
        f"matched={points[group['world']][TARGET]['F']:.2f} Dg={d['Dg'][TARGET]:+.2f} "
        f"interval={d['lo']:+.2f}..{d['hi']:+.2f} [{_short(d['word'])}] Dg40={d['Dg'][40]:+.2f} Dg60={d['Dg'][60]:+.2f} | "
        f"published D={old['D']:+.2f} interval={old['lo']:+.2f}..{old['hi']:+.2f} [{_short(old['word'])}] "
        f"Dg-D={d['Dg'][TARGET] - old['D']:+.2f}"
    )


def format_group(group, sides, reading, differences):
    key = resample_seed(group)
    lines = [f"GROUP {roc.label(group)} resamples={roc.RESAMPLES} key={key[0]},{key[1]}"]
    for ref in group["refs"]:
        name = f"{roc.label(group)} ref={ref} role={role_of(group, ref)}"
        falls, rises = split_of(sides[ref])
        lines.append(f"PLANTED {name} found={falls + rises}/{len(sides[ref])} falls={falls} rises={rises}")
        for target in (SENSITIVITY[0], TARGET, SENSITIVITY[1]):
            e = reading["points"][ref][target]
            lines.append(
                f"G {name} A={target} G={e['F']:.2f} w={e['w']:.4f} {_point('lower', e['lower'])} {_point('upper', e['upper'])}"
            )
    lines.extend(dg_line(group, reading, ref, differences) for ref in group["refs"][1:])
    return lines


# ---------------------------------------------------------------- the test of the rival


def verdict_of(word, lean):
    """One pair. `word` is T-5754's word for Dg, `lean` the side of the reference's null cell."""
    if word == roc.FEWER:
        return FAILS
    return EXPLAINS if lean == RISE else OPEN


def headline_of(verdicts):
    explains, fails = verdicts.count(EXPLAINS), verdicts.count(FAILS)
    if explains >= MAIN_EXPLAINS and fails <= MAIN_FAILS:
        return "the rival is the main story"
    if fails >= WRONG_FAILS:
        return "the rival is wrong as the main story"
    return "neither"


def format_rival(cells, readings):
    """The 12 pairs in the plan's order, then the three counts."""
    lines, verdicts = [], []
    for n, (cue, share, size, ref) in enumerate(DEFICITS, start=1):
        word = readings[(cue, share, size)]["diffs"][ref]["word"]
        cell = cells[(cue, size, ref)]
        verdicts.append(verdict_of(word, cell["lean"]))
        lines.append(
            f"PAIR {n} cue={cue} share={share:.1f} size={size} ref={ref} role={cell['role']} Dg=[{_short(word)}] "
            f"null=[{_lean_words(cell['lean'])}] falls={cell['falls']} rises={cell['rises']}: {verdicts[-1]}"
        )
    lines.append(
        f"HEADLINE of={len(verdicts)} explains={verdicts.count(EXPLAINS)} fails={verdicts.count(FAILS)} "
        f"cannot-be-told={verdicts.count(OPEN)}: {headline_of(verdicts)}"
    )
    return lines


# ---------------------------------------------------------------- commands


def format_sides(kept):
    """One line for each group and reference. `kept` is a list of (group, sides)."""
    lines = [
        "tag-ref-side kept counts of Rf, buzz score, as low/high: of 200 chance sets, those at or below "
        "the observed score and those at or above it. A tie counts in both. In seed order."
    ]
    for group, sides in kept:
        last = group["base"] + group["count"] - 1
        for ref in group["refs"]:
            lines.append(
                f"S kind={kind_of(group)} {roc.label(group)} ref={ref} seeds={group['base']}-{last}: "
                + " ".join(f"{low}/{high}" for low, high in sides[ref].tolist())
            )
    return lines


def all_groups():
    return roc.null_groups() + roc.planted_groups()


def cmd_smoke(n, directory, jobs, runner=None):
    """The first n studies of every cell. A test that the program runs, not a count of a cell."""
    if not 1 <= n <= runs.PLANT_N:
        raise SystemExit(f"smoke N lies from 1 to {runs.PLANT_N}")
    published_steps = load_steps()
    started = time.perf_counter()
    if runner is None:
        roc._load_data()
    times = [f"load wall_s={time.perf_counter() - started:.3f}"]
    lines = ["tag-ref-side smoke", f"The first {n} studies of each cell. Not a count of a cell."]
    kept = []
    failed = False
    for group in all_groups():
        short = dict(group, count=n)
        started = time.perf_counter()
        payloads = (runner or run_group)(short, jobs)
        times.append(
            f"{roc.label(group)} refs={len(group['refs'])} studies={n} of={group['count']} jobs={jobs} "
            f"wall_s={time.perf_counter() - started:.3f}"
        )
        sides = sides_of(payloads, group["refs"])
        kept.append((short, sides))
        for ok, line in (roc.check_b(short, payloads), check_p(short, sides, published_steps)):
            failed = failed or not ok
            lines.append(line)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    power._write(directory / "smoke.txt", lines)
    power._write(directory / "sides.txt", format_sides(kept))
    power._write(directory / "time.txt", times)
    print("\n".join(lines), flush=True)
    return 2 if failed else 0


def cmd_full(jobs, runner=None, published=None, folder=None):
    checks_path, side_path, sides_path = (
        path if folder is None else Path(folder) / path.name for path in (CHECKS_TXT, SIDE_TXT, SIDES_TXT)
    )
    # An older result must not survive a run that stops, also one that stops by an exception.
    side_path.unlink(missing_ok=True)
    sides_path.unlink(missing_ok=True)
    published = load_published() if published is None else published
    if runner is None:
        roc._load_data()
    checks = ["tag-ref-side checks"]
    kept = []
    for group in all_groups():
        payloads = (runner or run_group)(group, jobs)
        sides = sides_of(payloads, group["refs"])
        results = [
            roc.check_b(group, payloads),
            check_p(group, sides, published["steps"]),
            check_c(group, sides, published["counts"]),
        ]
        checks.extend(line for _ok, line in results)
        print("\n".join(line for _ok, line in results), flush=True)
        failed = not all(ok for ok, _line in results)
        if failed:
            checks.append("STOP a check failed; no later group was run and there is no side.txt and no sides.txt")
        power._write(checks_path, checks)
        if failed:
            return 2
        kept.append((group, sides))

    nulls = [(group, sides) for group, sides in kept if not group["how"]]
    steps = {(g["world"], g["size"]): {ref: fall_steps(c) for ref, c in sides.items()} for g, sides in nulls}
    cells = read_nulls(nulls)
    body = ["tag-ref-side", "CHECK B PASS", "CHECK P PASS", "CHECK C PASS"] + format_nulls(cells, published["D"])
    readings = {}
    for group, sides in kept:
        if group["how"]:
            plants = {ref: fall_steps(c) for ref, c in sides.items()}
            reading = read_group(group, steps[(group["world"], group["size"])], plants)
            readings[(group["world"], group["share"], group["size"])] = reading
            body.extend(format_group(group, sides, reading, published["D"]))
    body.extend(format_rival(cells, readings))
    power._write(sides_path, format_sides(kept))
    power._write(side_path, body)
    print("\n".join(body), flush=True)
    return 0


def main(argv):
    """`--jobs` or `--smoke` has to be given, so a bare call never starts the full run."""
    parser = argparse.ArgumentParser(prog="side.py", allow_abbrev=False)
    parser.add_argument("--smoke", nargs=2, metavar=("N", "DIR"))
    parser.add_argument("--jobs", type=int)
    args = parser.parse_args(argv)
    if (args.jobs is None and args.smoke is None) or (args.jobs is not None and args.jobs < 1):
        parser.error("give --jobs K (the full run) or --smoke N DIR [--jobs K], with K at least 1")
    if args.smoke is not None:
        if not args.smoke[0].isdigit():
            parser.error("smoke N is a whole number")
        return cmd_smoke(int(args.smoke[0]), args.smoke[1], args.jobs or 1)
    return cmd_full(args.jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
