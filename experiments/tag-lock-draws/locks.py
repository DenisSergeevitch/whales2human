"""Eight draws of the locks by two seed sets: how much does a false-alarm count depend on the locks?

The rules are in experiments/tag-lock-draws/plan.md. This file imports the bench,
experiments/tag-bench-runs/runs.py and experiments/tag-world-between/between.py and
calls their functions. It does not copy them.

    python3 -I experiments/tag-lock-draws/test_locks.py
    python3 -I experiments/tag-lock-draws/locks.py worlds
    python3 -I experiments/tag-lock-draws/locks.py --smoke N DIR --jobs K
    python3 -I experiments/tag-lock-draws/locks.py --jobs K

`worlds` runs no study. The last command compares the cue lists, runs the four
published cells again, and only then the 28 new ones. checks.txt and locks.txt do not
depend on the number of workers.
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
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BETWEEN_DIR = ROOT / "experiments" / "tag-world-between"
sys.path.insert(0, str(BETWEEN_DIR))

import between  # noqa: E402  (it puts tools/ and tag-bench-runs/ on the path)
import draws  # noqa: E402
import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

HERE = Path(__file__).resolve().parent
WORLDS_TXT = HERE / "worlds.txt"
CHECKS_TXT = HERE / "checks.txt"
LOCKS_TXT = HERE / "locks.txt"
PUBLISHED_FILE = BETWEEN_DIR / "between.txt"

LEVELS = (50, 75)
LETTERS = "abcdefgh"  # the draw number d is the position in this string
SETS = ("A", "B")
SIZE = 29
# The seeds of the published cells at size 29: draw a is set A, draw b is set B.
SEED_BASE = {(50, "A"): 310000, (50, "B"): 314000, (75, "A"): 318000, (75, "B"): 322000}
PUBLISHED = (("a", "A"), ("b", "B"))

# Upper 5% points of F with 7 and 7, and with 5 and 5, degrees of freedom, in thousandths.
LINE = 3787
LINE_UNSEEN = 5050
UNSEEN = slice(2, 8)


def world_name(level, letter):
    return f"L{level}{letter}"


WORLDS = tuple(world_name(level, letter) for level in LEVELS for letter in LETTERS)
PUBLISHED_WORLDS = tuple(world_name(level, letter) for level in LEVELS for letter, _set in PUBLISHED)


# ---------------------------------------------------------------- worlds


def build_worlds(data):
    """Cue lists and stranger means of the 16 worlds, keyed as build_study reads them."""
    positions = between.tag_positions(data["tags"])
    cache = {}
    means = {}
    for d, letter in enumerate(LETTERS):
        for _t0, listener, _members in data["encounters"]:
            pool = data["pool"][listener]
            locks = [
                between.draw_u(len(data["tags"][s].hunts), d, positions[listener], positions[s]) for s in pool
            ]
            for level in LEVELS:
                world = world_name(level, letter)
                for exposure in (False, True):
                    grid = between.listener_tag(data, listener, exposure)
                    lists = []
                    for stranger, u in zip(pool, locks):
                        cues = between.place_buzzes(data["tags"][stranger], grid, u, level)
                        cues.flags.writeable = False
                        cache[(listener, stranger, world, between.KIND, exposure)] = cues
                        lists.append(cues)
                    block = {"buzz": tb.alt_means_of(grid.buzz, lists), "click": tb.alt_means_of(grid.click, lists)}
                    for arr in block.values():
                        arr.flags.writeable = False
                    means[(listener, world, between.KIND, exposure)] = block
    return cache, means


def published_worlds(data):
    """The lists and means of between.install_worlds, on a copy, so `data` stays as it is."""
    copy = dict(data, cache=dict(data["cache"]), means=dict(data["means"]))
    between.install_worlds(copy)
    return copy["cache"], copy["means"]


def check_w(cache, means, want_cache, want_means):
    """Every list and every mean of the four published worlds, against between.py's own."""
    bad = []
    lists = blocks = same_lists = same_blocks = 0
    for key, cues in cache.items():
        if key[2] not in PUBLISHED_WORLDS:
            continue
        lists += 1
        if between.same_cues(cues, want_cache[key]):
            same_lists += 1
        else:
            bad.append(f"MISMATCH list listener={key[0]} stranger={key[1]} world={key[2]} exposure={int(key[4])}")
    for key, block in means.items():
        if key[1] not in PUBLISHED_WORLDS:
            continue
        blocks += 1
        if all(np.array_equal(block[s], want_means[key][s], equal_nan=True) for s in ("buzz", "click")):
            same_blocks += 1
        else:
            bad.append(f"MISMATCH means listener={key[0]} world={key[1]} exposure={int(key[3])}")
    ok = not bad and lists > 0 and blocks > 0
    lines = [
        f"CHECK W lists {same_lists}/{lists} means {same_blocks}/{blocks} {'PASS' if ok else 'FAIL'}"
    ]
    return ok, lines + bad[:20]


def install(data):
    """Build the 16 worlds, compare the published four, and put this task's lists in place."""
    cache, means = build_worlds(data)
    ok, lines = check_w(cache, means, *published_worlds(data))
    data["cache"].update(cache)
    data["means"].update(means)
    return ok, lines


def position_lines(data):
    lines = []
    for world in WORLDS:
        lines.append(f"POSITION {world}")
        values = []
        for _t0, listener, _members in data["encounters"]:
            value = between.listener_position(data, listener, world)
            values.append(value)
            lines.append(f"{listener} {between._fmt_stat(value)}")
        stats = between.summarize(values)
        lines.append(
            f"SUMMARY {world} n={stats['n']} median={between._fmt_stat(stats['median'])} "
            f"min={between._fmt_stat(stats['min'])} max={between._fmt_stat(stats['max'])}"
        )
    return lines


# ---------------------------------------------------------------- cells


def cell(level, letter, seed_set):
    made = between._cell(world_name(level, letter), SIZE, SEED_BASE[(level, seed_set)], runs.NULL_N)
    made["set"] = seed_set
    return made


def all_cells():
    return [cell(level, letter, s) for level in LEVELS for letter in LETTERS for s in SETS]


def key_of(made):
    return made["world"], made["set"]


def published_cells():
    return [cell(level, letter, s) for level in LEVELS for letter, s in PUBLISHED]


def new_cells():
    known = {key_of(made) for made in published_cells()}
    return [made for made in all_cells() if key_of(made) not in known]


def count_of(result, comp):
    """The deciding count: the nearer side, or the only count of Zb, Zf, Zs and Zt."""
    return between.hits_of(result, "buzz", comp)


def check_a(results, published):
    """The four published cells, count by count, against between.txt."""
    lines = []
    matched = 0
    wanted = published_cells()
    if [key_of(r.cell) for r in results] != [key_of(c) for c in wanted]:
        return False, ["CHECK A the published cells were not run FAIL"]
    for result in results:
        world = result.cell["world"]
        for comp in runs.ORDER:
            got = count_of(result, comp)
            want = published.get((world, SIZE), {}).get(comp)
            same = got == want
            matched += same
            lines.append(
                f"CHECK A world={world} set={result.cell['set']} {comp} {got}/{want} {'PASS' if same else 'FAIL'}"
            )
    total = len(wanted) * len(runs.ORDER)
    ok = matched == total
    lines.append(f"CHECK A {matched}/{total} {'PASS' if ok else 'FAIL'}")
    return ok, lines


# ---------------------------------------------------------------- the reading


def spreads(a, b):
    """n ΣT² − (ΣT)² for the sums and for the differences, along the last axis. Whole numbers."""
    a = np.asarray(a, dtype=np.int64)
    b = np.asarray(b, dtype=np.int64)
    n = a.shape[-1]

    def about_mean(x):
        return n * (x * x).sum(axis=-1) - x.sum(axis=-1) ** 2

    return about_mean(a + b), about_mean(a - b)


def crosses(a, b, line=LINE):
    """F at or over the line. No spread in the differences: crossed when the sums have some."""
    sums, diffs = spreads(a, b)
    return (sums > 0) & (1000 * sums >= line * diffs)


def ratio(a, b):
    """F, or None when the differences have no spread."""
    sums, diffs = spreads(a, b)
    return None if diffs == 0 else float(sums) / float(diffs)


def sd(values):
    return float(np.std(np.asarray(values, dtype=np.float64), ddof=1))


def lock_size(a, b):
    """Lock spread, seed spread left, and the 95% limit of the first over the second."""
    a = np.asarray(a)
    b = np.asarray(b)
    covariance = (sd(a + b) ** 2 - sd(a - b) ** 2) / 4.0
    f = ratio(a, b)
    limit = None if f is None else math.sqrt(max(0.0, (LINE / 1000 * f - 1.0) / 2.0))
    return math.sqrt(max(0.0, covariance)), sd(a - b) / math.sqrt(2.0), limit


def headline(a, b, n):
    """Lock draws too generous on both seed sets, on A only, on B only, on neither."""
    out = {"both": 0, "A": 0, "B": 0, "neither": 0}
    for ka, kb in zip(a, b):
        on_a = between.word_of(ka, n) == "too-generous"
        on_b = between.word_of(kb, n) == "too-generous"
        out["both" if on_a and on_b else "A" if on_a else "B" if on_b else "neither"] += 1
    return out


def side(found):
    if found["both"] >= 5:
        return "mostly-too-generous"
    if found["neither"] >= 5:
        return "mostly-not-too-generous"
    return "split"


def crossing_orders(tables):
    """Comparisons at or over the line, as observed and in each order of set B's lock draws.

    `tables` is a list of (A, B), each of shape (comparisons, draws). One order is used
    for every comparison and every table. The first order is the true one.
    """
    draws_n = np.asarray(tables[0][0]).shape[-1]
    orders = np.asarray(list(itertools.permutations(range(draws_n))), dtype=np.int64)
    total = np.zeros(len(orders), dtype=np.int64)
    for a, b in tables:
        for row_a, row_b in zip(np.asarray(a), np.asarray(b)):
            total += crosses(row_a[None, :], row_b[orders])
    observed = int(total[0])
    return observed, float(total.mean()), float(np.mean(total >= observed))


def _num(value, digits=3):
    return "undefined" if value is None else f"{value:.{digits}f}"


def format_reading(results):
    """Tables, the two-way reading and the headline, from the 32 cells."""
    by_key = {key_of(r.cell): r for r in results}
    n = results[0].cell["count"]
    lines = []
    tail = []
    tables = []
    for level in LEVELS:
        lines.append(f"READ level={level} size={SIZE} studies={n}")
        rows_a = []
        rows_b = []
        crossed = []
        for comp in runs.ORDER:
            a, b = (
                [count_of(by_key[(world_name(level, letter), s)], comp) for letter in LETTERS] for s in SETS
            )
            rows_a.append(a)
            rows_b.append(b)
            lines.append(f"COMP {comp}")
            for letter, ka, kb in zip(LETTERS, a, b):
                lines.append(
                    f"DRAW {world_name(level, letter)} A {ka}/{n} {between.word_of(ka, n)} "
                    f"B {kb}/{n} {between.word_of(kb, n)} difference={ka - kb}"
                )
            diff = np.asarray(a) - np.asarray(b)
            p = (sum(a) + sum(b)) / (16.0 * n)
            lines.append(
                f"SEEDS {comp} mean_difference={diff.mean():.3f} sd={sd(diff):.3f} "
                f"two_samples={math.sqrt(2 * n * p * (1 - p)):.3f}"
            )
            for s, column in zip(SETS, (a, b)):
                p = sum(column) / (8.0 * n)
                lines.append(
                    f"LOCKS {comp} set={s} mean={sum(column) / 8.0:.3f} sd={sd(column):.3f} min={min(column)} "
                    f"max={max(column)} one_sample={math.sqrt(n * p * (1 - p)):.3f}"
                )
            over = bool(crosses(a, b))
            if over:
                crossed.append(comp)
            lock, seed, limit = lock_size(a, b)
            lines.append(
                f"TWOWAY {comp} F={_num(ratio(a, b))} line={LINE / 1000:.3f} "
                f"{'the-locks-move-it' if over else 'not-shown'} lock_spread={lock:.3f} "
                f"seed_spread_left={seed:.3f} lock_over_seed_at_most={_num(limit)}"
            )
            ua, ub = a[UNSEEN], b[UNSEEN]
            lines.append(
                f"UNSEEN {comp} draws=c-h F={_num(ratio(ua, ub))} line={LINE_UNSEEN / 1000:.3f} "
                f"{'over' if crosses(ua, ub, LINE_UNSEEN) else 'under'}"
            )
            found = headline(a, b, n)
            tail.append(
                f"HEADLINE level={level} {comp} both={found['both']} A_only={found['A']} B_only={found['B']} "
                f"neither={found['neither']} {side(found)}"
            )
        tables.append((rows_a, rows_b))
        tail.append(f"CROSS level={level} {len(crossed)}/15 {' '.join(crossed) or 'none'}")
    for label, chosen in (("50", tables[:1]), ("75", tables[1:]), ("50+75", tables)):
        observed, mean, share = crossing_orders(chosen)
        word = "more-than-chance" if share <= 0.05 else "not-more-than-chance"
        tail.append(f"ORDERS level={label} observed={observed} mean={mean:.4f} share_at_least={share:.6f} {word}")
    return lines + tail


# ---------------------------------------------------------------- commands


def _write(path, lines):
    path.write_text("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


def cmd_worlds():
    data = tb.ensure()
    ok, lines = install(data)
    lines = ["tag-lock-draws worlds"] + lines
    lines += position_lines(data) if ok else ["STOP the lists differ from between.py"]
    _write(WORLDS_TXT, lines)
    return 0 if ok else 2


def cmd_smoke(n, directory, jobs):
    if not 1 <= n <= runs.NULL_N:
        raise SystemExit(f"smoke N must be 1 to {runs.NULL_N}")
    ok, lines = install(tb.ensure())
    if not ok:
        raise SystemExit("\n".join(lines))
    started = time.perf_counter()
    results = runs._execute(between._trimmed(all_cells(), n), jobs)
    wall = time.perf_counter() - started
    body = [
        "tag-lock-draws smoke",
        f"first={n} jobs={jobs} wall_s={wall:.3f}",
        "These are the first studies of each cell. They are not a false-alarm count of a cell.",
    ] + lines
    for result in results:
        body.extend(between.format_cell(result))
    body.extend(format_reading(results))
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    _write(directory / "smoke.txt", body)
    return 0


def cmd_full(jobs):
    # An older result must not outlive a run that stops.
    LOCKS_TXT.unlink(missing_ok=True)
    ok, lines = install(tb.ensure())
    lines = ["tag-lock-draws checks"] + lines
    if not ok:
        _write(CHECKS_TXT, lines + ["STOP the lists differ from between.py; no cell was run"])
        return 2
    published = draws.read_cells(PUBLISHED_FILE.read_text())
    known = runs._execute(published_cells(), jobs)
    ok, more = check_a(known, published)
    lines += more
    if not ok:
        _write(CHECKS_TXT, lines + ["STOP a published count did not match; new cells were not run"])
        return 2
    _write(CHECKS_TXT, lines)
    by_key = {key_of(r.cell): r for r in known + runs._execute(new_cells(), jobs)}
    results = [by_key[key_of(made)] for made in all_cells()]
    body = ["tag-lock-draws", "CHECK W PASS", "CHECK A PASS"]
    for result in results:
        body.extend(between.format_cell(result))
    body.extend(format_reading(results))
    _write(LOCKS_TXT, body)
    return 0


def main(argv):
    parser = argparse.ArgumentParser(prog="locks.py")
    parser.add_argument("command", nargs="?", choices=("worlds",))
    parser.add_argument("--smoke", nargs=2, metavar=("N", "DIR"))
    parser.add_argument("--jobs", type=int)
    args = parser.parse_args(argv)
    if args.command and (args.smoke or args.jobs is not None):
        parser.error("worlds takes no option")
    if args.command:
        return cmd_worlds()
    # A bare call would start the long run by accident.
    if args.jobs is None and not args.smoke:
        parser.error("name a command: worlds, --smoke N DIR, or --jobs K")
    jobs = 1 if args.jobs is None else args.jobs
    if jobs < 1:
        parser.error("jobs must be at least 1")
    if args.smoke:
        return cmd_smoke(int(args.smoke[0]), args.smoke[1], jobs)
    return cmd_full(jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
