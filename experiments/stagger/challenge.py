"""Post-score diagnostics; see challenge.md. No refitting on later days."""

import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise
from math import log2
from pathlib import Path
from statistics import mean, median

here = Path(__file__).resolve().parent
s = runpy.run_path(str(here / "stagger.py"))

api = s["api"]
parent = runpy.run_path(str(here.parent / "duet" / "stress.py"))
CAP = s["CAP"]


def curve(rows):
    # Each row contributes a V centered at g/d. Sweep its derivative exactly.
    days = Counter(r.day for r in rows)
    changes = defaultdict(F)
    cost = slope = F(0)
    for r in rows:
        w = F(1, len(days) * days[r.day])
        cost += w * abs(r.f)
        slope -= w * r.d
        changes[F(abs(r.f), r.d)] += 2 * w * r.d
    prev = F(0)
    points = []
    for k in sorted({q for q in changes if q < 1} | {F(0), F(1)}):
        cost += slope * (k - prev)
        points.append((k, cost))
        slope += changes[k]
        prev = k
    return points


def value(points, k):
    for (a, y), (b, z) in pairwise(points):
        if a <= k <= b:
            return y + (z - y) * (k - a) / (b - a)
    raise ValueError(k)


def best(points):
    low = min(v for _, v in points)
    ks = [k for k, v in points if v == low]
    return min(ks), max(ks), low


def interval(points, threshold, strict=True):
    # Return closure of the strict sublevel, or the weak sublevel.
    if strict and min(y for x, y in points) >= threshold:
        return None
    bounds = [x for x, y in points if y <= threshold]
    for (a, y), (b, z) in pairwise(points):
        if min(y, z) < threshold < max(y, z):
            bounds.append(a + (b - a) * (threshold - y) / (z - y))
    return (min(bounds), max(bounds)) if bounds else None


def describe(interval_):
    if interval_ is None:
        return "none"
    return ":".join(f"{float(x):.6f}" for x in interval_)


def scale(v, train, dev):
    graph = curve(v)
    left, right, cost = best(graph)
    days = s["grouping"](v, lambda r: r.day)
    flat = []
    trained = []
    omit = []
    for day, group in sorted(days.items()):
        learning = [r for r in train if not dev or r.day != day]
        k = best(curve(learning))[0]
        c = F(median(abs(r.f) for r in learning))
        flat.append(mean(abs(abs(r.f) - c) for r in group))
        trained.append(value(curve(group), k))
        if len(days) > 1:
            omit.append(best(curve([r for r in v if r.day != day])))
    typical = mean(flat)
    retain = graph[-1][1]
    print(
        "k oracle",
        describe((left, right)),
        "MAE-ms oracle,fit-only,keep,flat",
        s["ms"](float(cost), float(mean(trained)), float(retain), float(typical)),
    )
    print(
        "k win closure vs keep,flat; >=50ms both",
        describe(interval(graph, retain)),
        describe(interval(graph, typical)),
        describe(interval(graph, min(typical, retain) - 50000, False)),
    )
    if omit:
        print(
            "k omit range", describe((min(x[0] for x in omit), max(x[1] for x in omit)))
        )
    return graph


def split(rows, gains):
    counts = Counter(r.day for r in rows)
    groups = defaultdict(list)
    for r, z in zip(rows, gains, strict=True):
        groups[r.f < 0, abs(r.f) < r.d].append(z / (counts[r.day] * len(counts)))
    return {key: (len(group), sum(group)) for key, group in groups.items()}


def joint(v, train, clips, dev):
    cases = [r for r in parent["scored"](clips) if r.b.t - r.a.t > 500000]
    if dev:
        forecasts = [
            f
            for day in api["DEV"]
            for f in api["forecast"](
                [r for r in train if r.tag != day], [r for r in cases if r.tag == day]
            )
        ]
    else:
        forecasts = api["forecast"](train, cases)
    chosen = {f.r.key: f for f in forecasts}
    if (
        len(forecasts) != len(v)
        or len(chosen) != len(v)
        or chosen.keys() != {r.key for r in v}
    ):
        raise ValueError("parent join")
    gains = []
    counts = Counter()
    for r in v:
        f = chosen[r.key]
        i, j = f.r.ij
        gains.append(log2(f.t[2, i, j] / parent["alternatives"](f)[0][i, j]))
        counts[bool(abs(i - j) <= 2), abs(r.f) <= 500000] += 1
    groups = split(v, gains)
    print(
        "Duet-TightPace bits",
        f"{sum(z for n, z in groups.values()):.7f}",
        "binOnly,exactOnly",
        counts[True, False],
        counts[False, True],
    )
    for (reverse, shrink), (n, z) in sorted(groups.items()):
        print(" contribute reversed,shrink,n,bits", reverse, shrink, n, f"{z:.7f}")
    days = sorted({r.day for r in v})
    if len(days) > 1:
        for day in days:
            use = [(r, g) for r, g in zip(v, gains, strict=True) if r.day != day]
            tally = split(*zip(*use, strict=True))
            print(" joint omit", day, f"{sum(z for _, z in tally.values()):.7f}")
    traps = [r for r in v if r.f <= -r.d]
    if traps:
        r = max(traps, key=lambda x: x.d)
        print(
            " max excess without approach",
            *r.key,
            *r.target,
            s["ms"](r.d, r.f, *s["contrast"](r.d, r.f)),
        )
    return gains


def flank(m, cap):
    byday = defaultdict(list)
    for key, (_, p, g) in m.items():
        byday[key[0][:6]].append(min(p, cap) - min(g, cap))
    return mean(mean(a) for a in byday.values())


def reserve(spans):
    # Iteration order is chronological by central pair inside each clip.
    used = {}
    for key, (start, end) in spans.items():
        rec = key[0]
        if rec not in used or start > used[rec]:
            yield key
            used[rec] = end


def nonoverlap(m, clips):
    spans = {}
    for clip in clips:
        seq = sorted(clip, key=lambda c: c.t)
        for a, b in pairwise(seq):
            k = a.rec, a.i, b.i
            if k not in m:
                continue
            past = [
                max(c.t for c in seq if c.t < a.t and c.who == w)
                for w in (a.who, b.who)
            ]
            future = [
                min(c.t for c in seq if c.t > b.t and c.who == w)
                for w in (a.who, b.who)
            ]
            spans[k] = min(past), max(future)
    if spans.keys() != m.keys():
        raise ValueError("missing flank")
    return {key: m[key] for key in reserve(spans)}


def stress(m, clips):
    grid = [0, 500000, 1000000, CAP, 2000000, 4000000, 8000000]
    ks = sorted(set(grid) | {x for _, p, g in m.values() for x in (p, g)})
    scores = [flank(m, k) for k in ks]
    signs = [q > 0 for q in scores if abs(q) > 1e-7]
    print(
        "cap sweep ms 0,500,1000,1500,2000,4000,8000",
        s["ms"](*(flank(m, k) for k in grid)),
    )
    print(
        "extrema ms,sign changes",
        s["ms"](min(scores), max(scores)),
        sum(a != b for a, b in pairwise(signs)),
    )
    days = Counter(key[0][:6] for key in m)
    groups = defaultdict(list)
    for key, (_, p, g) in m.items():
        groups[p > CAP, g > CAP].append(
            (min(p, CAP) - min(g, CAP)) / (len(days) * days[key[0][:6]])
        )
    for k, values in sorted(groups.items()):
        print(" clipped past,future,n,ms", *k, len(values), s["ms"](sum(values)))
    for day in sorted(days):
        reduced = {k: v for k, v in m.items() if k[0][:6] != day}
        if reduced:
            print(" flank omit", day, len(reduced), s["ms"](flank(reduced, CAP)))
    for name, subset in [
        ("min3", {k: v for k, v in m.items() if days[k[0][:6]] >= 3}),
        ("noReuse", nonoverlap(m, clips)),
    ]:
        print(
            name,
            len(subset),
            len({k[0][:6] for k in subset}),
            s["ms"](flank(subset, CAP)) if subset else "empty",
        )


def run(data):
    panels = api["data"](data)
    fit = panels["fit"]
    train = s["complete"](s["collect"](fit))
    print("frozen lower k from fit", describe(best(curve(train))[:2]))
    for name, clips in panels.items():
        print("---", name)
        v = s["complete"](s["collect"](clips))
        scale(v, train, name == "fit")
        joint(v, parent["scored"](fit), clips, name == "fit")
        stress(s["verify_reverse"](clips), clips)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
