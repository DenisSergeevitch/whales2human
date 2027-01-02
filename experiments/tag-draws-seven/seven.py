"""Fifteen comparisons at 7 encounters, Rf under three references: eight lock draws by two seed sets.

The rules are in experiments/tag-draws-seven/plan.md. This file imports the bench,
experiments/tag-bench-runs/runs.py, experiments/tag-world-between/between.py,
experiments/tag-ref-mismatch/mismatch.py, experiments/tag-lock-draws/locks.py and
experiments/tag-ref-locks/reflocks.py and calls their functions. It does not copy them.

    python3 -I experiments/tag-draws-seven/test_seven.py
    python3 -I experiments/tag-draws-seven/seven.py --smoke N DIR [--jobs K]
    python3 -I experiments/tag-draws-seven/seven.py --jobs K

locks.py holds its size and its seeds as constants, for 29 encounters. Importing this
file sets them to 7 and to the seeds of that size, in this process only. Do not import
it beside a program that needs locks.py at 29.

The last command makes the checks after each cell, the published cells first, and stops
at the first that fails. checks.txt and seven.txt do not depend on the number of workers.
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

ROOT = Path(__file__).resolve().parents[2]
REFLOCKS_DIR = ROOT / "experiments" / "tag-ref-locks"
sys.path.insert(0, str(REFLOCKS_DIR))

import reflocks  # noqa: E402  (it puts the other folders on the path)
import between  # noqa: E402
import locks  # noqa: E402
import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
RESULT_TXT = HERE / "seven.txt"
PUBLISHED_BETWEEN = between.BETWEEN_TXT
PUBLISHED_MISMATCH = reflocks.PUBLISHED_MISMATCH
PUBLISHED_29 = REFLOCKS_DIR / "reflocks.txt"
PUBLISHED_LOCKS = reflocks.PUBLISHED_LOCKS

SIZE = 7
# The published seeds of draw a are set A, those of draw b set B.
SEED_BASE = {(50, "A"): 308000, (50, "B"): 312000, (75, "A"): 316000, (75, "B"): 320000}
MATCHED, REFS, FOURTEEN = reflocks.MATCHED, reflocks.REFS, reflocks.FOURTEEN
MOVED = "the-locks-move-this-count"

locks.SIZE = SIZE
locks.SEED_BASE = SEED_BASE
# count_lines names the reference it reads. The fourteen others read none.
reflocks.REF_NAME = dict(reflocks.REF_NAME, **{MATCHED: "matched"}, **{comp: "none" for comp in FOURTEEN})


# ---------------------------------------------------------------- the published counts at 29


def read_29(text):
    """{(world, set, reference): count of Rf} from the cells of reflocks.txt."""
    out = {}
    cell = None
    for line in text.splitlines():
        if line.startswith("READ "):
            break
        if line.startswith("CELL "):
            fields = dict(part.split("=", 1) for part in line.split()[1:])
            cell = (fields["world"], fields["set"]) if fields["size"] == "29" else None
        found = re.match(rf"Rf ref=(\w+) (\d+)/{runs.NULL_N} ", line)
        if found and cell:
            out[cell + (found.group(1),)] = int(found.group(2))
    return out


def read_f29(reflocks_text, locks_text):
    """{(level, reference): the F that was printed at 29 encounters}."""
    out = {
        (int(level), ref): f
        for level, ref, f in re.findall(r"^TWOWAY level=(\d+) ref=(\w+) F=(\S+) ", reflocks_text, re.M)
    }
    level = None
    for line in locks_text.splitlines():
        if line.startswith("READ level="):
            level = int(line.split("=")[1].split()[0])
        elif line.startswith("TWOWAY Rf "):
            out[(level, MATCHED)] = line.split("F=")[1].split()[0]
    return out


def columns_29(counts, level, ref):
    return tuple([counts.get((locks.world_name(level, letter), s, ref)) for letter in locks.LETTERS] for s in locks.SETS)


def check_p(counts, published_f):
    """The counts at 29 that were read give the F that was printed. No study."""
    lines = []
    ok = len(counts) == len(locks.WORLDS) * len(locks.SETS) * len(REFS)
    lines.append(f"CHECK P counts at 29 encounters {len(counts)}/96 {'PASS' if ok else 'FAIL'}")
    for ref, level in itertools.product(REFS, locks.LEVELS):
        a, b = columns_29(counts, level, ref)
        got = None if None in a + b else locks._num(locks.ratio(a, b))
        want = published_f.get((level, ref))
        same = got is not None and got == want
        ok = ok and same
        lines.append(f"CHECK P level={level} ref={ref} F_at_29 {got}/{want} {'PASS' if same else 'FAIL'}")
    return ok, lines


def check_b(readings, published):
    """The matched reading of a published cell against between.txt, all fifteen counts."""
    ok, lines = reflocks.check_m(readings, published)
    return ok, [line.replace(" M ", " B ", 1) for line in lines]


# ---------------------------------------------------------------- the reading


def headline_line(a, b, where, n):
    found = locks.headline(a, b, n)
    return (
        f"HEADLINE {where} both={found['both']} A_only={found['A']} B_only={found['B']} neither={found['neither']} "
        f"{locks.side(found)} {MOVED if locks.crosses(a, b) else 'not-shown'} "
        f"mean_difference={np.mean(np.subtract(a, b)):+.3f}"
    )


def words_line(counts, where, n):
    words = [between.word_of(k, n) for k in counts]
    pieces = " ".join(f"{w.replace('-', '_')}={words.count(w)}" for w in ("too-generous", "holds", "too-strict"))
    return f"WORDS {where} {pieces} of={len(words)}"


def comp_lines(a, b, level, comp, n):
    """The reading of one of the fourteen others. count_lines writes the name as a reference."""
    return [line.replace(f"ref={comp}", f"comp={comp}", 1) for line in reflocks.count_lines(a, b, level, comp, n)]


def crossing_lines(tables):
    """How many of the fourteen cross at each level and together, and over the orders."""
    lines = []
    for label, levels in (("50", (50,)), ("75", (75,)), ("50+75", locks.LEVELS)):
        names = [f"{comp}@{level}" for level in levels for comp, (a, b) in tables[level].items() if locks.crosses(a, b)]
        total = len(levels) * len(FOURTEEN)
        lines.append(
            f"CROSS level={label} crossed={len(names)} of={total} by_chance={0.05 * total:.1f} {' '.join(names) or 'none'}"
        )
        chosen = [tuple(zip(*tables[level].values())) for level in levels]
        observed, mean, share = locks.crossing_orders(chosen)
        lines.append(
            f"ORDERS level={label} comps={len(FOURTEEN)} observed={observed} mean={mean:.4f} "
            f"share_at_least={share:.6f} {'more-than-chance' if share <= 0.05 else 'not-more-than-chance'}"
        )
    return lines


def double_ranks(values):
    """Twice the rank of each value, equal values sharing the mean of their ranks. Whole numbers."""
    values = np.asarray(values)
    return np.array([2 * np.sum(values < v) + np.sum(values == v) + 1 for v in values], dtype=np.int64)


def rank_relation(x, y):
    """Spearman's rho and its exact two-sided p over every order of y. (None, None) without a spread."""
    rx, ry = double_ranks(x), double_ranks(y)
    n = len(rx)

    def about_means(u, v):
        return n * (u * v).sum(axis=-1) - u.sum() * v.sum(axis=-1)

    size = about_means(rx, rx) * about_means(ry, ry)
    if size == 0:
        return None, None
    orders = np.asarray(list(itertools.permutations(range(n))), dtype=np.int64)
    every = about_means(rx, ry[orders])
    # The first order is the true one.
    return float(every[0] / math.sqrt(size)), float(np.mean(np.abs(every) >= abs(every[0])))


def relation_word(rho, p):
    if p is None or p > 0.05 + 1e-12:
        return "not-shown"
    return "runs-the-same-way" if rho > 0 else "runs-the-opposite-way"


def size_lines(now, then, level, ref):
    """F and the eight draw means at 7 and at 29 encounters. `now` and `then` are (A, B)."""
    where = f"level={level} ref={ref}"

    def f_of(table):
        return f"{locks._num(locks.ratio(*table))} {MOVED if locks.crosses(*table) else 'not-shown'}"

    sums = [np.add(*table) for table in (now, then)]
    means = [",".join(f"{t / 2:.1f}" for t in column) for column in sums]
    rho, p = rank_relation(*sums)
    shown = "undefined" if rho is None else f"{rho:+.4f}"
    return [
        f"SIZES {where} F_at_7={f_of(now)} F_at_29={f_of(then)} line={locks.LINE / 1000:.3f}",
        f"MEANS {where} draws=a-h at_7={means[0]} at_29={means[1]}",
        f"RANKS {where} rho={shown} p={locks._num(p, 6)} {relation_word(rho, p)}",
    ]


def format_reading(results, counts_29):
    """Rf under the three references, the fourteen others, and the tables beside 29 encounters."""
    by_key = {locks.key_of(r[MATCHED].cell): r for r in results}
    n = results[0][MATCHED].cell["count"]

    def table(level, ref, comp):
        return tuple(
            [locks.count_of(by_key[(locks.world_name(level, letter), s)][ref], comp) for letter in locks.LETTERS]
            for s in locks.SETS
        )

    lines = []
    rf = {(ref, level): table(level, ref, "Rf") for ref in REFS for level in locks.LEVELS}
    for level in locks.LEVELS:
        lines += reflocks.count_lines(*rf[(MATCHED, level)], level, MATCHED, n)
    lines += reflocks.format_reading(results)
    for level in locks.LEVELS:
        lines.append(headline_line(*rf[(MATCHED, level)], f"level={level} ref={MATCHED}", n))
    for ref in REFS:
        lines.append(words_line(sum((a + b for a, b in (rf[(ref, level)] for level in locks.LEVELS)), []),
                                f"level=50+75 ref={ref}", n))
    for ref in reflocks.OTHER_REFS:
        excess = [locks.count_of(r[ref], "Rf") - locks.count_of(r[MATCHED], "Rf") for r in results]
        lines.append(
            f"ABOVE ref={ref} over=matched above_0={sum(e > 0 for e in excess)} at_0={sum(e == 0 for e in excess)} "
            f"below_0={sum(e < 0 for e in excess)} of={len(excess)}"
        )

    others = {level: {comp: table(level, MATCHED, comp) for comp in FOURTEEN} for level in locks.LEVELS}
    for level in locks.LEVELS:
        for comp, (a, b) in others[level].items():
            lines += comp_lines(a, b, level, comp, n)
    for level in locks.LEVELS:
        for comp, (a, b) in others[level].items():
            lines.append(headline_line(a, b, f"level={level} comp={comp}", n))
    for comp in FOURTEEN:
        lines.append(words_line(sum((a + b for a, b in (others[level][comp] for level in locks.LEVELS)), []),
                                f"level=50+75 comp={comp}", n))
    lines += crossing_lines(others)

    for ref, level in itertools.product(REFS, locks.LEVELS):
        lines += size_lines(rf[(ref, level)], columns_29(counts_29, level, ref), level, ref)
    return lines


def format_cell(readings):
    """The lines of reflocks.py for Rf, then the fourteen others as between.py prints a count."""
    n = readings[MATCHED].cell["count"]
    return reflocks.format_cell(readings) + [
        f"{comp} {tb._fmt_rate(locks.count_of(readings[MATCHED], comp), n, between.RATE)}" for comp in FOURTEEN
    ]


# ---------------------------------------------------------------- commands


def before_any_study():
    """Checks P and W. Returns (passed, lines, the counts at 29 encounters)."""
    text = PUBLISHED_29.read_text()
    counts = read_29(text)
    ok, lines = check_p(counts, read_f29(text, PUBLISHED_LOCKS.read_text()))
    same, more = locks.install(tb.ensure())
    return ok and same, lines + more, counts


def cmd_smoke(n, directory, jobs):
    if not 1 <= n <= runs.NULL_N:
        raise SystemExit(f"smoke N must be 1 to {runs.NULL_N}")
    ok, lines, counts_29 = before_any_study()
    if not ok:
        raise SystemExit("\n".join(lines))
    started = time.perf_counter()
    results = reflocks.execute(between._trimmed(locks.all_cells(), n), jobs)
    wall = time.perf_counter() - started
    for readings in results:
        same, more = reflocks.check_s(readings)
        ok = ok and same
        lines += more
    body = [
        "tag-draws-seven smoke",
        f"first={n} jobs={jobs} wall_s={wall:.3f}",
        "These are the first studies of each cell. They are not a false-alarm count of a cell.",
    ] + lines
    for readings in results:
        body += format_cell(readings)
    body += format_reading(results, counts_29)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    locks._write(directory / "smoke.txt", body)
    return 0 if ok else 2


def cmd_full(jobs):
    # An older result must not outlive a run that stops.
    RESULT_TXT.unlink(missing_ok=True)
    CHECKS_TXT.unlink(missing_ok=True)
    matched = reflocks.published_matched(PUBLISHED_BETWEEN.read_text())
    other = reflocks.published_other(PUBLISHED_MISMATCH.read_text())
    ok, lines, counts_29 = before_any_study()
    lines = ["tag-draws-seven checks"] + lines
    if not ok:
        locks._write(CHECKS_TXT, lines + ["STOP a check before the studies failed; no cell was run"])
        return 2
    by_key = {}
    known = [locks.key_of(cell) for cell in locks.published_cells()]
    for cell in locks.published_cells() + locks.new_cells():
        readings = reflocks.execute([cell], jobs)[0]
        made = [reflocks.check_s(readings)]
        if locks.key_of(cell) in known:
            made += [check_b(readings, matched), reflocks.check_a(readings, other)]
        for _ok, more in made:
            lines += more
        if not all(passed for passed, _more in made):
            locks._write(CHECKS_TXT, lines + ["STOP a check failed; no further cell was run and there is no result file"])
            return 2
        by_key[locks.key_of(cell)] = readings
    for name, total in (
        ("B", len(known) * len(runs.ORDER)),
        ("A", len(known) * len(reflocks.OTHER_REFS)),
        ("S", len(by_key) * len(reflocks.OTHER_REFS) * len(FOURTEEN)),
    ):
        lines.append(f"CHECK {name} {total}/{total} PASS")
    locks._write(CHECKS_TXT, lines)
    results = [by_key[locks.key_of(cell)] for cell in locks.all_cells()]
    body = ["tag-draws-seven"] + [f"CHECK {name} PASS" for name in "PWBAS"]
    for readings in results:
        body += format_cell(readings)
    body += format_reading(results, counts_29)
    locks._write(RESULT_TXT, body)
    return 0


def main(argv):
    parser = argparse.ArgumentParser(prog="seven.py")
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
