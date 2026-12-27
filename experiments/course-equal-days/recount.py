#!/usr/bin/env python3
"""Second count of days.py --score, written apart from it, and checks chosen after the score. Standard library.

python3 -I recount.py
python3 -I recount.py --old   made-up seasons at the places of 2019-2020, which the plan did not try"""
import csv, importlib.util, math, pathlib, random, statistics, sys
from collections import defaultdict

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
FLOOR = dict(ble=868, sav=790, wil=460, chb=401)


def load(season, repair=True):
    """Every pair of tracks at every shared window: day, whales, bearings' cosine, the two speeds, weight"""
    look, pairs = {}, set()
    with open(ADEON / f"{season}-windows.csv", newline="") as f:
        for r in csv.DictReader(f):
            v, e = float(r["speed"]), float(r["error"])
            if repair:
                h = float(r["range"])
                k = math.sqrt(h * h + (FLOOR[r["station_day"][:3]] - float(r["depth"])) ** 2) / h
                v, e = v * k, e * k
            look.setdefault((r["recording"], int(r["whale"])), {})[int(r["window"])] = r["station_day"], v, e, float(r["bearing"])
    with open(ADEON / f"{season}-pairs.csv", newline="") as f:
        for r in csv.DictReader(f):
            pairs.add((r["recording"], *sorted((int(r["whale_a"]), int(r["whale_b"])))))
    out = []
    for rec, a, b in sorted(pairs):
        A, B = look.get((rec, a), {}), look.get((rec, b), {})
        for w in sorted(set(A) & set(B)):
            (day, va, ea, ta), (_, vb, eb, tb) = A[w], B[w]
            if math.isfinite(va) and math.isfinite(vb):
                out.append((day, (rec, a), (rec, b), math.cos(ta - tb), va, vb, 1 / ((ea ** 2 + .49) * (eb ** 2 + .49))))
    return out


def daily(rows, kind="common", flip=None):
    top, low, n = defaultdict(float), defaultdict(float), defaultdict(int)
    for day, a, b, c, va, vb, w in rows:
        if kind == "same" and c <= .5 or kind == "opposite" and c >= -.5:
            continue
        g = c if kind == "common" else 1
        s = flip[a] * flip[b] if flip else 1
        top[day] += w * g * va * vb * s
        low[day] += w * g * g
        n[day] += 1
    return {d: (top[d] / low[d], n[d], top[d], low[d]) for d in sorted(top)}


def interval(x, seed=7, draws=10_000):
    rng = random.Random(seed)
    v = sorted(statistics.fmean(rng.choices(x, k=len(x))) for _ in range(draws))
    return v[int(.025 * draws)], v[int(.975 * draws)]


def line(label, x):
    if len(x) < 3:
        return print(f"  {label:38s}{len(x):3d} days  {statistics.fmean(x):+.3f}, too few for an interval" if x else f"  {label:38s}  0 days")
    lo, hi = interval(x)
    print(f"  {label:38s}{len(x):3d} days  {statistics.fmean(x):+.3f} ({lo:+.3f} to {hi:+.3f})")


def older():
    spec = importlib.util.spec_from_file_location("days", pathlib.Path(__file__).with_name("days.py"))
    D = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(D)
    D.season_rows, D.HEAVY = D.frozen_rows, D.L.HEAVY
    print("Chosen after the score. Made-up seasons at the places of 2019-2020, of 200")
    for i, u in enumerate((0, .3, .42, .6)):
        print(f"  shared velocity {u * u:.2f}, own movement 0.6:", D.world((u, .6, 900 + i, 200)))


def main():
    if "--old" in sys.argv:
        return older()
    new, old = load("season"), load("heading")
    print("Second count, range repaired, pooled and with every day alike")
    for kind in ("common", "same", "opposite"):
        d = daily(new, kind).values()
        print(f"  {kind:9s}{sum(x[1] for x in d):5d} rows {len(d):3d} days  pooled {sum(x[2] for x in d) / sum(x[3] for x in d):+.3f}  alike {statistics.fmean(x[0] for x in d):+.3f}")
    print("Second count, as published:", {k: round(statistics.fmean(x[0] for x in daily(load("season", False), k).values()), 3) for k in ("common", "same", "opposite")})
    print("Chosen after the score. Common velocity, range repaired, every day alike")
    d = daily(new)
    x = {k: v[0] for k, v in d.items()}
    for site in sorted({k[:3] for k in x}):
        line("site " + site, [v for k, v in x.items() if k[:3] == site])
    for least in (5, 10, 20, 50):
        line(f"days with {least} rows or more", [v for k, v in x.items() if d[k][1] >= least])
    order = sorted(x, key=x.get, reverse=True)
    for k in (1, 2, 3):
        line(f"without the {k} highest day{'s' * (k > 1)}", [x[i] for i in order[k:]])
    line("each day cut off at 1 either way", [max(-1, min(1, v)) for v in x.values()])
    print("  middle day", f"{statistics.median(x.values()):+.3f}", " five highest:", ", ".join(f"{i} {x[i]:+.2f} ({d[i][1]})" for i in order[:5]))
    y = [v[0] for v in daily(old).values()]
    print("  2019-2020:", len(y), "days,", sum(v > 0 for v in y), "above 0, middle day", f"{statistics.median(y):+.3f}")
    rng = random.Random(3)
    gap = sorted(statistics.fmean(rng.choices(list(x.values()), k=len(x))) - statistics.fmean(rng.choices(y, k=len(y))) for _ in range(10_000))
    print(f"  2017-2018 less 2019-2020: {statistics.fmean(x.values()) - statistics.fmean(y):+.3f} ({gap[250]:+.3f} to {gap[9750]:+.3f})")
    p, q = ([v[0] for k, v in daily(r).items() if k[:3] == "ble"] for r in (new, old))
    r2 = random.Random(4)
    g = sorted(statistics.fmean(r2.choices(p, k=len(p))) - statistics.fmean(r2.choices(q, k=len(q))) for _ in range(10_000))
    print(f"  asked for in review, days of ble alone, {len(p)} and {len(q)}: {statistics.fmean(p) - statistics.fmean(q):+.3f} ({g[250]:+.3f} to {g[9750]:+.3f})")
    whales = sorted({w for r in new for w in r[1:3]})
    real, null = statistics.fmean(x.values()), []
    for _ in range(2000):
        flip = {w: rng.choice((-1, 1)) for w in whales}
        null.append(statistics.fmean(v[0] for v in daily(new, flip=flip).values()))
    null.sort()
    print(f"  each track's direction flipped at random, 2,000 times: 95% within {null[50]:+.3f} to {null[1949]:+.3f}, {sum(v >= real for v in null)} reach {real:+.3f}")


if __name__ == "__main__":
    main()
