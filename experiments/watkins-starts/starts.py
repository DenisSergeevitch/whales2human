"""Could the direction tables of the Watkins tapes test whether whales start codas together? Steps before any score.

starts.py CLICKS survey   runs that both hydrophone pairs confirm, tape by tape, and pairs of callers 3 s or more apart
starts.py CLICKS clock    where channel 3 of 81019 jumps against channels 1 and 2 (reads CLICKS/../clocks.csv)
starts.py CLICKS gate     size and power on runs whose close timing was destroyed; never prints the real close pairs
starts.py test            self-tests

The joint starts themselves were never counted. On 81019 the runs are not the codas people marked, see plan.md.

CLICKS is the folder clicks/ of experiments/watkins-masters (#2762). Python 3.10 or newer, standard library only.
"""

import bisect
import csv
import gzip
import math
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

SILENCE, GAP, LEAST, MOST = 0.6, 0.33, 4, 12  # s without a click of the source that ends a run; longest gap; clicks
MATCH, SPREAD, SHARE = 0.0015, 0.4, 0.75  # s and ms: a click seen by the other pair; one direction there; clicks needed
APART = 1.0  # ms by which all three delays of two callers must differ
ECHO = 8.0  # s back in which a copy of a call from another direction is looked for
END = 1003.0  # s: from here on channel 3 is 0.206 s late in one table only
JOIN, WAIT, LATER = (0.15, 1.0), (1.0, 3.0), (3.0, 10.0)  # s from one start to the next
BLOCK = 60.0  # s left out at once
TAGS_LOW = 1.88  # lower end of the ratio on the Dominica tags, T-1437
T975 = {4: 2.776, 8: 2.306, 10: 2.228, 12: 2.179, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101}


def table(folder, name):
    """{source: clicks (time s, delay ms)} of one hydrophone pair."""
    out = defaultdict(list)
    with gzip.open(Path(folder) / f"{name}.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            out[int(r["source"])].append((float(r["t_s"]), float(r["delay_ms"])))
    return out


def runs(sources, least=LEAST):
    """Coda-like runs of one source: (click times, median delay)."""
    out = []
    for clicks in sources.values():
        clicks.sort()
        run = [clicks[0]]
        for a, b in zip(clicks, clicks[1:] + [(math.inf, 0)]):
            if b[0] - a[0] < SILENCE:
                run.append(b)
                continue
            t = [c[0] for c in run]
            if least <= len(t) <= MOST and max(y - x for x, y in zip(t, t[1:])) <= GAP:
                out.append((t, median(c[1] for c in run)))
            run = [b]
    return sorted(out)


def heard(t, times, delays, centre=0.0, half=0.1):
    """The delay on the other pair if it hears the run from one direction at one constant offset, else None."""
    need, best = max(3, math.ceil(SHARE * len(t))), None
    for x in t:
        lo, hi = bisect.bisect_left(times, x + centre - half), bisect.bisect_right(times, x + centre + half)
        for k in range(lo, hi):
            off, got = times[k] - x, []
            for z in t:
                i = bisect.bisect_left(times, z + off - MATCH)
                if i < len(times) and times[i] <= z + off + MATCH:
                    got.append(delays[i])
            if len(got) >= need:
                m = median(got)
                n = sum(abs(d - m) <= SPREAD for d in got)
                if n >= need and (best is None or (n, -abs(off - centre)) > best[:2]):
                    best = (n, -abs(off - centre), m)
    return best and best[2]


def copies(a, b):
    """T-1437's echo rule: three clicks and 75% of the shorter run at one constant offset within 1.5 ms."""
    most = 0
    for x in a:
        for y in b:
            most = max(most, sum(any(abs(w - z - (y - x)) <= MATCH for w in b) for z in a))
    return most >= max(3, math.ceil(0.75 * min(len(a), len(b))))


def differ(p, q):
    """Two callers: the delays 1-3, 2-3 and so 1-2 all differ. One wrong path or one clock jump leaves one of them alone."""
    a, b = p[1] - q[1], p[2] - q[2]
    return min(abs(a), abs(b), abs(a - b)) >= APART


def calls(folder, least=LEAST, shift=0.0):
    """Runs on pair 2-3 that pair 1-3 confirms, before END, without later copies: (start, d13, d23, click times)."""
    other = sorted(c for v in table(folder, "81019_13").values() for c in v)
    times, delays = [c[0] for c in other], [c[1] for c in other]
    out = []
    for t, d23 in runs(table(folder, "81019_23"), least):
        if t[-1] < END and (d13 := heard(t, times, delays, shift)) is not None:
            out.append((t[0], d13, d23, t))
    keep = []
    for k, c in enumerate(out):
        near = [b for b in out[max(0, k - 60) : k] if c[0] - b[0] <= ECHO and max(abs(b[1] - c[1]), abs(b[2] - c[2])) >= APART]
        if not any(copies(b[3], c[3]) for b in near):
            keep.append(c)
    return keep


def pairs(v, least=0.0, most=10.0, rule=differ):
    """(lag, block) of every two calls of different callers whose starts lie least to most seconds apart."""
    out = []
    for i, a in enumerate(v):
        for b in v[i + 1 :]:
            if b[0] - a[0] >= most:
                break
            if b[0] - a[0] >= least and rule(a, b):
                out.append((b[0] - a[0], int(a[0] // BLOCK)))
    return out


def ratio(p, over=JOIN, under=WAIT):
    """Pairs per second of lag in one window over another with a jackknife 95% interval over minutes."""
    def c(q):
        n = [sum(w[0] <= x < w[1] for x, _ in q) for w in (over, under)]
        return (n[0] + 0.5) / (n[1] + 0.5) * (under[1] - under[0]) / (over[1] - over[0])

    used = sorted({b for x, b in p if over[0] <= x < under[1]})
    if len(used) < 3:
        return c(p), 0.0, math.inf
    g = [math.log(c([z for z in p if z[1] != b])) for b in used]
    m, n = sum(g) / len(g), len(g)
    se = math.sqrt((n - 1) / n * sum((x - m) ** 2 for x in g))
    t = T975[max((k for k in T975 if k <= n - 1), default=4)]
    return c(p), c(p) * math.exp(-t * se), c(p) * math.exp(t * se)


def moved(v, rng):
    """Every call moved by 10 to 30 s either way: shared bouts stay, close timing goes."""
    out = [(c[0] + rng.choice((-1, 1)) * rng.uniform(10, 30), *c[1:]) for c in v]
    return sorted(out, key=lambda c: c[0])


def reading(r, p):
    if r[1] > 1 and p <= 0.05:
        return "STARTS TOGETHER"
    return "NOT AS ON THE TAGS" if r[2] < TAGS_LOW else "UNDETERMINED"


# ---------------------------------------------------------------- modes


def survey(folder):
    """Tapes with two trusted pairs. The clock between the pairs is the line that most calls of 5 minutes agree on."""
    print("tape, runs of 4-12 clicks, confirmed by the other pair, next best line, pairs of callers per s at 3-10 s and 20-60 s")
    for tape, one, two in (("81019", "23", "13"), ("83022", "34", "12"), ("84015", "34", "12"), ("90018", "34", "12"),
                           ("90019", "34", "12"), ("90026", "12", "34"), ("90040", "34", "12"), ("94002", "34", "12"), ("94003", "34", "12")):
        other = sorted(c for v in table(folder, f"{tape}_{two}").values() for c in v)
        times, delays, found = [c[0] for c in other], [c[1] for c in other], runs(table(folder, f"{tape}_{one}"))
        good, runner, kept = 0, 0, []
        for w in range(0, 1800, 300):
            part = [r for r in found if w <= r[0][0] < w + 300]
            spots = [(r, o) for r in part for o in offsets(r[0], times, delays)]
            lines = [(0, 0.0, 0.0)]
            for near in (None, 1):
                use = spots if near is None else [(r, o) for r, o in spots if abs(o - lines[1][1] - lines[1][2] * (r[0][0] - w)) > 0.3]
                best = (0, 0.0, 0.0)
                for r, o in use:
                    for k in range(-10, 11):
                        slope = k * 0.0005
                        n = len({q[0][0] for q, x in use if abs(x - o - slope * (q[0][0] - r[0][0])) <= 0.08})
                        best = max(best, (n, o - slope * (r[0][0] - w), slope))
                lines.append(best)
            good, runner = good + lines[1][0], runner + lines[2][0]
            if lines[1][0] >= 5 and lines[1][0] >= 3 * lines[2][0]:
                for r in part:
                    d = heard(r[0], times, delays, lines[1][1] + lines[1][2] * (r[0][0] - w), 0.08)
                    if d is not None:
                        kept.append((r[0][0], d, r[1], r[0]))
        apart = lambda p, q: abs(p[1] - q[1]) >= APART and abs(p[2] - q[2]) >= APART
        lag = [x for x, _ in pairs(sorted(kept), 3.0, 60.0, apart)]
        print(f"{tape} {len(found):4d} {good:4d} {runner:3d}  {sum(x < 10 for x in lag) / 7:5.1f} {sum(x >= 20 for x in lag) / 40:5.1f}")


def offsets(t, times, delays, reach=9.0):
    """Every constant offset within reach s at which the other pair hears the run from one direction."""
    seen, out = set(), []
    need = max(3, math.ceil(SHARE * len(t)))
    for x in t[: len(t) - need + 1]:
        for k in range(bisect.bisect_left(times, x - reach), bisect.bisect_right(times, x + reach)):
            off = round((times[k] - x) * 2000) / 2000
            if off not in seen:
                seen.add(off)
                if heard(t, times, delays, off, 0.0006) is not None:
                    out.append(off)
    return out


def clock(folder):
    """Windows of 20 s in which channel 3 of 81019 leaves its usual offset while channels 1 and 2 keep theirs."""
    rows = defaultdict(dict)
    with open(Path(folder).parent / "clocks.csv") as f:
        for r in csv.DictReader(f):
            if r["tape"] == "81019" and r["offset_ms"]:
                rows[float(r["start_s"])][r["channels"]] = float(r["offset_ms"])
    print("start s, offsets 1-2, 1-3, 2-3 in ms, and the state of channel 3")
    for s, o in sorted(rows.items()):
        if len(o) == 3 and s < 1100:
            print(f"{s:6.0f} {o['1-2']:7.1f} {o['1-3']:7.1f} {o['2-3']:7.1f}  {'usual' if abs(o['2-3']) < 20 else f'moved by {o['2-3'] - 4:+.0f} ms'}")


def gate(folder):
    v, rng = calls(folder), random.Random(81019)
    others = sorted(c for q in table(folder, "81019_13").values() for c in q)
    wrong = [sum(heard(t, [c[0] for c in others], [c[1] for c in others], s) is not None for t, _ in runs(table(folder, "81019_23")) if t[-1] < END) for s in (3.1, -4.3, 7.7, -9.1)]
    print(f"calls {len(v)}; confirmed at wrong offsets of 3 to 9 s: {wrong}")
    lag = [x for x, _ in pairs(v, 3.0, 60.0)]
    print("pairs of callers per s of lag, 3-10, 10-20, 20-60 s:", [round(sum(a <= x < b for x in lag) / (b - a), 1) for a, b in ((3, 10), (10, 20), (20, 60))])
    top = sorted(ratio(pairs(moved(v, rng)))[0] for _ in range(1000))
    print(f"close timing destroyed: C {top[500]:.2f}, 95% of worlds {top[25]:.2f} to {top[975]:.2f}")
    cut = top[950]
    for lost in (0.0, 0.3):
        print(f"calls lost when two overlap: {lost:.0%}\njoiners  median C  starts together  not as on the tags  undetermined")
        for q in (0.0, 0.05, 0.1, 0.15, 0.2, 0.3):
            seen, c = defaultdict(int), []
            for _ in range(300):
                w = moved(v, rng)
                for k in range(len(w)):
                    if rng.random() < q:
                        a = [b for b in w if abs(b[0] - w[k][0]) <= 30 and differ(b, w[k])]
                        if a:
                            w[k] = (rng.choice(a)[0] + rng.uniform(*JOIN), *w[k][1:])
                w.sort(key=lambda x: x[0])
                w = [x for n, x in enumerate(w) if not (rng.random() < lost and any(differ(x, y) and y[0] <= x[0] <= y[0] + y[3][-1] - y[3][0] for y in w[max(0, n - 6) : n]))]
                r = ratio(pairs(w))
                c.append(r[0])
                seen[reading(r, 0.05 if r[0] >= cut else 1)] += 1
            print(f"{q:6.0%} {median(c):9.2f} " + " ".join(f"{seen[k] / 300:16.0%}" for k in ("STARTS TOGETHER", "NOT AS ON THE TAGS", "UNDETERMINED")))


def test():
    rng = random.Random(3)
    a = [0.0, 0.2, 0.4, 0.55, 0.7]
    assert copies(a, [x + 0.04 for x in a]) and not copies(a, [0.03, 0.27, 0.36, 0.61, 0.79])
    assert differ((0, 5, 1), (0, 9, 3)) and not differ((0, 43, 4), (0, 5, -34)) and not differ((0, 43, 4), (0, 43, 9))
    src = {0: [(x, 5.0) for x in a] + [(x + 5, 5.0) for x in a[:3]], 1: [(x + 9, 2.0) for x in a] + [(9.75 + 0.4, 2.0)]}
    assert [len(r[0]) for r in runs(src)] == [5] and len(runs(src, 3)) == 2
    assert heard(a, [x + 0.02 for x in a], [7.0] * 5) == 7.0 and heard(a, [x + 0.02 for x in a], [7.0, 1, 3, 9, 7]) is None
    v = []
    for k in range(120):
        s = 8.0 * k + rng.uniform(0, 4)
        v += [(s, 5.0, 1.0, a), (s + rng.uniform(0.15, 1), 9.0, 3.0, a)]
    r = ratio(pairs(sorted(v)))
    assert r[1] > 3 and reading(r, 0.001) == "STARTS TOGETHER"
    u = sorted((rng.uniform(0, 960), *rng.choice([(5.0, 1.0), (9.0, 3.0)]), a) for _ in range(900))
    r = ratio(pairs(u))
    assert 0.8 < r[0] < 1.25 and reading(r, 0.5) == "NOT AS ON THE TAGS"
    print("self-tests pass")


if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        test()
    elif len(sys.argv) == 3 and sys.argv[2] in ("survey", "clock", "gate"):
        {"survey": survey, "clock": clock, "gate": gate}[sys.argv[2]](sys.argv[1])
    else:
        sys.exit(__doc__)
