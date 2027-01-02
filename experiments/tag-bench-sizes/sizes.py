"""How many encounters Rf needs, at the nominal cut, to find a planted silence.

The rules are in experiments/tag-bench-sizes/plan.md. This file imports the bench,
the nearer-side count, the thinning run and the planted-silence run. It calls their
functions. The study builder is here because the bench's `_picks` refuses every size
except 7 and the number of encounters.

    python3 -I experiments/tag-bench-sizes/test_sizes.py
    python3 -I experiments/tag-bench-sizes/sizes.py --smoke 10 DIR
    python3 -I experiments/tag-bench-sizes/sizes.py --jobs 4

Each study is a function of its seed. checks.txt and sizes.txt do not depend on the
number of workers. Smoke output is not a result.
"""

import os

# Before numpy, which the imported run loads. One thread keeps a sum in the same order.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-onset-bench"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-bench-runs"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-bench-plants"))

import plants  # noqa: E402
import rank  # noqa: E402
import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

if runs.rank_p is not rank.rank_p:
    raise RuntimeError("runs.rank_p is not rank.rank_p")

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
SIZES_TXT = HERE / "sizes.txt"
PUBLISHED = HERE.parent / "tag-bench-plants" / "plant.txt"

WORLDS = ("W0", "W1")
SHARES = (0.1, 0.2, 0.5)
SIZES = (7, 10, 14, 20, 29, "29r")
LADDER_SIZES = (7, 10, 14, 20, 29)
NEW_SIZES = (10, 14, 20, "29r")
COMPS = ("Tn", "In", "Zt", "Mp", "Rf")
OLD_SIZES = (7, 29)
OLD_SHARES = (0.2, 0.5)
NULL_N = 2000
PLANT_N = 1000
SETS = 200
BAR = 800
NOMINAL = 0.05

_ROW = re.compile(
    r"^(?P<comp>Tn|In|Zt|Mp|Rf) null (?P<null_k>\d+)/(?P<null_n>\d+)"
    r".*? nominal05 (?P<k05>\d+)/(?P<n05>\d+)"
    r".*? nominal10 (?P<k10>\d+)/(?P<n10>\d+)"
    r".*? honest(?:=missing| (?P<hk>\d+)/(?P<hn>\d+).*? cut=(?P<cut>[0-9.]+))"
)


def null_base(world, size):
    """First seed of a null cell. Kept cells are the bench's seeds."""
    key = (world, size)
    if key in runs.NULL_BASE:
        return runs.NULL_BASE[key]
    j = WORLDS.index(world) * len(NEW_SIZES) + NEW_SIZES.index(size)
    return 200000 + 2000 * j


def plant_base(share, world, size):
    """First seed of a planted cell. A cell T-5645 ran keeps that cell's seeds."""
    key = (share, world, size)
    if key in runs.PLANT_BASE:
        return runs.PLANT_BASE[key]
    j = SHARES.index(share) * 12 + WORLDS.index(world) * 6 + SIZES.index(size)
    return 220000 + 1000 * j


def unused_plant_bases():
    """Formula slots whose cell already had seeds. Not the seed of any cell."""
    out = []
    j = 0
    for share in SHARES:
        for world in WORLDS:
            for size in SIZES:
                if (share, world, size) in runs.PLANT_BASE:
                    out.append(220000 + 1000 * j)
                j += 1
    return out


def _cell(world, size, base, count, how, share):
    return {
        "world": world,
        "size": size,
        "base": base,
        "count": count,
        "n_sets": SETS,
        "how": how,
        "share": share,
        "cue": "buzz",
        "exposure": False,
    }


def null_cells():
    """Twelve null cells. Kept sizes first, then the new sizes, world by world."""
    cells = []
    for world in WORLDS:
        for size in OLD_SIZES:
            cells.append(_cell(world, size, null_base(world, size), NULL_N, None, None))
    for world in WORLDS:
        for size in NEW_SIZES:
            cells.append(_cell(world, size, null_base(world, size), NULL_N, None, None))
    return cells


def plant_cells():
    """Thirty-six silences, in share, world, size order."""
    cells = []
    for share in SHARES:
        for world in WORLDS:
            for size in SIZES:
                cells.append(
                    _cell(world, size, plant_base(share, world, size), PLANT_N, "silence", share)
                )
    return cells


def seed_ranges():
    """Inclusive seed ranges of every cell, nulls then plants, in cell order."""
    ranges = []
    for cell in null_cells() + plant_cells():
        ranges.append(
            (
                cell["how"],
                cell["share"],
                cell["world"],
                cell["size"],
                cell["base"],
                cell["base"] + cell["count"] - 1,
            )
        )
    return ranges


def _specs(cell, n=None):
    count = cell["count"] if n is None else min(n, cell["count"])
    out = []
    for i in range(count):
        out.append(
            {
                "seed": cell["base"] + i,
                "world": cell["world"],
                "size": cell["size"],
                "cue": "buzz",
                "how": cell["how"],
                "share": cell["share"],
                "exposure": False,
                "n_sets": cell["n_sets"],
            }
        )
    return out


def draw_encounters(rng, n_enc, size):
    """Encounter indices. Sizes 7 and 29 go through the bench's `_picks`.

    Sizes 10, 14, 20 and 29r are the same `integers` call the bench uses for
    size 7. `_picks` raises on those sizes, which is why the call is here.
    Size 29 does not draw, and `_picks` does not draw either.
    """
    n_enc = int(n_enc)
    if size == 29 or size == "29r":
        if n_enc != 29:
            raise ValueError("sizes 29 and 29r need 29 encounters")
    if size == "29r":
        return [int(i) for i in rng.integers(0, n_enc, size=29)]
    if size in (10, 14, 20):
        return [int(i) for i in rng.integers(0, n_enc, size=size)]
    if size == 7 or size == 29:
        return tb._picks(rng, n_enc, size)
    raise ValueError(f"size must be 7, 10, 14, 20, 29 or 29r, not {size!r}")


def build_study(data, spec):
    """Listeners, strangers and, when asked, a planted record. Stream 0 only.

    The same steps as `tag_onset_bench.build_study`. The encounter draw is the
    only line that differs, and at sizes 7 and 29 that line is `_picks`.
    """
    rng = tb.generator(spec["seed"], 0)
    enc = data["encounters"]
    picks = draw_encounters(rng, len(enc), spec["size"])
    chosen = []
    for i in picks:
        listener = enc[i][1]
        pool = data["pool"][listener]
        stranger = pool[int(rng.integers(0, len(pool)))]
        chosen.append((listener, stranger, pool))
    rows = []
    how, share = spec["how"], spec["share"]
    world, kind, exposure = spec["world"], spec["cue"], spec["exposure"]
    for listener, stranger, pool in chosen:
        if exposure and listener in data["prefix"]:
            tag = data["prefix"][listener]
        else:
            tag = data["tags"][listener]
        cues = data["cache"][(listener, stranger, world, kind, exposure)]
        alt_cues = [data["cache"][(listener, other, world, kind, exposure)] for other in pool]
        if how:
            buzz, click = tb.plant_counts(tag, cues, rng, how, share)
            alt_mean = None
        else:
            buzz, click = tag.buzz, tag.click
            alt_mean = data["means"][(listener, world, kind, exposure)]
        rows.append(tb.Row(tag, cues, buzz, click, alt_cues, alt_mean, kind, stranger))
    return rows


def score_buzz(rows, seed, n_sets):
    """Nearer-side p of Tn, In, Mp and Rf, and the t-test Zt. Buzz score only."""
    runs.install_band()
    runs._SINK.ranks = []
    try:
        block = tb._evaluate_score(rows, seed, n_sets, "buzz")
        ranks = list(runs._SINK.ranks)
    finally:
        runs._SINK.ranks = None
    nearer, cursor = runs._consume_ranks(ranks, 0, block)
    if cursor != len(ranks):
        raise RuntimeError(f"band count {len(ranks)} did not match the comparisons")
    means = []
    for row in rows:
        value = row.mean("buzz")
        if value is not None:
            means.append(value)
    out = {name: nearer[name] for name in ("Tn", "In", "Mp", "Rf")}
    out["Zt"] = runs.student_p(means)
    return out


def one_study(spec):
    data = tb.ensure()
    rows = build_study(data, spec)
    return {
        "seed": spec["seed"],
        "p": score_buzz(rows, spec["seed"], spec["n_sets"]),
        "cues": int(sum(len(row.cues) for row in rows)),
    }


def run_list(specs, jobs):
    """Run studies. The caller sorts each cell by seed before reducing it."""
    if not specs:
        return []
    tb.ensure()
    runs._prebuild()
    runs.install_band()
    print(f"running {len(specs)} studies on {jobs} workers", file=sys.stderr, flush=True)

    def consume(mapper, n):
        out = []
        for i, payload in enumerate(mapper, start=1):
            out.append(payload)
            if i % 100 == 0 or i == n:
                print(f"progress {i}/{n}", file=sys.stderr, flush=True)
        return out

    if jobs <= 1:
        return consume((one_study(spec) for spec in specs), len(specs))
    try:
        pool = ProcessPoolExecutor(
            max_workers=jobs, mp_context=get_context("fork"), initializer=tb._worker_init
        )
    except (PermissionError, OSError) as exc:
        print(
            f"process pool unavailable ({exc.__class__.__name__}); using threads",
            file=sys.stderr,
            flush=True,
        )
        pool = ThreadPoolExecutor(max_workers=jobs)
    with pool:
        return consume(pool.map(one_study, specs, chunksize=4), len(specs))


class CellResult:
    def __init__(self, cell):
        self.cell = cell
        self.p = {comp: [] for comp in COMPS}
        self.cues = []

    def add(self, payload):
        self.cues.append(payload["cues"])
        for comp in COMPS:
            self.p[comp].append(payload["p"][comp])


def _reduce(cells, payloads, offset):
    results = []
    cursor = offset
    for cell in cells:
        count = cell["ran"]
        got = payloads[cursor:cursor + count]
        cursor += count
        got.sort(key=lambda payload: payload["seed"])
        expected = list(range(cell["base"], cell["base"] + count))
        if [payload["seed"] for payload in got] != expected:
            raise RuntimeError(f"seeds for {cell['world']} size {cell['size']} are not the cell")
        result = CellResult(cell)
        for payload in got:
            result.add(payload)
        results.append(result)
    return results, cursor


def _execute(cells, jobs, n=None):
    specs = []
    runnable = []
    for cell in cells:
        chunk = _specs(cell, n)
        cell = dict(cell)
        cell["ran"] = len(chunk)
        runnable.append(cell)
        specs.extend(chunk)
    payloads = run_list(specs, jobs)
    if len(payloads) != len(specs):
        raise RuntimeError("study count does not match the cells")
    results, cursor = _reduce(runnable, payloads, 0)
    if cursor != len(payloads):
        raise RuntimeError("reduce did not consume the studies")
    return results


def _pct(k, n):
    return f"{k}/{n} {100.0 * k / n:6.2f}%"


def comparison_line(comp, null_ps, planted_ps):
    """One comparison. The nominal share at .05 carries its own Wilson limits."""
    n0 = len(null_ps)
    k0 = runs._hits(null_ps, NOMINAL)
    lo, hi, word = tb._rate_word(k0, n0, NOMINAL)
    n1 = len(planted_ps)
    k05 = runs._hits(planted_ps, NOMINAL)
    k10 = runs._hits(planted_ps, 0.10)
    lo5, hi5 = tb.wilson(k05, n1)
    line = (
        f"{comp} null {_pct(k0, n0)} Wilson z=1.96 {100 * lo:7.4f}-{100 * hi:7.4f} {word} "
        f"nominal05 {_pct(k05, n1)} Wilson z=1.96 {100 * lo5:7.4f}-{100 * hi5:7.4f} "
        f"nominal10 {_pct(k10, n1)}"
    )
    hit = plants.honest_hit(null_ps, planted_ps)
    if hit is None:
        return line + " honest=missing"
    k, n, cut, _share = hit
    return line + f" honest {_pct(k, n)} cut={cut:.6f}"


def _usable(null_k, null_n):
    """Not too generous. Too strict still counts as usable."""
    _lo, _hi, word = tb._rate_word(null_k, null_n, NOMINAL)
    return word != "too-generous"


def ladder_line(world, share, rows):
    """The five ladder sizes for Rf. `29r` is skipped. Any other size is an error.

    Shares are in order when the nominal counts do not fall. The smallest is the
    first size that is enough, even when a later size is not. Nothing is smoothed.
    """
    by = {}
    for row in rows:
        size = row["size"]
        if size == "29r":
            continue
        if size not in LADDER_SIZES:
            raise ValueError(f"unknown ladder size {size!r}")
        if size in by:
            raise ValueError(f"repeated ladder size {size!r}")
        by[size] = row
    if set(by) != set(LADDER_SIZES):
        raise ValueError("a ladder size is missing")
    pieces = [f"LADDER world={world} share={share:.1f} Rf"]
    counts = []
    smallest = None
    for size in LADDER_SIZES:
        row = by[size]
        k = row["nominal_k"]
        n = row["nominal_n"]
        if n != PLANT_N:
            raise ValueError(f"planted studies are {PLANT_N}, not {n}")
        usable = _usable(row["null_k"], row["null_n"])
        enough = usable and k >= BAR
        pieces.append(
            f"{size}={k}/{n} {'usable' if usable else 'not-usable'} "
            f"{'enough' if enough else 'not-enough'}"
        )
        counts.append(k)
        if enough and smallest is None:
            smallest = size
    in_order = all(counts[i] <= counts[i + 1] for i in range(len(counts) - 1))
    smallest_txt = "not-by-29" if smallest is None else str(smallest)
    pieces.append(f"order={'in' if in_order else 'out'}")
    pieces.append(f"smallest={smallest_txt}")
    return " ".join(pieces)


def _header(result):
    cell = result.cell
    last = cell["base"] + cell["count"] - 1
    cues = sum(result.cues) / len(result.cues)
    return (
        f"CELL world={cell['world']} size={cell['size']} gap=none "
        f"how=silence share={cell['share']:.1f} studies={cell['count']} sets={cell['n_sets']} "
        f"seeds={cell['base']}-{last} cues={cues:.1f}"
    )


def _index_null(results):
    return {(result.cell["world"], result.cell["size"]): result for result in results}


def _index_plant(results):
    return {
        (result.cell["share"], result.cell["world"], result.cell["size"]): result
        for result in results
    }


def sizes_lines(null_by, plant_by):
    """Planted cells in table order, then one ladder line per world and silence."""
    lines = []
    for cell in plant_cells():
        result = plant_by[(cell["share"], cell["world"], cell["size"])]
        null = null_by[(cell["world"], cell["size"])]
        lines.append(_header(result))
        for comp in COMPS:
            lines.append(comparison_line(comp, null.p[comp], result.p[comp]))
    for share in SHARES:
        for world in WORLDS:
            rows = []
            for size in SIZES:
                result = plant_by[(share, world, size)]
                null = null_by[(world, size)]
                rows.append(
                    {
                        "size": size,
                        "nominal_k": runs._hits(result.p["Rf"], NOMINAL),
                        "nominal_n": len(result.p["Rf"]),
                        "null_k": runs._hits(null.p["Rf"], NOMINAL),
                        "null_n": len(null.p["Rf"]),
                    }
                )
            lines.append(ladder_line(world, share, rows))
    return lines


def _parts(line):
    return dict(piece.split("=", 1) for piece in line.split() if "=" in piece)


def parse_published(text):
    """Unthinned silence lines of plant.txt. A thinned cell is not stored.

    The key is (world, size, share, comparison). Share stays the header text.
    """
    out = {}
    cell = None
    for line in text.splitlines():
        if line.startswith("CELL "):
            parts = _parts(line)
            keep = (
                parts.get("gap") == "none"
                and parts.get("how") == "silence"
                and parts.get("world") in WORLDS
                and parts.get("size") in ("7", "29")
            )
            if keep:
                cell = (parts["world"], int(parts["size"]), parts["share"])
            else:
                cell = None
            continue
        if cell is None:
            continue
        matched = _ROW.match(line)
        if not matched:
            continue
        out[cell + (matched.group("comp"),)] = {
            "null_k": int(matched.group("null_k")),
            "null_n": int(matched.group("null_n")),
            "k05": int(matched.group("k05")),
            "n05": int(matched.group("n05")),
            "k10": int(matched.group("k10")),
            "n10": int(matched.group("n10")),
            "honest_k": None if matched.group("hk") is None else int(matched.group("hk")),
            "honest_n": None if matched.group("hn") is None else int(matched.group("hn")),
            "cut": matched.group("cut"),
        }
    return out


def _flag(ok):
    return "PASS" if ok else "FAIL"


def check_a(results, published):
    """The four kept nulls, five comparisons. Always twenty lines."""
    by = _index_null(results)
    lines = []
    ok = True
    for world in WORLDS:
        for size in OLD_SIZES:
            result = by.get((world, size))
            for comp in COMPS:
                got_k = None if result is None else runs._hits(result.p[comp], NOMINAL)
                got_n = None if result is None else len(result.p[comp])
                left = "missing" if got_k is None else f"{got_k}/{got_n}"
                one = published.get((world, size, "0.2", comp))
                two = published.get((world, size, "0.5", comp))
                if one is None or two is None:
                    right = "missing"
                    passed = False
                elif (one["null_k"], one["null_n"]) != (two["null_k"], two["null_n"]):
                    right = "split"
                    passed = False
                else:
                    right = f"{one['null_k']}/{one['null_n']}"
                    passed = (
                        got_k == one["null_k"]
                        and got_n == one["null_n"]
                        and one["null_n"] == NULL_N
                    )
                lines.append(
                    f"CHECK A world={world} size={size} {comp} null {left} published={right} {_flag(passed)}"
                )
                ok = ok and passed
    return ok, lines


def _count_token(k):
    return "missing" if k is None else str(k)


def _cut_token(cut):
    if cut is None:
        return "missing"
    if isinstance(cut, str):
        return cut
    return f"{cut:.6f}"


def check_b(nulls, planted, published):
    """The eight kept silences, five comparisons. Always forty lines."""
    null_by = _index_null(nulls)
    plant_by = _index_plant(planted)
    lines = []
    ok = True
    for share in OLD_SHARES:
        for world in WORLDS:
            for size in OLD_SIZES:
                result = plant_by.get((share, world, size))
                null = null_by.get((world, size))
                share_txt = f"{share:.1f}"
                for comp in COMPS:
                    pub = published.get((world, size, share_txt, comp))
                    if result is None or null is None:
                        got05 = got10 = got_h = got_c = None
                    else:
                        planted_ps = result.p[comp]
                        null_ps = null.p[comp]
                        got05 = runs._hits(planted_ps, NOMINAL)
                        got10 = runs._hits(planted_ps, 0.10)
                        hit = plants.honest_hit(null_ps, planted_ps)
                        if hit is None:
                            got_h, got_c = None, None
                        else:
                            got_h, got_n, got_c, _share = hit
                            if got_n != PLANT_N:
                                got_h = None
                    if pub is None:
                        right05 = right10 = right_h = right_c = "missing"
                        passed = False
                    else:
                        right05 = str(pub["k05"])
                        right10 = str(pub["k10"])
                        right_h = _count_token(pub["honest_k"])
                        right_c = _cut_token(pub["cut"])
                        n_ok = pub["n05"] == PLANT_N and pub["n10"] == PLANT_N
                        if pub["honest_k"] is None:
                            h_ok = pub["cut"] is None and got_h is None and got_c is None
                        else:
                            h_ok = (
                                pub["honest_n"] == PLANT_N
                                and got_h == pub["honest_k"]
                                and _cut_token(got_c) == pub["cut"]
                            )
                        passed = (
                            n_ok
                            and got05 == pub["k05"]
                            and got10 == pub["k10"]
                            and h_ok
                        )
                    lines.append(
                        f"CHECK B world={world} size={size} share={share_txt} {comp} "
                        f"at05 {_count_token(got05)}/{right05} "
                        f"at10 {_count_token(got10)}/{right10} "
                        f"honest={_count_token(got_h)}/{right_h} "
                        f"cut={_cut_token(got_c)}/{right_c} {_flag(passed)}"
                    )
                    ok = ok and passed
    return ok, lines


def _write(path, lines):
    path.write_text("\n".join(lines) + "\n")


def _drop_sizes():
    if SIZES_TXT.exists():
        SIZES_TXT.unlink()


def full_run(jobs):
    """Checks A and B on the kept cells, then the new cells, then both files."""
    nulls = null_cells()
    planted = plant_cells()
    old_null = [cell for cell in nulls if cell["size"] in OLD_SIZES]
    new_null = [cell for cell in nulls if cell["size"] not in OLD_SIZES]
    old_plant = [
        cell for cell in planted if cell["share"] in OLD_SHARES and cell["size"] in OLD_SIZES
    ]
    old_ids = {id(cell) for cell in old_plant}
    new_plant = [cell for cell in planted if id(cell) not in old_ids]
    if (len(old_null), len(new_null), len(old_plant), len(new_plant)) != (4, 8, 8, 28):
        raise RuntimeError("the kept and new cells are not 4, 8, 8 and 28")

    published = parse_published(PUBLISHED.read_text())
    null_results = _execute(old_null, jobs)
    a_ok, a_lines = check_a(null_results, published)
    check_lines = ["tag-bench-sizes checks"] + a_lines
    if not a_ok:
        check_lines.append("STOP check A failed; no planted cell was run")
        _write(CHECKS_TXT, check_lines)
        _drop_sizes()
        print("\n".join(check_lines), flush=True)
        return 2

    old_results = _execute(old_plant, jobs)
    b_ok, b_lines = check_b(null_results, old_results, published)
    check_lines.extend(b_lines)
    if not b_ok:
        check_lines.append("STOP check B failed; no new cell was run")
        _write(CHECKS_TXT, check_lines)
        _drop_sizes()
        print("\n".join(check_lines), flush=True)
        return 2

    null_results.extend(_execute(new_null, jobs))
    plant_results = old_results + _execute(new_plant, jobs)
    _write(CHECKS_TXT, check_lines)
    _write(SIZES_TXT, sizes_lines(_index_null(null_results), _index_plant(plant_results)))
    print("\n".join(check_lines), flush=True)
    return 0


# The smoke run swaps `one_study` for `_timed_study`. A nested function does not
# pickle into a process pool, so the wrapper stays at module level.
_PLAIN_STUDY = None


def _timed_study(spec):
    """`one_study` plus its own seconds. The seconds are not a result."""
    started = time.perf_counter()
    payload = _PLAIN_STUDY(spec)
    payload["seconds"] = time.perf_counter() - started
    return payload


def _smoke_header(cell, count):
    last = cell["base"] + count - 1
    share = "-" if cell["share"] is None else f"{cell['share']:.1f}"
    how = "-" if cell["how"] is None else cell["how"]
    return (
        f"CELL world={cell['world']} size={cell['size']} gap=none "
        f"how={how} share={share} studies={count} seeds={cell['base']}-{last}"
    )


def _study_line(payload):
    parts = [f"seed={payload['seed']}", f"seconds={payload['seconds']:.6f}"]
    for comp in COMPS:
        parts.append(f"{comp}={payload['p'][comp]:.6f}")
    return " ".join(parts)


def smoke(n, directory, jobs):
    """The first n studies of every cell. Writes DIR only, not checks.txt or sizes.txt."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    cells = null_cells() + plant_cells()
    specs = []
    runnable = []
    for cell in cells:
        chunk = _specs(cell, n)
        specs.extend(chunk)
        runnable.append((cell, len(chunk)))
    # Timed studies. run_list calls one_study, so the name is swapped for this call.
    global one_study, _PLAIN_STUDY
    saved = one_study
    _PLAIN_STUDY = saved
    one_study = _timed_study
    try:
        payloads = run_list(specs, jobs)
    finally:
        one_study = saved
    if len(payloads) != len(specs):
        raise RuntimeError("smoke study count does not match the cells")
    blocks = [f"SMOKE studies={n}"]
    timing = [f"SMOKE timing studies={n}"]
    cursor = 0
    all_seconds = []
    for cell, count in runnable:
        got = payloads[cursor:cursor + count]
        cursor += count
        got.sort(key=lambda payload: payload["seed"])
        header = _smoke_header(cell, count)
        blocks.append(header)
        seconds = []
        for payload in got:
            blocks.append(_study_line(payload))
            seconds.append(payload["seconds"])
        mean = sum(seconds) / len(seconds) if seconds else 0.0
        timing.append(header)
        timing.append(f"MEAN seconds={mean:.6f} studies={count} total={sum(seconds):.6f}")
        all_seconds.extend(seconds)
    if cursor != len(payloads):
        raise RuntimeError("smoke did not consume the studies")
    total = sum(all_seconds)
    mean = total / len(all_seconds) if all_seconds else 0.0
    timing.append(f"ALL seconds mean={mean:.6f} studies={len(all_seconds)} total={total:.6f}")
    _write(directory / "studies.txt", blocks)
    _write(directory / "timing.txt", timing)
    print("\n".join(timing), flush=True)
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    jobs = None
    smoke_n = None
    smoke_dir = None
    i = 0
    usage = "usage: sizes.py --smoke N DIR [--jobs K] | sizes.py --jobs K"
    while i < len(argv):
        if argv[i] == "--jobs":
            i += 1
            jobs = max(1, int(argv[i]))
        elif argv[i] == "--smoke":
            i += 1
            smoke_n = int(argv[i])
            i += 1
            smoke_dir = argv[i]
        else:
            raise SystemExit(usage)
        i += 1
    if smoke_n is not None:
        if smoke_n < 1:
            raise SystemExit("smoke N is at least 1")
        return smoke(smoke_n, smoke_dir, 1 if jobs is None else jobs)
    if jobs is None:
        raise SystemExit(usage)
    return full_run(jobs)


if __name__ == "__main__":
    sys.exit(main())
