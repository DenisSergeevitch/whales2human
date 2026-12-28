"""Does a whale take up the click pace of the whale behind it, or of the whale ahead? See plan.md.

    python3 lead.py design                 counts and power on the test tables, with random front labels only
    python3 lead.py labels                 how often the front label is right, no pace is used
    python3 lead.py score development      the tables the rule was made on
    python3 lead.py score test             the planned score, once
    python3 lead.py measure OUT PACE.csv[,...] WORK [WORK ...]    the two tables from the clicks, WORK as in ../adeon/far.py

whales-*.csv.gz   one row per whale of the pace tables: where and when, bearing, and its drift over its error (cut at 3)
series-*.csv.gz   its click interval in each 30 s: median of the steady intervals, and how many there were"""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SETS = {"development": ("adeon-2018-2020", "northeast-2022"),
        "test": ("escarpment-2017", "adeon-other", "northeast-2023", "northeast-2024", "gulf")}
BIN, LEAST = 30, 5                   # s, and steady intervals in it
BANDS = {"1 to 3 min": range(2, 7), "4 to 6 min": range(8, 13)}                # lags in bins. The first decides
APART, TOGETHER = 12.0, 120.0        # degrees, s: as in pace.py
NEAR, RIDGE = 1.5, 0.5               # h: whales that show the course, and a pull to none
COURSE, AHEAD = 1.0, 0.5             # least strength of the course, and least difference of the cosines
CUT, USUAL = 0.7, 180.0              # log pace, h
WRONG = 0.15                         # share of wrong labels assumed in the design run
REPS = 4000


def turn(x):
    return (x + 180) % 360 - 180


def load(name):
    r = list(csv.DictReader(gzip.open(HERE / f"whales-{name}.csv.gz", "rt")))
    d = {k: np.array([x[k] for x in r]) for k in ("recording", "station_day")}
    d |= {k: np.array([float(x[k]) for x in r]) for k in ("hour", "whale", "start", "end", "bearing", "drift", "pace")}
    d["site"] = np.array([a.split(".")[0] + b[:-8] for a, b in zip(d["recording"], d["station_day"])])
    y, usual = np.log(d["pace"]), np.zeros(len(r))
    for s in np.unique(d["site"]):
        m = np.flatnonzero(d["site"] == s)
        n = abs(d["hour"][m][:, None] - d["hour"][m]) < USUAL
        usual[m] = n @ y[m] / n.sum(1)
    row = {(a, int(b)): n for n, (a, b) in enumerate(zip(d["recording"], d["whale"]))}
    x = np.full((len(r), 60), np.nan)
    for s in csv.DictReader(gzip.open(HERE / f"series-{name}.csv.gz", "rt")):
        if int(s["n"]) >= LEAST and int(s["bin"]) < 60:
            x[row[s["recording"], int(s["whale"])], int(s["bin"])] = np.log(float(s["interval"]))
    x = np.clip(x - usual[:, None], -CUT, CUT)
    two = np.stack([x[:, :-1], x[:, 1:]])                                      # means of two neighbouring bins, one is enough
    n = np.isfinite(two).sum(0)
    d["z"] = np.where(n, np.nansum(two, 0) / np.maximum(n, 1), np.nan)
    return d


def pairs(d):
    """Whales i and j of one recording, and how far j is ahead of i along the common course: 0 if that is not known"""
    a = np.radians(d["bearing"])
    q, out = np.c_[-np.sin(a), np.cos(a)], []                                  # a whale on bearing a with velocity u drifts by u @ q / range
    for s in np.unique(d["site"]):
        S = np.flatnonzero(d["site"] == s)
        for r in np.unique(d["recording"][S]):
            here = S[d["recording"][S] == r]
            m = S[abs(d["hour"][S] - d["hour"][here[0]]) <= NEAR]
            u = np.linalg.solve(np.eye(2) * RIDGE + q[m].T @ q[m], q[m].T @ d["drift"][m])
            c = (np.cos(a[here]) * u[0] + np.sin(a[here]) * u[1]) / max(np.hypot(*u), 1e-9)
            for x, i in enumerate(here):
                for y, j in enumerate(here[:x]):
                    if min(d["end"][i], d["end"][j]) - max(d["start"][i], d["start"][j]) >= TOGETHER and abs(turn(d["bearing"][i] - d["bearing"][j])) >= APART:
                        out.append((i, j, c[y] - c[x] if np.hypot(*u) > COURSE else 0))
    out = np.array(out)
    return out[:, :2].astype(int), out[:, 2]


def terms(z, p, s, lags, share=0.0, true=None):
    """Rear's next times front's last, less front's next times rear's last. s = 1: j is ahead of i. The four values of a line stand at the same
    two moments, so a state that both share, however it changes, drops out. share: the whale ahead (by the label true) takes over so much"""
    A, B, n, m, k = z[p[:, 0]], z[p[:, 1]], 0, 0, 0
    for g in lags:
        a0, a1, b0, b1 = A[:, :-g], A[:, g:], B[:, :-g], B[:, g:]
        if share:
            f = (true > 0)[:, None]
            a1, b1 = np.where(f, a1, (1 - share) * a1 + share * b0), np.where(f, (1 - share) * b1 + share * a0, b1)
        ok = np.isfinite(a0 + a1 + b0 + b1)
        n = n + s * np.where(ok, a1 * b0 - b1 * a0, 0).sum(1)
        m = m + np.where(ok, (a0 ** 2 + a1 ** 2 + b0 ** 2 + b1 ** 2) / 4, 0).sum(1)
        k = k + ok.sum(1)
    use = k >= 2
    return (n / np.maximum(k, 1))[use], (m / np.maximum(k, 1))[use], use


def judge(n, m, day, reps=REPS):
    """Index, 95% interval by drawing days, p by turning the course of whole days round, and every day alike"""
    g = np.unique(day, return_inverse=True)[1]
    n, m, k = np.bincount(g, n), np.bincount(g, m), np.bincount(g)
    r = np.random.default_rng(0)
    b = r.integers(len(n), size=(reps, len(n)))
    turned = r.choice([-1.0, 1.0], (reps, len(n)))
    ok = m > 0
    return n.sum() / m.sum(), np.percentile(n[b].sum(1) / m[b].sum(1), [2.5, 97.5]), (abs(turned @ n) >= abs(n.sum()) - 1e-12).mean(), (n[ok] / m[ok]).mean(), len(k)


def say(label, v, count):
    print(f"  {label:44s} {v[0]:+.3f} ({v[1][0]:+.3f} to {v[1][1]:+.3f}), p {v[2]:.3f}, every day alike {v[3]:+.3f}. {count} pairs, {v[4]} days")


def score(names):
    D = [(n, d, *pairs(d)) for n in names for d in [load(n)]]
    for band, lags in BANDS.items():
        print(band)
        for label, lo, hi in (("front and rear", AHEAD, 9), ("  far ahead, difference above 1", 1, 9), ("  beside, difference below 0.3, says little", 1e-9, 0.3)):
            R = []
            for name, d, p, ahead in D:
                k = (abs(ahead) > lo) & (abs(ahead) <= hi)
                n, m, use = terms(d["z"], p[k], np.sign(ahead[k]), lags)
                R.append((n, m, d["station_day"][p[k][:, 0]][use]))
            say(label, judge(*map(np.concatenate, zip(*R))), sum(len(r[0]) for r in R))
            if lo == AHEAD:
                for (name, *_), r in zip(D, R):
                    if len(set(r[2])) > 4:
                        say(f"    {name}", judge(*r), len(r[0]))
                n, m, day = map(np.concatenate, zip(*R))
                top = max(set(day), key=lambda x: m[day == x].sum())
                say(f"    without {top}, {m[day == top].sum() / m.sum():.0%} of the weight", judge(n[day != top], m[day != top], day[day != top]), (day != top).sum())


def design():
    D, rng = [(n, d, *pairs(d)) for n in SETS["test"] for d in [load(n)]], np.random.default_rng(5)
    for name, d, p, ahead in D:
        k = abs(ahead) > AHEAD
        c = [terms(d["z"], p[k], np.ones(k.sum()), lags)[2] for lags in BANDS.values()]
        print(f"{name:18s} {len(p)} pairs, {k.sum()} with a front, " + ", ".join(f"{x.sum()} on {len(set(d['station_day'][p[k][x][:, 0]]))} days at {b}" for b, x in zip(BANDS, c)))
    print(f"random front labels, {WRONG:.0%} of them wrong, 200 worlds. Share the whale ahead takes over: mean index, sd, front seen to follow, rear seen to follow")
    for band, lags in BANDS.items():
        for share in (0, .05, .1, .15, .2, .3):
            got = []
            for _ in range(200):
                R = []
                for name, d, p, ahead in D:
                    q = p[abs(ahead) > AHEAD]
                    s = rng.choice([-1.0, 1.0], len(q))
                    n, m, use = terms(d["z"], q, s * np.where(rng.random(len(q)) < WRONG, -1, 1), lags, share, s)
                    R.append((n, m, d["station_day"][q[:, 0]][use]))
                v = judge(*map(np.concatenate, zip(*R)), 1000)
                got.append((v[0], v[1][1] < 0, v[1][0] > 0))
            got = np.array(got)
            print(f"  {band}  {share:.2f}: {got[:, 0].mean():+.3f}, {got[:, 0].std():.3f}, {got[:, 1].mean():.1%}, {got[:, 2].mean():.1%}")


def labels():
    """How sure is the label? The course from two random halves of the whales near in time, the pair itself left out. No pace is used"""
    rng = np.random.default_rng(0)
    for name in [n for s in SETS.values() for n in s]:
        d = load(name)
        a = np.radians(d["bearing"])
        q, same = np.c_[-np.sin(a), np.cos(a)], []
        for (i, j), ahead in zip(*pairs(d)):
            m = rng.permutation(np.flatnonzero((d["site"] == d["site"][i]) & (abs(d["hour"] - d["hour"][i]) <= NEAR)))
            m = m[(m != i) & (m != j)]
            if abs(ahead) > AHEAD and len(m) >= 4:
                u = [np.linalg.solve(np.eye(2) * RIDGE + q[k].T @ q[k], q[k].T @ d["drift"][k]) for k in np.array_split(m, 2)]
                x = [(np.cos(a[j]) - np.cos(a[i])) * v[0] + (np.sin(a[j]) - np.sin(a[i])) * v[1] for v in u]
                same.append(x[0] * x[1] > 0)
        s = np.mean(same)
        print(f"{name:18s} {len(same)} pairs with four other whales near, halves agree {s:.0%}, so one half is right in about {(1 + np.sqrt(max(2 * s - 1, 0))) / 2:.0%}")


def measure(out, tables, works):
    """Reads the clicks of scan.py. Needs the programs of ../adeon"""
    import pickle

    sys.path.insert(0, str(HERE.parent / "adeon"))
    import far
    import lander
    import pace
    rows = {}
    for t in tables.split(","):
        for r in csv.DictReader(open(t)):
            rows.setdefault(r["recording"], []).append(r)
    with gzip.open(HERE / f"whales-{out}.csv.gz", "wt") as f, gzip.open(HERE / f"series-{out}.csv.gz", "wt") as g:
        f.write("recording,station_day,hour,whale,start,end,bearing,drift,pace\n")
        g.write("recording,whale,bin,interval,n\n")
        for w in map(Path, works):
            p = pickle.load(open(w / "far.pkl", "rb"))
            for (name, _), whales in p["found"][0].items():
                if name not in rows:
                    continue
                with np.load(w / "clicks" / f"{name}.npz") as z:
                    c = z["d"]
                c, u = lander.directions(c, p["cal"], 11.8)
                c, u = c[c[:, 8] < pace.KHZ], u[c[:, 8] < pace.KHZ]
                az = lander.azel(u, p["cal"]["up"])[0]
                for r in rows.pop(name):
                    x = whales[int(r["whale"])]
                    assert abs(x[:, 1].mean() - float(r["bearing"])) < 0.06, (name, r["whale"])
                    f.write(",".join((name, r["station_day"], r["hour"], r["whale"], r["start"], r["end"], r["bearing"], f"{far.drift(x)[0]:.3f}", r["pace"])) + "\n")
                    i, when = pace.pace(pace.clicks(c, u, az, x)[0])
                    b = ((when - i / 2) // BIN).astype(int)
                    for k in np.unique(b):
                        g.write(f"{name},{r['whale']},{k},{np.median(i[b == k]):.4f},{(b == k).sum()}\n")
    print(out, "recordings not found:", len(rows))


if __name__ == "__main__":
    if sys.argv[1] == "measure":
        measure(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif sys.argv[1] in ("design", "labels"):
        globals()[sys.argv[1]]()
    else:
        score(SETS[sys.argv[2]])
