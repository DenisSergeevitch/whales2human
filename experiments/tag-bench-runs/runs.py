"""Thin cue runs on the tag onset bench, and score the nearer side.

The rules are in experiments/tag-bench-runs/plan.md. This file imports the bench
and the nearer-side count. Two helpers repeat the bench with the thinning added:
`build_rows` follows `build_study` and `_means_of` follows `alt_means_of`. Check 1
scores the unthinned cells through the bench's own `build_study`.

    python3 -I experiments/tag-bench-runs/test_runs.py
    python3 -I experiments/tag-bench-runs/runs.py --checks
    python3 -I experiments/tag-bench-runs/runs.py --jobs 4

Each study is a function of its seed. The files do not depend on the number of workers.
"""

import os

# Before numpy. The bench sets the same limits at its own import, which is too late
# once numpy is already loaded. One thread keeps a sum in the same order on every run.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import threading
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-onset-bench"))

import tag_onset_bench as tb  # noqa: E402
from rank import rank_p  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT_TXT = HERE / "output.txt"
CHECKS_TXT = HERE / "checks.txt"
PLANT_TXT = HERE / "plant.txt"

MR_GAP = 240
NULL_N = 2000
PLANT_N = 1000
SETS = 200
# Replaced check 3. Zt is the pass or fail. The bootstrap is the reference.
ZT_N = 10000
ZT_Z = 3.29
ZT_SEED = {7: 71007, 29: 71029}
REF_N = 100000
REF_Z = 1.96
REF_SEED = {7: 72007, 29: 72029}
# The first run's boot_p counts, printed beside the reference. Not recomputed.
FIRST_BOOT = {7: (1348, 10000), 29: (668, 10000)}

# The bench calls band_p ten times per score, in this order, unless Mp has no cue left.
BANDS = ("Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf")
ZERO = ("Zb", "Zf", "Zs")
ORDER = ("Zb", "Zf", "Zs", "Zt", "Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr")
PLANT_ORDER = ("Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf", "Mr", "Zt")
NULL_BASE = {("W0", 7): 0, ("W0", 29): 2000, ("W1", 7): 4000, ("W1", 29): 6000}
# Silence seeds from T-5605: share 0.2 then 0.5, world W0 then W1, size 7 then 29.
PLANT_BASE = {
    (0.2, "W0", 7): 100000,
    (0.2, "W0", 29): 102000,
    (0.2, "W1", 7): 104000,
    (0.2, "W1", 29): 106000,
    (0.5, "W0", 7): 108000,
    (0.5, "W0", 29): 110000,
    (0.5, "W1", 7): 112000,
    (0.5, "W1", 29): 114000,
}

_ORIG_BAND = tb.band_p
_SINK = threading.local()


def _band_and_rank(observed, sets):
    """The bench's count, and the nearer-side count of the same sets, per thread."""
    p = _ORIG_BAND(observed, sets)
    sink = getattr(_SINK, "ranks", None)
    if sink is not None:
        sink.append(rank_p(observed, sets))
    return p


def install_band():
    tb.band_p = _band_and_rank


def sort_cues(cues):
    cues = np.asarray(cues, dtype=np.int64)
    if cues.size == 0:
        return cues
    return cues[np.argsort(cues, kind="stable")]


def slices(cues, gap):
    """Half-open slices of a sorted cue list. A gap greater than `gap` starts a run."""
    n = int(cues.size)
    if n == 0:
        return []
    starts = [0]
    if n > 1:
        for i, dist in enumerate(np.diff(cues).tolist(), start=1):
            if dist > gap:
                starts.append(i)
    starts.append(n)
    return list(zip(starts[:-1], starts[1:]))


def group_runs(cues, gap):
    """The runs of a cue list, each as a sorted array of grid indices."""
    cues = sort_cues(cues)
    return [cues[s:e].copy() for s, e in slices(cues, gap)]


def thin(cues, gap):
    """The first cue of each run. `gap` None keeps the list, still sorted."""
    cues = sort_cues(cues)
    if gap is None or cues.size == 0:
        return cues
    return np.concatenate([cues[s:s + 1] for s, _e in slices(cues, gap)])


def legal_images(anchor, members, intervals, imin, imax):
    """Anchor seconds that keep every cue of the run on the grid.

    `intervals` are half-open, as Me returns them. `imin` and `imax` are the
    inclusive grid bounds of a cue whose window stays on the record. Images may
    leave the anchor's segment: a run is a cluster in time, and the anchor
    carries the match to the third.
    """
    lo_ok = -10**18
    hi_ok = 10**18
    anchor = int(anchor)
    for cue in np.asarray(members, dtype=np.int64).tolist():
        dist = int(cue) - anchor
        lo_ok = max(lo_ok, int(imin) - dist)
        hi_ok = min(hi_ok, int(imax) - dist)
    if hi_ok < lo_ok:
        return []
    out = []
    for lo, hi in intervals:
        lo2 = max(int(lo), lo_ok)
        hi2 = min(int(hi), hi_ok + 1)
        if hi2 > lo2:
            out.append((lo2, hi2))
    return out


def place_run(anchor_seconds, members):
    """Move a run rigidly. One row per drawn anchor second."""
    members = np.asarray(members, dtype=np.int64)
    drawn = np.asarray(anchor_seconds, dtype=np.int64)
    return drawn[:, None] + (members - int(members[0]))[None, :]


def _me_intervals(a1, b1, a2, b2, index):
    out = []
    if int(b1[index]) > int(a1[index]):
        out.append((int(a1[index]), int(b1[index])))
    if int(b2[index]) > int(a2[index]):
        out.append((int(a2[index]), int(b2[index])))
    return out


def _draw_seconds(intervals, rng, n_sets):
    """Every remaining second equally likely. The bench's rule for a matched second."""
    lengths = [hi - lo for lo, hi in intervals]
    total = int(sum(lengths))
    slot = np.floor(rng.random(n_sets) * total).astype(np.int64)
    np.minimum(slot, total - 1, out=slot)
    chosen = np.empty(n_sets, dtype=np.int64)
    prev = 0
    for (lo, _hi), length in zip(intervals, lengths):
        hit = (slot >= prev) & (slot < prev + length)
        chosen[hit] = lo + (slot[hit] - prev)
        prev += length
    return chosen


def student_p(means):
    """Two-sided one-sample t-test against zero. scipy.stats.t supplies the tail."""
    values = np.asarray(list(means), dtype=np.float64)
    values = values[np.isfinite(values)]
    n = int(values.size)
    if n < 2:
        return 1.0
    mean = float(values.mean())
    var = float(np.sum((values - mean) ** 2) / (n - 1))
    if var <= 0.0:
        return 1.0 if abs(mean) <= 1e-12 else 0.0
    stat = mean / np.sqrt(var / n)
    p = 2.0 * float(student_t.sf(abs(float(stat)), n - 1))
    return 1.0 if p > 1.0 else float(p)


def _means_of(tag, lists):
    buzz_m = np.empty(len(lists), dtype=np.float64)
    click_m = np.empty(len(lists), dtype=np.float64)
    for i, cues in enumerate(lists):
        buzz_m[i] = tb._mean_or_nan(tag.buzz, cues)
        click_m[i] = tb._mean_or_nan(tag.click, cues)
    return {"buzz": buzz_m, "click": click_m}


def build_rows(data, spec, gap):
    """Listeners and strangers, then the cue list, then the plant.

    The encounter draw and the stranger draw match the bench. Thinning, when
    asked, sits between that draw and the plant, and it uses no random numbers.
    """
    rng = tb.generator(spec["seed"], 0)
    enc = data["encounters"]
    picks = tb._picks(rng, len(enc), spec["size"])
    chosen = []
    for i in picks:
        listener = enc[i][1]
        pool = data["pool"][listener]
        stranger = pool[int(rng.integers(0, len(pool)))]
        chosen.append((listener, stranger, pool))
    world, kind, exposure = spec["world"], spec["cue"], spec["exposure"]
    how, share = spec["how"], spec["share"]
    rows = []
    for listener, stranger, pool in chosen:
        if exposure and listener in data["prefix"]:
            tag = data["prefix"][listener]
        else:
            tag = data["tags"][listener]
        raw = data["cache"][(listener, stranger, world, kind, exposure)]
        cues = raw if gap is None else thin(raw, gap)
        alt_raw = [data["cache"][(listener, other, world, kind, exposure)] for other in pool]
        alt_cues = alt_raw if gap is None else [thin(other, gap) for other in alt_raw]
        if how:
            buzz, click = tb.plant_counts(tag, cues, rng, how, share)
            alt_mean = None
        else:
            buzz, click = tag.buzz, tag.click
            if gap is None:
                alt_mean = data["means"][(listener, world, kind, exposure)]
            else:
                alt_mean = _means_of(tag, alt_cues)
        rows.append(tb.Row(tag, cues, buzz, click, alt_cues, alt_mean, kind, stranger))
    return rows


def _run_stats(tag, cues):
    """Cues, runs at 240 s, and how many of those runs cross a segment."""
    cues = sort_cues(cues)
    n = int(cues.size)
    if n == 0:
        return 0, 0, 0
    runs = 0
    cross = 0
    for start, end in slices(cues, MR_GAP):
        runs += 1
        segs = tag.seg_of[cues[start:end]]
        if np.any(segs != segs[0]):
            cross += 1
    return n, runs, cross


def mr_encounter(arr, cues, tag, rng, n_sets):
    """Control means for one encounter, and the cues Mr kept.

    One draw per run on the stream the caller passes. A run with no second that
    keeps every image on the grid is dropped on both sides and draws nothing.
    """
    cues = sort_cues(cues)
    empty = np.full(n_sets, np.nan)
    if cues.size == 0:
        return empty, np.zeros(0, dtype=np.int64)
    a1, b1, a2, b2 = tb._control_bounds(tag, cues)
    imin = tb.WINDOW
    imax = tag.length - tb.WINDOW - 1
    sums = np.zeros(n_sets, dtype=np.float64)
    count = 0
    kept = []
    for start, end in slices(cues, MR_GAP):
        members = cues[start:end]
        legal = legal_images(
            int(members[0]), members, _me_intervals(a1, b1, a2, b2, start), imin, imax
        )
        if not legal:
            continue
        images = place_run(_draw_seconds(legal, rng, n_sets), members)
        sums += arr[images].sum(axis=1)
        count += int(members.size)
        kept.append(members)
    if count == 0:
        return empty, np.zeros(0, dtype=np.int64)
    sets = sums / count
    return sets, np.concatenate(kept)


def _consume_ranks(ranks, cursor, block):
    """Pull the nearer-side p's for one score. Mp is absent when it has no cue."""
    out = {}
    for name in BANDS:
        if name == "Mp" and block["Mp"]["entered"] == 0:
            out[name] = 1.0
        else:
            out[name] = float(ranks[cursor])
            cursor += 1
    return out, cursor


def score_study(rows, seed, n_sets):
    """Both scores. The thirteen comparisons come from the bench. Mr and Zt are added."""
    _SINK.ranks = []
    try:
        base = tb.evaluate(rows, seed, n_sets)
        ranks = list(_SINK.ranks)
    finally:
        _SINK.ranks = None
    cursor = 0
    nearer = {}
    for which in ("buzz", "click"):
        nearer[which], cursor = _consume_ranks(ranks, cursor, base[which])
    if cursor != len(ranks):
        raise RuntimeError(f"band count {len(ranks)} did not match the comparisons")

    out = {}
    for which in ("buzz", "click"):
        arrs = [(row.buzz if which == "buzz" else row.click) for row in rows]
        means = []
        for row in rows:
            value = row.mean(which)
            if value is not None:
                means.append(value)
        block = {}
        for name in ZERO:
            rec = base[which][name]
            block[name] = {
                "plan": float(rec["p"]),
                "rank": None,
                "mean": rec["mean"],
                "entered": int(rec["entered"]),
            }
        block["Zt"] = {
            "plan": student_p(means),
            "rank": None,
            "mean": tb._observed_mean(means),
            "entered": len(means),
        }
        for name in BANDS:
            rec = base[which][name]
            block[name] = {
                "plan": float(rec["p"]),
                "rank": nearer[which][name],
                "mean": rec["mean"],
                "entered": int(rec["entered"]),
            }
        rng = tb.generator(seed, 14)
        cols = []
        obs = []
        kept_n = 0
        for row, arr in zip(rows, arrs):
            sets, kept = mr_encounter(arr, row.cues, row.tag, rng, n_sets)
            cols.append(sets)
            if kept.size:
                obs.append(float(arr[np.asarray(kept, dtype=np.int64)].mean()))
                kept_n += int(kept.size)
        mr_mean = tb._observed_mean(obs)
        plan, rank = _ORIG_BAND(mr_mean, tb._combine(cols)), rank_p(mr_mean, tb._combine(cols))
        block["Mr"] = {
            "plan": float(plan),
            "rank": float(rank),
            "mean": mr_mean,
            "entered": len(obs),
            "kept": kept_n,
        }
        out[which] = block
    return out


def one_study(spec):
    data = tb.ensure()
    gap = spec["gap"]
    if gap is None:
        rows = tb.build_study(data, spec)
    else:
        rows = build_rows(data, spec, gap)
    scored = score_study(rows, spec["seed"], spec["n_sets"])
    cues = runs = cross = mr_kept = 0
    for row in rows:
        n, n_runs, n_cross = _run_stats(row.tag, row.cues)
        cues += n
        runs += n_runs
        cross += n_cross
    # Mr keeps the same cues for both scores. The buzz pass counted them.
    mr_kept = int(scored["buzz"]["Mr"]["kept"])
    return {
        "seed": spec["seed"],
        "scored": scored,
        "cues": cues,
        "runs": runs,
        "cross": cross,
        "mr_kept": mr_kept,
    }


def _prebuild():
    for m in range(1, 30):
        tb.boot_index(m)
        tb.flip_index(m)


def run_list(specs, jobs):
    """Run studies and return payloads in seed order within each cell."""
    if not specs:
        return []
    tb.ensure()
    _prebuild()
    install_band()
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


def _hits(values, thr):
    return sum(p <= thr + 1e-12 for p in values)


def _mean(values):
    kept = [v for v in values if v is not None]
    if not kept:
        return None
    return sum(kept) / len(kept)


class CellResult:
    def __init__(self, cell):
        self.cell = cell
        self.p = {score: {comp: {"plan": [], "rank": []} for comp in ORDER} for score in ("buzz", "click")}
        self.mean = {score: {comp: [] for comp in ORDER} for score in ("buzz", "click")}
        self.entered = {score: {comp: [] for comp in ORDER} for score in ("buzz", "click")}
        self.cues = []
        self.runs = []
        self.cross = []
        self.mr_kept = []

    def add(self, payload):
        self.cues.append(payload["cues"])
        self.runs.append(payload["runs"])
        self.cross.append(payload["cross"])
        self.mr_kept.append(payload["mr_kept"])
        for score, block in payload["scored"].items():
            for comp, rec in block.items():
                self.p[score][comp]["plan"].append(rec["plan"])
                rank = rec["plan"] if rec["rank"] is None else rec["rank"]
                self.p[score][comp]["rank"].append(rank)
                self.entered[score][comp].append(rec["entered"])
                if rec["mean"] is not None:
                    self.mean[score][comp].append(rec["mean"])


def _avg(values):
    return sum(values) / len(values) if values else 0.0


def _gap_label(gap):
    return "none" if gap is None else str(gap)


def _rate_piece(k, n, rate):
    return f"{tb._fmt_rate(k, n, rate)}"


def format_cell(result, scores, reference):
    cell = result.cell
    last = cell["base"] + cell["count"] - 1
    lines = [
        "CELL world={world} size={size} gap={gap} how={how} share={share} "
        "studies={count} sets={n_sets} seeds={base}-{last} "
        "cues={cues:.1f} runs240={runs:.1f} cross={cross:.1f} mr_cues={mr:.1f}".format(
            world=cell["world"],
            size=cell["size"],
            gap=_gap_label(cell["gap"]),
            how=cell["how"] or "-",
            share="-" if cell["share"] is None else f"{cell['share']:.1f}",
            count=cell["count"],
            n_sets=cell["n_sets"],
            base=cell["base"],
            last=last,
            cues=_avg(result.cues),
            runs=_avg(result.runs),
            cross=_avg(result.cross),
            mr=_avg(result.mr_kept),
        )
    ]
    for score in scores:
        lines.append("SCORE " + score)
        for comp in ORDER:
            plan = result.p[score][comp]["plan"]
            rank = result.p[score][comp]["rank"]
            n = len(plan)
            mean = tb._fmt_mean(result.mean[score][comp])
            entered = tb._fmt_entered(result.entered[score][comp])
            tail = f"mean={mean} entered={entered}"
            if comp in ZERO or comp == "Zt":
                k05 = _hits(plan, 0.05)
                k10 = _hits(plan, 0.10)
                lines.append(
                    f"{comp} {_rate_piece(k05, n, 0.05)} at10 {_rate_piece(k10, n, 0.10)} {tail}"
                )
                if comp == "Zb":
                    lines.append(zb_read_line(score, cell["size"], k05, n, reference[cell["size"]]))
            else:
                pk05, pk10 = _hits(plan, 0.05), _hits(plan, 0.10)
                rk05, rk10 = _hits(rank, 0.05), _hits(rank, 0.10)
                lines.append(
                    f"{comp} plan {_rate_piece(pk05, n, 0.05)} at10 {_rate_piece(pk10, n, 0.10)} "
                    f"| rank {_rate_piece(rk05, n, 0.05)} at10 {_rate_piece(rk10, n, 0.10)} {tail}"
                )
    return lines


def format_plant(result, null):
    """Nearer-side rates, and the honest cut against the matching null cell."""
    cell = result.cell
    last = cell["base"] + cell["count"] - 1
    lines = [
        "CELL world={world} size={size} gap={gap} how=silence share={share:.1f} "
        "studies={count} sets={n_sets} seeds={base}-{last} cues={cues:.1f}".format(
            world=cell["world"],
            size=cell["size"],
            gap=_gap_label(cell["gap"]),
            share=cell["share"],
            count=cell["count"],
            n_sets=cell["n_sets"],
            base=cell["base"],
            last=last,
            cues=_avg(result.cues),
        )
    ]
    lines.append("SCORE buzz")
    for comp in PLANT_ORDER:
        ps = result.p["buzz"][comp]["rank"]
        n = len(ps)
        k05 = _hits(ps, 0.05)
        line = f"{comp} rank {_rate_piece(k05, n, 0.05)}"
        share, cut = tb.honest_cut(null.p["buzz"][comp]["rank"], ps)
        if share is None:
            line += " honest=missing"
        else:
            line += f" honest={100 * share:6.2f}% cut={cut:.6f}"
        lines.append(line)
    return lines


def _parse_published(path):
    """Found counts at .05 and .10, keyed by (world, size, score, comp) for the four null cells."""
    out = {}
    key = None
    score = None
    wanted = {("W0", 7), ("W0", 29), ("W1", 7), ("W1", 29)}
    for line in path.read_text().splitlines():
        if line.startswith("CELL "):
            parts = dict(piece.split("=", 1) for piece in line.split() if "=" in piece)
            keep = (
                parts.get("name") == "null"
                and parts.get("cue") == "buzz"
                and parts.get("exposure") == "no"
                and parts.get("how") == "-"
                and (parts.get("world"), int(parts.get("size", "0"))) in wanted
            )
            key = (parts.get("world"), int(parts["size"])) if keep else None
            score = None
            continue
        if key is None:
            continue
        if line.startswith("SCORE "):
            score = line.split()[1]
            continue
        if score is None:
            continue
        parts = line.split()
        comp = parts[0]
        if comp not in tb.COMPS:
            continue
        at10 = parts.index("at10")
        k05 = int(parts[2].split("/")[0])
        k10 = int(parts[at10 + 1].split("/")[0])
        out[(key[0], key[1], score, comp)] = (k05, k10)
    return out


def check_published(results):
    plan = _parse_published(ROOT / "experiments" / "tag-onset-bench" / "output.txt")
    rank = _parse_published(ROOT / "experiments" / "tag-onset-bench" / "rank.txt")
    lines = []
    ok = True
    n = 0
    matched = 0
    for result in results:
        cell = result.cell
        if cell["gap"] is not None or cell["how"]:
            continue
        for score in ("buzz", "click"):
            for comp in tb.COMPS:
                got_plan = (
                    _hits(result.p[score][comp]["plan"], 0.05),
                    _hits(result.p[score][comp]["plan"], 0.10),
                )
                got_rank = (
                    _hits(result.p[score][comp]["rank"], 0.05),
                    _hits(result.p[score][comp]["rank"], 0.10),
                )
                key = (cell["world"], cell["size"], score, comp)
                match = got_plan == plan[key] and got_rank == rank[key]
                ok = ok and match
                n += 1
                matched += int(match)
                word = "PASS" if match else "FAIL"
                lines.append(
                    f"CHECK reproduce world={cell['world']} size={cell['size']} score={score} {comp} "
                    f"plan05 {got_plan[0]}/{plan[key][0]} plan10 {got_plan[1]}/{plan[key][1]} "
                    f"rank05 {got_rank[0]}/{rank[key][0]} rank10 {got_rank[1]}/{rank[key][1]} {word}"
                )
    lines.insert(0, f"CHECK reproduce {matched}/{n} {'PASS' if ok else 'FAIL'}")
    return ok, lines


def rate_word(k, n, rate, z):
    """Wilson interval at `z`. `holds` when the interval contains `rate`."""
    lo, hi = tb.wilson(k, n, z)
    if lo > rate:
        word = "too-generous"
    elif hi < rate:
        word = "too-strict"
    else:
        word = "holds"
    return lo, hi, word


def _fmt_interval(k, n, z):
    lo, hi = tb.wilson(k, n, z)
    pct = 100.0 * k / n if n else float("nan")
    return f"{k}/{n} {pct:6.2f}% Wilson z={z:.2f} {100 * lo:7.4f}-{100 * hi:7.4f}"


def _normal_draws(n, count, seed):
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    return rng.normal(size=(count, n))


def _count_zt(draws):
    limit = 0.05 + 1e-12
    hits = 0
    for row in draws:
        if student_p(row) <= limit:
            hits += 1
    return hits


def _count_boot(draws, n_units):
    limit = 0.05 + 1e-12
    hits = 0
    total = int(draws.shape[0])
    for i, row in enumerate(draws, start=1):
        if tb.boot_p(row.tolist()) <= limit:
            hits += 1
        if i % 20000 == 0 or i == total:
            print(f"reference n={n_units} {i}/{total}", file=sys.stderr, flush=True)
    return hits


def zt_line(n, hits):
    _lo, _hi, word = rate_word(hits, ZT_N, 0.05, ZT_Z)
    passed = word == "holds"
    line = (
        f"CHECK Zt n={n} {_fmt_interval(hits, ZT_N, ZT_Z)} {word} target=5% "
        f"{'PASS' if passed else 'FAIL'}"
    )
    return line, passed


def ref_line(n, hits):
    """The reference is a measured rate. The line has no pass or fail."""
    first_k, first_n = FIRST_BOOT[n]
    return f"REF boot n={n} {_fmt_interval(hits, REF_N, REF_Z)} first={first_k}/{first_n}"


def zb_against(k, n, reference):
    """Where a tag rate of Zb sits against the normal-sample reference.

    The interval is the plan's Wilson interval, z = 1.96. holds-reference means
    the interval contains the reference. above-reference means the lower limit
    lies above it. below-reference means the upper limit lies below it.
    """
    lo, hi, word = rate_word(k, n, reference, REF_Z)
    if word == "too-generous":
        placed = "above-reference"
    elif word == "too-strict":
        placed = "below-reference"
    else:
        placed = "holds-reference"
    return lo, hi, placed


def zb_read_line(score, size, k, n, reference):
    lo, hi, word = zb_against(k, n, reference)
    return (
        f"Zb-read score={score} size={size} {k}/{n} "
        f"Wilson z={REF_Z:.2f} {100 * lo:7.4f}-{100 * hi:7.4f} "
        f"ref={100 * reference:.4f}% {word}"
    )


def check_normal():
    """Replaced check 3. Zt on the two samples of 10,000 can pass or fail.

    boot_p on 100,000 fresh standard normal samples is the reference a tag
    rate of Zb is read against. It is not a pass or a fail. The first two
    counts are the ones the first run printed.
    """
    lines = []
    ok = True
    for n in (7, 29):
        hits = _count_zt(_normal_draws(n, ZT_N, ZT_SEED[n]))
        line, passed = zt_line(n, hits)
        ok = ok and passed
        lines.append(line)
    reference = {}
    for n in (7, 29):
        hits = _count_boot(_normal_draws(n, REF_N, REF_SEED[n]), n)
        reference[n] = hits / REF_N
        lines.append(ref_line(n, hits))
    return ok, lines, reference


def check_rf(results):
    """A thinned stranger has to hold at 5% under both counts. Sixteen rates."""
    lines = []
    ok = True
    for result in results:
        cell = result.cell
        if cell["gap"] is None or cell["how"]:
            continue
        for which, label in (("plan", "plan"), ("rank", "rank")):
            ps = result.p["buzz"]["Rf"][which]
            k = _hits(ps, 0.05)
            lo, hi, word = tb._rate_word(k, len(ps), 0.05)
            passed = lo <= 0.05 <= hi
            ok = ok and passed
            lines.append(
                f"CHECK Rf world={cell['world']} size={cell['size']} gap={cell['gap']} {label} "
                f"{tb._fmt_rate(k, len(ps), 0.05)} {'PASS' if passed else 'FAIL'}"
            )
    lines.insert(0, f"CHECK Rf {len(lines)} {'PASS' if ok else 'FAIL'}")
    return ok, lines


def _cell(world, size, gap, base, count, how=None, share=None):
    return {
        "world": world,
        "size": size,
        "gap": gap,
        "base": base,
        "count": count,
        "n_sets": SETS,
        "how": how,
        "share": share,
        "cue": "buzz",
        "exposure": False,
        "busy": False,
    }


def null_cells():
    cells = []
    for gap in (None, MR_GAP, 120):
        for world in ("W0", "W1"):
            for size in (7, 29):
                cells.append(_cell(world, size, gap, NULL_BASE[(world, size)], NULL_N))
    return cells


def plant_cells():
    cells = []
    for share in (0.2, 0.5):
        for world in ("W0", "W1"):
            for size in (7, 29):
                for gap in (None, MR_GAP):
                    cells.append(
                        _cell(
                            world, size, gap, PLANT_BASE[(share, world, size)], PLANT_N, "silence", share
                        )
                    )
    return cells


def _specs(cell):
    out = []
    for i in range(cell["count"]):
        out.append(
            {
                "seed": cell["base"] + i,
                "world": cell["world"],
                "size": cell["size"],
                "gap": cell["gap"],
                "cue": "buzz",
                "how": cell["how"],
                "share": cell["share"],
                "exposure": False,
                "n_sets": cell["n_sets"],
                "busy": False,
            }
        )
    return out


def _accumulate(cells, payloads):
    results = [CellResult(cell) for cell in cells]
    cursor = 0
    for result, cell in zip(results, cells):
        got = payloads[cursor:cursor + cell["count"]]
        cursor += cell["count"]
        got.sort(key=lambda payload: payload["seed"])
        for payload in got:
            result.add(payload)
    if cursor != len(payloads):
        raise RuntimeError("study count does not match the cells")
    return results


def _write(path, lines):
    path.write_text("\n".join(lines) + "\n")


def gap_lines(data):
    """Cue lists as the comparisons see them. Not a rate."""
    lines = ["COUNTS cue lists after mapping and after a window that leaves the record is dropped"]
    for world in ("W0", "W1"):
        gaps = []
        zeros = 0
        pairs = 0
        for _t0, listener, _members in data["encounters"]:
            pool = data["pool"][listener]
            for stranger in pool:
                pairs += 1
                cues = np.asarray(
                    data["cache"][(listener, stranger, world, "buzz", False)], dtype=np.int64
                )
                if cues.size >= 2:
                    dist = np.diff(cues)
                    zeros += int(np.sum(dist == 0))
                    gaps.append(dist)
            cues_m = []
            k240 = []
            k120 = []
            for stranger in pool:
                cues = data["cache"][(listener, stranger, world, "buzz", False)]
                cues_m.append(int(np.asarray(cues).size))
                k240.append(int(thin(cues, 240).size))
                k120.append(int(thin(cues, 120).size))
            lines.append(
                f"COUNT listener world={world} listener={listener} strangers={len(pool)} "
                f"cues={_avg(cues_m):.1f} kept240={_avg(k240):.1f} kept120={_avg(k120):.1f}"
            )
        all_gaps = np.concatenate(gaps)
        lines.append(
            f"COUNT gaps world={world} pairs={pairs} gaps={int(all_gaps.size)} "
            f"median={float(np.median(all_gaps)):.1f} "
            f"le120={100 * float(np.mean(all_gaps <= 120)):.2f} "
            f"le240={100 * float(np.mean(all_gaps <= 240)):.2f} zeros={zeros}"
        )
    return lines


def _null_scores(cell):
    """Click is a result for W0. W1 click is computed and used only in the published check."""
    if cell["world"] == "W0":
        return ("buzz", "click")
    return ("buzz",)


def _execute(cells, jobs):
    specs = []
    for cell in cells:
        specs.extend(_specs(cell))
    return _accumulate(cells, run_list(specs, jobs))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    checks_only = False
    jobs = os.cpu_count() or 1
    i = 0
    while i < len(argv):
        if argv[i] == "--checks":
            checks_only = True
        elif argv[i] == "--jobs":
            i += 1
            jobs = max(1, int(argv[i]))
        else:
            raise SystemExit("usage: runs.py [--checks] [--jobs N]")
        i += 1
    jobs = max(1, jobs)

    # Replaced check 3, then check 1. A failed t-test stops before any tag cell.
    normal_ok, normal_lines, reference = check_normal()
    check_lines = ["tag-bench-runs checks"] + normal_lines
    if not normal_ok:
        check_lines.append("STOP the t-test check failed")
        _write(CHECKS_TXT, check_lines)
        print("\n".join(check_lines), flush=True)
        return 2

    # The four published cells first. A mismatch stops the run before a thinned cell.
    published_cells = [cell for cell in null_cells() if cell["gap"] is None]
    published = _execute(published_cells, jobs)
    rep_ok, rep_lines = check_published(published)
    check_lines.extend(rep_lines)
    if not rep_ok:
        check_lines.append("STOP a published count did not match; thinned cells were not continued")
        _write(CHECKS_TXT, check_lines)
        body = ["tag-bench-runs null partial"]
        body.extend(gap_lines(tb.ensure()))
        for result in published:
            body.extend(format_cell(result, _null_scores(result.cell), reference))
        _write(OUT_TXT, body)
        print("\n".join(check_lines), flush=True)
        return 2
    if checks_only:
        check_lines.append("CHECKS done; thinned cells and plants were not run")
        _write(CHECKS_TXT, check_lines)
        print("\n".join(check_lines), flush=True)
        return 0

    rest = [cell for cell in null_cells() if cell["gap"] is not None]
    results = published + _execute(rest, jobs)
    rf_ok, rf_lines = check_rf(results)
    check_lines.extend(rf_lines)
    body = ["tag-bench-runs null"]
    body.extend(gap_lines(tb.ensure()))
    for result in results:
        body.extend(format_cell(result, _null_scores(result.cell), reference))
    _write(OUT_TXT, body)
    if not rf_ok:
        check_lines.append("STOP Rf after thinning did not hold; plants were not run")
        _write(CHECKS_TXT, check_lines)
        print("\n".join(check_lines), flush=True)
        return 2

    planted = _execute(plant_cells(), jobs)
    null_index = {(r.cell["world"], r.cell["size"], r.cell["gap"]): r for r in results}
    plant_lines = ["tag-bench-runs plants nearer-side honest cut"]
    for result in planted:
        key = (result.cell["world"], result.cell["size"], result.cell["gap"])
        plant_lines.extend(format_plant(result, null_index[key]))
    _write(PLANT_TXT, plant_lines)
    check_lines.append("PLANTS done")
    _write(CHECKS_TXT, check_lines)
    print("\n".join(check_lines), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
