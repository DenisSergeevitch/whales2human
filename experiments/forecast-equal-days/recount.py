#!/usr/bin/env python3
"""Second count of forecast.py --score, written apart from it, and checks chosen after the score. Standard library.

python3 -I recount.py"""
import csv, pathlib, random, statistics
from collections import defaultdict

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
cut = lambda v: max(-2.5, min(2.5, v))
rows = []
for name in ("season-forecasts.csv", "later-forecasts.csv"):
    with open(ADEON / name, newline="") as f:
        rows += [{k: v if k in ("recording", "station_day") else float(v) for k, v in r.items()} for r in csv.DictReader(f)]
size = defaultdict(int)
for r in rows:
    size[r["station_day"]] += 1
SETS = {"own": ("own_last", "own_mean"), "own and older": ("own_last", "own_mean", "older"), "own and pooled course": ("own_last", "own_mean", "pooled")}


def leftover(cols, v):
    """v less its least-squares line on the columns, by taking the columns off one after the other"""
    basis = []
    for c in cols:
        for b in basis:
            k = sum(x * y for x, y in zip(c, b)) / sum(x * x for x in b)
            c = [x - k * y for x, y in zip(c, b)]
        basis.append(c)
    for b in basis:
        k = sum(x * y for x, y in zip(v, b)) / sum(x * x for x in b)
        v = [x - k * y for x, y in zip(v, b)]
    return v


def parts(given, near, use=None):
    use = use or range(len(rows))
    cols = [[cut(rows[i][c]) for i in use] for c in SETS[given]]
    a, b = leftover(cols, [cut(rows[i]["next"]) for i in use]), leftover(cols, near)
    day = defaultdict(list)
    for i, x, y in zip(use, a, b):
        day[rows[i]["station_day"]].append((x * y, y * y))
    return {d: (statistics.fmean(p for p, _ in v), statistics.fmean(q for _, q in v)) for d, v in sorted(day.items()) if len(v) >= 5}


slope = lambda v: sum(a for a, _ in v) / sum(b for _, b in v)


def line(label, v, seed=4):
    v, rng = list(v), random.Random(seed)
    s = sorted(slope(rng.choices(v, k=len(v))) for _ in range(5000))
    print(f"  {label:52s}{len(v):3d} days  {slope(v):+.3f} ({s[125]:+.3f} to {s[4874]:+.3f})")


def main():
    along = lambda i, j: cut(rows[j]["neighbours_x"] * rows[i]["axis_x"] + rows[j]["neighbours_y"] * rows[i]["axis_y"])
    near = [along(i, i) for i in range(len(rows))]
    print("Second count")
    for g in ("own", "own and older"):
        line("beside " + g, parts(g, near).values())
    print("Chosen after the score")
    line("beside own and pooled course", parts("own and pooled course", near).values())
    for g in ("own", "own and older"):
        p = parts(g, near)
        order = sorted(p, key=lambda d: p[d][0], reverse=True)
        line(f"beside {g}, without the 3 days that help most", [p[d] for d in order[3:]])
        one = [slope([v for e, v in p.items() if e != d]) for d in p]
        print(f"    any one day left out: {min(one):+.3f} to {max(one):+.3f}")
    rng = random.Random(8)
    for label, other in (("same day, another recording", lambda i, j: rows[i]["station_day"] == rows[j]["station_day"] and rows[i]["recording"] != rows[j]["recording"]),
                         ("another day, same site", lambda i, j: rows[i]["station_day"] != rows[j]["station_day"] and rows[i]["station_day"][:3] == rows[j]["station_day"][:3])):
        pool = [[j for j in range(len(rows)) if other(i, j)] for i in range(len(rows))]
        use = [i for i, p in enumerate(pool) if p]
        for g in ("own", "own and older"):
            real = parts(g, [near[i] for i in use], use)
            fake = sorted(slope(parts(g, [along(i, rng.choice(pool[i])) for i in use], use).values()) for _ in range(500))
            print(f"  beside {g}, {len(use)} forecasts, {len(real)} days: real neighbours {slope(real.values()):+.3f}, those of {label} {statistics.fmean(fake):+.3f} "
                  f"(95% {fake[12]:+.3f} to {fake[487]:+.3f}), {sum(v >= slope(real.values()) for v in fake)} of 500 as high")


if __name__ == "__main__":
    main()
