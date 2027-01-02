"""The `Rf` count of every cell at 7 encounters under each reference, and the paired splits, made once more.

Written by the supervisor from the plan before the full command was run. It imports
nothing from `seven.py`, `reflocks.py`, `locks.py` or `mismatch.py`. It uses the
supervisor's second count of T-5805 (`experiments/tag-ref-locks/recount.py`) for the
random stream, the nearer-side count, the lock worlds (own placement, own draw of `u`,
own lock rule) and the reading of the run's file. Like that count it takes from the
bench the loaded tags with their hunts, the encounters with their listeners, the
stranger pools, the per-second buzz score of each listener and the finished cue lists
of W0 and W1: it is independent of this task's program, not of the bench.

What is new here is the study of 7 encounters: stream 0 of a seed draws 7 encounters
with replacement, then one stranger for each in that order; stream 13 draws the 200
reference strangers of each of the 7.

`Rf` is the one comparison recounted.

    python3 -I -B experiments/tag-draws-seven/recount.py --published
        the four published cue cells only, beside T-5690's and T-5734's counts (run before the full command)
    python3 -I -B experiments/tag-draws-seven/recount.py experiments/tag-draws-seven/seven.txt | diff experiments/tag-draws-seven/recount.txt -
        every cell, with the run's count and split beside it
"""

import importlib.util
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

_spec = importlib.util.spec_from_file_location("reflocks_recount", ROOT / "experiments" / "tag-ref-locks" / "recount.py")
first = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(first)
tb = first.tb

LEVELS = (50, 75)
LETTERS = "abcdefgh"
SEED_BASE = {(50, "A"): 308000, (50, "B"): 312000, (75, "A"): 316000, (75, "B"): 320000}
STUDIES = 2000
SETS = 200
SIZE = 7
REFS = ("matched", "W0", "W1")
# T-5734's published counts at 7 encounters (mismatch.txt): clock, hunt number.
PUBLISHED = {("L50a", "A"): (110, 87), ("L50b", "B"): (124, 97), ("L75a", "A"): (129, 100), ("L75b", "B"): (101, 83)}


def flags(data, cue_scores, ref_scores, base):
    """For each study of 7 encounters, whether Rf is at or under .05 with the reference scored from ref_scores."""
    enc = data["encounters"]
    out = []
    for seed in range(base, base + STUDIES):
        rng = first.stream(seed, 0)
        picks = [int(i) for i in rng.integers(0, len(enc), size=SIZE)]
        rows = []
        for i in picks:
            listener = enc[i][1]
            rows.append((listener, int(rng.integers(0, len(data["pool"][listener])))))
        own = [cue_scores[listener][j] for listener, j in rows]
        kept = [v for v in own if not math.isnan(v)]
        observed = sum(kept) / len(kept) if kept else None
        rng = first.stream(seed, 13)
        columns = []
        for listener, _ in rows:
            alt = ref_scores[listener]
            columns.append(alt[rng.integers(0, alt.size, size=SETS)] if alt.size else np.full(SETS, np.nan))
        mat = np.vstack(columns)
        n = np.sum(~np.isnan(mat), axis=0)
        sets = np.full(SETS, np.nan)
        np.divide(np.nansum(mat, axis=0), n, out=sets, where=n > 0)
        out.append(first.nearer_side(observed, sets) <= 0.05 + 1e-12)
    return out


def matched_published():
    """T-5690's matched Rf counts at 7 encounters, from between.txt."""
    out, world = {}, None
    for line in (ROOT / "experiments" / "tag-world-between" / "between.txt").read_text().splitlines():
        if line.startswith("CELL "):
            fields = dict(part.split("=", 1) for part in line.split()[1:] if "=" in part)
            world = fields["world"] if fields.get("size") == "7" and fields.get("how") == "-" else None
        elif world and line.startswith("Rf "):
            m = re.match(r"Rf\s+(\d+)/2000", line)
            if m and world not in out:
                out[world] = int(m.group(1))
    return out


def main(argv):
    published = "--published" in argv
    argv = [a for a in argv if a != "--published"]
    data = tb.ensure()
    run = first.run_lines(argv[0]) if argv else None
    ends = {"W0": first.bench_scores(data, "W0"), "W1": first.bench_scores(data, "W1")}
    print("tag-draws-seven recount" + (", the four published cue cells" if published else ""))
    matched = matched_published() if published else {}
    agree = total = 0
    for level in LEVELS:
        for d, letter in enumerate(LETTERS):
            world = f"L{level}{letter}"
            cue = None
            for seed_set in ("A", "B"):
                if published and (world, seed_set) not in PUBLISHED:
                    continue
                if cue is None:
                    cue = first.lock_scores(data, level, d)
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
                    if published:
                        want = matched.get(world) if ref == "matched" else PUBLISHED[(world, seed_set)][0 if ref == "W0" else 1]
                        total += 1
                        agree += want == k
                        line += f" published={want} {'same' if want == k else 'DIFFERENT'}"
                    elif run is not None:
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
    if published:
        print(f"recount of published cells: {agree} of {total} the same")
    elif run is not None:
        print(f"recount: {agree} of {total} readings the same")


if __name__ == "__main__":
    main(sys.argv[1:])
