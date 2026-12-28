"""Run w04_order_align.py with the clocks of channels 1-2 and 3-4 aligned. Post hoc.

Plan: experiments/w04-clock-align-plan.md. The offset between the clocks is a line fitted on the
anchored ordinary codas of w04-order-align-anchors.csv. Fits are found in each channel's own time;
only their starts are moved to the clock of channels 1-2 before fits within 0.1 s are joined.

Takes the options of w04_order_align.py, for tapes 90009, 90033 and 90040, plus
  --reverse   control: the offset with its sign reversed
Needs numpy and scipy. Run with python3 -I.
"""
import csv
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w04_order_align as oa  # noqa: E402
from w04_master_recount import SAME_EVENT, fits, xlsx_rows  # noqa: E402

NEAR, MIN_CODAS = 3.0, 10


class Tape(list):
    """Peak times per channel, with the line offset = a + k * t between the two channel pairs."""
    a = k = 0.0

    def common(self, ci, s):
        """A start in channel ci's own time, on the clock of channels 1-2 (channel order 1, 2, 3, 4)."""
        return s if ci < 2 else (s - self.a) / (1 + self.k)

    def own_time(self, ci, s):
        return s if ci < 2 else s * (1 + self.k) + self.a


def events(chans, gaps):
    """As w04_master_recount.events, but starts are compared on the common clock."""
    found = sorted((chans.common(ci, s), e, ci) for ci, t in enumerate(chans) for s, e in fits(t, gaps))
    groups = []
    for f in found:
        if groups and f[0] - groups[-1][-1][0] <= SAME_EVENT:
            groups[-1].append(f)
        else:
            groups.append([f])
    best = [min(g, key=lambda f: (f[1], f[2])) for g in groups]
    return [(ci, s, e) for s, e, ci in best]


def clock_line(chans, codas):
    """Offset of channels 3-4 against 1-2 from (start, gaps) of anchored codas: a, k, n, span, residuals."""
    got = []
    for s0, gaps in codas:
        one = {}
        for ci, t in enumerate(chans):
            near = [s for s, _ in fits(t, gaps) if abs(s - s0) < NEAR]
            if len(near) == 1:
                one[ci] = near[0]
        lo, hi = [one[c] for c in (0, 1) if c in one], [one[c] for c in (2, 3) if c in one]
        if lo and hi:
            got.append((np.mean(lo), np.mean(hi) - np.mean(lo)))
    assert len(got) >= MIN_CODAS, f"only {len(got)} codas on both clocks"
    x, y = np.array(sorted(got)).T
    k = float(np.median([(y[j] - y[i]) / (x[j] - x[i])
                         for i, j in combinations(range(len(x)), 2) if x[j] - x[i] > 5]))
    a = float(np.median(y - k * x))
    return a, k, len(x), (x[0], x[-1]), np.abs(y - a - k * x)


def main():
    reverse = "--reverse" in sys.argv
    if reverse:
        sys.argv.remove("--reverse")
    vachon = Path(sys.argv[sys.argv.index("--vachon") + 1])
    gaps = {r["coda#"]: [float(r[f"ICI{i}"]) for i in range(1, int(float(r["NumClicks"])))]
            for r in xlsx_rows(vachon, "FULL")}
    with (HERE / "w04-order-align-anchors.csv").open(newline="") as f:
        anchors = list(csv.DictReader(f))
    plain, cache = oa.load, {}

    def load(folders, tape):
        if tape not in cache:
            peaks, end = plain(folders, tape)
            assert len(peaks) == 4, f"{tape}: four channels expected"
            chans = Tape(peaks)
            codas = [(float(r["start_s"]), gaps[r["coda"]]) for r in anchors if r["tape"] == tape]
            a, k, n, span, res = clock_line(chans, codas)
            sign = -1 if reverse else 1
            chans.a, chans.k = sign * a, sign * k
            print(f"{tape}: channels 3-4 minus 1-2 = {a:+.4f} s {k * 1000:+.3f} ms/s * t, from {n} codas at "
                  f"{span[0]:.0f}-{span[1]:.0f} s, residual median {np.median(res) * 1000:.1f} ms, "
                  f"largest {res.max() * 1000:.1f} ms" + (" | REVERSED for this run" if reverse else ""))
            count = Counter(min(sum(abs(s - s0) < NEAR for _, s, _ in events(chans, g)), 3) for s0, g in codas)
            print(f"  anchored codas with 1, 2, 3 or more events within {NEAR:.0f} s: "
                  f"{count[1]}, {count[2]}, {count[3]} (none: {count[0]})")
            cache[tape] = chans, end
        return cache[tape]

    oa.load, oa.events = load, events
    oa.main()


if __name__ == "__main__":
    main()
