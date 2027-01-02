"""Made-up worlds between the clock and hunts locked by number.

The rules are in experiments/tag-world-between/plan.md. This file imports the bench
and experiments/tag-bench-runs/runs.py and calls their functions. It does not copy them.

    python3 -I experiments/tag-world-between/test_between.py
    python3 -I experiments/tag-world-between/between.py worlds
    python3 -I experiments/tag-world-between/between.py --smoke N DIR --jobs K
    python3 -I experiments/tag-world-between/between.py --jobs K

`worlds` runs no study. `--jobs` runs the published null cells and then the twelve
new cells. One study is a function of its seed. checks.txt and between.txt do not
depend on the number of workers.
"""

import os

# Before numpy. runs.py sets the same limits, which is too late if numpy is already loaded.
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

import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

HERE = Path(__file__).resolve().parent
WORLDS_TXT = HERE / "worlds.txt"
CHECKS_TXT = HERE / "checks.txt"
BETWEEN_TXT = HERE / "between.txt"

RATE = 0.05
KIND = "buzz"
DRAW_OF = {"a": 0, "b": 1}
LEVELS = (0, 25, 50, 75, 100)
# n counts L25a, L25b, L50a, L50b, L75a, L75b, and inside a world size 7 then 29.
NEW_WORLDS = ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b")
WORLD_ORDER = ("L0a", "L0b", "L25a", "L25b", "L50a", "L50b", "L75a", "L75b", "L100a", "L100b")
ENDPOINT = {"L0a": "W0", "L0b": "W0", "L100a": "W1", "L100b": "W1"}
PUBLISHED_FILE = ROOT / "experiments" / "tag-bench-runs" / "output.txt"

# Inclusive ranges of study seeds already used on main. 300000 to 323999 meets none of them.
# Onset-flip's studies are 10,000,000 to 15,704,999, not a span from 0.
# 9,900,000 to 9,900,999 is the onset-flip timing exclusion.
OCCUPIED = (
    (0, 27999),
    (71007, 71007),
    (71029, 71029),
    (72007, 72007),
    (72029, 72029),
    (10000, 14999),
    (100000, 100999),
    (102000, 102999),
    (104000, 104999),
    (106000, 106999),
    (108000, 108999),
    (110000, 110999),
    (112000, 112999),
    (114000, 114999),
    (116000, 116999),
    (118000, 118999),
    (120000, 120999),
    (122000, 122999),
    (124000, 124999),
    (126000, 126999),
    (128000, 128999),
    (130000, 130999),
    (800000, 804999),
    (2000000, 2003999),
    (3000000, 3003999),
    (9900000, 9900999),
    (10000000, 15704999),
    (20000000, 23301999),
    (30000000, 34399999),
)


def tag_positions(names):
    """Positions in the sorted list of tag names. `ind` ascending."""
    order = sorted(names)
    return {name: i for i, name in enumerate(order)}


def draw_u(n, d, i, j):
    """One uniform number per hunt. The same seed is the same draw."""
    return np.random.default_rng([770077, int(d), int(i), int(j)]).random(int(n))


def locked_mask(u, q):
    """Hunt k is locked when u[k] < q/100. A value equal to q/100 is not locked."""
    return np.asarray(u, dtype=np.float64) < (q / 100.0)


def place_buzzes(stranger, listener, u, q):
    """Buzz cues for one pair. Locked hunts use place_hunt. The rest use place_clock.

    Drop rules are the ones cue_indices uses for that buzz's own mapping: a buzz
    outside a hunt is dropped, and a placement of None is dropped. The kept indices
    are sorted with a stable argsort.
    """
    u = np.asarray(u, dtype=np.float64)
    n_hunts = len(stranger.hunts)
    if u.shape != (n_hunts,):
        raise ValueError(f"u has length {u.size}, stranger has {n_hunts} hunts")
    locked = locked_mask(u, q)
    out = []
    for raw, second, hunt in stranger.events:
        if hunt < 0:
            continue
        hunt = int(hunt)
        if hunt >= u.size:
            raise ValueError(f"hunt {hunt} is outside u of length {u.size}")
        if locked[hunt]:
            idx = tb.place_hunt(raw, hunt, stranger, listener)
        else:
            idx = tb.place_clock(second, listener)
        if idx is not None:
            out.append(idx)
    if not out:
        return np.zeros(0, dtype=np.int32)
    arr = np.asarray(out, dtype=np.int32)
    return arr[np.argsort(arr, kind="stable")]


def _world_name(q, draw):
    return f"L{q}{draw}"


def _parse_world(name):
    """L25a -> (25, 0). The draw letter is the last character."""
    draw = name[-1]
    q = int(name[1:-1])
    if draw not in DRAW_OF:
        raise ValueError(name)
    return q, DRAW_OF[draw]


def listener_tag(data, listener, exposure):
    if exposure:
        return data["prefix"].get(listener, data["tags"][listener])
    return data["tags"][listener]


def install_worlds(data):
    """Add Lq cue arrays and means the way prepare adds W0 and W1. Kind is buzz."""
    if data.get("between_installed"):
        return data
    positions = tag_positions(data["tags"])
    if len(positions) != 44:
        raise SystemExit(f"expected 44 tags, got {len(positions)}")
    if len(data["encounters"]) != 29:
        raise SystemExit(f"expected 29 listeners, got {len(data['encounters'])}")
    draws = {}
    for _t0, listener, _members in data["encounters"]:
        for stranger in data["pool"][listener]:
            n_hunts = len(data["tags"][stranger].hunts)
            for d in (0, 1):
                draws[(d, listener, stranger)] = draw_u(
                    n_hunts, d, positions[listener], positions[stranger]
                )
    cache = data["cache"]
    means = data["means"]
    n_arrays = 0
    for name in WORLD_ORDER:
        q, d = _parse_world(name)
        for _t0, listener, _members in data["encounters"]:
            pool = data["pool"][listener]
            for exposure in (False, True):
                grid = listener_tag(data, listener, exposure)
                buzz_m = np.empty(len(pool), dtype=np.float64)
                click_m = np.empty(len(pool), dtype=np.float64)
                for i, stranger in enumerate(pool):
                    cues = place_buzzes(
                        data["tags"][stranger], grid, draws[(d, listener, stranger)], q
                    )
                    cues.flags.writeable = False
                    cache[(listener, stranger, name, KIND, exposure)] = cues
                    buzz_m[i] = tb._mean_or_nan(grid.buzz, cues)
                    click_m[i] = tb._mean_or_nan(grid.click, cues)
                    n_arrays += 1
                block = {"buzz": buzz_m, "click": click_m}
                buzz_m.flags.writeable = False
                click_m.flags.writeable = False
                means[(listener, name, KIND, exposure)] = block
    data["between_installed"] = True
    print(f"installed {n_arrays} cue arrays", file=sys.stderr, flush=True)
    return data


def same_cues(got, want):
    got = np.asarray(got)
    want = np.asarray(want)
    return got.shape == want.shape and got.dtype == want.dtype and np.array_equal(got, want)


def cue_shares(tag, cue_lists):
    """Share of cues on a hunt, or None when that stranger placed no cue."""
    out = []
    for cues in cue_lists:
        cues = np.asarray(cues, dtype=np.int64)
        if cues.size == 0:
            out.append(None)
        else:
            out.append(float(np.mean(tag.hunt_index[cues] >= 0)))
    return out


def mean_share(shares):
    """Mean over strangers that placed a cue. An empty list is left out."""
    kept = [s for s in shares if s is not None]
    if not kept:
        return None
    return float(np.mean(np.asarray(kept, dtype=np.float64)))


def position(s_world, s_w0, s_w1):
    """(s(world) - s(W0)) / (s(W1) - s(W0)). None when the denominator is zero."""
    if s_world is None or s_w0 is None or s_w1 is None:
        return None
    if s_w1 == s_w0:
        return None
    return (s_world - s_w0) / (s_w1 - s_w0)


def summarize(values):
    """Median, minimum and maximum. None entries are left out. Median is numpy.median."""
    kept = [float(v) for v in values if v is not None]
    if not kept:
        return {"n": 0, "median": None, "min": None, "max": None}
    arr = np.asarray(kept, dtype=np.float64)
    return {
        "n": int(arr.size),
        "median": float(np.median(arr)),
        "min": float(arr.min()),
        "max": float(arr.max()),
    }


def _fmt_stat(value):
    if value is None:
        return "undefined"
    return f"{value:.6f}"


def listener_position(data, listener, world):
    """Position of one listener. s(W0) and s(W1) are the bench's own arrays."""
    tag = data["tags"][listener]
    pool = data["pool"][listener]

    def shares(mapping):
        lists = [data["cache"][(listener, stranger, mapping, KIND, False)] for stranger in pool]
        return mean_share(cue_shares(tag, lists))

    return position(shares(world), shares("W0"), shares("W1"))


def endpoint_report(data):
    """Check L0 against W0 and L100 against W1. No study."""
    listeners = [listener for _t0, listener, _m in data["encounters"]]
    pairs = sum(len(data["pool"][listener]) for listener in listeners)
    mismatches = []
    checked = 0
    for listener in listeners:
        for stranger in data["pool"][listener]:
            for exposure in (False, True):
                for world, mapping in ENDPOINT.items():
                    got = data["cache"][(listener, stranger, world, KIND, exposure)]
                    want = data["cache"][(listener, stranger, mapping, KIND, exposure)]
                    checked += 1
                    if not same_cues(got, want):
                        mismatches.append(
                            f"MISMATCH listener={listener} stranger={stranger} "
                            f"exposure={int(exposure)} world={world} mapping={mapping} "
                            f"got={int(np.asarray(got).size)} want={int(np.asarray(want).size)}"
                        )
    ok = not mismatches
    lines = [
        "tag-world-between worlds",
        f"tags=44 listeners=29 pairs={pairs}",
        f"CHECK W {checked - len(mismatches)}/{checked} {'PASS' if ok else 'FAIL'}",
    ]
    if mismatches:
        shown = mismatches[:20]
        lines.extend(shown)
        if len(mismatches) > len(shown):
            lines.append(f"MISMATCH more={len(mismatches) - len(shown)}")
        return False, lines
    for world in WORLD_ORDER:
        lines.append(f"POSITION {world}")
        values = []
        for listener in listeners:
            pos = listener_position(data, listener, world)
            values.append(pos)
            lines.append(f"{listener} {_fmt_stat(pos)}")
        stats = summarize(values)
        lines.append(
            f"SUMMARY {world} n={stats['n']} median={_fmt_stat(stats['median'])} "
            f"min={_fmt_stat(stats['min'])} max={_fmt_stat(stats['max'])}"
        )
    return True, lines


def _cell(world, size, base, count):
    return {
        "world": world,
        "size": size,
        "gap": None,
        "base": base,
        "count": count,
        "n_sets": runs.SETS,
        "how": None,
        "share": None,
        "cue": KIND,
        "exposure": False,
        "busy": False,
    }


def published_cells():
    cells = []
    for world, size in (("W0", 7), ("W0", 29), ("W1", 7), ("W1", 29)):
        cells.append(_cell(world, size, runs.NULL_BASE[(world, size)], runs.NULL_N))
    return cells


def new_cells():
    cells = []
    for n, world in enumerate(NEW_WORLDS):
        for step, size in enumerate((7, 29)):
            index = 2 * n + step
            base = 300000 + 2000 * index
            cells.append(_cell(world, size, base, runs.NULL_N))
    return cells


def new_seed_ranges():
    """Inclusive seed ranges of the twelve new cells, in cell order."""
    out = []
    for cell in new_cells():
        out.append((cell["world"], cell["size"], cell["base"], cell["base"] + cell["count"] - 1))
    return out


def ranges_overlap(a, b):
    """Both pairs are inclusive."""
    return a[0] <= b[1] and b[0] <= a[1]


def parse_published(text):
    """Deciding counts at .05 from tag-bench-runs output, gap none only.

    Zb, Zf, Zs and Zt have one count, stored as plan, with rank None.
    The other comparisons store plan and rank. A later cell with a gap is ignored.
    A Zb-read line is not a comparison.
    """
    out = {}
    keep = False
    world = size = score = None
    wanted = {("W0", 7), ("W0", 29), ("W1", 7), ("W1", 29)}
    for line in text.splitlines():
        if line.startswith("CELL "):
            parts = dict(piece.split("=", 1) for piece in line.split() if "=" in piece)
            world = parts.get("world")
            size = int(parts["size"]) if "size" in parts else None
            keep = parts.get("gap") == "none" and parts.get("how") == "-" and (world, size) in wanted
            score = None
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
        if comp in runs.ZERO or comp == "Zt":
            plan = int(tokens[1].split("/")[0])
            out[(world, size, score, comp)] = {"plan": plan, "rank": None}
        else:
            plan = int(tokens[tokens.index("plan") + 1].split("/")[0])
            rank = int(tokens[tokens.index("rank") + 1].split("/")[0])
            out[(world, size, score, comp)] = {"plan": plan, "rank": rank}
    return out


def word_of(k, n, rate=RATE):
    """The bench's word. _rate_word calls wilson with z = 1.96."""
    _lo, _hi, word = tb._rate_word(k, n, rate)
    return word


def deciding_count(rec):
    """Rank for a band or Mr. The only count for Zb, Zf, Zs and Zt."""
    if rec["rank"] is None:
        return rec["plan"]
    return rec["rank"]


def hits_of(result, score, comp):
    if comp in runs.ZERO or comp == "Zt":
        values = result.p[score][comp]["plan"]
    else:
        values = result.p[score][comp]["rank"]
    return runs._hits(values, RATE)


def _scores_for(world):
    """Same branch as runs._null_scores. A new world is not W0, so buzz only."""
    if world == "W0":
        return ("buzz", "click")
    return ("buzz",)


def check_a(results, published):
    lines = ["tag-world-between checks"]
    matched = 0
    total = 0
    ok = True
    for result in results:
        cell = result.cell
        for score in _scores_for(cell["world"]):
            for comp in runs.ORDER:
                want = published.get((cell["world"], cell["size"], score, comp))
                total += 1
                if want is None:
                    ok = False
                    lines.append(
                        f"CHECK A world={cell['world']} size={cell['size']} score={score} "
                        f"{comp} missing FAIL"
                    )
                    continue
                if comp in runs.ZERO or comp == "Zt":
                    got = runs._hits(result.p[score][comp]["plan"], RATE)
                    match = got == want["plan"]
                    piece = f"{got}/{want['plan']}"
                else:
                    got_plan = runs._hits(result.p[score][comp]["plan"], RATE)
                    got_rank = runs._hits(result.p[score][comp]["rank"], RATE)
                    match = got_plan == want["plan"] and got_rank == want["rank"]
                    piece = f"plan {got_plan}/{want['plan']} rank {got_rank}/{want['rank']}"
                ok = ok and match
                matched += int(match)
                lines.append(
                    f"CHECK A world={cell['world']} size={cell['size']} score={score} "
                    f"{comp} {piece} {'PASS' if match else 'FAIL'}"
                )
    lines.append(f"CHECK A {matched}/{total} {'PASS' if ok else 'FAIL'}")
    if not ok:
        lines.append("STOP a published count did not match; new cells were not run")
    return ok, lines


def combine_level(words):
    """Level word, and whether the draws disagree.

    Too generous if either word is. When the words differ and neither is too
    generous, the level word is `disagree` and the level is not too generous.
    """
    disagree = len(set(words)) > 1
    if any(word == "too-generous" for word in words):
        return "too-generous", disagree
    if disagree:
        return "disagree", True
    return words[0], False


def level_too_generous(words):
    return any(word == "too-generous" for word in words)


def move_word(counts):
    """Rise, fall, or does-not-rise across the five levels. A flat series does not rise."""
    counts = [float(c) for c in counts]
    up = all(counts[i] <= counts[i + 1] for i in range(len(counts) - 1))
    down = all(counts[i] >= counts[i + 1] for i in range(len(counts) - 1))
    if up and counts[-1] > counts[0]:
        return "rise"
    if down and counts[-1] < counts[0]:
        return "fall"
    return "does-not-rise"


def first_too_generous(words):
    for level, word in zip(LEVELS, words):
        if word == "too-generous":
            return str(level)
    return "none"


def _banner(cell):
    last = cell["base"] + cell["count"] - 1
    how = cell["how"] or "-"
    share = "-" if cell["share"] is None else f"{cell['share']:.1f}"
    gap = "none" if cell["gap"] is None else str(cell["gap"])
    return (
        f"CELL world={cell['world']} size={cell['size']} gap={gap} how={how} share={share} "
        f"studies={cell['count']} sets={cell['n_sets']} seeds={cell['base']}-{last}"
    )


def format_cell(result):
    """Buzz only. One deciding count per comparison, in runs.ORDER."""
    cell = result.cell
    lines = [_banner(cell), "SCORE buzz"]
    n = len(result.p["buzz"]["Zb"]["plan"])
    for comp in runs.ORDER:
        k = hits_of(result, "buzz", comp)
        lines.append(f"{comp} {tb._fmt_rate(k, n, RATE)}")
    return lines


def _published_count(published, world, size, comp):
    return deciding_count(published[(world, size, "buzz", comp)])


def format_reading(published, results):
    by_key = {(result.cell["world"], result.cell["size"]): result for result in results}
    lines = []
    level_words = {29: {}, 7: {}}
    for size in (29, 7):
        lines.append(f"READ size={size}")
        for comp in runs.ORDER:
            lines.append(f"COMP {comp}")
            words = []
            counts = []
            for level in LEVELS:
                if level == 0:
                    draws = (("W0", _published_count(published, "W0", size, comp)),)
                elif level == 100:
                    draws = (("W1", _published_count(published, "W1", size, comp)),)
                else:
                    draws = []
                    for draw in ("a", "b"):
                        world = f"L{level}{draw}"
                        k = hits_of(by_key[(world, size)], "buzz", comp)
                        draws.append((world, k))
                draw_words = [word_of(k, runs.NULL_N) for _world, k in draws]
                level_word, disagree = combine_level(draw_words)
                if len(draws) == 2:
                    mean = (draws[0][1] + draws[1][1]) / 2.0
                else:
                    mean = float(draws[0][1])
                counts.append(mean)
                words.append(level_word)
                detail = " ".join(f"{world} {k}/{runs.NULL_N} {word}" for (world, k), word in zip(draws, draw_words))
                mark = " the draws disagree" if disagree else ""
                lines.append(
                    f"LEVEL {level} word={level_word}{mark} mean={mean:.1f} {detail}"
                )
            lines.append(f"FIRST {comp} {first_too_generous(words)}")
            lines.append(f"MOVE {comp} {move_word(counts)}")
            level_words[size][comp] = words
    for level in (50, 75):
        names = [
            comp for comp in runs.ORDER
            if level_words[29][comp][LEVELS.index(level)] != "too-generous"
        ]
        joined = " ".join(names) if names else "none"
        lines.append(f"HEADLINE size=29 at={level} not-too-generous {joined}")
    return lines


def _write(path, lines):
    path.write_text("\n".join(lines) + "\n")


def cmd_worlds():
    data = tb.ensure()
    install_worlds(data)
    _ok, lines = endpoint_report(data)
    _write(WORLDS_TXT, lines)
    print("\n".join(lines), flush=True)
    return 0 if _ok else 2


def _trimmed(cells, n):
    out = []
    for cell in cells:
        copied = dict(cell)
        copied["count"] = n
        out.append(copied)
    return out


def cmd_smoke(n, directory, jobs):
    if n < 1:
        raise SystemExit("smoke N must be at least 1")
    data = tb.ensure()
    install_worlds(data)
    cells = _trimmed(published_cells() + new_cells(), n)
    started = time.perf_counter()
    results = runs._execute(cells, jobs)
    wall = time.perf_counter() - started
    lines = [
        "tag-world-between smoke",
        f"first={n} jobs={jobs} wall_s={wall:.3f}",
        "These are the first studies of each cell. They are not a false-alarm count of a cell.",
    ]
    for result in results:
        cell = result.cell
        last = cell["base"] + cell["count"] - 1
        lines.append(
            f"SMOKE world={cell['world']} size={cell['size']} seeds={cell['base']}-{last} "
            f"studies={cell['count']} score=buzz"
        )
        for comp in runs.ORDER:
            k = hits_of(result, "buzz", comp)
            lines.append(f"SMOKE {comp} {k}/{cell['count']}")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    _write(directory / "smoke.txt", lines)
    print("\n".join(lines), flush=True)
    return 0


def cmd_full(jobs):
    data = tb.ensure()
    install_worlds(data)
    published = parse_published(PUBLISHED_FILE.read_text())
    published_results = runs._execute(published_cells(), jobs)
    ok, lines = check_a(published_results, published)
    _write(CHECKS_TXT, lines)
    print("\n".join(lines), flush=True)
    if not ok:
        if BETWEEN_TXT.exists():
            BETWEEN_TXT.unlink()
        return 2
    new = runs._execute(new_cells(), jobs)
    body = ["tag-world-between", "CHECK A PASS"]
    for result in new:
        body.extend(format_cell(result))
    body.extend(format_reading(published, new))
    _write(BETWEEN_TXT, body)
    print("\n".join(body), flush=True)
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        raise SystemExit(
            "usage: between.py worlds | between.py --smoke N DIR [--jobs K] | between.py [--jobs K]"
        )
    if argv[0] == "worlds":
        if len(argv) != 1:
            raise SystemExit("usage: between.py worlds")
        return cmd_worlds()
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
                "usage: between.py worlds | between.py --smoke N DIR [--jobs K] | between.py [--jobs K]"
            )
        i += 1
    if smoke_n is not None:
        return cmd_smoke(smoke_n, smoke_dir, jobs)
    return cmd_full(jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
