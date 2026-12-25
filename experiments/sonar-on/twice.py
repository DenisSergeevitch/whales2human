"""Post hoc, written after check.py found shared clicks: what happens to an onset once they are removed?

twice.py clall.txt [--rows]

At each onset on the nine measured dates, mark the recipient's clicks that a companion's list repeats:
part of a run of four successive gaps equal to 2 ms, within 3 s of the pair's clock. Report how much of
the first minute is shared, how far apart the two lists start, and how long until the recipient's own
unshared train begins. --rows adds the time and depth of each onset. Keep that output local: the click
table has no license.
"""
import sys
from collections import defaultdict

import numpy as np

ROWS = "--rows" in sys.argv
CLOCK = {
    "sw02_254": {"a": 40164, "b": 37731, "c": 38055}, "sw03_253": {"a": 0, "b": 582.55, "c": 2363.91},
    "sw14_119": {"a": 0, "b": 1870.17}, "sw15_061": {"b": 0, "c": 3833.84},
    "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84, "d": 3053.39}, "sw15_090": {"a": 0, "b": 1449.80},
    "sw15_091": {"a": 0, "b": 2011.47}, "sw18_140": {"a": 0, "b": 2093.46}, "sw21_215": {"a": 0, "b": 13570.05},
}
clock = {d + k: o for d, g in CLOCK.items() for k, o in g.items()}
rows = defaultdict(dict)
with open([a for a in sys.argv[1:] if a != "--rows"][0]) as f:
    next(f)
    for line in f:
        _, s, tag, z = line.replace('"', "").split()
        if tag in clock:
            rows[tag].setdefault(float(s), float("nan") if z == "NA" else float(z))
T = {t: np.array(sorted(r)) for t, r in rows.items()}
Z = {t: np.array([rows[t][s] for s in T[t]]) for t in T}


def onsets(t, z):
    after = np.searchsorted(t, t + 30, "right") - np.arange(len(t))
    out, last = [], -np.inf
    for j in np.flatnonzero(after >= 10):
        if t[j] - last > 300:
            later = (t > t[j] + 60) & (t < t[j] + 120)
            if later.sum() >= 3 and np.nanmedian(z[later]) - z[j] >= 20:
                out.append(j)
        last = max(last, t[j + after[j] - 1])
    return out


def shared(b):
    """For each click of b: the companion that repeats it."""
    who = np.full(len(T[b]), "", object)
    gb = np.diff(T[b])
    for a in T:
        if a == b or a[:8] != b[:8]:
            continue
        ga, move = np.diff(T[a]), clock[b] - clock[a]
        lo, hi = np.searchsorted(T[a], T[b] + move - 3), np.searchsorted(T[a], T[b] + move + 3, "right")
        for i in range(len(gb) - 3):
            j = np.arange(lo[i], min(hi[i], len(ga) - 3))
            j = j[np.abs(ga[j] - gb[i]) < .002]
            for k in (1, 2, 3):
                j = j[np.abs(ga[j + k] - gb[i + k]) < .002]
            if len(j):
                who[i:i + 5] = a
    return who


On = {t: onsets(T[t], Z[t]) for t in T}
listed = {t: shared(t) for t in T}
print("tag        shared in first minute  companion   lists start apart   own train without shared clicks begins")
moved = []
for b in sorted(T):
    who = listed[b]
    first = {j: np.flatnonzero((T[b] >= T[b][j]) & (T[b] <= T[b][j] + 60)) for j in On[b]}
    tainted = [j for j in On[b] if (who[first[j]] != "").any()]
    usual = [Z[b][j] for j in On[b] if j not in tainted]
    left = who == ""
    t2, z2 = T[b][left], Z[b][left]
    for j in tainted:
        k = first[j]
        a = next(x for x in who[k] if x)
        apart = [T[a][i] + clock[a] - T[b][j] - clock[b] for i in On[a]]
        near = min(apart, key=abs) if apart else np.inf
        run = np.searchsorted(t2, t2 + 30, "right") - np.arange(len(t2)) >= 10
        own = np.flatnonzero(run & (t2 >= T[b][j]))
        z = z2[own[0]] if len(own) else np.nan
        moved.append((Z[b][j], z, np.median(usual) if usual else np.nan))
        print(f"{b} {np.mean(who[k] != ''):21.0%} {a:>12s}  " + (f"{abs(near):15.2f} s" if abs(near) < 600 else f"{'-':>17s}")
              + (f" {t2[own[0]] - T[b][j]:+20.0f} s" if len(own) else f"{'-':>22s}")
              + (f"   row {T[b][j]:.1f} s, {Z[b][j]:.0f} m, own unshared onsets {' '.join(f'{u:.0f}' for u in usual)}" if ROWS else ""))
m = np.array(moved)
ok = np.isfinite(m).all(1)
print(f"\n{len(m)} shared onsets. Median distance from the whale's own unshared median: "
      f"{np.median(np.abs(m[ok, 0] - m[ok, 2])):.0f} m as listed, {np.median(np.abs(m[ok, 1] - m[ok, 2])):.0f} m without the shared clicks")

print("\nevery pair of starts on two tags of a date, by how far apart they are")
pairs = []
for a in T:
    for b in T:
        if a < b and a[:8] == b[:8]:
            for i in On[a]:
                for j in On[b]:
                    k = (T[a] >= T[a][i]) & (T[a] <= T[a][i] + 60)
                    pairs.append((a, b, abs(T[a][i] + clock[a] - T[b][j] - clock[b]), np.mean(listed[a][k] == b)))
for low, high in ((0, 1), (1, 10), (10, 60), (60, 300)):
    here = [q for q in pairs if low <= q[2] < high]
    print(f"  {low:3d}-{high:3d} s: {len(here):2d} pairs, {sum(q[3] > .5 for q in here):2d} with most of the first minute identical")
print("\nstarts within 10 s that share less than half of the first minute")
for a, b, d, s in sorted(pairs, key=lambda q: q[2]):
    if d < 10 and s <= .5:
        print(f"  {a} / {b[-1]}: {d:.2f} s apart, {s:.0%} shared")
