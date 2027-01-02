#!/usr/bin/env python3
"""The day-weight audit of T-1731, unchanged, on the season 2017-2018. Plan: plan.md. Standard library.

python3 -I days.py --check   replay of 2019-2020 and made-up seasons. No score of 2017-2018
python3 -I days.py --score   the season 2017-2018"""
import csv, hashlib, importlib.util, math, pathlib, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor

ADEON = pathlib.Path(__file__).resolve().parents[1] / "adeon"
spec = importlib.util.spec_from_file_location("leverage", ADEON / "heading_leverage.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
SHA = {"windows": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8", "pairs": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0"}
FLOOR = dict(ble=868., sav=790., wil=460., chb=401.)
HEAVY = {"ble20180910", "ble20180911"}                    # the two heaviest days, named on the page of T-1522
GATE = ("same", "opposite")
frozen_rows = L.rows


def season_rows(name):
    path = ADEON / f"season-{name}.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[name]:
        raise ValueError(path.name + ": input digest differs")
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def repaired(rows):
    """Speeds are bearing rate times range, and the range lacked the height above the whale (#2272)."""
    def use(name):
        out = rows(name)
        if name == "windows":
            for r in out:
                h = float(r["range"])
                k = math.hypot(h, FLOOR[r["station_day"][:3]] - float(r["depth"])) / h
                r["speed"], r["error"] = float(r["speed"]) * k, float(r["error"]) * k
        return out
    return use


def totals(rows):
    L.rows = rows
    return L.totals(L.pair_windows())


def both(parts, draws=10_000):
    """Pooled and equal-day value, each with the interval of T-1731"""
    rng, means = random.Random(1254), [n / d for _, n, d in parts]
    if draws != 10_000:
        a, b = [], []
        for _ in range(draws):
            k = rng.choices(range(len(parts)), k=len(parts))
            a.append(L.ratio([parts[i] for i in k])), b.append(statistics.fmean(means[i] for i in k))
        iv = [(L.percentile(sorted(v), .025), L.percentile(sorted(v), .975)) for v in (a, b)]
    else:
        text = L.intervals(parts)
        iv = [tuple(float(x) for x in t.strip("[] ").split(",")) for t in text.split("] [")]
    return (L.ratio(parts), *iv[0]), (statistics.fmean(means), *iv[1])


def right(name, v):
    return v[2] < 0 if name == "opposite" else v[1] > 0


def show(metrics, heavy):
    passed = True
    for name in ("common", "same", "opposite"):
        for label, gone in (("all", set()), ("without the two heaviest", heavy)):
            parts = [p for d, p in metrics[name].items() if d not in gone and p[2] > 0]
            if len(parts) < 3:
                print(f"  {name:9s}{label:26s}{len(parts)} days, no interval")
                passed &= name not in GATE
                continue
            pool, each = both(parts)
            print(f"  {name:9s}{label:26s}{L.count(parts):5d} rows {len(parts):3d} days  pooled {pool[0]:+.3f} ({pool[1]:+.3f} to {pool[2]:+.3f})"
                  f"  every day alike {each[0]:+.3f} ({each[1]:+.3f} to {each[2]:+.3f})")
            if name in GATE:
                passed &= right(name, pool) and right(name, each)
    print("  GATE OF T-1731, all eight intervals on the right side of 0:", "passed" if passed else "not passed")


def world(job):
    """Made-up seasons at the real bearings, errors and pairs: one course a day (u m/s each way) and own movement (own m/s)."""
    u, own, seed, runs = job
    rng, base, pairs = random.Random(seed), season_rows("windows"), season_rows("pairs")
    hit = dict.fromkeys(("common", "same", "opposite", "gate"), 0)
    for _ in range(runs):
        day, whale = {}, {}
        rows = []
        for r in base:
            d = day.setdefault(r["station_day"], (rng.gauss(0, u), rng.gauss(0, u)))
            w = whale.setdefault((r["recording"], r["whale"]), (rng.gauss(0, own), rng.gauss(0, own)))
            a, e = float(r["bearing"]), float(r["error"])
            v = -math.sin(a) * (d[0] + w[0]) + math.cos(a) * (d[1] + w[1]) + rng.gauss(0, math.hypot(e, .4))
            rows.append(dict(r, speed=v))
        m, ok = totals(lambda name: rows if name == "windows" else pairs), True
        for name in ("common", *GATE):
            good = True
            for gone in (set(), HEAVY):
                parts = [p for d, p in m[name].items() if d not in gone and p[2] > 0]
                pool, each = both(parts, 300)
                good &= right(name, each) and right(name, pool)
                if not gone:
                    hit[name] += right(name, each)
            if name in GATE:
                ok &= good
        hit["gate"] += ok
    return hit


def main():
    if "--score" in sys.argv:
        print("2017-2018, as published")
        show(totals(season_rows), HEAVY)
        m = totals(repaired(season_rows))
        print("2017-2018, range repaired")
        show(m, HEAVY)
        for name in ("common", *GATE):
            v = {d: n / w for d, (_, n, w) in m[name].items() if w > 0}
            wrong = [f"{d} {x:+.2f} ({m[name][d][0]})" for d, x in v.items() if (x >= 0) == (name == "opposite")]
            print(f"  {name}: {len(v) - len(wrong)} of {len(v)} days on the expected side. Others (rows):", ", ".join(wrong) or "none")
        print("Both seasons, range repaired, every day one vote")
        old = totals(repaired(frozen_rows))
        for name in ("common", *GATE):
            parts = [p for x in (old, m) for p in x[name].values() if p[2] > 0]
            v = both(parts)[1]
            print(f"  {name:9s}{len(parts)} days {v[0]:+.3f} ({v[1]:+.3f} to {v[2]:+.3f})")
        return
    m = totals(frozen_rows)
    L.published_check(m)
    print("2019-2020, as published")
    show(m, L.HEAVY)
    print("2019-2020, range repaired")
    show(totals(repaired(frozen_rows)), L.HEAVY)
    m = totals(season_rows)
    print("2017-2018, coverage only:", {k: (sum(p[0] for p in v.values()), len(v)) for k, v in m.items()})
    print("Made-up seasons at the places of 2017-2018, how many of 200 give an interval on the right side with every day alike, and pass the gate")
    worlds = [(0, .6), (.3, .6), (.42, .6), (.6, .6), (.6, .9)]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(world, [(u, o, 100 * i + j, 25) for i, (u, o) in enumerate(worlds) for j in range(8)]))
    for i, (u, o) in enumerate(worlds):
        s = {k: sum(r[k] for r in res[8 * i:8 * i + 8]) for k in res[0]}
        print(f"  common course {u:.2f} m/s each way (shared velocity {u * u:.2f}), own movement {o:.1f}: {s}")


if __name__ == "__main__":
    main()
