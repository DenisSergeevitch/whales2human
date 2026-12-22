"""Second calculation for sonar_on.py, written from plan.md with plain loops and no shared code.

check.py clall.txt rows.txt [S06 directory] [--rows]

rows.txt is the output of `sonar_on.py clall.txt --rows`. Part 1 rebuilds every onset, cue and the
slope. Part 2 looks for the companion's clicks on the recipient's list at each onset. Part 3 asks a
simpler question, clicking against silent within whales, with labels shuffled inside each whale.
Part 4 replaces the assumed descent speed by measured pressure, and needs scipy. --rows also lists the
shared onsets with their times and depths, which `sonar_on.py --drop` reads. Keep that output local:
the click table has no license.
"""
import math
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
from statistics import mean, median

ROWS = "--rows" in sys.argv
args = [a for a in sys.argv[1:] if a != "--rows"]
CLOCK = {
    "sw02_254": {"a": 40164, "b": 37731, "c": 38055}, "sw03_253": {"a": 0, "b": 582.55, "c": 2363.91},
    "sw14_119": {"a": 0, "b": 1870.17}, "sw15_061": {"b": 0, "c": 3833.84},
    "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84, "d": 3053.39}, "sw15_090": {"a": 0, "b": 1449.80},
    "sw15_091": {"a": 0, "b": 2011.47}, "sw18_140": {"a": 0, "b": 2093.46}, "sw21_215": {"a": 0, "b": 13570.05},
}
offset = {d + x: o for d, g in CLOCK.items() for x, o in g.items()}
depth = {t: {} for t in offset}
for n, line in enumerate(open(args[0])):
    if n:
        _, s, tag, z = line.replace('"', "").split()
        if tag in depth:
            depth[tag].setdefault(float(s), math.nan if z == "NA" else float(z))
times = {t: sorted(d) for t, d in depth.items()}


def count(t, lo, hi):  # clicks in (lo, hi]
    return bisect_right(times[t], hi) - bisect_right(times[t], lo)


def onsets(tag):
    ts, found, quiet_since = times[tag], [], -math.inf
    for i, s in enumerate(ts):
        end = bisect_right(ts, s + 30)
        if end - i < 10:
            continue
        if s - quiet_since > 300:
            later = [depth[tag][x] for x in ts[end:bisect_left(ts, s + 120)] if s + 60 < x]
            later = [z for z in later if not math.isnan(z)]
            if len(later) >= 3 and median(later) - depth[tag][s] >= 20:
                found.append(s)
        quiet_since = max(quiet_since, ts[end - 1])
    return found


def build(crossing):
    rows = []
    for tag in offset:
        mine = []
        for s in onsets(tag):
            z = depth[tag][s]
            at = crossing(tag, s, z)
            if at is None:
                continue
            near = [a for a in offset if a[:8] == tag[:8] and a != tag
                    and times[a][0] <= at + offset[tag] - offset[a] <= times[a][-1]]
            if near:
                on = any(count(a, at + offset[tag] - offset[a] - 60, at + offset[tag] - offset[a]) >= 10 for a in near)
                mine.append((tag, s, z, int(on), near))
        rows += mine if len(mine) >= 3 else []
    return rows


def slope(rows):
    top = bottom = 0
    for tag, s, z, on, _ in rows:
        rest = [(math.exp(-abs(s - r[1]) / 7200), r[2], r[3]) for r in rows if r[0] == tag and r[1] != s]
        w = sum(r[0] for r in rest)
        ry, rc = z - sum(r[0] * r[1] for r in rest) / w, on - sum(r[0] * r[2] for r in rest) / w
        top, bottom = top + rc * ry, bottom + rc * rc
    return top / bottom


assumed = build(lambda tag, s, z: s - max(0, z - 50) / 1.3)
print(f"1. {len(assumed)} dives, {sum(r[3] for r in assumed)} with a clicking companion, slope {slope(assumed):+.2f} m")
theirs = [x.split() for x in open(args[1]) if x.startswith("row ")]
unmatched = list(theirs)
for tag, t, z, on, _ in assumed:  # printed to 0.1 s and 0.1 m
    for r in unmatched:
        if r[2] == tag and abs(float(r[3]) - offset[tag] - t) < .06 and abs(float(r[4]) - z) < .06 and int(r[5]) == on:
            unmatched.remove(r)
            break
print(f"   rows of the first script: {len(theirs)}, without a partner here: {len(unmatched)}")


def leaked(tag, s, near):
    """Four successive gaps in the first minute that a companion repeats to 2 ms, within 3 s of the clock."""
    mine = times[tag][bisect_left(times[tag], s):bisect_right(times[tag], s + 60)]
    for c in near:
        move = offset[tag] - offset[c]
        for i in range(len(mine) - 4):
            for j in range(bisect_left(times[c], mine[i] + move - 3), bisect_right(times[c], mine[i] + move + 3)):
                if j + 4 < len(times[c]) and all(
                        abs((mine[i + k + 1] - mine[i + k]) - (times[c][j + k + 1] - times[c][j + k])) < .002 for k in range(4)):
                    return True
    return False


bad = [r for r in assumed if leaked(r[0], r[1], r[4])]
kept = [r for r in assumed if r not in bad]
print(f"2. onsets sharing clicks with a companion: {len(bad)}, companion silent before {sum(not r[3] for r in bad)}")
print("   by tag:", ", ".join(f"{t} {n}" for t, n in sorted(Counter(r[0] for r in bad).items())))


def contrast(rows):
    """Clicking minus silent within each whale, weighted by the information each whale holds."""
    top = bottom = 0
    for tag in {r[0] for r in rows}:
        on, off = [r[2] for r in rows if r[0] == tag and r[3]], [r[2] for r in rows if r[0] == tag and not r[3]]
        if on and off:
            w = len(on) * len(off) / (len(on) + len(off))
            top, bottom = top + w * (mean(on) - mean(off)), bottom + w
    return top / bottom


def shuffled(rows, draws=5000):
    rng, seen, hits = random.Random(1), contrast(rows), 0
    for _ in range(draws):
        new = []
        for tag in sorted({r[0] for r in rows}):
            mine = [r for r in rows if r[0] == tag]
            labels = [r[3] for r in mine]
            rng.shuffle(labels)
            new += [(r[0], r[1], r[2], x, r[4]) for r, x in zip(mine, labels)]
        hits += abs(contrast(new)) >= abs(seen)
    return seen, (hits + 1) / (draws + 1)


for r in bad if ROWS else []:
    print(f"     {r[0]} {r[1]:9.1f} s, onset {r[2]:3.0f} m, own other dives {mean(x[2] for x in assumed if x[0] == r[0] and x[1] != r[1]):3.0f} m, companion {'clicking' if r[3] else 'silent'}")
have = [t for t in offset if len({r[3] for r in kept if r[0] == t}) == 2]
print("   without them: slope %+.2f m on %d dives; clicking minus silent %+.1f m, shuffle p = %.3f" % (
    slope(kept), len(kept), *shuffled([r for r in kept if r[0] in have])))

both = [t for t in offset if len({r[3] for r in assumed if r[0] == t}) == 2]
used = [r for r in assumed if r[0] in both]
print("3. whales with both cues: %d, %d dives. Clicking minus silent %+.1f m, shuffle p = %.3f" % (len(both), len(used), *shuffled(used)))

if len(args) > 2:
    from scipy.io import loadmat
    pressure = {}
    for tag in offset:
        f = Path(args[2]) / f"{tag}prh10.mat"
        if f.exists():
            m = loadmat(f, variable_names=["p", "fs"])
            pressure[tag] = m["p"].ravel(), float(m["fs"].ravel()[0])

    def measured(tag, s, z):
        if tag not in pressure:
            return None
        p, fs = pressure[tag]
        i = min(int(s * fs), len(p) - 1)
        while i > 0 and p[i] > 50:
            i -= 1
        return i / fs
    real = build(measured)
    old = {(r[0], r[1]): r[3] for r in assumed}
    speed = [(r[2] - 50) / (r[1] - measured(*r[:3])) for r in real if r[2] > 60]
    print(f"4. measured 50 m crossing on {len({r[0] for r in real})} tags, {len(real)} dives, median descent {median(speed):.2f} m/s")
    print(f"   cues changed {sum(old.get((r[0], r[1]), r[3]) != r[3] for r in real)}, slope {slope(real):+.2f} m; "
          f"same tags with the assumed speed {slope([r for r in assumed if r[0] in pressure]):+.2f} m")
