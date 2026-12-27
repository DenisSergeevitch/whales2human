"""Program of plan.md. python right_whales.py INPUTS counts | control WORLD | dry | score"""
import collections
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import whalers as W  # reader of the workbook, great-circle lag and Poisson fit of T-1834

GROUNDS = ("East", "Kamchatka", "Okhotsk and Kurils", "Japan Sea")
FULL, HALF, EARLY, LATE, END = .75, .37, 2.4, 5, 26
SEED = 20261224


DRY = None  # a random generator here replaces every real strike by a made-up one


def ground(lat, east):
    if east < 142.5 and lat < 52:
        return "Japan Sea"
    if east < 156 and lat >= 44:
        return "Okhotsk and Kurils"
    return "Kamchatka" if east < 180 else "East"


def days(root, species=("Right",)):
    """Rules 1 to 3: one record per kept day with this species north of 10 N."""
    every, meets, hits = collections.defaultdict(list), collections.Counter(), collections.Counter()
    for r in W.rows(root):
        every[r["VIDYearSSeq"]].append(r)
        v = r["VIDYearSSeq"].split(":")[0]
        meets[v] += r["Enc"] != "NoEnc"
        hits[v] += r["Enc"] == "Strike"
    out = []
    for key, rr in every.items():
        group = collections.defaultdict(list)
        for r in rr:
            group[float(r["Jul"])].append(r)
        for t, g in group.items():
            first = g[0]
            if first["Activity"] != "Unspecified" or (len(g) == 1 and t - 1 not in group and t + 1 not in group):
                continue
            s, lat = [r for r in g if r["Species"] in species], float(first["Lat"])
            if not s or lat <= 10:
                continue
            v, east = key.split(":")[0], float(first["Lon"]) % 360
            out.append(dict(v=v, lat=lat, lon=east, t=t, year=int(float(first["Year"])), doy=(float(first["Month"]) - 1) * 30.4 + float(first["Day"]),
                            coml=float(first["Source"] == "CoML"), struck=float(DRY.poisson(.3)) if DRY else sum(W.num(r["NStruck"]) for r in s), silent=meets[v] >= 10 and hits[v] == 0,
                            ground=ground(lat, east)))
    return out


def sample(root, species=("Right",), km=1000, lat=(30, 61), silent=False, middle=False):
    """Rules 4 to 7. First sightings are dated from all days north of 10 N, silent voyages included."""
    d = [x for x in W.lags(days(root, species), km) if lat[0] < x["lat"] < lat[1] and (silent or not x["silent"])]
    return [dict(x, early=float(x["lag"] < EARLY)) for x in d if x["lag"] < EARLY or (0 if middle else LATE) <= x["lag"] < END]


def matrix(d, terms=("ground",)):
    g, year = np.array([x["ground"] for x in d]), np.array([x["year"] for x in d])
    w = 2 * np.pi * np.array([x["doy"] for x in d]) / 365.25
    cols = [np.ones(len(d)), np.array([x["early"] for x in d]), np.sin(w), np.cos(w), np.array([x["coml"] for x in d])]
    if "ground" in terms:
        cols += [(g == k).astype(float) for k in GROUNDS[1:]]
    if "year" in terms:
        cols += [((year >= a) & (year < b)).astype(float) for a, b in ((0, 1844), (1846, 1848), (1848, 1850), (1850, 9999))]
    if "voyage" in terms:
        v = np.array([x["v"] for x in d])
        cols += [(v == k).astype(float) for k in np.unique(v)[1:]]
    X = np.column_stack(cols)
    return X[:, [i for i in range(X.shape[1]) if i < 2 or np.ptp(X[:, i]) > 0]]


MAIN, SHIP = ("ground", "year"), ("ground", "voyage")


def ships(d):
    """Voyages with days in both arms."""
    arms = collections.defaultdict(set)
    for x in d:
        arms[x["v"]].add(x["early"])
    return np.array([len(arms[x["v"]]) == 2 for x in d])


def estimate(d, y, terms=MAIN, draws=2000, seed=SEED):
    """b, its interval with voyages drawn with replacement, and the spread of the draws."""
    X = matrix(d, terms)
    names, at = np.unique([x["v"] for x in d], return_inverse=True)
    b, rng, out = W.fit(X, y), np.random.default_rng(seed), []
    for _ in range(draws):
        n = np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[at].astype(float)
        if (n * X[:, 1]).any():
            out.append(W.fit(X, y, n, b)[1])
    return b[1], np.percentile(out, [2.5, 97.5]), np.std(out)


def counts(root):
    a = [x for x in W.lags(days(root), 1000)]
    print("days with right whales north of 10 N", len(a), "voyages", len({x["v"] for x in a}))
    inside = [x for x in a if 30 < x["lat"] < 61]
    print("between 30 and 61 N", len(inside), len({x["v"] for x in inside}), "of them silent voyages", sum(x["silent"] for x in inside), len({x["v"] for x in inside if x["silent"]}))
    k = [x for x in inside if not x["silent"]]
    for name, lo, hi in (("early", 0, EARLY), ("middle", EARLY, LATE), ("late", LATE, END), ("later", END, 999)):
        q = [x for x in k if lo <= x["lag"] < hi]
        print(f"{name:7}", len(q), len({x['v'] for x in q}), {g: (sum(x['ground'] == g for x in q), len({x['v'] for x in q if x['ground'] == g})) for g in GROUNDS})
    d = sample(root)
    arms = collections.defaultdict(collections.Counter)
    for x in d:
        arms[x["v"]][x["early"]] += 1
    both = [c for c in arms.values() if len(c) == 2]
    print("scored days", len(d), "voyages", len(arms), "in both arms", len(both), "with 5 days in each", sum(min(c.values()) >= 5 for c in both))
    print("days of the largest early voyages", sorted((c[1.] for c in arms.values()), reverse=True)[:12])
    print("correlation of lag and year", round(np.corrcoef([x["lag"] for x in d], [x["year"] for x in d])[0, 1], 2))
    cells = collections.Counter((x["ground"], x["year"], x["early"]) for x in d)
    for g in GROUNDS:
        print(g, "early", {y: n for (h, y, e), n in sorted(cells.items()) if h == g and e}, "late", {y: n for (h, y, e), n in sorted(cells.items()) if h == g and not e})
    return d


WORLDS = {  # log ratio early to late, spread between ground-years, calendar trend per year, share of late voyages that lose strikes
    "none": (0, .2, 0, 0), "calm": (0, 0, 0, 0), "rough": (0, .4, 0, 0), "published": (FULL, .2, 0, 0), "half": (HALF, .2, 0, 0),
    "fleet": (0, .2, -.10, 0), "lost": (0, .2, 0, .15), "misdated": (FULL, .2, 0, 0)}


def made_up(d, world, rng, mean=.30, voyage_sd=.5):
    """Strikes with the real days, voyages, grounds and years. Nothing real about strikes is used except the pooled mean and spread."""
    b, cell_sd, trend, lost = WORLDS[world]
    v, at = np.unique([x["v"] for x in d], return_inverse=True)
    c, cell = np.unique([f"{x['ground']}{x['year']}" for x in d], return_inverse=True)
    early, year = np.array([x["early"] for x in d]), np.array([x["year"] for x in d])
    effect = b * early * (np.array([x["ground"] != "East" for x in d]) if world == "misdated" else 1)
    draw = lambda sd, n: rng.gamma(1 / sd ** 2, sd ** 2, n) if sd else np.ones(n)
    late_only = np.bincount(at, early) == 0
    keep = ~(late_only & (rng.random(len(v)) < lost))
    return rng.poisson(mean * np.exp(effect + trend * (year - 1845)) * draw(voyage_sd, len(v))[at] * keep[at] * draw(cell_sd, len(c))[cell])


def verdict(b, interval, without):
    if b >= HALF and interval[0] > 0 and min(without) > 0:
        return "right whales fell too"
    if interval[1] < HALF:
        return "no such fall"
    if interval[1] < FULL and interval[0] <= 0:
        return "not at the published size"
    return "undecided"


def decide(d, y, draws, terms=MAIN):
    b, interval, sd = estimate(d, y, terms, draws)
    g = np.array([x["ground"] for x in d])
    without = [W.fit(matrix([x for x in d if x["ground"] != k], terms), y[g != k])[1] for k in GROUNDS]
    return b, interval, without, verdict(b, interval, without)


def control(root, world, tables=200, draws=200):
    d, rng = sample(root), np.random.default_rng(SEED)
    for terms in (MAIN, ("ground",), SHIP):
        if terms == SHIP:
            d = [x for x, k in zip(d, ships(d)) if k]
        got = []
        for _ in range(tables):
            y = made_up(d, world, rng).astype(float)
            got.append(decide(d, y, draws, terms))
        n = collections.Counter(x[3] for x in got)
        b = np.array([x[0] for x in got])
        hit = np.mean([x[1][0] <= WORLDS[world][0] <= x[1][1] for x in got])
        print(world, "+".join(terms), {k: round(100 * c / tables, 1) for k, c in n.items()}, "mean b", round(b.mean(), 2), "SD", round(b.std(), 2), "interval covers planted b", round(100 * hit, 1),
              "interval width", round(np.mean([np.ptp(x[1]) for x in got]), 2), flush=True)


def show(name, d, y=None, terms=MAIN, draws=2000):
    y = np.array([x["struck"] for x in d]) if y is None else y
    e = np.array([x["early"] for x in d]) == 1
    b, i, _ = estimate(d, y, terms, draws)
    print(f"{name:58} early {e.sum():5} days {len({x['v'] for x in d if x['early']}):3} voyages {y[e].mean():.3f} a day, late {(~e).sum():5} {len({x['v'] for x in d if not x['early']}):3} {y[~e].mean():.3f}, b {b:+.3f} ({i[0]:+.3f} to {i[1]:+.3f})", flush=True)
    return b, i


def score(root):
    d = sample(root)
    y = np.array([x["struck"] for x in d])
    b, i, without, word = decide(d, y, 20000)
    show("PLANNED TEST, 2,000 draws here", d)
    print(f"PLANNED TEST, 20,000 draws: b {b:+.3f} ({i[0]:+.3f} to {i[1]:+.3f}); without " + ", ".join(f"{g} {w:+.3f}" for g, w in zip(GROUNDS, without)))
    print("VERDICT:", word)
    print("\nPlanned checks")
    show("1 calendar years not held fixed", d, terms=("ground",))
    k = [x for x, z in zip(d, ships(d)) if z]
    show("2 the same voyage early and late", k, terms=SHIP)
    for g in GROUNDS:
        show("3 only " + g, [x for x in d if x["ground"] == g], terms=())
    show("4 days with any strike", d, (y > 0).astype(float))
    show("5 silent voyages kept", sample(root, silent=True))
    show("6 'Whale' counted as right whale, north of 40 N", sample(root, ("Right", "Whale"), lat=(40, 61)))
    show("6 right whales north of 40 N", sample(root, lat=(40, 61)))
    for km in (500, 2000):
        show(f"7 grounds of {km} km", sample(root, km=km))
    show("7 10 to 50 N as in the paper", sample(root, lat=(10, 50)))
    a = [x for x in W.lags(days(root)) if 30 < x["lat"] < 61 and not x["silent"]]
    for lo, hi, start in ((0, 1, 5), (2.4, 5, 5), (5, 7.4, 7.4)):
        show(f"8 years {lo} to {hi} against {start} to 26", [dict(x, early=float(x["lag"] < hi)) for x in a if lo <= x["lag"] < hi or start <= x["lag"] < END])
    print("8 raw strikes a day by years since the first sighting:", {f"{p} to {q}": (len(z), round(np.mean(z), 3)) for p, q in ((0, 1), (1, 2.4), (2.4, 5), (5, 8), (8, 11), (11, 26)) for z in [[x["struck"] for x in a if p <= x["lag"] < q]]})
    print("\n9 sperm whales and right whales in the model of T-1834 (place as smooth terms)")
    sperm = W.arms(W.lags([dict(x, lon=x["lon"]) for x in W.load(root)[0]]))
    sperm = [dict(x, struck=float(DRY.poisson(.6))) if DRY else x for x in sperm if not x["only"]]
    for extra in ((), ("decade",)):
        draw = []
        for name, z in (("sperm", sperm), ("right", d)):
            z = [dict(x, decade=(x["year"] - 1840) / 10) for x in z]
            X, s, v = W.matrix(z, extra), np.array([x["struck"] for x in z], float), np.array([x["v"] for x in z])
            first = W.fit(X, s)
            many, _ = W.boot(X, s, v, 5000, np.random.default_rng([SEED, len(draw)]), first)
            many = np.asarray(many)
            many = many[:, 1] if many.ndim == 2 else many
            print("  ", name, "calendar year held" if extra else "calendar year free", len(z), f"b {first[1]:+.3f}", np.round(np.percentile(many, [2.5, 97.5]), 3))
            draw.append((first[1], many))
        n = min(len(draw[0][1]), len(draw[1][1]))
        print("   sperm minus right", round(draw[0][0] - draw[1][0], 3), np.round(np.percentile(draw[0][1][:n] - draw[1][1][:n], [2.5, 97.5]), 3))


if __name__ == "__main__":
    if sys.argv[2] == "counts":
        counts(sys.argv[1])
    elif sys.argv[2] == "control":
        control(sys.argv[1], sys.argv[3], *map(int, sys.argv[4:]))
    elif sys.argv[2] == "dry":
        DRY = np.random.default_rng(1)
        score(sys.argv[1])
    elif sys.argv[2] == "score":
        score(sys.argv[1])
