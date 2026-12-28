"""Which channel, and so which clock, does each start time in w04-order-align-anchors.csv come from?

Added after the review of #2095 (plan, dated note 7). Reads the committed peak times, no audio.
Every anchored coda is searched again on each channel of its tape with the rule of
w04_master_recount.py (every annotated gap within 3 ms, scale 1), keeping fits that start within
3 s of the published start. Then, for each pair of channels, the offset between the two starts of
the same coda is fitted as a line in tape time (Theil-Sen over codas more than 5 s apart).

  python3 -I w04_order_clocks.py S28V.xlsx            print the offsets
  python3 -I w04_order_clocks.py S28V.xlsx --write    also rewrite the anchors file with the columns
      file             channel file whose fit gives start_s (the smallest gap error)
      clock            channels that share that file's clock
      other_file       channel of the other clock where the coda also fits, if any
      other_start_s    its start there

Needs numpy and scipy.
"""
import csv
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from w04_master_recount import fits, read_peaks, xlsx_rows  # noqa: E402

FOLDERS = ["w04-order-align-peaks-c", "w04-order-align-peaks", "w04-master-recount-peaks"]
NEAR = 3.0          # s, largest distance from the published start
FOUR = {"84015"}    # tapes on which all four channels share one clock (the offsets printed here show it)


def channel(stem):
    """90009C12L -> 1, 90009C34R -> 4, 84015hi3 -> 3, 90040CH2 -> 2."""
    s = stem[5:]
    return {"C12L": 1, "C12R": 2, "C34L": 3, "C34R": 4}.get(s) or int(s[-1])


def clock(tape, stem):
    return "1-4" if tape in FOUR else "1-2" if channel(stem) <= 2 else "3-4"


def main():
    path = HERE / "w04-order-align-anchors.csv"
    gaps = {r["coda#"]: [float(r[f"ICI{i}"]) for i in range(1, int(float(r["NumClicks"])))]
            for r in xlsx_rows(Path(sys.argv[1]), "FULL")}
    rows = list(csv.DictReader(path.open(newline="")))
    out, total = [], Counter()
    for tape in dict.fromkeys(r["tape"] for r in rows):
        files = next(sorted((HERE / f).glob(f"{tape}*.txt")) for f in FOLDERS if any((HERE / f).glob(f"{tape}*.txt")))
        peaks = {p.stem: read_peaks(p)[3] for p in files}
        starts, used = defaultdict(dict), Counter()
        for r in (r for r in rows if r["tape"] == tape):
            s0 = float(r["start_s"])
            near = [(e, abs(s - s0), c, s) for c, t in peaks.items() for s, e in fits(t, gaps[r["coda"]])
                    if abs(s - s0) < NEAR]
            src = min(f for f in near if f[1] < 1e-4)          # start_s has four decimals
            here = clock(tape, src[2])
            for c in peaks:
                one = [f for f in near if f[2] == c]
                if len(one) == 1:                              # two fits on one channel: not used for offsets
                    starts[r["coda"]][c] = one[0][3]
            other = min((f for f in near if clock(tape, f[2]) != here), default=None)
            used[src[2]] += 1
            total["other clock too"] += other is not None
            out.append([r["tape"], r["coda"], r["clicks"], r["start_s"], r["weight"], src[2], here,
                        other[2] if other else "", f"{other[3]:.4f}" if other else ""])
        print(f"{tape}: starts from " + ", ".join(f"{c} {n}" for c, n in sorted(used.items())))
        for a, b in combinations(peaks, 2):
            got = np.array([(d[a], d[b] - d[a]) for d in starts.values() if a in d and b in d])
            if len(got) < 3:
                print(f"  {a} to {b}: {len(got)} codas on both, offset not measured")
                continue
            x, y = got[np.argsort(got[:, 0])].T
            k = np.median([(y[j] - y[i]) / (x[j] - x[i]) for i, j in combinations(range(len(x)), 2) if x[j] - x[i] > 5])
            res = np.abs(y - k * x - np.median(y - k * x)) * 1000
            print(f"  {a} to {b}: {len(got)} codas, offset {y[0]:+.3f} s at {x[0]:.0f} s and {y[-1]:+.3f} s at "
                  f"{x[-1]:.0f} s, drift {k * 1000:+.2f} ms/s, residual median {np.median(res):.1f} ms, "
                  f"largest {res.max():.1f} ms")
    print(f"{len(rows)} codas, {total['other clock too']} of them also fit on the other clock")
    if "--write" in sys.argv:
        with path.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(
                [["tape", "coda", "clicks", "start_s", "weight", "file", "clock", "other_file", "other_start_s"], *out])


if __name__ == "__main__":
    main()
