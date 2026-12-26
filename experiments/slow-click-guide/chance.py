"""Post hoc, after the second review (26 December 2026). Own counting code, imports no other script of this folder.

    python3 -I experiments/slow-click-guide/chance.py > experiments/slow-click-guide/chance.txt

The cases, windows and week bootstrap are those of plan.md. Two things differ from rate.py:
- Chance is exact. The mean over all start times between 60 s and the end minus 60 s is computed, no random times are drawn.
- Two baselines are shown side by side: the last 20 s before the first slow click (the plan) and the 20 s before those.
1. The three ratios by season.
2. Bouts moved to the listeners of another recording of the same season and length, 400 times.
3. The width of the range by the number of cases. What a next test needs is in power.py, what unspent recorders hold in supply.py.
4. How often another bout still sounds in a baseline window, and T-1439's size over the earlier rate of its own rows."""
import csv
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

T = Path(__file__).resolve().parent.parent / "slow-listeners"
YEARS = {2022: "2022", 2024: "2024-25", 2023: "2023"}
RATIOS = ("after / last 20 s (planned)", "after / earlier 20 s", "last 20 s / earlier 20 s")
PAIRS = ((0, 1), (0, 2), (1, 2))            # columns of: after, last 20 s, earlier 20 s


def table(year, name):
    with open(T / f"{year}-{name}.csv") as f:
        return list(csv.DictReader(f))


def read(year):
    """Per recording with bouts: length in s, week, beginnings [(t0, gap)], sums of four bins for each listener"""
    length = {r["recording"]: int(r["seconds"]) for r in table(year, "recordings")}
    bouts, heard = {}, {}
    for r in table(year, "bouts"):
        bouts.setdefault(r["recording"], []).append((float(r["begin"]), float(r["gap"])))
    for r in table(year, "listeners"):
        if r["who"] == "listener":
            n = np.array([int(c, 36) for c in r["clicks_in_5s"]], float)
            heard.setdefault(r["recording"], []).append(np.convolve(n, np.ones(4), "valid"))   # item i: bins i to i+3
    out = []
    for name, rows in bouts.items():
        s, last, cues = length[name], -1e9, []
        for t0, gap in sorted(rows):
            if t0 - last > 90 and 60 <= t0 <= s - 60:
                cues.append((t0, gap))
            last = t0
        t = datetime.strptime(name.split(".")[1][:13], "%Y%m%dT%H%M").replace(tzinfo=timezone.utc)
        out.append((s, int(t.timestamp() // 60) // 10080, cues, heard.get(name, [])))
    return out


def mean_over(w, s, shift, up):
    """Mean of w[k(u)] for u even between 60 and s - 60. k = ceil((u + shift) / 5) if up, else floor(u / 5) + shift"""
    if up:
        k = np.arange(math.ceil((60 + shift) / 5), math.ceil((s - 60 + shift) / 5) + 1)
        a, b = 5 * k - 5 - shift, 5 * k - shift
    else:
        j = np.arange(12, (s - 60) // 5 + 1)
        a, b, k = 5 * j, 5 * j + 5, j + shift
    part = np.clip(np.minimum(b, s - 60) - np.maximum(a, 60), 0, None)
    return (w[k] * part).sum() / part.sum()


def case(w, s, t0, gap):
    """after, last 20 s, earlier 20 s, and the same three by chance"""
    c, j = gap + 2.7, math.floor(t0 / 5)
    return (w[math.ceil((t0 + c) / 5)], w[j - 4], w[j - 8], mean_over(w, s, c, True), mean_over(w, s, -4, False), mean_over(w, s, -8, False))


def cases(recs, source=None):
    """One row for each listener at each beginning: week and the six numbers. source: whose listeners each recording gets"""
    out = []
    for i, (s, week, cues, heard) in enumerate(recs):
        for w in heard if source is None else recs[source[i]][3]:
            out += [(week, *case(w, s, t0, gap)) for t0, gap in cues]
    return np.array(out)


def effect(sums, pair):
    a, b = pair
    return sums[a] / sums[b] / (sums[a + 3] / sums[b + 3]) - 1


def by_week(x):
    u, i = np.unique(x[:, 0], return_inverse=True)
    return np.stack([np.bincount(i, x[:, c]) for c in range(1, 7)]), np.bincount(i)


def ranges(x, seed=0, reps=4000):
    S, n = by_week(x)
    k = np.random.default_rng(seed).integers(0, len(n), (reps, len(n)))
    s = S[:, k].sum(2)
    return [(effect(S.sum(1), p), *np.percentile(effect(s, p), [2.5, 97.5])) for p in PAIRS]


def moved(recs, rng):
    """Each recording gets the listeners of another one of the same length: a random ring, so nobody keeps its own"""
    source = np.arange(len(recs))
    lengths = np.array([r[0] for r in recs])
    for s in np.unique(lengths):
        ring = rng.permutation(np.flatnonzero(lengths == s))
        source[ring] = np.roll(ring, 1)
    return source


def widths(x, sizes, pair, reps=4000):
    """Half the 95% span of the effect when whole weeks are drawn until there are at least n cases"""
    S, n = by_week(x)
    rng, out = np.random.default_rng(1), []
    for size in sizes:
        k = rng.integers(0, len(n), (reps, int(size / n.mean() * 2) + 60))
        use = np.cumsum(n[k], 1) - n[k] < size
        s = (S[:, k] * use).sum(2)
        good = (s[[pair[0], pair[1], pair[0] + 3, pair[1] + 3]] > 0).all(0)
        lo, hi = np.percentile(effect(s[:, good], pair), [2.5, 97.5])
        out.append((size, (hi - lo) / 2))
    return out


def sounding(year):
    """Cases of a season, and those where an earlier bout reaches into the last 20 s and into the earlier 20 s"""
    length = {r["recording"]: int(r["seconds"]) for r in table(year, "recordings")}
    ears, bouts, out = {}, {}, np.zeros(3, int)
    for r in table(year, "listeners"):
        ears[r["recording"]] = ears.get(r["recording"], 0) + (r["who"] == "listener")
    for r in table(year, "bouts"):
        bouts.setdefault(r["recording"], []).append((float(r["begin"]), float(r["end"])))
    for name, rows in bouts.items():
        rows.sort()
        for i, (t0, _) in enumerate(rows):
            if (i == 0 or t0 - rows[i - 1][0] > 90) and 60 <= t0 <= length[name] - 60:
                j = 5 * math.floor(t0 / 5)                 # the last 20 s end here
                hit = [any(b < hi and e > lo for b, e in rows[:i]) for lo, hi in ((j - 20, j), (j - 40, j - 20))]
                out += ears[name] * np.array([1, *hit])
    return out


def main():
    recs = {y: read(y) for y in YEARS}
    x = {y: cases(recs[y]) for y in YEARS}
    test = np.vstack([x[2022], x[2024]])
    sets = [(YEARS[y], x[y]) for y in YEARS]
    sets += [("2022 + 2024-25", test), ("all three", np.vstack([test, x[2023]]))]
    print("1. Exact chance, by season. 95% ranges from whole weeks, 4,000 draws, seed 0")
    print(f"{'':16s}{'cases':>6s}{'weeks':>6s}  " + "".join(f"{r:32s}" for r in RATIOS).rstrip())
    for name, d in sets:
        cells = "".join(f"{100 * e:+5.1f}% ({100 * lo:+5.1f} to {100 * hi:+5.1f})".ljust(32) for e, lo, hi in ranges(d))
        print(f"{name:16s}{len(d):6d}{len(np.unique(d[:, 0])):6d}  {cells.rstrip()}")
    top = [100 * ranges(test, seed)[0][2] for seed in range(20)]
    print(f"   Upper end of the planned range, 2022 + 2024-25, with bootstrap seeds 0 to 19: {min(top):+.1f} to {max(top):+.1f}%, "
          f"below 0 with {sum(t < 0 for t in top)} of 20")
    early = [100 * ranges(test, seed)[1][1] for seed in range(20)]
    print(f"   Lower end against the earlier 20 s, same seeds: {min(early):+.1f} to {max(early):+.1f}%")

    print("\n2. Bouts moved to the listeners of another recording of the same season and length, 2022 + 2024-25, 400 times, seed 2")
    rng = np.random.default_rng(2)
    null = []
    for _ in range(400):
        d = np.vstack([cases(recs[y], moved(recs[y], rng)) for y in (2022, 2024)])
        null.append([effect(d[:, 1:].sum(0), p) for p in PAIRS])
    null = np.array(null)
    for i, (r, p) in enumerate(zip(RATIOS, PAIRS)):
        e = effect(test[:, 1:].sum(0), p)
        lo, hi = np.percentile(null[:, i], [2.5, 97.5])
        far = np.mean(null[:, i] >= e) if e > 0 else np.mean(null[:, i] <= e)
        print(f"   {r:28s} mean {100 * null[:, i].mean():+.1f}%, 95% of them {100 * lo:+.1f} to {100 * hi:+.1f}%. "
              f"Measured {100 * e:+.1f}%: as far that way in {100 * far:.1f}% of the runs")

    print("\n3. Half the 95% range by number of cases, whole weeks of 2022 + 2024-25 drawn until there are that many")
    sizes = (10, 70, 150, 250, 500, 1047, 2000, 3000, 3500, 4000, 4500, 5000)
    a, b = widths(test, sizes, PAIRS[0]), widths(test, sizes, PAIRS[1])
    for (n, p), (_, q) in zip(a, b):
        print(f"   {n:5d} cases: planned baseline +-{100 * p:.1f} points, earlier baseline +-{100 * q:.1f} points")

    n, late, early = sounding(2022) + sounding(2024)
    print(f"\n4. An earlier bout still sounds in the last 20 s in {late} of {n} test cases, in the earlier 20 s in {early}")
    for label, f, d in (("frozen rows", "male-slow-clicks-rows.tsv", -0.045683), ("strictly causal rows", "male-slow-clicks-causal-rows.tsv", -0.152207)):
        with open(T.parent / f) as g:
            r = [float(q["r_pre20"]) for q in csv.DictReader(g, delimiter="\t") if q["kind"] == "cue" and q["role"] == "holdout"]
        print(f"   T-1439, {label}: {len(r)} pairs, {np.mean(r):.3f} clicks/s in the 20 s before the forecast. "
              f"Its {d:+.3f} is {100 * d / np.mean(r):+.1f}% of that, and {100 * d / 0.81:+.1f}% of the 0.81 in the plan")


if __name__ == "__main__":
    main()
