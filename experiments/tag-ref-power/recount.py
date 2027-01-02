"""A second count of `Rf` on planted studies, with the reference from another world.

Written by the supervisor from the plan, before the full command was run and without
reading `power.py` beyond the names of its cells. It takes from the bench the loaded
tags, the pools and the cue lists (`tag_onset_bench.ensure`, `between.install_worlds`)
and does the rest itself: the draw of listeners and strangers, the plant (which cues
are followed by a silence, and the 120 seconds deleted after each), the score of
every second of the planted record, the score of the cue list and of each reference
stranger's list on that record, the 200 reference sets and the nearer-side count.

    python3 -I -B experiments/tag-ref-power/recount.py --published
        the eight published matched cells only (what was run before the full command)
    python3 -I -B experiments/tag-ref-power/recount.py experiments/tag-ref-power/power.txt | diff experiments/tag-ref-power/recount.txt -
        every cell, with the run's count beside it

It prints and writes nothing. `--jobs K` sets the processes (default 6); the output
does not depend on it.
"""

import math
import re
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-bench-runs"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-onset-bench"))
sys.path.insert(0, str(ROOT / "experiments" / "tag-world-between"))

import tag_onset_bench as tb  # noqa: E402
import between  # noqa: E402

W = 120
SETS = 200
STUDIES = 1000
LQ = ("L50a", "L50b", "L75a", "L75b")
CUES = ("W0",) + LQ + ("W1",)
OLD_BASE = {
    (0.2, "W0", 7): 100000, (0.2, "W0", 29): 102000, (0.2, "W1", 7): 104000, (0.2, "W1", 29): 106000,
    (0.5, "W0", 7): 108000, (0.5, "W0", 29): 110000, (0.5, "W1", 7): 112000, (0.5, "W1", 29): 114000,
}
DATA = None


def base_of(cue, share, size):
    if cue in LQ:
        n = 4 * LQ.index(cue) + 2 * (0 if share == 0.2 else 1) + (0 if size == 7 else 1)
        return 764000 + 1000 * n
    return OLD_BASE[(share, cue, size)]


def refs_of(cue):
    out = [cue]
    for ref in ("W1", "W0"):
        if ref not in out:
            out.append(ref)
    return out


def stream(seed, branch):
    return np.random.Generator(np.random.PCG64((int(seed) * 1000003 + int(branch) * 9176) % 2**32))


def planted_score(tag, cues, rng, share):
    """After minus before at every second, on a copy with 120 s of buzzes deleted after a share of the cues."""
    counts = np.array(tag.buzz_count, dtype=np.float64)
    length = counts.size
    ordered = np.sort(np.asarray(cues, dtype=np.int64), kind="stable")
    followed = ordered[rng.random(ordered.size) < share] if ordered.size else ordered
    if followed.size:
        edge = np.zeros(length + 1, dtype=np.int64)
        lo = followed + 1
        hi = np.minimum(length, followed + W + 1)
        keep = lo < hi
        np.add.at(edge, lo[keep], 1)
        np.add.at(edge, hi[keep], -1)
        counts[np.cumsum(edge[:length]) > 0] = 0.0
    score = np.zeros(length, dtype=np.float64)
    if length > 2 * W:
        total = np.concatenate(([0.0], np.cumsum(counts)))
        j = np.arange(W, length - W)
        score[j] = (total[j + W + 1] - total[j + 1]) - (total[j] - total[j - W])
    return score


def list_mean(score, cues):
    cues = np.asarray(cues, dtype=np.int64)
    return float(score[cues].mean()) if cues.size else math.nan


def nearer_side(observed, sets):
    if observed is None:
        return 1.0
    missing = np.isnan(sets)
    low = int(np.count_nonzero(missing | (sets <= observed + 1e-12)))
    high = int(np.count_nonzero(missing | (sets >= observed - 1e-12)))
    return min(1.0, 2 * (min(low, high) + 1) / (sets.size + 1))


def group(args):
    """The found count of each reference for one cue world, share and size."""
    cue, share, size = args
    data = DATA
    enc = data["encounters"]
    refs = refs_of(cue)
    found = {ref: 0 for ref in refs}
    base = base_of(cue, share, size)
    for seed in range(base, base + STUDIES):
        rng = stream(seed, 0)
        if size == 7:
            picks = [int(i) for i in rng.integers(0, len(enc), size=7)]
        else:
            picks = list(range(len(enc)))
        chosen = []
        for i in picks:
            listener = enc[i][1]
            pool = data["pool"][listener]
            chosen.append((listener, pool[int(rng.integers(0, len(pool)))], pool))
        own = []
        alt = {ref: [] for ref in refs}
        for listener, stranger, pool in chosen:
            tag = data["tags"][listener]
            cues = data["cache"][(listener, stranger, cue, "buzz", False)]
            score = planted_score(tag, cues, rng, share)
            own.append(list_mean(score, cues))
            for ref in refs:
                alt[ref].append(
                    np.asarray([list_mean(score, data["cache"][(listener, other, ref, "buzz", False)]) for other in pool])
                )
        kept = [v for v in own if not math.isnan(v)]
        observed = sum(kept) / len(kept) if kept else None
        for ref in refs:
            rng13 = stream(seed, 13)
            columns = []
            for values in alt[ref]:
                columns.append(values[rng13.integers(0, values.size, size=SETS)] if values.size else np.full(SETS, np.nan))
            mat = np.vstack(columns)
            n = np.sum(~np.isnan(mat), axis=0)
            sets = np.full(SETS, np.nan)
            np.divide(np.nansum(mat, axis=0), n, out=sets, where=n > 0)
            if nearer_side(observed, sets) <= 0.05 + 1e-12:
                found[ref] += 1
    return args, found


def run_counts(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        m = re.match(r"CELL cue=(\S+) share=(\S+) size=(\d+) ref=(\S+) .*?found=(\d+)/1000", line)
        if m:
            out[(m.group(1), float(m.group(2)), int(m.group(3)), m.group(4))] = int(m.group(5))
    return out


def main(argv):
    global DATA
    jobs = 6
    if "--jobs" in argv:
        at = argv.index("--jobs")
        jobs = int(argv[at + 1])
        del argv[at:at + 2]
    published = "--published" in argv
    argv = [a for a in argv if a != "--published"]
    DATA = tb.ensure()
    between.install_worlds(DATA)
    worlds = ("W0", "W1") if published else CUES
    todo = [(cue, share, size) for cue in worlds for share in (0.2, 0.5) for size in (7, 29)]
    with get_context("fork").Pool(jobs) as pool:
        done = dict(pool.map(group, todo, chunksize=1))
    run = run_counts(argv[0]) if argv else None
    print("tag-ref-power recount")
    agree = total = 0
    for key in todo:
        cue, share, size = key
        for ref in refs_of(cue):
            if published and ref != cue:
                continue
            k = done[key][ref]
            line = f"RF cue={cue} share={share} size={size} ref={ref} found={k}/{STUDIES}"
            if run is not None:
                total += 1
                got = run.get((cue, share, size, ref))
                agree += got == k
                line += f" run={got} {'same' if got == k else 'DIFFERENT'}"
            print(line)
    if run is not None:
        print(f"recount: {agree} of {total} cells the same")


if __name__ == "__main__":
    main(sys.argv[1:])
