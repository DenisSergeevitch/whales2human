"""Checks chosen after the score of score.py, to break it. None of them votes. Run beside trains.csv.gz."""
import numpy as np

from score import FAR, LATER, NEAR, Trains, like, say

T = Trains()
z = T.usual(T.y)
near = T.pairs(NEAR, FAR)
keep = lambda m: tuple(x[m[near[0]] & m[near[1]]] for x in near)


def within(group, columns=()):
    """less the mean of each group, and less what the columns explain within groups"""
    g = np.unique(group, return_inverse=True)[1]
    off = lambda v: v - (np.bincount(g, v) / np.bincount(g))[g]
    y = off(T.y)
    if len(columns):
        X = np.column_stack([off(np.asarray(v, float)) for v in columns])
        y = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    return y


print("The clock")
same = [T.pairs((d - 1.3, d + 1.3), FAR) for d in (24, 48, 72)]
clock = tuple(np.concatenate([p[k] for p in same]) for k in (0, 1))
say("  different whales 1 to 3 days apart at the same clock hour", like(T, z, clock))
say("  A less that", like(T, z, near, clock))
hour = (T.h.astype(int) % 24)
say("  A, pace less the mean of its deployment and clock hour", like(T, within(T.rec * 100 + hour), near))

print("Slow change")
say("  A, pace less the mean of its deployment and 30 days", like(T, within(T.rec * 1000 + (T.h // 720).astype(int)), near))
say("  A, pace less the mean of its deployment and week", like(T, within(T.week), near))
say("  A, pace less the mean of its deployment and day", like(T, within(T.rec * 10000 + (T.h // 24).astype(int)), near))

print("What C takes out, one at a time")
names = "log spacing and square", "log clicks in the file", "noise", "level", "share of the clicks"
c = T.conditions()
for name, cols in zip(names, (c[:2], c[2:3], c[3:4], c[4:5], c[5:6])):
    say(f"  {name}", like(T, T.usual(T.y, cols), near))

print("Readings that could be wrong")
say("  whales that differ by 1 ms or more", like(T, z, T.pairs(NEAR, 1.0)))
say("  jitter 0.01 or more (no machine-regular trains)", like(T, z, keep(T.d["jitter"] >= 0.01)))
say("  pace 0.45 to 1.0 s only", like(T, z, keep((T.d["pace"] >= 0.45) & (T.d["pace"] <= 1.0))))
say("  trains of 50 clicks or more", like(T, z, keep(T.d["clicks"] >= 50)))
say("  a clearer spacing (peak above 8 and twice the next)", like(T, z, keep((T.d["peak"] > 8) & (T.d["peak"] > 2 * T.d["second"]))))
say("  no other clicks meanwhile (train is 90% of them)", like(T, z, keep(T.d["clicks"] >= 0.9 * T.d["meanwhile"])))

print("Who carries it")
say("  without station 17", like(T, z, keep(T.place != "stn17")))
for s in np.unique(T.place):
    say(f"  {s}", like(T, z, keep(T.place == s)))
print(f"  share of trains by spacing: below 3.6 ms {(T.sp < 3.6).mean():.0%}, 4.3 ms or more {(T.sp >= 4.3).mean():.0%}")
