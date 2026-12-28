"""How well does a sperm whale's own record foretell when it goes hunting again, in a sea the forecast has never seen?

rest_clock.py clall.txt --count      rests, moments and dates; the ends of rests are not set beside the clock
rest_clock.py clall.txt --planted    the program on made-up rests of known regularity
rest_clock.py clall.txt --score      the planned score
Rules: plan.md. Prints totals only. Needs NumPy, pandas and SciPy.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SILENCE, CLICKS = 480, 300                 # s without a click that ends a hunt, and clicks that make one (T-1862)
FIRST, OLD, AHEAD = 8, 20, 5               # min: the first moment, where a rest counts as long, and how far ahead
KNOTS = (12, 16, 20, 30, 45, 60, 120)
MODEL = "clock and last hunt"


def sea(tag):
    """where a tag was put on. Gives the dates of each sea printed in experiments/descent-beat/dates.csv"""
    if tag.startswith("pm"):
        return "Kaikoura" if tag.startswith("pm13") else "Azores"
    year, day = int(tag[2:4]), int(tag[5:8])
    if year in (1, 2, 3):
        if tag[:8] in ("sw01_265", "sw03_247", "sw03_249", "sw03_253"):
            return "Mediterranean"
        return "Delaware" if year == 3 and 190 <= day <= 210 else "Gulf of Mexico"
    if tag != "sw16_134a" and (year in (14, 15) or year == 16 and day != 131 or year == 17 or year == 18 and day < 200):
        return "Dominica"
    if year in (5, 9, 10, 16) or tag[:8] in ("sw19_253", "sw19_259"):
        return "Norway"
    return "Azores"


def load(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA256, "another version of clall.txt"
    exposed = set((HERE / "exposed.txt").read_text().split())
    out = {}
    for tag, d in pd.read_csv(path, sep=" ").dropna().groupby("tag"):
        if tag not in exposed:
            s, k = np.unique(d["sss"].to_numpy(float), return_index=True)
            out[tag] = s, d["z"].to_numpy(float)[k]
    return out


def rests(data):
    """every silence between two hunts of a record: its length, what was known when it began, and the clicks inside that were no hunt"""
    rows, inside = [], []
    for tag, (s, z) in data.items():
        k = np.flatnonzero(np.diff(s) >= SILENCE)
        h = [(i, j) for i, j in zip(np.r_[0, k + 1], np.r_[k, len(s) - 1]) if j - i > CLICKS]
        before = []
        for n in range(1, len(h)):
            (a, b), (c, _) = h[n - 1], h[n]
            length = (s[c] - s[b]) / 60
            rows.append((sea(tag), f"{sea(tag)} {tag[:8]}", tag, n, length, z[a:b + 1].max() / 1000, z[b] / 1000, (s[b] - s[a]) / 60 if n > 1 else np.nan, np.mean(np.log(before)) if before else np.nan))
            inside.append((s[b + 1:c] - s[b]) / 60)
            before.append(length)
    return pd.DataFrame(rows, columns="sea date tag rest length deepest last hunt before".split()), inside


def moments(r, inside, first=FIRST):
    """every whole minute after the last click until the next hunt begins, if the whale has been silent for the last eight"""
    rows = []
    for k, (length, c) in enumerate(zip(r["length"].to_numpy(), inside)):
        e = np.arange(first, np.ceil(length))
        if len(c):
            last = np.r_[-np.inf, c][np.searchsorted(c, e, "right")]
            e = e[e - last >= SILENCE / 60]
        rows.append(np.column_stack([np.full(len(e), k), e]))
    m = np.concatenate(rows)
    d = r.loc[m[:, 0].astype(int)].reset_index(drop=True)
    d["e"], d["left"] = m[:, 1], d["length"].to_numpy() - m[:, 1]
    return d


def columns(d, model):
    e = np.log(d.e.to_numpy(float))
    X = [e] + [np.maximum(0, e - np.log(k)) for k in KNOTS]
    if model != "clock":
        X += [d.deepest, d["last"]]
    if model == "all, own earlier rests":
        X += [d.before, np.maximum(0, d.before - e), np.maximum(0, e - d.before)]
    return np.column_stack([np.asarray(x, float) for x in X])


def each_date(d):
    return 1 / d.groupby("date").date.transform("size").to_numpy(float)


def fit(X, y, w, ridge=1.0):
    """logistic forecast, every date alike, slopes pulled towards 0 on standardised columns (as in T-2893)"""
    m = np.average(X, axis=0, weights=w)
    sd = np.sqrt(np.average((X - m) ** 2, axis=0, weights=w))
    sd = np.where(sd > 1e-6, sd, 1.)
    A = np.column_stack([np.ones(len(X)), (X - m) / sd])
    b, P = np.zeros(A.shape[1]), np.diag([0.] + [ridge] * X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-(A @ b).clip(-30, 30)))
        step = np.linalg.solve((A * (w * p * (1 - p))[:, None]).T @ A + P, A.T @ (w * (y - p)) - P @ b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return lambda Q: 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Q)), (Q - m) / sd]) @ b).clip(-30, 30)))


def unseen(d, y, model, by="sea"):
    """forecast for every sea from the others, and the constant of the others"""
    p, q, X, g = np.zeros(len(d)), np.zeros(len(d)), columns(d, model), d[by].to_numpy()
    for s in np.unique(g):
        a = g != s
        w = each_date(d[a])
        p[~a], q[~a] = fit(X[a], y[a], w)(X[~a]), np.average(y[a], weights=w)
    return p, q


def gain(d, y, p, q):
    """share of the squared error of q that p takes off, every date alike. 95% range from leaving out one date at a time, with Student's t (T-2775)"""
    g = pd.DataFrame({"date": d.date.to_numpy(), "own": (p - y) ** 2, "ref": (q - y) ** 2}).groupby("date").mean().to_numpy()
    out, n = 1 - g[:, 0].sum() / g[:, 1].sum(), len(g)
    if n < 3:
        return out, np.nan, np.nan
    one = 1 - (g[:, 0].sum() - g[:, 0]) / (g[:, 1].sum() - g[:, 1])
    h = student.ppf(.975, n - 1) * np.sqrt((n - 1) / n * ((one - one.mean()) ** 2).sum())
    return out, out - h, out + h


def say(label, d, y, p, q):
    v = gain(d, y, p, q)
    print(f"{label}: {len(d)} moments, {d.groupby(['tag', 'rest']).ngroups} rests, {d.date.nunique()} dates, happened in {np.average(y, weights=each_date(d)):.1%} | "
          f"error taken off {v[0]:+.1%} (95% {v[1]:+.1%} to {v[2]:+.1%})", flush=True)
    return v


def verdicts(d, ahead=AHEAD):
    out = []
    for m in (d, d[d.e >= OLD].reset_index(drop=True)):
        y = (m.left <= ahead).to_numpy(float)
        out.append((m, y, *unseen(m, y, MODEL)))
    return out


def score(d):
    end = lambda x, m=AHEAD: (x.left <= m).to_numpy(float)
    print("PLANNED. Forecast for every sea from the others, squared error against the constant of the others")
    (d, y, p, q), (m, yy, r, c) = verdicts(d)
    one = say("1. all moments", d, y, p, q)
    each = {s: gain(d[d.sea == s], y[d.sea == s], p[d.sea == s], q[d.sea == s])[0] for s in sorted(d.sea.unique())}
    up = sum(v > 0 for v in each.values())
    print(f"   better than the constant in {up} of {len(each)} seas. VERDICT 1: " + ("travels" if one[1] > 0 and up >= 6 else "does not travel" if one[2] < 0 else "undecided"))
    two = say(f"2. {OLD} minutes or more after the last click", m, yy, r, c)
    print("   VERDICT 2: " + ("useful" if two[1] > .1 else "hardly" if two[2] < .1 else "undecided"))
    print("\nBESIDE, no vote")
    for s in sorted(d.sea.unique()):
        k, h = (d.sea == s).to_numpy(), (m.sea == s).to_numpy()
        own = lambda x, v, f: gain(x, v, f, np.full(len(x), np.average(v, weights=each_date(x))))[0]
        print(f"   {s:15s} all moments {each[s]:+.0%}, against its own best constant {own(d[k], y[k], p[k]):+.0%}, {d[k].date.nunique()} dates"
              + (f" | from {OLD} min {gain(m[h], yy[h], r[h], c[h])[0]:+.0%}, {own(m[h], yy[h], r[h]):+.0%}, {m[h].date.nunique()} dates" if h.any() else ""))
    for name, x in (("all moments", d), (f"from {OLD} min", m)):
        clock, c0 = unseen(x, end(x), "clock")
        say(f"clock alone, {name}", x, end(x), clock, c0)
        say(f"depth of the last hunt on top of the clock, {name}", x, end(x), unseen(x, end(x), MODEL)[0], clock)
        k = x[x.before.notna()].reset_index(drop=True)
        say(f"whales with an earlier rest, {name}: its length on top of clock and depth", k, end(k), unseen(k, end(k), "all, own earlier rests")[0], unseen(k, end(k), MODEL)[0])
        for ahead in (2, 10):
            say(f"begins within {ahead} min, {name}", x, end(x, ahead), *unseen(x, end(x, ahead), MODEL))
        say(f"one forecast for all seas, tested on dates left out, {name}", x, end(x), *unseen(x, end(x), MODEL, "date"))
    print("\nCHANCE THAT THE NEXT HUNT BEGINS WITHIN 5 MIN, every date alike")
    e = pd.cut(d.e, [7, 9, 11, 13, 15, 19, 24, 29, 39, 59, 9999], labels="8-9 10-11 12-13 14-15 16-19 20-24 25-29 30-39 40-59 60+".split())
    print(d.assign(minute=e, y=y).groupby(["minute", "date"], observed=True).y.mean().groupby("minute", observed=True).agg(["mean", "size"]).round(2).rename(columns={"mean": "chance", "size": "dates"}).T.to_string())


def one_world(job):
    """every rest gets a made-up length: scattered around a common one by a given spread, or ending at any minute alike. The depths stay, so they say nothing"""
    r, inside, spread, seed, times = job
    rng, out = np.random.default_rng(seed), []
    for _ in range(times):
        x = FIRST + (rng.exponential(15, len(r)) if spread is None else 12 * np.exp(rng.normal(0, spread, len(r))))
        for m, y, p, q in verdicts(moments(r.assign(length=x), [np.empty(0)] * len(r))):
            out.append(gain(m, y, p, q))
    return np.array(out).reshape(-1, 2, 3)


def planted(r, inside, times=48, parts=6):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(parts) as pool:
        for spread in (None, 1.5, 1., .7, .5, .3):
            v = np.concatenate(list(pool.map(one_world, [(r, inside, spread, [7, i], times // parts) for i in range(parts)])))
            print(f"{'begins at any minute alike' if spread is None else f'lengths beyond 8 min spread by a factor of {np.exp(spread):.2f}'}: "
                  + " | ".join(f"{n} {v[:, k, 0].mean():+.1%}, range above 0 in {np.mean(v[:, k, 1] > 0):.0%}, above 10% in {np.mean(v[:, k, 1] > .1):.0%}, below 10% in {np.mean(v[:, k, 2] < .1):.0%}"
                               for k, n in enumerate(("all moments", f"from {OLD} min"))) + f" of {len(v)} worlds", flush=True)


def main():
    r, inside = rests(load(sys.argv[1]))
    d = moments(r, inside)
    if "--count" in sys.argv:
        t = d.assign(old=d.e >= OLD).groupby("sea").agg(tags=("tag", "nunique"), dates=("date", "nunique"), rests=("e", "size"), moments=("e", "size"), old=("old", "sum"))
        t["rests"] = d.drop_duplicates(["tag", "rest"]).groupby("sea").size()
        o = d[d.e >= OLD]
        t["old rests"], t["old dates"] = o.drop_duplicates(["tag", "rest"]).groupby("sea").size(), o.groupby("sea").date.nunique()
        print(t.fillna(0).astype(int).to_string())
        print(f"{d.drop_duplicates(['tag', 'rest']).shape[0]} rests of {d.tag.nunique()} tags on {d.date.nunique()} dates, {len(d)} moments; with {OLD} minutes or more: {o.drop_duplicates(['tag', 'rest']).shape[0]} rests of {o.tag.nunique()} tags on {o.date.nunique()} dates")
        print(f"rests with clicks inside that made no hunt: {sum(len(c) > 0 for c in inside)}")
    if "--planted" in sys.argv:
        planted(r, inside)
    if "--score" in sys.argv:
        score(d)


if __name__ == "__main__":
    main()
