"""The cue lists of the sixteen worlds and the `Rf` count of every cell, made once more.

Written by the supervisor from the plan while the full command was running, without
reading `locks.py` beyond the names of its worlds and cells. It takes from the bench
the loaded tags and the pools of strangers, and from `locks.py` only its finished
cue lists, to compare with.

1. Lists. Every cue list of `L50a` to `L50h` and `L75a` to `L75h` is built with the
   supervisor's own placement (`by_clock` and `by_hunt` of
   `experiments/tag-world-between/recount.py`), its own draw of `u` and its own lock
   rule, and compared with the program's list value for value: 2,296 lists per world
   (1,148 pairs, with and without the exposure cut).
2. Counts. For each of the 32 cells the count of studies `Rf` finds is made again
   from those lists: the score of a list, the draw of strangers, the 200 reference
   sets and the nearer-side count are the supervisor's arithmetic. With the run's
   file as the first argument, the run's count is printed beside it.

`Rf` is the one comparison recounted. The other fourteen go through the bench's own
functions in the run, and check A ties those to the published cells.

It prints and writes nothing:

    python3 -I -B experiments/tag-lock-draws/recount.py experiments/tag-lock-draws/locks.txt | diff experiments/tag-lock-draws/recount.txt -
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
sys.path.insert(0, str(HERE))

import tag_onset_bench as tb  # noqa: E402

_spec = importlib.util.spec_from_file_location("between_recount", ROOT / "experiments" / "tag-world-between" / "recount.py")
placement = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(placement)

LEVELS = (50, 75)
LETTERS = "abcdefgh"
SEED_BASE = {(50, "A"): 310000, (50, "B"): 314000, (75, "A"): 318000, (75, "B"): 322000}
STUDIES = 2000
SETS = 200


def stream(seed, branch):
    return np.random.Generator(np.random.PCG64((int(seed) * 1000003 + int(branch) * 9176) % 2**32))


def nearer_side(observed, sets):
    if observed is None:
        return 1.0
    missing = np.isnan(sets)
    low = int(np.count_nonzero(missing | (sets <= observed + 1e-12)))
    high = int(np.count_nonzero(missing | (sets >= observed - 1e-12)))
    return min(1.0, 2 * (min(low, high) + 1) / (sets.size + 1))


def found(data, scores, base):
    """Studies of 29 encounters in which Rf is at or under .05, of 2,000."""
    enc = data["encounters"]
    count = 0
    for seed in range(base, base + STUDIES):
        rng = stream(seed, 0)
        rows = []
        for _t, listener, _m in enc:
            rows.append((listener, int(rng.integers(0, len(data["pool"][listener])))))
        own = [scores[listener][j] for listener, j in rows]
        kept = [v for v in own if not math.isnan(v)]
        observed = sum(kept) / len(kept) if kept else None
        rng = stream(seed, 13)
        columns = []
        for listener, _ in rows:
            alt = scores[listener]
            columns.append(alt[rng.integers(0, alt.size, size=SETS)] if alt.size else np.full(SETS, np.nan))
        mat = np.vstack(columns)
        n = np.sum(~np.isnan(mat), axis=0)
        sets = np.full(SETS, np.nan)
        np.divide(np.nansum(mat, axis=0), n, out=sets, where=n > 0)
        if nearer_side(observed, sets) <= 0.05 + 1e-12:
            count += 1
    return count


def run_counts(path):
    out = {}
    key = None
    for line in Path(path).read_text().splitlines():
        if line.startswith("CELL "):
            fields = dict(part.split("=", 1) for part in line.split()[1:] if "=" in part)
            key = (fields["world"], fields["seeds"].split("-")[0])
        elif key and line.startswith("Rf "):
            out[key] = int(re.match(r"Rf (\d+)/2000", line).group(1))
            key = None
    return out


def main(argv):
    data = tb.ensure()
    names = sorted(data["tags"])
    place = {name: i for i, name in enumerate(names)}
    listeners = [listener for _t, listener, _m in data["encounters"]]

    import locks  # the program's finished lists, for the comparison only

    theirs, _means = locks.build_worlds(data)
    print("tag-lock-draws recount")
    scores = {}
    for level in LEVELS:
        for d, letter in enumerate(LETTERS):
            world = f"L{level}{letter}"
            same = differs = hunts = locked_n = 0
            scores[world] = {}
            for listener in listeners:
                values = []
                for stranger in data["pool"][listener]:
                    other = data["tags"][stranger]
                    u = np.random.default_rng([770077, d, place[listener], place[stranger]]).random(len(other.hunts))
                    locked = [bool(x < level / 100) for x in u]
                    hunts += len(locked)
                    locked_n += sum(locked)
                    for exposure in (False, True):
                        grid = data["prefix"].get(listener, data["tags"][listener]) if exposure else data["tags"][listener]
                        mine = placement.cues_of(other, grid, locked)
                        if mine == [int(x) for x in theirs[(listener, stranger, world, "buzz", exposure)]]:
                            same += 1
                        else:
                            differs += 1
                        if not exposure:
                            values.append(float(grid.buzz[np.asarray(mine, dtype=np.int64)].mean()) if mine else math.nan)
                scores[world][listener] = np.asarray(values, dtype=np.float64)
            print(f"LISTS world={world} same={same} differ={differs} hunts_locked={locked_n}/{hunts}")
    run = run_counts(argv[0]) if argv else None
    agree = total = 0
    for level in LEVELS:
        for letter in LETTERS:
            world = f"L{level}{letter}"
            for seed_set in ("A", "B"):
                base = SEED_BASE[(level, seed_set)]
                k = found(data, scores[world], base)
                line = f"RF world={world} set={seed_set} seeds={base}-{base + STUDIES - 1} found={k}/{STUDIES}"
                if run is not None:
                    total += 1
                    got = run.get((world, str(base)))
                    agree += got == k
                    line += f" run={got} {'same' if got == k else 'DIFFERENT'}"
                print(line)
    if run is not None:
        print(f"recount: {agree} of {total} cells the same")


if __name__ == "__main__":
    main(sys.argv[1:])
