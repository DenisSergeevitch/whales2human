"""Reference strangers placed by a different world from the cues.

The rules are in experiments/tag-ref-mismatch/plan.md. This file imports the bench,
experiments/tag-bench-runs/runs.py and experiments/tag-world-between/between.py.
It calls their functions. It does not copy their bodies.

    python3 -I experiments/tag-ref-mismatch/test_mismatch.py
    python3 -I experiments/tag-ref-mismatch/mismatch.py --smoke N DIR [--jobs K]
    python3 -I experiments/tag-ref-mismatch/mismatch.py --jobs K

One study is a function of its seed. checks.txt and mismatch.txt do not depend
on the number of workers. A failed check removes mismatch.txt.
"""

import os

# Before numpy. between.py and runs.py set the same limits, which is too late
# if numpy is already loaded.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-onset-bench"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-bench-runs"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-world-between"))

import between  # noqa: E402
import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
MISMATCH_TXT = HERE / "mismatch.txt"
RUNS_TXT = ROOT / "experiments" / "tag-bench-runs" / "output.txt"
BETWEEN_TXT = ROOT / "experiments" / "tag-world-between" / "between.txt"

RATE = 0.05
KIND = "buzz"
CLOCK_CUES = ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "W1")
HUNT_CUES = ("W0", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b")
OTHER_CUES = ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b")
OTHER_REF = {
    "L25a": "L25b",
    "L25b": "L25a",
    "L50a": "L50b",
    "L50b": "L50a",
    "L75a": "L75b",
    "L75b": "L75a",
}
SCORE_WORLDS = ("W0", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "W1")
GROUP_LEVELS = {
    "clock": (25, 50, 75, 100),
    "hunt": (0, 25, 50, 75),
    "other": (25, 50, 75),
}
# Low distance first. The other-locks group has no level distance.
DISTANCE_ORDER = {
    "clock": (25, 50, 75, 100),
    "hunt": (75, 50, 25, 0),
}

# Captured before install_builder replaces it. study_rows calls this, not the wrapper.
_ORIG_BUILD = tb.build_study


def published_base(world, size):
    """Seed base of the published cell of this cue world and size."""
    if world in ("W0", "W1"):
        return runs.NULL_BASE[(world, size)]
    for cell in between.new_cells():
        if cell["world"] == world and cell["size"] == size:
            return cell["base"]
    raise KeyError((world, size))


def _cell(group, cue, ref, size):
    base = published_base(cue, size)
    return {
        "group": group,
        "world": cue,
        "ref": ref,
        "size": size,
        "gap": None,
        "base": base,
        "count": runs.NULL_N,
        "n_sets": runs.SETS,
        "how": None,
        "share": None,
        "cue": KIND,
        "exposure": False,
        "busy": False,
    }


def matched_cells():
    """The four published cells, run with the reference world equal to the cue world."""
    cells = []
    for world, size in (("W0", 7), ("W0", 29), ("W1", 7), ("W1", 29)):
        cells.append(_cell("matched", world, world, size))
    return cells


def new_cells():
    """The 40 cells. Seeds are the published seeds of the cue world."""
    cells = []
    for cue in CLOCK_CUES:
        for size in (7, 29):
            cells.append(_cell("clock", cue, "W0", size))
    for cue in HUNT_CUES:
        for size in (7, 29):
            cells.append(_cell("hunt", cue, "W1", size))
    for cue in OTHER_CUES:
        for size in (7, 29):
            cells.append(_cell("other", cue, OTHER_REF[cue], size))
    return cells


def retarget(rows, data, spec, ref):
    """Point the reference fields at world `ref`. Cues and the record stay.

    On a null study Rf reads alt_mean and does not call alt_means_of. alt_cues
    is still taken from the same world, so the row names one reference and the
    fallback in _evaluate_score would be that world too.
    """
    kind = spec["cue"]
    exposure = spec["exposure"]
    for row in rows:
        listener = row.name
        pool = data["pool"][listener]
        row.alt_cues = [data["cache"][(listener, other, ref, kind, exposure)] for other in pool]
        row.alt_mean = data["means"][(listener, ref, kind, exposure)]
    return rows


def study_rows(data, spec):
    """Rows of build_study for the cue world, then the reference world on Rf's fields."""
    rows = _ORIG_BUILD(data, spec)
    return retarget(rows, data, spec, spec["ref"])


def _wrapped_build(data, spec):
    """What runs.one_study calls after install_builder. `spec["world"]` is the cue world."""
    return study_rows(data, spec)


def install_builder():
    """Send runs.one_study through study_rows. The original stays on _ORIG_BUILD."""
    tb.build_study = _wrapped_build


def specs_of(cell):
    out = []
    for i in range(cell["count"]):
        out.append(
            {
                "seed": cell["base"] + i,
                "world": cell["world"],
                "ref": cell["ref"],
                "size": cell["size"],
                "gap": cell["gap"],
                "cue": cell["cue"],
                "how": cell["how"],
                "share": cell["share"],
                "exposure": cell["exposure"],
                "n_sets": cell["n_sets"],
                "busy": False,
            }
        )
    return out


def execute(cells, jobs):
    """Score cells. The builder is installed first, including inside a forked worker."""
    install_builder()
    specs = []
    for cell in cells:
        specs.extend(specs_of(cell))
    return runs._accumulate(cells, runs.run_list(specs, jobs))


def word_of(k, n):
    """The bench's word. between.word_of calls _rate_word, which calls wilson."""
    return between.word_of(k, n, RATE)


def level_word(words):
    """Too generous if either draw is. `disagree` when the words differ and neither is."""
    return between.combine_level(words)


def first_too_generous(levels, words):
    for level, word in zip(levels, words):
        if word == "too-generous":
            return str(level)
    return "none"


def move_of(group, count_by_level):
    """Rise, fall or does-not-rise along the distance from the reference. Same level has none."""
    if group == "other":
        return "same-level"
    order = DISTANCE_ORDER[group]
    return between.move_word([count_by_level[level] for level in order])


def parse_between_deciding(text):
    """Deciding counts from between.txt. One number per comparison, buzz only.

    Reading stops at the reading section, so a later line cannot replace a cell.
    """
    out = {}
    keep = False
    world = size = score = None
    for line in text.splitlines():
        if line.startswith("CELL "):
            parts = dict(piece.split("=", 1) for piece in line.split() if "=" in piece)
            world = parts.get("world")
            size = int(parts["size"]) if "size" in parts else None
            keep = parts.get("gap") == "none" and parts.get("how") == "-"
            score = None
            continue
        if line.startswith("READ ") or line.startswith("HEADLINE ") or line.startswith("CHECK "):
            keep = False
            continue
        if not keep:
            continue
        if line.startswith("SCORE "):
            score = line.split()[1]
            continue
        if score is None or not line:
            continue
        tokens = line.split()
        comp = tokens[0]
        if comp not in runs.ORDER:
            continue
        out[(world, size, score, comp)] = int(tokens[1].split("/")[0])
    return out


def _scores_of(world, size, runs_pub):
    """Scores the matched file prints for this cue world. Lq files are buzz only."""
    if world in ("W0", "W1"):
        return tuple(
            score for score in ("buzz", "click") if (world, size, score, "Zb") in runs_pub
        )
    return ("buzz",)


def _matched_count(world, size, score, comp, runs_pub, between_pub):
    if world in ("W0", "W1"):
        return between.deciding_count(runs_pub[(world, size, score, comp)])
    return between_pub[(world, size, score, comp)]


def check_a(results, published):
    """Both counts in output.txt. The header is this task's. A mismatch stops the run."""
    ok, lines = between.check_a(results, published)
    lines[0] = "tag-ref-mismatch checks"
    return ok, lines


def check_c(result, runs_pub, between_pub):
    """Every comparison except Rf matches the published matched cell. Rf may differ.

    The count is the deciding count: nearer side for a band, the only count for
    Zb, Zf, Zs and Zt. The plan's far-from-zero count is not this comparison.
    """
    cell = result.cell
    lines = []
    ok = True
    compared = 0
    for score in _scores_of(cell["world"], cell["size"], runs_pub):
        for comp in runs.ORDER:
            try:
                want = _matched_count(cell["world"], cell["size"], score, comp, runs_pub, between_pub)
            except KeyError:
                ok = False
                lines.append(
                    f"CHECK C group={cell['group']} cue={cell['world']} ref={cell['ref']} "
                    f"size={cell['size']} score={score} {comp} missing FAIL"
                )
                continue
            got = between.hits_of(result, score, comp)
            if comp == "Rf":
                lines.append(
                    f"CHECK C group={cell['group']} cue={cell['world']} ref={cell['ref']} "
                    f"size={cell['size']} score={score} Rf {got}/{want} allowed"
                )
                continue
            compared += 1
            match = got == want
            ok = ok and match
            lines.append(
                f"CHECK C group={cell['group']} cue={cell['world']} ref={cell['ref']} "
                f"size={cell['size']} score={score} {comp} {got}/{want} "
                f"{'PASS' if match else 'FAIL'}"
            )
    return ok, compared, lines


def _listener_names(data):
    return [listener for _t0, listener, _members in data["encounters"]]


def listener_mean(block):
    """Mean of one listener's stranger means. A stranger with no cue is nan and is left out."""
    values = np.asarray(block, dtype=np.float64)
    kept = values[np.isfinite(values)]
    if kept.size == 0:
        return None
    return float(kept.mean())


def _fmt_score(value):
    if value is None:
        return "undefined"
    return f"{value:+.6f}"


def format_scores(data):
    """No study. The mean buzz score of a cue list, over the listeners, for both exposures."""
    lines = []
    listeners = _listener_names(data)
    for world in SCORE_WORLDS:
        for exposure in (False, True):
            values = []
            for listener in listeners:
                block = data["means"][(listener, world, KIND, exposure)]["buzz"]
                values.append(listener_mean(block))
            kept = [value for value in values if value is not None]
            if kept:
                mean = float(np.mean(np.asarray(kept, dtype=np.float64)))
                low = float(np.min(np.asarray(kept, dtype=np.float64)))
                high = float(np.max(np.asarray(kept, dtype=np.float64)))
            else:
                mean = low = high = None
            label = "yes" if exposure else "no"
            lines.append(
                f"SCORE world={world} exposure={label} n={len(kept)} "
                f"mean={_fmt_score(mean)} min={_fmt_score(low)} max={_fmt_score(high)}"
            )
    return lines


def _banner(cell):
    last = cell["base"] + cell["count"] - 1
    return (
        f"CELL group={cell['group']} cue={cell['world']} ref={cell['ref']} "
        f"size={cell['size']} gap=none how=- share=- "
        f"studies={cell['count']} sets={cell['n_sets']} seeds={cell['base']}-{last}"
    )


def format_cell(result):
    """Buzz only. One deciding count per comparison, in runs.ORDER."""
    cell = result.cell
    lines = [_banner(cell), "SCORE buzz"]
    n = len(result.p["buzz"]["Zb"]["plan"])
    for comp in runs.ORDER:
        k = between.hits_of(result, "buzz", comp)
        lines.append(f"{comp} {tb._fmt_rate(k, n, RATE)}")
    return lines


def _cue_worlds(group, level):
    if level == 0:
        return ("W0",)
    if level == 100:
        return ("W1",)
    return (f"L{level}a", f"L{level}b")


def _draw_counts(group, size, level, by_key, runs_pub, between_pub, matched):
    """Rf counts of the draws at one level. `matched` reads the published cells."""
    draws = []
    for world in _cue_worlds(group, level):
        if matched:
            k = _matched_count(world, size, "buzz", "Rf", runs_pub, between_pub)
        else:
            k = between.hits_of(by_key[(group, world, size)], "buzz", "Rf")
        draws.append((world, k))
    return draws


def _level_line(prefix, draws):
    words = [word_of(k, runs.NULL_N) for _world, k in draws]
    level, disagree = level_word(words)
    if len(draws) == 2:
        mean = (draws[0][1] + draws[1][1]) / 2.0
    else:
        mean = float(draws[0][1])
    detail = " ".join(f"{world} {k}/{runs.NULL_N} {word}" for (world, k), word in zip(draws, words))
    mark = " the draws disagree" if disagree else ""
    return level, mean, f"{prefix}{mark} mean={mean:.1f} {detail}"


def format_reading(results, runs_pub, between_pub):
    by_key = {(result.cell["group"], result.cell["world"], result.cell["size"]): result for result in results}
    lines = []
    headlines = []
    firsts = []
    for size in (29, 7):
        for group in ("clock", "hunt", "other"):
            lines.append(f"READ group={group} size={size}")
            words = []
            count_by_level = {}
            for level in GROUP_LEVELS[group]:
                new_draws = _draw_counts(group, size, level, by_key, runs_pub, between_pub, False)
                old_draws = _draw_counts(group, size, level, by_key, runs_pub, between_pub, True)
                new_word, new_mean, new_detail = _level_line("word=" , new_draws)
                # _level_line already starts with the word. Rebuild with both sides visible.
                old_word, _old_mean, old_detail = _level_line("", old_draws)
                words.append(new_word)
                count_by_level[level] = new_mean
                mark = " the draws disagree" if "the draws disagree" in new_detail else ""
                # new_detail is "word=holds mean=... detail" or with the mark inside from _level_line.
                # Print a stable line instead of reparsing that string.
                new_body = " ".join(
                    f"{world} {k}/{runs.NULL_N} {word_of(k, runs.NULL_N)}" for world, k in new_draws
                )
                old_body = " ".join(
                    f"{world} {k}/{runs.NULL_N} {word_of(k, runs.NULL_N)}" for world, k in old_draws
                )
                new_mark = " the draws disagree" if level_word(
                    [word_of(k, runs.NULL_N) for _w, k in new_draws]
                )[1] else ""
                lines.append(
                    f"LEVEL {level} word={new_word}{new_mark} matched={old_word} "
                    f"{new_body} | matched {old_body}"
                )
            lines.append(f"FIRST group={group} size={size} {first_too_generous(GROUP_LEVELS[group], words)}")
            lines.append(f"MOVE group={group} size={size} {move_of(group, count_by_level)}")
            firsts.append((group, size, words))
            if size == 29 and group == "clock":
                for level in (50, 75):
                    headlines.append((group, level, words[GROUP_LEVELS[group].index(level)]))
            if size == 29 and group in ("hunt", "other"):
                for level in (50, 75):
                    headlines.append((group, level, words[GROUP_LEVELS[group].index(level)]))
    # Headlines after both sizes, clock first, as the plan reads them.
    # The loop above appended clock's size-29 headlines first, then hunt, then other,
    # because group order is clock, hunt, other and size 29 is first. Size 7 is not a headline.
    for group, level, word in headlines:
        flag = "yes" if word == "too-generous" else "no"
        # matched word is on the LEVEL line. Repeat it here from a fresh combine.
        lines.append(f"HEADLINE size=29 group={group} at={level} word={word} too-generous={flag}")
    return lines


def _write(path, lines):
    path.write_text("\n".join(lines) + "\n")


def _remove(path):
    if path.exists():
        path.unlink()


def _trimmed(cells, n):
    out = []
    for cell in cells:
        copied = dict(cell)
        copied["count"] = n
        out.append(copied)
    return out


def load_published(runs_text, between_text):
    return between.parse_published(runs_text), parse_between_deciding(between_text)


def cmd_smoke(n, directory, jobs, runner=None):
    if n < 1:
        raise SystemExit("smoke N must be at least 1")
    if runner is None:
        tb.ensure()
        between.install_worlds(tb.ensure())
    cells = _trimmed(matched_cells() + new_cells(), n)
    started = time.perf_counter()
    results = (runner or execute)(cells, jobs)
    wall = time.perf_counter() - started
    lines = [
        "tag-ref-mismatch smoke",
        f"first={n} jobs={jobs} wall_s={wall:.3f}",
        "These are the first studies of each cell. They are not a false-alarm count of a cell.",
    ]
    for result in results:
        cell = result.cell
        last = cell["base"] + cell["count"] - 1
        lines.append(
            f"SMOKE group={cell['group']} cue={cell['world']} ref={cell['ref']} "
            f"size={cell['size']} seeds={cell['base']}-{last} studies={cell['count']}"
        )
        for comp in runs.ORDER:
            k = between.hits_of(result, "buzz", comp)
            lines.append(f"SMOKE {comp} {k}/{cell['count']}")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    _write(directory / "smoke.txt", lines)
    print("\n".join(lines), flush=True)
    return 0


def cmd_full(jobs, runner=None, data=None, runs_text=None, between_text=None, checks_path=None, result_path=None):
    checks_path = CHECKS_TXT if checks_path is None else Path(checks_path)
    result_path = MISMATCH_TXT if result_path is None else Path(result_path)
    if runs_text is None:
        runs_text = RUNS_TXT.read_text()
    if between_text is None:
        between_text = BETWEEN_TXT.read_text()
    runs_pub, between_pub = load_published(runs_text, between_text)
    if runner is None and data is None:
        data = tb.ensure()
        between.install_worlds(data)
    run = runner or execute

    matched = run(matched_cells(), jobs)
    ok, lines = check_a(matched, runs_pub)
    _write(checks_path, lines)
    print("\n".join(lines), flush=True)
    if not ok:
        _remove(result_path)
        return 2

    if data is None:
        data = tb.ensure()
        between.install_worlds(data)
    score_lines = format_scores(data)
    print("\n".join(score_lines), flush=True)

    new_results = []
    compared = 0
    failed = False
    for cell in new_cells():
        got = run([cell], jobs)
        ok_c, n_compared, clines = check_c(got[0], runs_pub, between_pub)
        compared += n_compared
        lines.extend(clines)
        if not ok_c:
            failed = True
            lines.append(f"CHECK C {compared} FAIL")
            lines.append("STOP a comparison other than Rf did not match; no result file")
            _write(checks_path, lines)
            print("\n".join(clines), flush=True)
            _remove(result_path)
            return 2
        new_results.append(got[0])
        print("\n".join(clines), flush=True)
    lines.append(f"CHECK C {compared} PASS")
    _write(checks_path, lines)

    body = ["tag-ref-mismatch", "CHECK A PASS"]
    body.extend(score_lines)
    for result in new_results:
        body.extend(format_cell(result))
    body.extend(format_reading(new_results, runs_pub, between_pub))
    _write(result_path, body)
    print("\n".join(body), flush=True)
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        raise SystemExit(
            "usage: mismatch.py --smoke N DIR [--jobs K] | mismatch.py [--jobs K]"
        )
    jobs = 1
    smoke_n = None
    smoke_dir = None
    i = 0
    while i < len(argv):
        if argv[i] == "--jobs":
            i += 1
            if i >= len(argv):
                raise SystemExit("usage: --jobs K")
            jobs = int(argv[i])
            if jobs < 1:
                raise SystemExit("jobs must be at least 1")
        elif argv[i] == "--smoke":
            i += 1
            if i + 1 >= len(argv):
                raise SystemExit("usage: --smoke N DIR")
            smoke_n = int(argv[i])
            i += 1
            smoke_dir = argv[i]
        else:
            raise SystemExit(
                "usage: mismatch.py --smoke N DIR [--jobs K] | mismatch.py [--jobs K]"
            )
        i += 1
    if smoke_n is not None:
        return cmd_smoke(smoke_n, smoke_dir, jobs)
    return cmd_full(jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
