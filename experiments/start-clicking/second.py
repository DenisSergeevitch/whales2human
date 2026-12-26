"""Does a whale start to click sooner when a companion already clicks as it leaves?

Written from the words of plan.md alone, without sight of start_clicking.py or its output.
Usage: python -I second.py CLICKS DIVES DEPLOYMENTS
"""
import csv
import sys
from collections import defaultdict

import numpy as np

# seconds to add to the time on each tag to get one clock for its day
ADD = dict(sw14_106a=0, sw14_106b=12897, sw14_114a=0, sw14_114b=4288, sw14_119a=0, sw14_119b=1870,
           sw15_061a=-4986, sw15_061b=0, sw15_061c=3834, sw15_078a=0, sw15_078b=1224, sw15_078c=2467,
           sw15_090a=0, sw15_090b=1450, sw15_090c=4789, sw15_091a=0, sw15_091b=2011, sw15_100a=0, sw15_100b=2752)
DEEP, LISTED = 200, 100            # metres; clicks listed in the dive
MANY, BEFORE = 20, 60              # clicks on one companion's list; seconds before leaving
MORE, WITHIN = 10, 30              # steady: ten more clicks within 30 s
LOW, HIGH = 60, 600                # seconds; the delay is held between these
GAPS, SAME, APART = 3, .003, 10    # runs of 3 gaps, equal to 3 ms, at most 10 s apart on the common clock
DEALS, SEED = 9999, 1
TOGETHER, REST = 120, 25 * 60


def day(tag):
    return tag[:-1]


def read(clicks, dives, deployments):
    t = defaultdict(list)
    with open(clicks, "rb") as f:
        next(f)
        for line in f:
            if b'"sw1' in line:
                _, s, tag, _ = line.split()
                tag = tag[1:-1].decode()
                if tag in ADD:
                    t[tag].append(float(s))
    t = {k: np.unique(v) + ADD[k] for k, v in t.items()}
    on = {r["tag"]: (float(r["on_whale_s"]) + ADD[r["tag"]], float(r["off_whale_s"]) + ADD[r["tag"]])
          for r in csv.DictReader(open(deployments)) if r["tag"] in ADD}
    deep = defaultdict(list)
    for r in csv.DictReader(open(dives)):
        if r["tag"] in ADD and float(r["max_depth_m"]) >= DEEP:
            deep[r["tag"]].append((float(r["start_s"]) + ADD[r["tag"]], float(r["end_s"]) + ADD[r["tag"]]))
    return t, on, {k: sorted(v) for k, v in deep.items()}


def companions(tag):
    return [c for c in ADD if day(c) == day(tag) and c != tag]


def shared(a, b, apart=APART):
    """True for each click of a that sits in a run of 3 gaps that b has too."""
    ga, gb = np.diff(a), np.diff(b)
    hit = np.zeros(len(a), bool)
    i = np.arange(len(ga) - GAPS + 1)
    j, end = np.searchsorted(b, a[i] - apart), np.searchsorted(b, a[i] + apart)
    end = np.minimum(end, len(gb) - GAPS + 1)
    while len(i):
        keep = j < end
        i, j, end = i[keep], j[keep], end[keep]
        same = np.all([abs(ga[i + m] - gb[j + m]) <= SAME for m in range(GAPS)], axis=0)
        for m in range(GAPS + 1):
            hit[i[same] + m] = True
        j = j + 1
    return hit


def without_shared(t):
    return {k: a[~np.any([shared(a, t[c]) for c in companions(k)], axis=0)] for k, a in t.items()}


def count(a, lo, hi):
    return int(np.searchsorted(a, hi) - np.searchsorted(a, lo))


def delay(a, start, end):
    """Seconds from leaving to the first click with ten more within 30 s; nan if there is none."""
    a = a[np.searchsorted(a, start):np.searchsorted(a, end, "right")]
    ok = np.flatnonzero(a[MORE:] - a[:-MORE] <= WITHIN)
    return a[ok[0]] - start if len(ok) else np.nan


def table(t, clean, on, deep, before=BEFORE):
    """One row for each case. Cases and states come from the list as it is; the delay from both lists."""
    rows = []
    for tag in ADD:
        last = None
        for k, (start, end) in enumerate(deep[tag]):
            rest, last = (np.nan if last is None else start - last), end
            here = [c for c in companions(tag) if on[c][0] <= start <= on[c][1]]
            if not here or count(t[tag], start, end) < LISTED:
                continue
            n = max(count(t[c], start - before, start) for c in here)
            gap = min((abs(s - start) for c in here for s, _ in deep[c]), default=np.inf)
            rows.append(dict(tag=tag, start=start, n=n, state=1 if n >= MANY else 0 if n == 0 else -1, gap=gap,
                             first=k == 0, rest=rest, raw=delay(t[tag], start, end), cut=delay(clean[tag], start, end)))
    return rows


def held(x):
    return np.log(np.clip(np.where(np.isnan(x), HIGH, x), LOW, HIGH))


def test(rows, which):
    """Mean over whales of (mean log delay, clicking, less mean log delay, silent); p; 95% range; parts."""
    rng = np.random.default_rng(SEED)
    use = [r for r in rows if r["state"] >= 0]
    parts, dealt, moved = {}, [], []
    for tag in ADD:
        z = np.array([r["state"] for r in use if r["tag"] == tag])
        if len(z) == 0 or z.min() == z.max():
            continue
        y = held(np.array([r[which] for r in use if r["tag"] == tag]))
        w = z / z.sum() - (1 - z) / (1 - z).sum()
        order = rng.permuted(np.tile(np.arange(len(z)), (DEALS, 1)), axis=1)
        parts[tag] = (w @ y, int(z.sum()), int((1 - z).sum()))
        dealt.append(w[order] @ y)
        moved.append(w[order] @ z)          # what a true shift of 1 would add to a dealt score
    score = np.mean([p[0] for p in parts.values()])
    dealt, moved = np.mean(dealt, axis=0), np.mean(moved, axis=0)

    def p(shift):
        return (1 + np.sum(abs(dealt - shift * moved) >= abs(score - shift) - 1e-12)) / (DEALS + 1)
    grid = np.arange(-2.5, 2.5, .0025)
    inside = grid[np.array([p(s) for s in grid]) > .05]
    return dict(score=score, p=p(0), lo=inside.min(), hi=inside.max(), parts=parts,
                n1=sum(r["state"] == 1 for r in use), n0=sum(r["state"] == 0 for r in use))


def pct(x):
    return f"{100 * (np.exp(x) - 1):+.0f}%"


def show(name, rows):
    out = []
    for which, label in (("raw", "as it is"), ("cut", "without shared")):
        r = test(rows, which)
        out.append(f"{label}: {pct(r['score']):>5} (p {r['p']:.3f}, {pct(r['lo'])} to {pct(r['hi'])})")
    print(f"  {name:<44} {r['n1']:>3}/{r['n0']:<3} whales {len(r['parts']):>2}  " + "  |  ".join(out))


def main(clicks, dives, deployments):
    t, on, deep = read(clicks, dives, deployments)
    clean = without_shared(t)
    rows = table(t, clean, on, deep)
    states = [r["state"] for r in rows]
    use = [r for r in rows if r["state"] >= 0]
    full = {which: test(rows, which) for which in ("raw", "cut")}
    print(f"dives {len(rows)}: companion clicking {states.count(1)}, silent {states.count(0)}, between {states.count(-1)}")
    print(f"scored dives {len(use)} of {len({r['tag'] for r in use})} whales on {len({day(r['tag']) for r in use})} days; "
          f"whales with both states {len(full['raw']['parts'])}")
    print(f"clicks in shared runs: {sum(map(len, t.values())) - sum(map(len, clean.values()))} of {sum(map(len, t.values()))}")
    for which, label in (("raw", "list as it is"), ("cut", "without shared clicks")):
        x = np.array([r[which] for r in use])
        y = held(x)
        inside = np.concatenate([y[i] - y[i].mean() for tag in ADD
                                 if len(i := [k for k, r in enumerate(use) if r["tag"] == tag])])
        dof = len(y) - len({r["tag"] for r in use})
        print(f"\n{label}")
        print(f"  middle delay {np.median(np.exp(y)):.0f} s; clicking {np.median(np.exp(y[[r['state'] == 1 for r in use]])):.0f} s, "
              f"silent {np.median(np.exp(y[[r['state'] == 0 for r in use]])):.0f} s; "
              f"spread inside a whale (sd of the log) {np.sqrt((inside ** 2).sum() / dof):.2f}")
        print(f"  under {LOW} s {np.sum(x < LOW)}, over {HIGH} s {np.sum(x > HIGH)}, never steady {np.isnan(x).sum()}")
        r = full[which]
        print(f"  score {r['score']:+.3f} = {pct(r['score'])}, p {r['p']:.4f}, 95% range {pct(r['lo'])} to {pct(r['hi'])}")
    a, b = full["raw"], full["cut"]
    yes = a["p"] <= .05 and b["p"] <= .05 and a["score"] * b["score"] > 0
    no = all(np.log(.8) < r["lo"] and r["hi"] < np.log(1.25) for r in (a, b))
    print(f"\nVERDICT: {'YES' if yes else 'NO' if no else 'OPEN'}")

    print("\nchecks (dives with a companion clicking/silent)")
    show("as planned", rows)
    near = [r for r in use if r["gap"] <= TOGETHER]
    print(f"  begun within {TOGETHER} s of a companion: {len(near)}, of them silent {sum(r['state'] == 0 for r in near)}")
    show("without silent dives begun together", [r for r in rows if not (r["gap"] <= TOGETHER and r["state"] == 0)])
    show("without all dives begun together", [r for r in rows if r["gap"] > TOGETHER])
    show("clicking in the last 5 minutes", table(t, clean, on, deep, before=300))
    show("without the first dive", [r for r in rows if not r["first"]])
    show("after rests under 25 minutes", [r for r in rows if r["rest"] < REST])
    for d in sorted({day(r["tag"]) for r in rows}):
        show("without " + d, [r for r in rows if day(r["tag"]) != d])

    print("\neach whale: clicking/silent dives, difference by the list as it is, without shared clicks")
    for tag, (d, n1, n0) in a["parts"].items():
        print(f"  {tag}  {n1}/{n0}  {pct(d):>6}  {pct(b['parts'][tag][0]):>6}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
