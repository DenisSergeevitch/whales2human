"""A second count of `Rf` with the cues from one world and the reference from another.

Written by the supervisor from the plan, without reading `mismatch.py` and without
importing it. It takes from the bench only the records and the cue lists
(`tag_onset_bench.ensure`, and `between.install_worlds` for the six worlds between),
and does the rest itself: the score of a cue list, the draw of listeners and
strangers, the 200 reference sets, the nearer-side count, the count of found studies.

For each cell it prints its own count of found studies of 2,000. With a file of the
run (`mismatch.txt`) as the first argument it also prints the run's count beside it
and ends with how many cells agree. It prints and writes nothing:

    python3 -I -B experiments/tag-ref-mismatch/recount.py experiments/tag-ref-mismatch/mismatch.txt | diff experiments/tag-ref-mismatch/recount.txt -

It also prints, for each world, the spread of the score across a listener's strangers
(SPREAD lines). The plan's SCORE lines give the mean. A reference whose strangers
spread less than the cue world's strangers can call too many responses with no gap in
the mean, so the spread is the other half of the named reason. Added by the supervisor
before the full run; it is a description.
"""

import math
import re
import sys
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

SETS = 200
STUDIES = 2000
LQ = ("L25a", "L25b", "L50a", "L50b", "L75a", "L75b")
WORLDS = ("W0",) + LQ + ("W1",)
OTHER = {"L25a": "L25b", "L25b": "L25a", "L50a": "L50b", "L50b": "L50a", "L75a": "L75b", "L75b": "L75a"}
PUBLISHED_BASE = {("W0", 7): 0, ("W0", 29): 2000, ("W1", 7): 4000, ("W1", 29): 6000}


def base_of(world, size):
    if world in LQ:
        return 300000 + 2000 * (2 * LQ.index(world) + (0 if size == 7 else 1))
    return PUBLISHED_BASE[(world, size)]


def stream(seed, branch):
    return np.random.Generator(np.random.PCG64((int(seed) * 1000003 + int(branch) * 9176) % 2**32))


def list_scores(data, world):
    """For each listener, the mean buzz score of each stranger's cue list, in pool order."""
    out = {}
    for _, listener, _ in data["encounters"]:
        buzz = data["tags"][listener].buzz
        values = []
        for other in data["pool"][listener]:
            cues = np.asarray(data["cache"][(listener, other, world, "buzz", False)], dtype=np.int64)
            values.append(float(buzz[cues].mean()) if cues.size else math.nan)
        out[listener] = np.asarray(values, dtype=np.float64)
    return out


def nearer_side(observed, sets):
    if observed is None:
        return 1.0
    missing = np.isnan(sets)
    low = int(np.count_nonzero(missing | (sets <= observed + 1e-12)))
    high = int(np.count_nonzero(missing | (sets >= observed - 1e-12)))
    return min(1.0, 2 * (min(low, high) + 1) / (sets.size + 1))


def found(data, scores, cue, ref, size):
    enc = data["encounters"]
    base = base_of(cue, size)
    count = 0
    for seed in range(base, base + STUDIES):
        rng = stream(seed, 0)
        if size == 7:
            picks = [int(i) for i in rng.integers(0, len(enc), size=7)]
        else:
            picks = list(range(len(enc)))
        rows = []
        for i in picks:
            listener = enc[i][1]
            j = int(rng.integers(0, len(data["pool"][listener])))
            rows.append((listener, j))
        own = [scores[cue][listener][j] for listener, j in rows]
        kept = [v for v in own if not math.isnan(v)]
        observed = sum(kept) / len(kept) if kept else None
        rng = stream(seed, 13)
        columns = []
        for listener, _ in rows:
            alt = scores[ref][listener]
            if alt.size == 0:
                columns.append(np.full(SETS, np.nan))
                continue
            columns.append(alt[rng.integers(0, alt.size, size=SETS)])
        mat = np.vstack(columns)
        n = np.sum(~np.isnan(mat), axis=0)
        sets = np.full(SETS, np.nan)
        np.divide(np.nansum(mat, axis=0), n, out=sets, where=n > 0)
        if nearer_side(observed, sets) <= 0.05 + 1e-12:
            count += 1
    return count


def cells():
    out = []
    for cue in LQ + ("W1",):
        out.append(("clock", cue, "W0"))
    for cue in ("W0",) + LQ:
        out.append(("hunt-number", cue, "W1"))
    for cue in LQ:
        out.append(("other-locks", cue, OTHER[cue]))
    return out


def run_counts(path):
    """The run's Rf count of each new cell: the line `Rf` that follows a CELL line."""
    found_in = {}
    key = None
    for line in Path(path).read_text().splitlines():
        if line.startswith("CELL "):
            fields = dict(part.split("=", 1) for part in line.split()[1:] if "=" in part)
            key = (fields.get("cue"), fields.get("ref"), int(fields.get("size")))
        elif key and line.startswith("Rf "):
            m = re.search(r"rank (\d+)/2000", line) or re.search(r"Rf (\d+)/2000", line)
            found_in[key] = int(m.group(1))
            key = None
    return found_in


def main(argv):
    data = tb.ensure()
    between.install_worlds(data)
    scores = {world: list_scores(data, world) for world in WORLDS}
    print("tag-ref-mismatch recount")
    for world in WORLDS:
        means = [float(np.nanmean(v)) for v in scores[world].values() if np.any(~np.isnan(v))]
        spreads = [float(np.nanstd(v, ddof=1)) for v in scores[world].values() if np.count_nonzero(~np.isnan(v)) > 1]
        print(
            f"SPREAD world={world} listeners={len(spreads)} mean_of_means={sum(means) / len(means):+.6f} "
            f"mean_sd_across_strangers={sum(spreads) / len(spreads):.6f} "
            f"smallest_sd={min(spreads):.6f} largest_sd={max(spreads):.6f}"
        )
    for world in WORLDS:
        for size in (7, 29):
            print(f"MATCHED cue={world} ref={world} size={size} found={found(data, scores, world, world, size)}/{STUDIES}")
    theirs = run_counts(argv[0]) if argv else None
    same = 0
    total = 0
    for group, cue, ref in cells():
        for size in (7, 29):
            k = found(data, scores, cue, ref, size)
            line = f"NEW group={group} cue={cue} ref={ref} size={size} found={k}/{STUDIES}"
            if theirs is not None:
                total += 1
                run = theirs.get((cue, ref, size))
                same += run == k
                line += f" run={run} {'same' if run == k else 'DIFFERENT'}"
            print(line)
    if theirs is not None:
        print(f"recount: {same} of {total} cells the same")


if __name__ == "__main__":
    main(sys.argv[1:])
