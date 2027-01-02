"""Second count for score.py, written another way: strangers are drawn as real whale-minutes of two
different days, and an error planted many times shows how often the test would have seen it.

python3 -I experiments/one-echo/check.py
"""
import csv, math, random
from collections import defaultdict
from pathlib import Path
from statistics import fmean, pstdev

A = Path(__file__).resolve().parent.parent / "adeon"
rng, cases = random.Random(11), []
LANDER = dict(ble=868.0, sav=790.0, wil=460.0, chb=401.0, jax=317.0, hat=291.0, vac=212.0)  # depth of the recorder, m
for minutes, pairs in (("vertical-minutes.csv", "heading-pairs.csv"), ("season-minutes.csv", "season-pairs.csv")):
    rows = list(csv.DictReader(open(A / minutes)))
    site = lambda r: r["station_day"][:3]
    ofsite = defaultdict(list)
    for r in rows:
        ofsite[site(r)].append(float(r["depth"]))
    z = lambda r: (float(r["depth"]) - fmean_[site(r)]) / sd_[site(r)]
    fmean_, sd_ = {s: fmean(v) for s, v in ofsite.items()}, {s: pstdev(v) for s, v in ofsite.items()}
    for r in rows:
        r["z"], r["far"] = z(r), float(r["range"])
    at = {(r["recording"], r["whale"], r["minute"]): r for r in rows}
    whale = defaultdict(list)
    for r in rows:
        whale[r["recording"], r["whale"]].append(r)
    seen = {}

    def borrowed(a, b):
        """product of z if b had taken the delay of a's echo: its depth then follows from that delay at b's own range.
        None if that lies below the sea floor, where nobody would have kept it"""
        path = -a["far"] + math.sqrt(a["far"] ** 2 + 4 * LANDER[site(a)] * max(float(a["depth"]), 0))
        depth = path * (path + 2 * b["far"]) / (4 * LANDER[site(a)])
        return None if depth > LANDER[site(a)] else a["z"] * (depth - fmean_[site(b)]) / sd_[site(b)]

    def like(r):
        """whale-minutes of the same site on other days, range within 10%"""
        k = site(r), r["far"], r["station_day"]
        if k not in seen:
            seen[k] = [q for q in rows if site(q) == k[0] and q["station_day"] != k[2] and .9 * k[1] <= q["far"] <= 1.1 * k[1]]
        return seen[k]

    for p in csv.DictReader(open(A / pairs)):
        for a in whale[p["recording"], p["whale_a"]]:
            b = at.get((p["recording"], p["whale_b"], a["minute"]))
            if b and min(len(like(a)), len(like(b))) >= 20:
                s = []
                while len(s) < 40:
                    x, y = rng.choice(like(a)), rng.choice(like(b))
                    if x["station_day"] != y["station_day"]:
                        s.append(x["z"] * y["z"])
                cases.append((a["station_day"], float(p["degrees_apart"]), a["z"] * b["z"], fmean(s), a["z"] ** 2,
                              borrowed(a, b), borrowed(b, a)))


def line(name, c):
    days = defaultdict(list)
    for d, _, r, s, *_ in c:
        days[d].append(r - s)
    v = list(days.values())
    boot = []
    for _ in range(3000):
        q = [x for _ in v for x in rng.choice(v)]
        boot.append(fmean(q))
    boot.sort()
    print(f"{name}: {len(c)} pair-minutes, {len(v)} days, real minus strangers {fmean(r - s for _, _, r, s, *_ in c):+.3f} "
          f"({boot[75]:+.2f} to {boot[2924]:+.2f})")


line("all", cases)
wide, close = [c for c in cases if c[1] >= 20], [c for c in cases if c[1] < 10]
line("20 degrees and more", wide)
line("under 10 degrees", close)
line("30 degrees and more", [c for c in cases if c[1] >= 30])
print("planted in pairs under 10 degrees, on top of what is there: a share given the partner's depth.")
print("one draw each, as in our first output; the 30% draw was a high one, see below")
for share in (.1, .3, .5):
    line(f"  {share:.0%}", [(d, g, zz if rng.random() < share else r, s, zz) for d, g, r, s, zz, *_ in close])

# after review: many plantings, and how often "under 10 degrees minus 20 and more" then has a range above zero
PLANT, REDRAW, rng = 500, 2000, random.Random(12)
names = sorted({c[0] for c in cases})
place = {n: i for i, n in enumerate(names)}
redraws = [[(i, q.count(i)) for i in set(q)] for q in (rng.choices(range(len(names)), k=len(names)) for _ in range(REDRAW))]


def by_day(c, value):
    s = [0.0] * len(names)
    for x, v in zip(c, value):
        s[place[x[0]]] += v
    return s


one = lambda c: by_day(c, [1] * len(c))
gain = lambda c: [x[2] - x[3] for x in c]
nw, nc, sw = one(wide), one(close), by_day(wide, gain(wide))
base = []                                                             # for each redraw: E of the wide pairs, close minutes, days
for q in redraws:
    w, n = sum(k * nw[i] for i, k in q), sum(k * nc[i] for i, k in q)
    if w and n:
        base.append((sum(k * sw[i] for i, k in q) / w, n, q))


def low(value):
    """lower end of the 95% range of close minus wide, redrawing whole days for both at once"""
    s = by_day(close, value)
    v = sorted(sum(k * s[i] for i, k in q) / n - w for w, n, q in base)
    return v[int(.025 * len(v))]


print(f"after review: {PLANT} plantings each. close = under 10 degrees, wide = 20 and more; seen = the range of close minus wide is above zero")
real = fmean(gain(close))
print(f"  nothing planted: close {real:+.2f}, close minus wide {real - fmean(gain(wide)):+.2f}, lower end {low(gain(close)):+.2f}")
for name, put in (("the partner's depth", lambda c: c[4]),
                  ("the partner's delay, depth worked out at its own range", lambda c: rng.choice([x for x in c[5:7] if x is not None]))):
    print("  given " + name)
    for share in (.1, .3, .5, 1.0):
        E, hit = [], 0
        for _ in range(PLANT):
            v = [(put(c) if rng.random() < share else c[2]) - c[3] for c in close]
            E.append(fmean(v))
            hit += low(v) > 0
        E.sort()
        print(f"    {share:4.0%}: close {fmean(E):+.2f} (95% of plantings {E[int(.025 * PLANT)]:+.2f} to {E[int(.975 * PLANT)]:+.2f}), "
              f"seen in {hit / PLANT:.0%}, at or below the real {real:+.2f} in {sum(e <= real for e in E) / PLANT:.0%}", flush=True)
