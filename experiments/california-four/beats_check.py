#!/usr/bin/env python3
"""Afterwards, not in the plan: are the lines that the loudness follows, but that have as much at twice their delay, really beats? The beats of one ship stand at whole multiples of one delay, whales do not. python3 beats_check.py new

For each recording with 10 such lines of version 3 or more: the one delay (60 to 200 ms, for a recording) of which most lines are whole multiples, within a tenth of it. The same for the confirmed lines. As a guess: the same number of delays drawn at random between 26 and 600 ms, 200 times. The best delay is sought anew each time.
"""
import sys
import numpy as np, pandas as pd

S = pd.read_csv(sys.argv[1] + "/mended/islands-said.csv.gz"); S = S[(S.finder == "old") & (S.follow >= .15)]; P = np.arange(30, 200, .5); g = np.random.default_rng(0)
def best(ms): f = [(np.abs(ms / p - np.round(ms / p)) * 1. <= .1).mean() - .2 for p in P]; return max(f) + .2, P[int(np.argmax(f))]
for name, Q in (("as much at twice the delay (beats)", S[S.twice > .5]), ("confirmed", S[S.twice <= .5])):
    a, n, r = [], 0, []
    for k, q in Q.groupby("recording"):
        if len(q) >= 10: s, p = best(q.ms.values); n += len(q); a.append(s * len(q)); r.append(len(q) * np.mean([best(g.uniform(26, 600, len(q)))[0] for _ in range(200)])); sys.argv[2:] and print("  ", k, len(q), round(s, 2), p)
    print(f"{name}: {len(Q)} lines, {n} in recordings with ten or more; {100 * sum(a) / n:.0f} of 100 stand at whole multiples of one delay, by chance {100 * sum(r) / n:.0f}")
