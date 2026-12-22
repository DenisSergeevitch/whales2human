"""After a comment by @abarsegov on #1338: fit the clock on the earlier half of the day, test the names on the later half.

forward.py clall.txt
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import click_maker as m  # noqa: E402

label, told, when, delay = m.usable(m.read(sys.argv[1]))
label, when, delay = label[told], when[told], delay[told]
block = np.r_[0, np.cumsum(np.diff(when) > 600)]
middle = (when.min() + when.max()) / 2
o, p = (x.ravel() for x in np.meshgrid(np.arange(-1, 1.0001, .002), np.arange(-50, 50.01, .25) * 1e-6))
right = np.array([np.sign(d - o - p * (t - middle)) == s for t, d, s in zip(when, delay, label)])
half = (block[-1] + 1) // 2
for name, fit in (("earlier half fits, later half tests", block < half), ("later half fits, earlier half tests", block >= half)):
    clocks = right[fit].all(0)
    hits = right[~fit][:, clocks].sum(0)
    print(f"{name}: {fit.sum()} stretches fitted, {clocks.sum()} of {len(o)} clocks put them all right")
    print(f"  the other {(~fit).sum()}: {hits.min()} to {hits.max()} right, median {np.median(hits):.0f}. "
          f"With no correction {(np.sign(delay) == label)[~fit].sum()}")
    if hits.size:
        turned = (~right[~fit])[:, clocks].any(1).sum()
        print(f"  stretches whose answer depends on the clock chosen: {turned}")
    rng = np.random.default_rng(20261222)       # names of the tested half swapped by block, same clocks
    flips = rng.choice([True, False], (9999, block[-1] + 1))[:, block[~fit]]
    worst = right[~fit][:, clocks]
    typical = np.median(worst, 1) >= .5
    null = (typical == flips).sum(1)
    print(f"  majority over those clocks: {typical.sum()} right, p {(1 + (null >= typical.sum()).sum()) / 10000:.4f}")
