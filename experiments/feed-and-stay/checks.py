"""Checks chosen after the score: checks.py D. Rules and reading: ../../theories/failed/feed-and-stay.md"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feed_and_stay as fs  # noqa: E402

folder, rng = Path(sys.argv[1]), np.random.default_rng(20261224)
clicks = fs.cs.read(folder / "clall.txt")
every = sorted(fs.gh.load(folder / "clall.txt"))
tags = [t for t in every if not t.startswith(fs.SEEN)]
minutes = fs.baseline(folder, [t for t in every if t.startswith(fs.cs.NORWAY)], clicks)
rows, dates = fs.table(clicks, tags, minutes)
print("one thing held at a time")
for name, c in (("first buzz", 4), ("median depth so far", 5), ("depth of the first click", 6)):
    fs.tell(name, rows, rng, beside=(c,))
fs.tell("minute of the first buzz instead of the count", rows, rng, column=4)
print("other ways to score")
fs.tell("with the four dates of #1445 added", fs.table(clicks, every, minutes)[0], rng)
ranked = rows.copy()
for w in np.unique(rows[:, 1]):
    k = rows[:, 1] == w
    for c in (2, 3):
        v = rows[k, c]
        ranked[k, c] = ((v[:, None] > v).sum(1) + (v[:, None] == v).sum(1) / 2) / k.sum()
fs.tell("ranks within a whale (slope of ranks)", ranked, rng)
own = np.array([fs.slope(rows[rows[:, 1] == w])[0] for w in np.unique(rows[:, 1])])
print(f"  whales with a longer stay after more buzzes: {(own > 0).sum()} of {np.isfinite(own).sum()}")
print("total length of the hunt: spread within a whale %.1f min, around a mean of %.1f" % (fs.slope(rows)[2].std(), rows[:, 3].mean() + 20))
