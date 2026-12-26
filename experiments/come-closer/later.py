"""The lead of come_closer.py on the untouched evening of the same day, with feeding read from pauses in the clicks.

later.py DIR clall.txt --plan   how well pauses find the known marks, support and power; the true evening is never scored
later.py DIR clall.txt          the score

Rules: plan-2.md. Counts and rates only.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "companion-stop")]
import come_closer as c  # noqa: E402
import companion_stop as cs  # noqa: E402

SHORT, LONG = 3, 60                 # seconds without a click that count as a pause
START = (15 * 60 + 31) * 60         # local time, the first minute after the last mark
SHIFT = 37732                       # local minus LATTE seconds (#344)
END = c.mc.TIMES[-1] + SHIFT


def pauses(clicks, grid):
    """For whales A, B, C: seconds of pause in each minute, and whether a pause begins in it."""
    share, begin = np.zeros((2, 3, len(grid)))
    for w, (tag, zero) in enumerate(cs.DEPTH["sw02_254"][0].items()):
        t = np.sort(clicks[tag][0]) + zero
        k = np.flatnonzero((np.diff(t) > SHORT) & (np.diff(t) < LONG))
        for i, m in enumerate(grid):
            share[w, i] = np.clip(np.minimum(t[k + 1], m + 60) - np.maximum(t[k], m), 0, None).sum()
            begin[w, i] = ((t[k] >= m) & (t[k] < m + 60)).any()
    return share, begin


def first(x):
    """Only the first minute of each run."""
    return x * (np.c_[np.zeros(3), x[:, :-1]] == 0)


def index(grid):
    return ((grid - SHIFT - c.mc.TIMES[0]) // 3).astype(int)


def auc(x, y):
    a, b = x[y == 1], x[y == 0]
    return (a[:, None] > b).mean() + (a[:, None] == b).mean() / 2


def power(r, cue, z, j, rng, level):
    null = c.cues(r, c.turned(cue, z, j, rng, 2000))
    m = c.design(r)
    xm = null @ m
    den = (xm * null).sum(1)
    out = []
    for e in (0, .05, .1, .15, .2, .28):
        hit = 0
        for k in range(1000):
            b = xm @ (r[:, 4] + e * null[k]) / den
            hit += np.mean(np.delete(b, k) >= b[k]) <= level
        out.append(f"{e:.2f} m/s {hit / 1000:.0%}")
    return ", ".join(out)


def main():
    z, flat, old, marks = c.load(Path(sys.argv[1]))
    clicks = cs.read(Path(sys.argv[2]))
    rng = np.random.default_rng(c.SEED)
    grid = np.arange(START, END, 60)
    j = index(grid)
    _, begin = pauses(clicks, grid)
    cue = first(begin)
    r = c.rows(z, flat, j)
    own = r[r[:, 1] == 0]
    early, _ = pauses(clicks, c.mc.CLOCK)
    if sys.argv[3:] == ["--plan"]:
        for w in range(3):
            d = c.at(z[w], old) >= c.DEEP
            print(f"whale {'ABC'[w]}: seconds of pause tell marked from unmarked deep minutes until 15:30, "
                  f"AUC {auc(early[w, d], marks[w, d]):.2f}; evening runs of pauses while deep "
                  f"{int(cue[w, c.at(z[w], j) >= c.DEEP].sum())}")
        print(f"evening rows {len(r)}, {int(c.cues(r, cue).sum())} after a first pause; "
              f"whale A feeding {len(own)}, {int(c.cues(own, cue).sum())}")
        print("all whales, found at p .025 if planted:", power(r, cue, z, j, rng, .025))
        print("whale A, found at p .025 if planted:", power(own, cue, z, j, rng, .025))
        return
    null = c.turned(cue, z, j, rng, 9999)
    c.line("1. evening, all whales", r, cue, null)
    c.line("2. evening, only whale A feeding", own, cue, null)
    print("no decision")
    for w in (1, 2):
        c.line(f"  evening, only whale {'ABC'[w]} feeding", r[r[:, 1] == w], cue, null)
    c.line("  evening, placebo before the pause", c.rows(z, flat, j, wait=-c.AHEAD), cue, null)
    for a in (3, 10):
        c.line(f"  evening, next {a} min", c.rows(z, flat, j, ahead=a), cue, null)
    c.line("  evening, every minute with a pause", r, begin, c.turned(begin, z, j, rng, 4999))
    _, b0 = pauses(clicks, c.mc.CLOCK)
    q, f0 = c.rows(z, flat, old), first(b0)
    n0 = c.turned(f0, z, old, rng, 4999)
    c.line("  until 15:30, pauses in place of marks", q, f0, n0)
    half = q[(q[:, 3] <= 139) & (q[:, 1] == 0)]
    c.line("  until 13:34, whale A, pauses in place of marks", half, f0, n0)


if __name__ == "__main__":
    main()
