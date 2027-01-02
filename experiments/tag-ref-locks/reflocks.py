"""Rf with its reference placed by the clock or by hunt number: eight lock draws by two seed sets.

The rules are in experiments/tag-ref-locks/plan.md. This file imports the bench,
experiments/tag-bench-runs/runs.py, experiments/tag-world-between/between.py,
experiments/tag-ref-mismatch/mismatch.py and experiments/tag-lock-draws/locks.py and
calls their functions. It does not copy them.

    python3 -I experiments/tag-ref-locks/test_reflocks.py
    python3 -I experiments/tag-ref-locks/reflocks.py --smoke N DIR [--jobs K]
    python3 -I experiments/tag-ref-locks/reflocks.py --jobs K

A study is built once and read under three references. The last command makes the
checks after each cell, the published cells first, and stops at the first that fails.
checks.txt and reflocks.txt do not depend on the number of workers.
"""

import os

# Before numpy, as in between.py.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import argparse
import itertools
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
LOCKS_DIR = ROOT / "experiments" / "tag-lock-draws"
MISMATCH_DIR = ROOT / "experiments" / "tag-ref-mismatch"
sys.path.insert(0, str(MISMATCH_DIR))
sys.path.insert(0, str(LOCKS_DIR))

import locks  # noqa: E402  (it puts tools/, tag-bench-runs/ and tag-world-between/ on the path)
import mismatch  # noqa: E402
import between  # noqa: E402
import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
RESULT_TXT = HERE / "reflocks.txt"
PUBLISHED_LOCKS = LOCKS_DIR / "locks.txt"
PUBLISHED_MISMATCH = MISMATCH_DIR / "mismatch.txt"

MATCHED = "matched"
OTHER_REFS = ("W0", "W1")
REFS = (MATCHED,) + OTHER_REFS
REF_NAME = {"W0": "clock", "W1": "hunt-number"}
FOURTEEN = tuple(comp for comp in runs.ORDER if comp != "Rf")


# ---------------------------------------------------------------- studies


def one_study(spec):
    """One set of rows, scored under the matched, the clock and the hunt-number reference."""
    data = tb.ensure()
    rows = tb.build_study(data, spec)
    out = {}
    for ref in REFS:
        mismatch.retarget(rows, data, spec, spec["world"] if ref == MATCHED else ref)
        scored = runs.score_study(rows, spec["seed"], spec["n_sets"])["buzz"]
        out[ref] = {comp: (scored[comp]["plan"], scored[comp]["rank"]) for comp in runs.ORDER}
    return {"seed": spec["seed"], "p": out}


class Reading:
    """The p values of one cell under one reference, in the shape between.hits_of reads."""

    def __init__(self, cell, studies):
        self.cell = cell
        self.p = {"buzz": {comp: {"plan": [s[comp][0] for s in studies], "rank": [s[comp][1] for s in studies]}
                           for comp in runs.ORDER}}


def execute(cells, jobs):
    """One dict {reference: Reading} per cell. runs.run_list is the runner."""
    specs = [spec for cell in cells for spec in runs._specs(cell)]
    kept = runs.one_study
    runs.one_study = one_study
    try:
        payloads = runs.run_list(specs, jobs)
    finally:
        runs.one_study = kept
    if [payload["seed"] for payload in payloads] != [spec["seed"] for spec in specs]:
        raise RuntimeError("the studies that came back are not the studies that were sent")
    out = []
    cursor = 0
    for cell in cells:
        got = payloads[cursor:cursor + cell["count"]]
        cursor += cell["count"]
        out.append({ref: Reading(cell, [payload["p"][ref] for payload in got]) for ref in REFS})
    return out


def found_flags(reading):
    """Whether Rf found each study, by the nearer-side count and the slack of runs._hits."""
    return [runs._hits([p], between.RATE) == 1 for p in reading.p["buzz"]["Rf"]["rank"]]


def paired(readings, ref):
    """Studies found under `ref` only, and under the matched reference only."""
    pairs = list(zip(found_flags(readings[ref]), found_flags(readings[MATCHED])))
    more = sum(new and not old for new, old in pairs)
    fewer = sum(old and not new for new, old in pairs)
    return more, fewer


def split_p(more, fewer):
    """Exact two-sided binomial p at one half. 1 when no study changes."""
    return 1.0 if more + fewer == 0 else float(binomtest(more, more + fewer, 0.5).pvalue)


# ---------------------------------------------------------------- checks


def read_cells(text):
    """(fields of the CELL line, {comparison: count}) for every cell before the reading."""
    cells = []
    counts = None
    for line in text.splitlines():
        if line.startswith("READ "):
            break
        if line.startswith("CELL "):
            counts = {}
            cells.append((dict(part.split("=", 1) for part in line.split()[1:]), counts))
        elif counts is not None:
            found = re.match(rf"(\w+) +(\d+)/{runs.NULL_N} ", line)
            if found and found.group(1) in runs.ORDER:
                counts[found.group(1)] = int(found.group(2))
    return cells


def published_matched(text):
    """{(cue world, first seed): counts of the fifteen} from locks.txt."""
    return {
        (f["world"], int(f["seeds"].split("-")[0])): counts
        for f, counts in read_cells(text) if f["size"] == str(locks.SIZE)
    }


def published_other(text):
    """{(cue world, reference, first seed): count of Rf} from mismatch.txt."""
    return {
        (f["cue"], f["ref"], int(f["seeds"].split("-")[0])): counts.get("Rf")
        for f, counts in read_cells(text) if f["size"] == str(locks.SIZE) and f["group"] in ("clock", "hunt")
    }


def check_m(readings, published):
    """The matched reading of a cell against locks.txt, all fifteen counts."""
    cell = readings[MATCHED].cell
    want = published.get((cell["world"], cell["base"]), {})
    bad = []
    for comp in runs.ORDER:
        got = locks.count_of(readings[MATCHED], comp)
        if got != want.get(comp):
            bad.append(f"MISMATCH M cue={cell['world']} set={cell['set']} {comp} {got}/{want.get(comp)}")
    same = len(runs.ORDER) - len(bad)
    return not bad, [
        f"CHECK M cue={cell['world']} set={cell['set']} {same}/{len(runs.ORDER)} {'PASS' if not bad else 'FAIL'}"
    ] + bad


def check_s(readings):
    """The fourteen other comparisons give the same p, study by study, under every reference."""
    cell = readings[MATCHED].cell
    bad = [
        f"MISMATCH S cue={cell['world']} set={cell['set']} ref={ref} {comp}"
        for ref in OTHER_REFS for comp in FOURTEEN
        if readings[ref].p["buzz"][comp] != readings[MATCHED].p["buzz"][comp]
    ]
    total = len(OTHER_REFS) * len(FOURTEEN)
    return not bad, [
        f"CHECK S cue={cell['world']} set={cell['set']} {total - len(bad)}/{total} {'PASS' if not bad else 'FAIL'}"
    ] + bad


def check_a(readings, published):
    """Rf under the two other references against mismatch.txt, on a published cell."""
    ok = True
    lines = []
    for ref in OTHER_REFS:
        cell = readings[ref].cell
        got = locks.count_of(readings[ref], "Rf")
        want = published.get((cell["world"], ref, cell["base"]))
        ok = ok and got == want
        lines.append(
            f"CHECK A cue={cell['world']} set={cell['set']} ref={ref} Rf {got}/{want} {'PASS' if got == want else 'FAIL'}"
        )
    return ok, lines


# ---------------------------------------------------------------- the reading


def beyond_two_errors(diff):
    """|mean| more than twice sd / sqrt(8), in whole numbers. Exactly two is within."""
    diff = [int(x) for x in diff]
    n = len(diff)
    about_mean = n * sum(x * x for x in diff) - sum(diff) ** 2
    return (n - 1) * sum(diff) ** 2 > 4 * about_mean


def answer_word(crossed, beyond):
    if crossed:
        return "both" if beyond else "the-lock-draw"
    return "the-seeds" if beyond else "not-separated"


def orders_share(a, b):
    """Share of the orders of set B's lock draws whose F is at least the observed one."""
    orders = np.asarray(list(itertools.permutations(range(len(b)))), dtype=np.int64)
    sums, diffs = locks.spreads(np.asarray(a)[None, :], np.asarray(b)[orders])
    # The first order is the true one. Cross-multiplied, so a spread of 0 needs no division.
    return float(np.mean(sums * diffs[0] >= sums[0] * diffs))


def table_lines(a, b, where, moved):
    """The seed shift, the two-way reading, the orders and the unseen draws of one table."""
    diff = np.asarray(a) - np.asarray(b)
    error = locks.sd(diff) / math.sqrt(len(diff))
    lock, seed, limit = locks.lock_size(a, b)
    unseen_a, unseen_b = a[locks.UNSEEN], b[locks.UNSEEN]
    return [
        f"SEEDS {where} mean_difference={diff.mean():.3f} sd={locks.sd(diff):.3f} standard_error={error:.3f} "
        f"{'more-than-two-errors-from-0' if beyond_two_errors(diff) else 'within-two-errors-of-0'}",
        f"TWOWAY {where} F={locks._num(locks.ratio(a, b))} line={locks.LINE / 1000:.3f} "
        f"{moved if locks.crosses(a, b) else 'not-shown'} lock_spread={lock:.3f} "
        f"seed_spread_left={seed:.3f} lock_over_seed_at_most={locks._num(limit)}",
        f"ORDERS {where} share_at_least={orders_share(a, b):.6f}",
        f"UNSEEN {where} draws=c-h F={locks._num(locks.ratio(unseen_a, unseen_b))} "
        f"line={locks.LINE_UNSEEN / 1000:.3f} "
        f"{'over' if locks.crosses(unseen_a, unseen_b, locks.LINE_UNSEEN) else 'under'}",
    ]


def count_lines(a, b, level, ref, n):
    """One reading of Rf: eight lock draws by two seed sets under one reference."""
    where = f"level={level} ref={ref}"
    lines = [f"READ {where} reference={REF_NAME[ref]} size={locks.SIZE} studies={n}"]
    for letter, ka, kb in zip(locks.LETTERS, a, b):
        lines.append(
            f"DRAW {locks.world_name(level, letter)} ref={ref} A {ka}/{n} {between.word_of(ka, n)} "
            f"B {kb}/{n} {between.word_of(kb, n)} difference={ka - kb}"
        )
    p = (sum(a) + sum(b)) / (2.0 * len(a) * n)
    lines.append(f"RULER {where} two_samples={math.sqrt(2 * n * p * (1 - p)):.3f}")
    for s, column in zip(locks.SETS, (a, b)):
        p = sum(column) / (len(column) * float(n))
        lines.append(
            f"LOCKS {where} set={s} mean={sum(column) / len(column):.3f} sd={locks.sd(column):.3f} "
            f"min={min(column)} max={max(column)} one_sample={math.sqrt(n * p * (1 - p)):.3f}"
        )
    return lines + table_lines(a, b, where, "the-locks-move-this-count")


def excess_lines(splits_a, splits_b, level, ref):
    """The excess over the matched reference. Each split is (more, fewer)."""
    where = f"level={level} ref={ref}"
    lines = [f"EXCESS {where} over=matched"]
    for letter, *pair in zip(locks.LETTERS, splits_a, splits_b):
        pieces = [
            f"{s} {more - fewer:+d} more={more} fewer={fewer} p={split_p(more, fewer):.4f}"
            for s, (more, fewer) in zip(locks.SETS, pair)
        ]
        lines.append(f"PAIR {locks.world_name(level, letter)} ref={ref} {' '.join(pieces)}")
    every = list(splits_a) + list(splits_b)
    marked = [(more, fewer) for more, fewer in every if split_p(more, fewer) <= 0.05 + 1e-12]
    lines.append(
        f"SIGNS {where} above_0={sum(m > f for m, f in every)} at_0={sum(m == f for m, f in every)} "
        f"below_0={sum(m < f for m, f in every)} of={len(every)} "
        f"p_at_.05_more={sum(m > f for m, f in marked)} p_at_.05_fewer={sum(m < f for m, f in marked)}"
    )
    a, b = ([more - fewer for more, fewer in column] for column in (splits_a, splits_b))
    return lines + table_lines(a, b, f"excess {where}", "the-locks-move-this-excess")


def gap_line(a, b, level):
    """Draw a on set A minus draw b on set B, split into a lock part and a seed part."""
    lock = ((a[0] + b[0]) - (a[1] + b[1])) / 2.0
    seed = ((a[0] - b[0]) + (a[1] - b[1])) / 2.0
    return f"GAP level={level} ref=W0 a_on_A-b_on_B={a[0] - b[1]:+d} lock_part={lock:+.1f} seed_part={seed:+.1f}"


def format_reading(results):
    """The tables of the two references at the two levels, the excess, and the headline."""
    by_key = {locks.key_of(r[MATCHED].cell): r for r in results}
    n = results[0][MATCHED].cell["count"]
    lines = []
    tail = []
    for ref in OTHER_REFS:
        for level in locks.LEVELS:
            columns = [
                [by_key[(locks.world_name(level, letter), s)] for letter in locks.LETTERS] for s in locks.SETS
            ]
            a, b = ([locks.count_of(r[ref], "Rf") for r in column] for column in columns)
            lines += count_lines(a, b, level, ref, n)
            lines += excess_lines(*([paired(r, ref) for r in column] for column in columns), level, ref)
            found = locks.headline(a, b, n)
            diff = np.asarray(a) - np.asarray(b)
            crossed = bool(locks.crosses(a, b))
            head = (
                f"HEADLINE level={level} ref={ref} both={found['both']} A_only={found['A']} B_only={found['B']} "
                f"neither={found['neither']} {locks.side(found)} "
                f"{'the-locks-move-this-count' if crossed else 'not-shown'} mean_difference={diff.mean():+.3f}"
            )
            tail.append(head)
            if ref == "W0":
                tail.append(f"ANSWER level={level} ref=W0 {answer_word(crossed, beyond_two_errors(diff))}")
                tail.append(gap_line(a, b, level))
    return lines + tail


def format_cell(readings):
    cell = readings[MATCHED].cell
    lines = [f"{between._banner(cell)} set={cell['set']}"]
    for ref in REFS:
        k = locks.count_of(readings[ref], "Rf")
        lines.append(f"Rf ref={ref} {tb._fmt_rate(k, cell['count'], between.RATE)}")
    return lines


# ---------------------------------------------------------------- commands


def cmd_smoke(n, directory, jobs):
    if not 1 <= n <= runs.NULL_N:
        raise SystemExit(f"smoke N must be 1 to {runs.NULL_N}")
    ok, lines = locks.install(tb.ensure())
    if not ok:
        raise SystemExit("\n".join(lines))
    started = time.perf_counter()
    results = execute(between._trimmed(locks.all_cells(), n), jobs)
    wall = time.perf_counter() - started
    for readings in results:
        same, more = check_s(readings)
        ok = ok and same
        lines += more
    body = [
        "tag-ref-locks smoke",
        f"first={n} jobs={jobs} wall_s={wall:.3f}",
        "These are the first studies of each cell. They are not a false-alarm count of a cell.",
    ] + lines
    for readings in results:
        body += format_cell(readings)
    body += format_reading(results)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    locks._write(directory / "smoke.txt", body)
    return 0 if ok else 2


def cmd_full(jobs):
    # An older result must not outlive a run that stops.
    RESULT_TXT.unlink(missing_ok=True)
    CHECKS_TXT.unlink(missing_ok=True)
    matched = published_matched(PUBLISHED_LOCKS.read_text())
    other = published_other(PUBLISHED_MISMATCH.read_text())
    ok, lines = locks.install(tb.ensure())
    lines = ["tag-ref-locks checks"] + lines
    if not ok:
        locks._write(CHECKS_TXT, lines + ["STOP the lists differ from between.py; no cell was run"])
        return 2
    by_key = {}
    known = [locks.key_of(cell) for cell in locks.published_cells()]
    for cell in locks.published_cells() + locks.new_cells():
        readings = execute([cell], jobs)[0]
        made = [check_m(readings, matched), check_s(readings)]
        if locks.key_of(cell) in known:
            made.append(check_a(readings, other))
        for _ok, more in made:
            lines += more
        if not all(passed for passed, _more in made):
            locks._write(CHECKS_TXT, lines + ["STOP a check failed; no further cell was run and there is no result file"])
            return 2
        by_key[locks.key_of(cell)] = readings
    cells_n = len(by_key)
    lines += [
        f"CHECK M {cells_n * len(runs.ORDER)}/{cells_n * len(runs.ORDER)} PASS",
        f"CHECK S {cells_n * len(OTHER_REFS) * len(FOURTEEN)}/{cells_n * len(OTHER_REFS) * len(FOURTEEN)} PASS",
        f"CHECK A {len(known) * len(OTHER_REFS)}/{len(known) * len(OTHER_REFS)} PASS",
    ]
    locks._write(CHECKS_TXT, lines)
    results = [by_key[locks.key_of(cell)] for cell in locks.all_cells()]
    body = ["tag-ref-locks", "CHECK W PASS", "CHECK M PASS", "CHECK S PASS", "CHECK A PASS"]
    for readings in results:
        body += format_cell(readings)
    body += format_reading(results)
    locks._write(RESULT_TXT, body)
    return 0


def main(argv):
    parser = argparse.ArgumentParser(prog="reflocks.py")
    parser.add_argument("--smoke", nargs=2, metavar=("N", "DIR"))
    parser.add_argument("--jobs", type=int)
    args = parser.parse_args(argv)
    # A bare call would start the long run by accident.
    if args.jobs is None and not args.smoke:
        parser.error("name a command: --smoke N DIR [--jobs K], or --jobs K")
    jobs = 1 if args.jobs is None else args.jobs
    if jobs < 1:
        parser.error("jobs must be at least 1")
    if args.smoke:
        return cmd_smoke(int(args.smoke[0]), args.smoke[1], jobs)
    return cmd_full(jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
