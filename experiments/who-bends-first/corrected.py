"""Correction after the score (review of #1428 by @DenisSergeevitch): pitch measured from the tag's own level at the surface.

A tag can slip on the skin. From then on its pitch is off by a constant, and a fixed limit of 10 degrees puts the bend
minutes too early. Here the limit is 10 degrees below the median pitch from 120 to 20 s before the whale is gone.

corrected.py S06 --plan   other departures only
corrected.py S06          the score, with all gaps
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import who_bends_first as w  # noqa: E402

FROM, TO = 120.0, 20.0
planned = w.departures


def departures(tag, v):
    p, fs, out = v["p"], v["fs"], []
    for came, _, gone, left in planned(tag, v):
        g = w.sample(tag, gone, fs)
        s = slice(max(g - int(FROM * fs), w.sample(tag, came, fs), 0), g - int(TO * fs))
        up = v["pitch"][s][p[s] < w.GONE]
        level = np.median(up) if len(up) >= 10 * fs else np.nan
        k = g - 1
        while k > 0 and v["pitch"][k] <= level + w.BEND:
            k -= 1
        out.append((came, float(w.common(tag, k / fs)) if np.isfinite(level) else np.nan, gone, left, level))
    return out


w.departures = departures


def main():
    tags = w.load(sys.argv[1])
    rows, dives = w.shared(tags)
    joint, apart = [r for r in rows if r[4]], [r for r in rows if not r[4]]
    if sys.argv[2:] == ["--plan"]:
        busy = {(t, v[3]) for r in joint for t, v in zip(r[1], r[3])}
        alone = [v for t, q in dives.items() for v in q if (t, v[3]) not in busy]
        long, level = np.array([v[2] - v[1] for v in alone]), np.array([v[4] for v in alone])
        print(f"other departures: {len(alone)}, level at the surface missing in {np.isnan(level).sum()}, more than 20 degrees from flat in {(np.abs(level) > 20).sum()}")
        print(f"  from the bend to gone, median {np.nanmedian(long):.1f} s, middle half {np.nanquantile(long, .25):.1f} to {np.nanquantile(long, .75):.1f}, over 30 s in {(long > 30).sum()}")
        return
    rng = np.random.default_rng(20261222)
    gaps, before = zip(*[w.measure(r) for r in joint])
    print("pair, seconds from the first bend to the second, level at the surface of the two tags in degrees, bend to gone in seconds")
    for r, g, b in zip(joint, gaps, before):
        one = [t[2:] for t in r[1]]
        print(f"  {one[0]}/{one[1][-1]}: {g:5.1f}  levels {r[3][0][4]:+.0f} and {r[3][1][4]:+.0f}, bend to gone {r[3][0][2] - r[3][0][1]:.1f} and {r[3][1][2] - r[3][1][1]:.1f}" + (", second bent before the first was gone" if b else ""))
    print(f"median {np.median(gaps):.1f} s; within {w.AT_ONCE:.0f} s in {sum(g <= w.AT_ONCE for g in gaps)} of {len(gaps)}, within 10 s in {sum(g <= 10 for g in gaps)}")
    print(f"  the second bent before the first was gone in {sum(before)} of {len(before)}  -> {w.verdict(gaps, before)}")
    for name, use in (("together", joint), ("apart", apart)):
        got, n, p = w.heading(tags, use, rng)
        print(f"  headings alike in the last minute, {name}: rank {got:.2f} ({n} stays, .50 by luck), p {p:.4f}")


if __name__ == "__main__":
    main()
