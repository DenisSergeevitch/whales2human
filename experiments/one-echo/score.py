"""Is the shared depth of hunting whales one echo counted for two? (plan.md)

python3 -I experiments/one-echo/score.py          standard library, reads only tables of this repository
"""
import bisect, collections, csv, math, os, random, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
SEASONS = {"2019-2020": ("vertical-minutes.csv", "heading-pairs.csv"),
           "2017-2018": ("season-minutes.csv", "season-pairs.csv")}
LANDER = dict(ble=868.0, sav=790.0, wil=460.0, chb=401.0, jax=317.0, hat=291.0, vac=212.0)
STEPS = ((0, 5), (5, 10), (10, 20), (20, 45), (45, 181))
HEAVY, NEAR_RANGE, LEAST = "ble20200615", 0.10, 20


def table(name):
    return csv.DictReader(open(os.path.join(HERE, "..", "adeon", name)))


def delay(depth, far, site):
    return (-far + math.sqrt(far * far + 4 * LANDER[site] * max(depth, 0))) / 1500


def load():
    """Pair-minutes: season, site, day, angle, real product, strangers' product, |difference| of delays / mean."""
    rows, strangers = [], []
    for season, (minutes, pairs) in SEASONS.items():
        whales, pool = collections.defaultdict(dict), collections.defaultdict(list)
        for r in table(minutes):
            site, depth, far = r["station_day"][:3], float(r["depth"]), float(r["range"])
            whales[r["recording"], r["whale"]][int(r["minute"])] = (depth, far, r["station_day"])
            pool[site].append((far, depth, r["station_day"]))
        level = {s: (st.mean(d for _, d, _ in v), st.pstdev([d for _, d, _ in v])) for s, v in pool.items()}
        for v in pool.values():
            v.sort()
        memo = {}

        def others(site, far, day):
            """mean z of whale-minutes at that range on other days, or None"""
            key = site, far, day
            if key not in memo:
                v = pool[site]
                part = v[bisect.bisect_left(v, (far * (1 - NEAR_RANGE),)):bisect.bisect_right(v, (far * (1 + NEAR_RANGE), 1e9))]
                z = [(d - level[site][0]) / level[site][1] for _, d, o in part if o != day]
                memo[key] = st.mean(z) if len(z) >= LEAST else None
            return memo[key]

        for r in table(pairs):
            a, b = (whales.get((r["recording"], r[k]), {}) for k in ("whale_a", "whale_b"))
            for m in sorted(set(a) & set(b)):
                (da, fa, day), (db, fb, _) = a[m], b[m]
                site = day[:3]
                sa, sb = others(site, fa, day), others(site, fb, day)
                if sa is None or sb is None:
                    continue
                mean, sd = level[site]
                ta, tb = delay(da, fa, site), delay(db, fb, site)
                rows.append(dict(season=season, day=day, angle=float(r["degrees_apart"]),
                                 real=(da - mean) * (db - mean) / sd ** 2, chance=sa * sb,
                                 gap=abs(ta - tb) / ((ta + tb) / 2) if ta + tb > 0 else 9.0, far=(fa, fb), deep=(da, db), site=site, rec=r["recording"]))
        # delays of whales of different days at the same two ranges, for the peak
        rng = random.Random(3)
        for x in [r for r in rows if r["season"] == season]:
            pick = []
            for far in x["far"]:
                v = pool[x["site"]]
                part = v[bisect.bisect_left(v, (far * .9,)):bisect.bisect_right(v, (far * 1.1, 1e9))]
                part = [q for q in part if q[2] != x["day"]]
                pick.append(part)
            g = []
            for _ in range(20):
                p, q = rng.choice(pick[0]), rng.choice(pick[1])
                if p[2] != q[2]:
                    ta, tb = delay(p[1], x["far"][0], x["site"]), delay(q[1], x["far"][1], x["site"])
                    g.append(abs(ta - tb) / ((ta + tb) / 2) <= .02 if ta + tb > 0 else False)
            x["peak"] = st.mean(g) if g else float("nan")
    return rows


def E(rows):
    return st.mean(r["real"] - r["chance"] for r in rows)


def draws(rows, k=5000, seed=1):
    """Redraw station-days."""
    by = collections.defaultdict(lambda: [0.0, 0])
    for r in rows:
        by[r["day"]][0] += r["real"] - r["chance"]
        by[r["day"]][1] += 1
    v, rng = list(by.values()), random.Random(seed)
    out = []
    for _ in range(k):
        p = rng.choices(v, k=len(v))
        out.append(sum(a for a, _ in p) / sum(b for _, b in p))
    return sorted(out)


def show(label, rows):
    d = draws(rows)
    lo, hi = d[124], d[4874]
    print(f"{label}: {len(rows)} pair-minutes, {len({r['day'] for r in rows})} days; real {st.mean(r['real'] for r in rows):+.2f}, "
          f"strangers {st.mean(r['chance'] for r in rows):+.2f}, E {E(rows):+.2f} ({lo:+.2f} to {hi:+.2f})")
    return E(rows), lo, hi


def main():
    rows = load()
    show("all pairs", rows)
    for a, b in STEPS:
        show(f"{a} to {b if b < 181 else '180'} degrees", [r for r in rows if a <= r["angle"] < b])
    wide, near = [r for r in rows if r["angle"] >= 20], [r for r in rows if r["angle"] < 10]
    e, lo, hi = show("PRIMARY, 20 degrees and more", wide)
    parts = [show(f"  {s}", [r for r in wide if r["season"] == s])[0] for s in SEASONS]
    parts.append(show("  without 15 June 2020", [r for r in wide if r["day"] != HEAVY])[0])
    for day, n in collections.Counter(r["day"] for r in wide).most_common(1):
        parts.append(show(f"  without the heaviest day here, {day} ({n})", [r for r in wide if r["day"] != day])[0])
    show(f"  after the score: no whale within 500 m of the lander (leaves nothing out, the nearest is at {min(min(r['far']) for r in rows):.0f} m)",
         [r for r in wide if min(r["far"]) >= 500])
    days = collections.defaultdict(list)
    for r in wide:
        days[r["day"]].append(r)
    each = [E(v) for v in days.values()]
    print(f"  days weighted equally: {st.mean(each):+.2f}, above zero on {sum(x > 0 for x in each)} of {len(each)}")
    # close minus wide, redrawing days for both at once
    rng, names, diff = random.Random(2), sorted({r["day"] for r in rows}), []
    sums = {n: [[sum(r["real"] - r["chance"] for r in s if r["day"] == n), sum(r["day"] == n for r in s)] for s in (near, wide)] for n in names}
    for _ in range(5000):
        p = [sums[n] for n in rng.choices(names, k=len(names))]
        if sum(q[0][1] for q in p) and sum(q[1][1] for q in p):
            diff.append(sum(q[0][0] for q in p) / sum(q[0][1] for q in p) - sum(q[1][0] for q in p) / sum(q[1][1] for q in p))
    diff.sort()
    dlo, dhi = diff[int(.025 * len(diff))], diff[int(.975 * len(diff))]
    print(f"below 10 degrees minus 20 and more: {E(near) - e:+.2f} ({dlo:+.2f} to {dhi:+.2f})")
    print("delays within 2% of each other, real pairs and strangers at the same ranges:")
    for a, b in STEPS:
        s = [r for r in rows if a <= r["angle"] < b]
        print(f"  {a} to {b if b < 181 else 180} degrees: {st.mean(r['gap'] <= .02 for r in s):.1%}, "
              f"{st.mean(r['peak'] for r in s if r['peak'] == r['peak']):.1%}")
    v = ("not a borrowed echo or a split track" if lo > 0 and min(parts) > 0 else
         "it may be one" if lo <= 0 <= hi and dlo > 0 else "undecided")
    print("VERDICT:", v)


if __name__ == "__main__":
    main()
