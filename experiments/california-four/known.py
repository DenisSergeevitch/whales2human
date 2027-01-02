#!/usr/bin/env python3
"""What the judge says of lines that four microphones have judged: python3 known.py known_lines.csv.gz   (the lines of the 205 Atlantic recordings of T-4607, version 3 = old, mended version 4 = new; four: 1 backed, 0 not, -1 cannot be asked)"""
import sys, pandas as pd
R = pd.read_csv(sys.argv[1]); R["yes"] = R.follow >= .15; R["both"] = R.yes & (R.twice <= .5)
for f, q in R.groupby("finder", sort=False):
    print(f"{f}: {len(q)} lines, {100 * (q.wrong >= .15).mean():.1f} of 100 follow at a delay 73 ms later")
    for four, name in ((1, "backed by four microphones"), (0, "not backed"), (-1, "cannot be asked")): g = q[q.four == four]; print(f"   {name}: {len(g)}, follow {100 * g.yes.mean():.0f} of 100, follow and no beat {100 * g.both.mean():.0f}")
