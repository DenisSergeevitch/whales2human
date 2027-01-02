"""The `Rf` count of every cell under each reference, and the paired splits, made once more.

Written by the supervisor from the plan while the full command was running, before any
result was read. It imports nothing from `reflocks.py`, `locks.py` or `mismatch.py`. It
takes from the bench the loaded tags, the pools of strangers and the finished cue lists
of W0 and W1. The sixteen lock worlds are built with the supervisor's own placement
(`cues_of` of `experiments/tag-world-between/recount.py`), its own draw of `u` and its
own lock rule, as in `experiments/tag-lock-draws/recount.py`.

For each of the 32 cue cells (a lock world on a seed set, 2,000 studies of 29 encounters)
the score of a list, the draw of strangers, the 200 reference sets and the nearer-side
count are the supervisor's arithmetic. `Rf` is read three times on the same studies: the
reference strangers scored from the cue world itself (matched), from W0 (the clock) and
from W1 (hunt number). The paired split of a reference against the matched one is the
number of studies found under that reference only (`more`) and under the matched one
only (`fewer`).

`Rf` is the one comparison recounted. The other fourteen go through the bench's own
functions in the run.

With the run's file as an argument, each count and split is compared with the run's:

    python3 -I -B experiments/tag-ref-locks/recount.py experiments/tag-ref-locks/reflocks.txt | diff experiments/tag-ref-locks/recount.txt -
"""

import importlib.util
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import tag_onset_bench as tb  # noqa: E402

_spec = importlib.util.spec_from_file_location("between_recount", ROOT / "experiments" / "tag-world-between" / "recount.py")
placement = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(placement)

LEVELS = (50, 75)
LETTERS = "abcdefgh"
SEED_BASE = {(50, "A"): 310000, (50, "B"): 314000, (75, "A"): 318000, (75, "B"): 322000}
STUDIES = 2000
SETS = 200
REFS = ("matched", "W0", "W1")


def stream(seed, branch):
    return np.random.Generator(np.random.PCG64((int(seed) * 1000003 + int(branch) * 9176) % 2**32))


def nearer_side(observed, sets):
    if observed is None:
        return 1.0
    missing = np.isnan(sets)
    low = int(np.count_nonzero(missing | (sets <= observed + 1e-12)))
    high = int(np.count_nonzero(missing | (sets >= observed - 1e-12)))
    return min(1.0, 2 * (min(low, high) + 1) / (sets.size + 1))


def bench_scores(data, world):
    """For each listener, the mean buzz score of each stranger's W0 or W1 cue list, in pool order."""
    out = {}
    for _t, listener, _m in data["encounters"]:
        buzz = data["tags"][listener].buzz
        values = []
        for other in data["pool"][listener]:
            cues = np.asarray(data["cache"][(listener, other, world, "buzz", False)], dtype=np.int64)
            values.append(float(buzz[cues].mean()) if cues.size else math.nan)
        out[listener] = np.asarray(values, dtype=np.float64)
    return out


def lock_scores(data, level, d):
    names = sorted(data["tags"])
    place = {name: i for i, name in enumerate(names)}
    out = {}
    for _t, listener, _m in data["encounters"]:
        grid = data["tags"][listener]
        values = []
        for stranger in data["pool"][listener]:
            other = data["tags"][stranger]
            u = np.random.default_rng([770077, d, place[listener], place[stranger]]).random(len(other.hunts))
            locked = [bool(x < level / 100) for x in u]
            mine = placement.cues_of(other, grid, locked)
            values.append(float(grid.buzz[np.asarray(mine, dtype=np.int64)].mean()) if mine else math.nan)
        out[listener] = np.asarray(values, dtype=np.float64)
    return out


def flags(data, cue_scores, ref_scores, base):
    """For each study, whether Rf is at or under .05 with the reference strangers scored from ref_scores."""
    enc = data["encounters"]
    out = []
    for seed in range(base, base + STUDIES):
        rng = stream(seed, 0)
        rows = [(listener, int(rng.integers(0, len(data["pool"][listener])))) for _t, listener, _m in enc]
        own = [cue_scores[listener][j] for listener, j in rows]
        kept = [v for v in own if not math.isnan(v)]
        observed = sum(kept) / len(kept) if kept else None
        rng = stream(seed, 13)
        columns = []
        for listener, _ in rows:
            alt = ref_scores[listener]
            columns.append(alt[rng.integers(0, alt.size, size=SETS)] if alt.size else np.full(SETS, np.nan))
        mat = np.vstack(columns)
        n = np.sum(~np.isnan(mat), axis=0)
        sets = np.full(SETS, np.nan)
        np.divide(np.nansum(mat, axis=0), n, out=sets, where=n > 0)
        out.append(nearer_side(observed, sets) <= 0.05 + 1e-12)
    return out


def run_lines(path):
    """The run's counts by (world, set, ref) and its splits by (world, ref, set)."""
    counts, splits = {}, {}
    key = None
    for line in Path(path).read_text().splitlines():
        if line.startswith("CELL "):
            fields = dict(part.split("=", 1) for part in line.split()[1:] if "=" in part)
            key = (fields.get("world") or fields.get("cue"), fields["set"])
        elif key and line.startswith("Rf ref="):
            m = re.match(r"Rf ref=(\S+) (\d+)/2000", line)
            counts[key + (m.group(1),)] = int(m.group(2))
        elif line.startswith("PAIR "):
            m = re.match(r"PAIR (\S+) ref=(\S+) (.*)$", line)
            for s, more, fewer in re.findall(r"\b([AB]) [+-]\d+ more=(\d+) fewer=(\d+)", m.group(3)):
                splits[(m.group(1), m.group(2), s)] = (int(more), int(fewer))
    return counts, splits


def main(argv):
    data = tb.ensure()
    run = run_lines(argv[0]) if argv else None
    ends = {"W0": bench_scores(data, "W0"), "W1": bench_scores(data, "W1")}
    print("tag-ref-locks recount")
    agree = total = 0
    for level in LEVELS:
        for d, letter in enumerate(LETTERS):
            world = f"L{level}{letter}"
            cue = lock_scores(data, level, d)
            for seed_set in ("A", "B"):
                base = SEED_BASE[(level, seed_set)]
                found = {
                    "matched": flags(data, cue, cue, base),
                    "W0": flags(data, cue, ends["W0"], base),
                    "W1": flags(data, cue, ends["W1"], base),
                }
                for ref in REFS:
                    k = sum(found[ref])
                    line = f"RF world={world} set={seed_set} ref={ref} found={k}/{STUDIES}"
                    if ref != "matched":
                        more = sum(1 for x, y in zip(found[ref], found["matched"]) if x and not y)
                        fewer = sum(1 for x, y in zip(found[ref], found["matched"]) if y and not x)
                        line += f" more={more} fewer={fewer}"
                    if run is not None:
                        total += 1
                        got = run[0].get((world, seed_set, ref))
                        ok = got == k
                        text = f" run={got}"
                        if ref != "matched":
                            pair = run[1].get((world, ref, seed_set))
                            ok = ok and pair == (more, fewer)
                            text += f" run_split={pair}"
                        agree += ok
                        line += text + (" same" if ok else " DIFFERENT")
                    print(line)
    if run is not None:
        print(f"recount: {agree} of {total} readings the same")


if __name__ == "__main__":
    main(sys.argv[1:])
