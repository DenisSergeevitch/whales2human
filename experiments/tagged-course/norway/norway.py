"""Do males a few km apart, not known to be together, swim the same way? See plan.md.

    python3 norway.py known S06      the scores of T-2868 and #2659 again, from means of whole minutes as in the Norwegian table
    python3 norway.py compass TABLE  every compass alone against the places where its whale was seen
    python3 norway.py twins TABLE    two tags on one whale
    python3 norway.py size TABLE     minutes, chance and power. Only whales that never wore tags at the same time are compared
    python3 norway.py score TABLE    the test
S06 is the folder with the prh files of version 2, TABLE the output of table.py and drawn.py."""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import chi2

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "tools")]
import course as C  # noqa: E402

DAYS = {"18 July 2005": ("sw05_199a", "sw05_199b", "sw05_199c"), "12 September 2019": ("sw19_255b", "sw19_255c"),
        "16 September 2019": ("sw19_259a", "sw19_259b")}
FAR = {"1 July 2017": ("sw17_182a", "sw17_182b"), "5 July 2017": ("sw17_186a", "sw17_186b"), "2 September 2019": ("sw19_244a", "sw19_245a")}
MAP = "12 September 2019"                        # a published map shows the ways of these whales
NO_VOTE = {MAP: "sw19_255d"}                     # tagged last that day, so it sets the start. tools/known-faults.csv: leave its depths out
PAIR = {"29 August 2019": ("sw19_241a", "sw19_241b")}     # dived together by the field report. Tag b is read from a drawing
TWINS = "sw19_250a", "sw19_250b"                  # two tags on one whale. Tag a is read from drawings
DRAWN = "sw19_241b", "sw19_250a"
AFTER_TAG, AFTER_SONAR = 30, 60                  # minutes left out
NO = 0.05                                        # both means below this: no
BROKEN = ("sw16", "sw17_184a")                   # no working magnetometer
DOMINICA = {("sw15_061a", "sw15_061b"): (4986, 0.442), ("sw15_061a", "sw15_061c"): (8818, 0.654), ("sw15_090c", "sw15_090a"): (-4789, 0.595),
            ("sw15_090c", "sw15_090b"): (-3340, 0.586), ("sw15_078a", "sw15_078b"): (1224.3, -0.134), ("sw15_078a", "sw15_078c"): (2466.9, 0.368),
            ("sw15_078b", "sw15_078c"): (1242.6, 0.401), ("sw15_090a", "sw15_090b"): (1449.8, 0.611), ("sw15_091a", "sw15_091b"): (2000.2, 0.495),
            ("sw15_100a", "sw15_100b"): (2751.0, 0.600)}     # seconds between the starts, published score


def vectors(pitch, head, deep):
    v = np.c_[np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head)]
    v[~deep] = np.nan
    return v


def read(path):
    """tag -> its first minute, the minute it went on, and per minute: least depth, mean pitch and heading, sonar mark, sonar trial"""
    Z, W = np.load(path), {}
    for k in sorted(set(Z["Deploy"])):
        i = Z["Deploy"] == k
        t, mark = np.round(Z["datetime"][i] / 60).astype(int), ~np.isin(Z["UPAS"][i], ["", "None"])
        on = np.datetime64("%s-%02d-%sT%s" % ((s := Z["tagstart_str"][i][0])[7:11], "JanFebMarAprMayJunJulAugSepOctNovDec".index(s[3:6]) // 3 + 1, s[:2], s[12:]), "s").astype(float)
        n = t[-1] - t[0] + 1
        full = lambda x, empty=np.nan: (lambda y: (y.__setitem__(t - t[0], x), y)[1])(np.full(n, empty, float))
        W[k] = dict(first=t[0], on=(on + Z["tagon"][i][0]) / 60, depth=full(Z["depth_min"][i]), pitch=full(Z["pitch_mean"][i]), head=full(Z["head_mean"][i]),
                    mark=full(mark, 0) > 0, trial=full(Z["Session"][i] != "Baseline", 0) > 0)
    return W


def clean(W, tags):
    """the same minutes for all tags of a day: from half an hour after its last whale was tagged to the first trial, and no sonar mark in the hour before"""
    start = min(W[k]["first"] for k in tags)
    n = max(W[k]["first"] + len(W[k]["depth"]) for k in tags) - start
    bad = np.zeros(n, bool)
    for k in tags:
        o = W[k]["first"] - start
        for m in np.flatnonzero(W[k]["mark"]):
            bad[o + m:o + m + AFTER_SONAR + 1] = True
        if W[k]["trial"].any():
            bad[o + np.flatnonzero(W[k]["trial"])[0]:] = True
    bad[:max(0, int(np.ceil(max(W[k]["on"] for k in tags))) + AFTER_TAG - start)] = True
    out = {}
    for k in tags:
        w, o = W[k], W[k]["first"] - start
        m = np.arange(len(w["depth"]))
        v = vectors(w["pitch"], w["head"], (w["depth"] > C.DEEP) & ~bad[o:o + len(m)])
        full = np.full((n, 2), np.nan)
        full[o:o + len(m)] = v
        out[k] = full
    return out


def days(W, which=DAYS):
    out = {}
    for d, tags in which.items():
        day = clean(W, tags + ((NO_VOTE[d],) if d in NO_VOTE else ()))
        out[d] = {k: day[k] for k in tags}
    return out


def pool(W):
    """every tag with a sound compass, cleaned the same way"""
    V = {k: clean(W, [k])[k] for k in W if not k.startswith(BROKEN) and k not in DRAWN}
    return {k: v for k, v in V.items() if np.isfinite(v[:, 0]).sum() >= C.NEED}


def together(W, a, b):
    """did the two tags record at the same time?"""
    p, q = W[a], W[b]
    return p["first"] < q["first"] + len(q["depth"]) and q["first"] < p["first"] + len(p["depth"])


def value(x, y):
    return (x * y).sum() / (np.hypot(*x.T) * np.hypot(*y.T)).sum()


def shifted(x, y, s):
    """rows of both, y starting s minutes after x"""
    x, y = x[max(s, 0):], y[max(-s, 0):]
    n = min(len(x), len(y))
    x, y = x[:n], y[:n]
    m = np.isfinite(x[:, 0]) & np.isfinite(y[:, 0])
    return x[m], y[m]


def moved(x, y, at=0):
    """mean score with the clock moved by 30 to 180 minutes either way"""
    r = [value(*p) for s in range(-180, 181, 5) if abs(s) >= 30 and len((p := shifted(x, y, at + s))[0]) >= C.NEED]
    return np.mean(r) if len(r) >= 10 else np.nan


def minutes(day):
    return {(a, b): len(shifted(day[a], day[b], 0)[0]) for a, b in combinations(day, 2)}


def planted(x, y, at, kappa, rng, block=50):
    """y gets the slow course of x, off by an angle that is new every 50 minutes (as in T-1614)"""
    lead = C.slow(x)[np.clip(np.arange(len(y)) + at, 0, len(x) - 1)]
    t = lead + np.repeat(rng.vonmises(0, kappa, len(y) // block + 1), block)[:len(y)] - C.slow(y)
    return np.c_[np.cos(t) * y[:, 0] - np.sin(t) * y[:, 1], np.sin(t) * y[:, 0] + np.cos(t) * y[:, 1]]


def fake(W, V, sizes, rng, kappa=None):
    """a day of whales that never wore tags at the same time, each pair with as many counting minutes, one after another, as the real pair: score, and score less moved clock"""
    names, k = list(V), max(1 + max(j) for j in sizes)
    while True:
        w = [names[i] for i in rng.choice(len(names), k, replace=False)]
        if any(together(W, a, b) or a[:8] == b[:8] for a, b in combinations(w, 2)):
            continue
        at = [0] + [int(rng.integers(-len(V[b]) + C.NEED, len(V[w[0]]) - C.NEED)) for b in w[1:]]
        v = [V[w[0]]] + [V[b] if kappa is None else planted(V[w[0]], V[b], t, kappa, rng) for b, t in zip(w[1:], at[1:])]
        r = []
        for (i, j), n in sizes.items():
            x, y = shifted(v[i], v[j], at[j] - at[i])
            if len(x) < C.NEED:
                break
            c = rng.integers(max(len(x) - n, 0) + 1)
            r.append((value(x[c:c + n], y[c:c + n]), moved(v[i], v[j], at[j] - at[i])))
        else:
            r = np.array(r)
            if np.isfinite(r).all():
                return r[:, 0].mean(), (r[:, 0] - r[:, 1]).mean()


def chance(W, D, rng, n, kappa=None):
    """made-up days: draws, days, (score, less moved)"""
    V, sizes = pool(W), []
    for day in D.values():
        tags = list(day)
        sizes.append({(tags.index(a), tags.index(b)): m for (a, b), m in minutes(day).items()})
    return np.array([[fake(W, V, s, rng, kappa) for s in sizes] for _ in range(n)])


def spread():
    """day means of T-2868 and #2659, their standard deviation, and its upper 95% bound"""
    day = {}
    for (a, _), (_, r) in DOMINICA.items():
        day.setdefault(a[:8], []).append(r)
    m = np.array([np.mean(r) for r in day.values()])
    return m, m.std(ddof=1), m.std(ddof=1) * np.sqrt((len(m) - 1) / chi2.ppf(.05, len(m) - 1))


def limit(x):
    """95% of chance, and at least .15 above its mean"""
    return max(np.quantile(x, .95), x.mean() + .15)


def means(x):
    """mean of the three days, and without the day of the map. x: (..., days)"""
    rest = [i for i, d in enumerate(DAYS) if d != MAP]
    return x.mean(-1), x[..., rest].mean(-1)


def limits(F):
    return [limit(x) for x in means(F[:, :3, 0])]


def verdict(days, pair, need):
    """days: scores of the three days, pair: score of the two that dived together. 1 yes, -1 no, 0 unclear"""
    three, two = means(np.asarray(days))
    yes = (three > need[0]) & (two > need[1])
    no = (three < NO) & (two < NO) & (np.asarray(pair) > need[0])
    return yes.astype(int) - no.astype(int)


def size(path):
    W, rng = read(path), np.random.default_rng(1)
    D = {**days(W), **days(W, PAIR)}
    for d, day in (*D.items(), *days(W, FAR).items()):
        print(d + ":", ", ".join(f"{a[5:]}-{b[5:]} {m} minutes, {apart(path, a, b, day)}" for (a, b), m in minutes(day).items()), "(together)" if d in PAIR else "(far apart, no vote)" if d in FAR else "")
    around(path, {**days(W), **days(W, FAR)})
    outside(W)
    print("12 September, 255c-255d, no vote:", apart(path, "sw19_255c", "sw19_255d", clean(W, DAYS[MAP] + (NO_VOTE[MAP],))), "; 254a to b, c and d of that day, all common minutes: km", " ".join(f"{gap(path, 'sw19_254a', k):.0f}" for k in DAYS[MAP] + (NO_VOTE[MAP],)))
    near = [(a, b) for a, b in [("sw19_255b", "sw19_255c"), ("sw19_255b", "sw19_255d"), ("sw19_255c", "sw19_255d"), *(("sw19_254a", k) for k in ("sw19_255b", "sw19_255c", "sw19_255d")), DAYS["16 September 2019"], *FAR.values()]]
    print("km apart in the middle of the common time:", ", ".join(f"{a[2:]}-{b[5:]} {gap(path, a, b, True):.1f}" for a, b in near))
    print(len(pool(W)), "tags for chance:", " ".join(pool(W)))
    F = chance(W, D, rng, 10000)
    x, need = F[:, :, 0], limits(F)
    print("moved clocks that can be used, of 62:", ", ".join(f"{a[5:]}-{b[5:]} {sum(len(shifted(day[a], day[b], m)[0]) >= C.NEED for m in range(-180, 181, 5) if abs(m) >= 30)}" for day in D.values() for a, b in combinations(day, 2)))
    print("each day by chance: mean", np.round(x.mean(0), 3), "standard deviation", np.round(x.std(0), 3))
    for name, v, n in zip(("three days", "without " + MAP), means(x[:, :3]), need):
        print(f"{name} by chance {v.mean():+.3f}, 95% below {np.quantile(v, .95):+.3f}, 5% below {np.quantile(v, .05):+.3f}. Needed for yes {n:+.3f}")
    for d in DAYS:
        if d != MAP:
            print(f"without {d} needed for yes {without(F, d):+.3f}")
    less = means(F[:, :3, 1])[0]
    print(f"less the moved clock by chance {less.mean():+.3f}, 95% below {np.quantile(less, .95):+.3f}. Needed for the moment {limit(less):+.3f}")
    far = chance(W, days(W, FAR), rng, 10000)[:, :, 0].mean(1)
    print(f"three far days by chance {far.mean():+.3f}, limit {limit(far):+.3f}")
    print("a common course planted in whales of different days: mean score, yes (without the differences between days), the moment found")
    for kappa in (.5, .8, 1.2, 1.8):
        G = chance(W, days(W), rng, 1000, kappa)
        y = means(G[:, :, 0])
        print(f"   {y[0].mean():+.2f} {np.mean((y[0] > need[0]) & (y[1] > need[1])):5.0%} {np.mean(G[:, :, 1].mean(1) > limit(less)):5.0%}")
    m, seen, worst = spread()
    print(f"day means off Dominica {np.round(m, 3)}, mean {m.mean():+.3f}, standard deviation {seen:.3f}, one-sided 95% bound {worst:.3f}")
    noise = x - x.mean(0)
    print("how often each answer comes. The pair that dived together has a true score of", round(m.mean(), 2))
    print("true score  spread of days    yes  unclear     no    unclear without the condition on the pair. First rows: chance only")
    for true in (0, .15, .3, .42, .48):
        for s in (0, seen, worst):
            y = noise + rng.normal(0, s, noise.shape) + np.where(true == 0, x.mean(0), true)
            y[:, 3] += m.mean() - (x.mean(0)[3] if true == 0 else true)
            v, w = verdict(y[:, :3], y[:, 3], need), verdict(y[:, :3], 1, need)
            print(f"   {x[:, :3].mean() if true == 0 else true:+.2f}       {s:.2f}        {np.mean(v == 1):6.0%}  {np.mean(v == 0):6.0%} {np.mean(v == -1):6.0%}    {np.mean(w == 0):6.0%}")
    print(f"the pair passes {need[0]:+.3f} by chance in {np.mean(x[:, 3] > need[0]):.0%}")
    print("Same year and the same hour of the day, on other days (a course that the place gives):", place(W))


def without(F, d):
    """the limit for yes on the days without d"""
    return limit(F[:, [i for i, e in enumerate(DAYS) if e != d], 0].mean(1))


def around(path, D):
    """what else was there in the minutes that count, by the table"""
    Z = np.load(path)
    at = {k: (np.round(Z["datetime"][Z["Deploy"] == k] / 60).astype(int), Z["datetime"][Z["Deploy"] == k] % 60, Z["DW_pres"][Z["Deploy"] == k]) for k in set(Z["Deploy"])}
    for d, day in D.items():
        first = min(at[k][0].min() for k in day)
        for a, b in combinations(day, 2):
            m = np.flatnonzero(np.isfinite(day[a][:, 0]) & np.isfinite(day[b][:, 0])) + first
            n = [int(at[k][2][np.isin(at[k][0], m)].sum()) for k in (a, b)]
            t = 60 * (np.round(at[a][1][0] / 60) - np.round(at[b][1][0] / 60)) - (at[a][1][0] - at[b][1][0])
            print(f"{a[5:]}-{b[5:]}: rows of the same minute begin {abs(t):.0f} s apart. Dolphins, pilot or killer whales marked on a in {n[0]}, on b in {n[1]} of {len(m)} minutes")


def outside(W):
    """sonar marks before the first trial on the days that vote, and what the hour after them costs"""
    for d, tags in DAYS.items():
        tags = tags + ((NO_VOTE[d],) if d in NO_VOTE else ())
        end = min((W[k]["first"] + np.flatnonzero(W[k]["trial"])[0] for k in tags if W[k]["trial"].any()), default=np.inf)
        marks = {k: np.flatnonzero(W[k]["mark"]) + W[k]["first"] for k in tags}
        said = ", ".join(f"{k[5:]} {len(v)} from {np.datetime64(int(v[0]), 'm').astype(str)[11:]} to {np.datetime64(int(v[-1]), 'm').astype(str)[11:]}" for k, v in ((k, v[v < end]) for k, v in marks.items()) if len(v))
        free = {k: {**w, "mark": w["mark"] & False} for k, w in W.items()}
        a, b = (minutes({k: x[k] for k in DAYS[d]}) for x in (clean(W, tags), clean(free, tags)))
        print(f"{d}, minutes with a sonar mark before the first trial: {said or 'none'}. Minutes that count with and without the hour after them:", ", ".join(f"{p[0][5:]}-{p[1][5:]} {a[p]} and {b[p]}" for p in a))


def gap(path, a, b, middle=False):
    """distance in all minutes in which both tags have a place, or in the middle one of them"""
    Z, P = np.load(path), {}
    for k in (a, b):
        i = (Z["Deploy"] == k) & np.isfinite(Z["Lat"]) & np.isfinite(Z["Lon"])
        P[k] = dict(zip(np.round(Z["datetime"][i] / 60).astype(int), np.radians(np.c_[Z["Lat"][i], Z["Lon"][i]])))
    q = np.array([np.r_[P[a][t], P[b][t]] for t in P[a] if t in P[b]])
    km = 6371 * np.hypot(q[:, 0] - q[:, 2], (q[:, 1] - q[:, 3]) * np.cos(q[:, 0]))
    return km[len(km) // 2] if middle else np.median(km)


def apart(path, a, b, day):
    """median distance in the minutes that count"""
    Z, P = np.load(path), {}
    for k in (a, b):
        i = Z["Deploy"] == k
        with np.errstate(invalid="ignore"):
            P[k] = dict(zip(np.round(Z["datetime"][i] / 60).astype(int), np.radians(np.c_[Z["Lat"][i], Z["Lon"][i]])))
    first = min(min(np.round(Z["datetime"][Z["Deploy"] == k] / 60).astype(int)) for k in day)
    m = np.flatnonzero(np.isfinite(day[a][:, 0]) & np.isfinite(day[b][:, 0])) + first
    q = np.array([np.r_[P[a][x], P[b][x]] for x in m])
    if not np.isfinite(q).all(1).any():
        return "no positions"
    km = 6371 * np.hypot(q[:, 0] - q[:, 2], (q[:, 1] - q[:, 3]) * np.cos(q[:, 0]))
    return "km {:.1f} ({:.1f} to {:.1f})".format(*np.nanquantile(km, (.5, 0, 1)))


def place(W):
    """whales of one year on different days, compared at the same hour of the day"""
    V, r = pool(W), []
    for a, b in combinations(V, 2):
        if a[:4] == b[:4] and a[:8] != b[:8] and not together(W, a, b):
            late = (W[b]["first"] - W[a]["first"]) % 1440
            x, y = max((shifted(V[a], V[b], late + d) for d in (-1440, 0)), key=lambda p: len(p[0]))
            if len(x) >= C.NEED:
                r.append(value(x, y))
    return f"{np.mean(r):+.3f} on {len(r)} pairs, standard deviation {np.std(r):.2f}"


def known(folder):
    import s06
    M = {}
    for k in sorted({k for pair in DOMINICA for k in pair}):
        d = s06.loadmat(f"{folder}/{k}prh10.mat", repair=("faults", "end"))
        n = len(d["p"]) // 10 * 10
        p, h, q = (np.ravel(d[c])[:n].astype(float).reshape(-1, 10) for c in ("p", "head", "pitch"))
        M[k] = p.mean(1), q.mean(1), np.exp(1j * h).mean(1), np.c_[(np.cos(q) * np.cos(h)).mean(1), (np.cos(q) * np.sin(h)).mean(1)]

    def table(k, off):
        p, q, h, _ = M[k]
        n, o = (len(p) - int(round(off))) // 60, int(round(off))
        f = lambda x: x[o:o + n * 60].reshape(n, 60)
        return vectors(f(q).mean(1), np.angle(f(h).mean(1)), f(p).min(1) > C.DEEP)

    both = []
    for (a, b), (late, published) in DOMINICA.items():
        r, n = C.score(*C.aligned(*(dict(depth=M[k][0], v=M[k][3], start=s) for k, s in ((a, 0), (b, late)))))
        x, y = shifted(table(a, max(late, 0)), table(b, max(-late, 0)), 0)
        print(f"{a} {b}: published {published:+.3f}, again {r:+.3f} on {n} minutes, from means of whole minutes {value(x, y):+.3f} on {len(x)}")
        both.append((value(x, y), value(*shifted(table(a, max(late, 0)), table(b, max(-late, 0) + 36), 0))))
    print("mean of the ten from whole minutes {:+.3f}, with the minutes of the second whale 36 s off {:+.3f}".format(*np.mean(both, 0)))


def compass(path):
    """legs of an hour or more between places where the whale was seen from the ship (Vis), and of an hour on the track of the table (Lat, Lon)"""
    Z, north = np.load(path), {}
    for k in sorted(set(Z["Deploy"])):
        i, line = Z["Deploy"] == k, []
        v = np.cos(Z["pitch_mean"][i]) * np.exp(1j * Z["head_mean"][i])
        for name, la, lo in (("seen", "Vis_lat", "Vis_lon"), ("track", "Lat", "Lon")):
            la, lo = np.radians(Z[la][i]), np.radians(Z[lo][i])
            ok = np.flatnonzero(np.isfinite(la) & np.isfinite(lo))
            if len(ok) < 180:
                continue
            z, a, legs = la + 1j * lo * np.cos(np.nanmean(la[ok])), ok[0], []
            for b in ok:
                if b - a >= 60:
                    legs.append((z[b] - z[a], np.nanmean(v[a:b])))
                    a = b
            d, m = np.array(legs).T
            fit = lambda m: (d * np.conj(m)).real.sum() / (abs(d) * abs(m)).sum()
            if name == "seen" and k[:4] in ("sw17", "sw19") and not k.startswith(BROKEN):
                north[k] = np.degrees(np.angle((d * np.conj(m) / abs(m)).sum()))
            line.append(f"{name} {fit(m):+.2f} (mirrored {fit(np.conj(m)):+.2f}) on {len(d)} legs")
            if name == "track":
                full = np.degrees(la) + 1j * np.degrees(lo) * np.cos(np.nanmean(la[ok]))
                bend = abs(np.diff(full, 2)) < .01 * abs(np.diff(full)[1:])
                line.append(f"track goes straight on in {np.mean(bend[np.isfinite(np.diff(full, 2))]):.0%} of its minutes")
        print(k, "; ".join(line) or "no places")
    v = np.array(list(north.values()))
    print("way between sightings less heading, degrees:", ", ".join(f"{k[5:]} {x:+.0f}" for k, x in north.items()), f"mean {v.mean():+.1f}, standard error {v.std(ddof=1) / len(v) ** .5:.1f}")


def twins(path):
    """two tags on one whale: how far their headings are apart, minute by minute"""
    Z = np.load(path)
    a, b = ({c: Z[c][Z["Deploy"] == k] for c in ("datetime", "head_mean", "pitch_mean", "depth_min", "Session")} for k in TWINS)
    at = np.searchsorted(b["datetime"], a["datetime"])
    assert (b["datetime"][at] == a["datetime"]).all()
    b = {c: v[at] for c, v in b.items()}
    off = np.angle(np.exp(1j * (a["head_mean"] - b["head_mean"])))
    deep, base = (a["depth_min"] > C.DEEP) & (b["depth_min"] > C.DEEP), b["Session"] == "Baseline"
    steep, hour = np.degrees(abs(b["pitch_mean"])), (b["datetime"] - b["datetime"][0]) / 3600
    x, y = (vectors(w["pitch_mean"], w["head_mean"], deep) for w in (a, b))

    def tell(name, m):
        d = np.degrees(off[m])
        print(f"   {name}: {m.sum()} minutes, a less b {np.degrees(np.angle(np.exp(1j * off[m]).mean())):+.1f} degrees on average, apart by {np.median(abs(d)):.1f} (median), {np.quantile(abs(d), .9):.1f} (90%)")

    print(*TWINS, f"least depth apart by {np.median(abs(a['depth_min'] - b['depth_min'])):.1f} m (median)")
    tell("all", deep | ~deep)
    tell("before any sonar of the ship", base)
    tell("deeper than 100 m", deep)
    for low, high in ((0, 30), (30, 60), (60, 90)):
        tell(f"pointing up or down by {low} to {high} degrees", (steep >= low) & (steep < high))
    for h in range(0, int(hour[-1]) + 1, 2):
        tell(f"hours {h} to {h + 2}", (hour >= h) & (hour < h + 2))
    tell("hour 10 to the first test signal of the ship", base & (hour >= 10))
    print(f"   our score, deeper than 100 m: {value(x[deep], y[deep]):+.3f} on {deep.sum()} minutes, before any sonar of the ship {value(x[deep & base], y[deep & base]):+.3f} on {(deep & base).sum()}")
    print(f"   the same with the clock of a moved by 30 to 180 minutes: {moved(x, y, 0):+.3f}")


def within(v):
    """without the mean course of each dive"""
    return C.centred(v)


def day_score(day, at=0, change=lambda v: v):
    r = [value(*p) for a, b in combinations(day, 2) if len((p := shifted(change(day[a]), change(day[b]), at))[0]) >= C.NEED]
    return np.mean(r) if r else np.nan


def score(path):
    W, rng = read(path), np.random.default_rng(1)
    D, pair, far = days(W), days(W, PAIR), days(W, FAR)
    F = chance(W, {**D, **pair}, rng, 10000)
    need, (null, _), less = limits(F), means(F[:, :3, 0]), means(F[:, :3, 1])[0]
    for d, day in (*D.items(), *pair.items(), *far.items()):
        print(d + ":", ", ".join(f"{a[5:]}-{b[5:]} {value(*shifted(day[a], day[b], 0)):+.3f}" for a, b in combinations(day, 2)), f"mean {day_score(day):+.3f}", "(together)" if d in PAIR else "(far apart, no vote)" if d in FAR else "")
    real, (control,) = [day_score(day) for day in D.values()], [day_score(day) for day in pair.values()]
    three, two = means(np.array(real))
    print(f"three days {three:+.3f}, needed for yes {need[0]:+.3f}, chance {null.mean():+.3f}, p {(1 + np.sum(null >= three)) / (1 + len(null)):.4f}")
    print(f"without {MAP} {two:+.3f}, needed {need[1]:+.3f}. For no both below {NO:+.2f} and the pair that dived together above {need[0]:+.3f}, it has {control:+.3f}")
    print("->", {1: "YES", -1: "NO", 0: "UNCLEAR"}[int(verdict(real, control, need))])
    if three < np.quantile(null, .05):
        print("   opposite ways: below 95% of chance")
    now = [np.mean([value(*shifted(day[a], day[b], 0)) - moved(day[a], day[b]) for a, b in combinations(day, 2)]) for day in D.values()]
    print(f"less the clock moved by 30 to 180 minutes: days {np.round(now, 3)}, mean {np.mean(now):+.3f}, needed {limit(less):+.3f} ->", "THE MOMENT COUNTS" if np.mean(now) > limit(less) else "NOT SHOWN", "(read only after a yes)")
    reach, m = limit(chance(W, far, rng, 10000)[:, :, 0].mean(1)), np.mean([day_score(day) for day in far.values()])
    print(f"three far days {m:+.3f}, needed {reach:+.3f} ->", "REACHES OVER 15 KM" if m > reach else "NOTHING SAID", "(read only after a yes)")
    for d in D:
        if d != MAP:
            m, n = np.mean([v for e, v in zip(D, real) if e != d]), without(F, d)
            print(f"without {d} {m:+.3f}, needed {n:+.3f}", "" if m > n else "-> a yes rests on this day", "(read only after a yes)")
    print("Without a vote")
    for m in (-5, -2, 2, 5):
        print(f"   clock wrong by {m:+d} minutes: {np.mean([day_score(day, m) for day in D.values()]):+.3f}")
    print(f"   without the mean course of each dive: {np.mean([day_score(day, 0, within) for day in D.values()]):+.3f}")
    print("   12 September with sw19_255d:", ", ".join(f"{a[5:]}-{b[5:]} {value(*shifted(day[a], day[b], 0)):+.3f}" for day in [clean(W, DAYS[MAP] + (NO_VOTE[MAP],))] for a, b in combinations(day, 2)))


if __name__ == "__main__":
    {"known": known, "compass": compass, "twins": twins, "size": size, "score": score}[sys.argv[1]](sys.argv[2])
