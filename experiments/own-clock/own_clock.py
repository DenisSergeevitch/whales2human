"""How early does a sperm whale's own record foretell the end of its hunt, in a sea the forecast has never seen? See plan.md.

python3 own_clock.py clall.txt --count      hunts and moments, no outcome
python3 own_clock.py clall.txt --planted    made-up hunts on the real records: false alarms and what the score means
python3 own_clock.py clall.txt --score      the planned score
python3 own_clock.py clall.txt --fit        after the score: writes forecast.json for chance.py, warm seas only
Python 3 with NumPy and pandas. exposed.txt lists the 32 tags on whales exposed to sonar, which are left out.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SILENCE, CLICKS, AHEAD = 480, 300, 10      # s of silence that ends a hunt, clicks in a hunt, minutes ahead
KNOTS = (10, 20, 30, 40, 50, 60)
MODEL = "clock and depth"


def sea(tag):
    """where a tag was put on. Gives the dates of each sea printed in experiments/descent-beat/dates.csv and the numbers of dates of T-1420"""
    year, day = int(tag[2:4]), int(tag[5:8])
    if tag.startswith("pm13"):
        return "Kaikoura"
    if tag.startswith("pm10"):
        return "Azores"
    if year <= 3:
        return "Mediterranean" if (year, day) in ((1, 265), (3, 247), (3, 249), (3, 253)) else "Delaware" if year == 3 and 195 < day < 210 else "Gulf of Mexico"
    if tag != "sw16_134a" and (year in (14, 15) or year == 16 and day != 131 or year == 17 or year == 18 and day < 200):
        return "Dominica"
    if year in (5, 9, 10, 16) or tag[:8] in ("sw19_253", "sw19_259"):
        return "Norway"
    return "Azores"


def load(path):
    out = set((HERE / "exposed.txt").read_text().split())
    d = pd.read_csv(path, sep=" ").dropna()          # the header has one name less than the rows: the first column is a row number
    d = d[~d.tag.isin(out)].drop_duplicates(["tag", "sss"]).sort_values(["tag", "sss"])
    return {t: q[["sss", "z"]].to_numpy().T for t, q in d.groupby("tag")}


def hunts(s):
    """first and last click of every stretch without a silence of 8 minutes, with more than 300 clicks"""
    k = np.flatnonzero(np.diff(s) > SILENCE)
    return [(i, j) for i, j in zip(np.r_[0, k + 1], np.r_[k, len(s) - 1]) if j - i > CLICKS]


def moments(data, first=1):
    """whole minutes of every hunt but the first and the last of a record, if a click fell in the 30 s before"""
    rows = []
    for tag, (s, z) in data.items():
        h = hunts(s)
        date, past = re.sub("[a-z]$", "", tag), []
        for n, (i, j) in enumerate(h[first:-1], first):
            a, b = s[i], s[j]
            for e in range(1, int((b - a) // 60) + 1):
                t = a + 60 * e
                k = np.searchsorted(s, t, "right") - 1
                if t - s[k] > 30:
                    continue
                at = lambda back: z[np.searchsorted(s, max(a, t - back), "right") - 1]
                rows.append((sea(tag), date, tag, n, e, z[k] / 1000, z[i:k + 1].max() / 1000, (at(60) - z[k]) / 1000, (at(120) - z[k]) / 1000, (at(180) - z[k]) / 1000,
                             np.mean(past) if past else np.nan, (b - t) / 60, (b - a) / 60))
            past.append((b - a) / 60)
    d = pd.DataFrame(rows, columns="sea date tag hunt e z deepest up1 up2 up3 before left length".split())
    d["deep"] = (d.e >= 10) & (d.z >= .8 * d.deepest) & (d.up2 < .05)
    return d


def columns(d, model):
    e = d.e.to_numpy(float)
    X = [e] + [np.maximum(0, e - k) for k in KNOTS]
    if model != "clock":
        X += [d.z, d.deepest, d.z / d.deepest.clip(lower=.05), d.up1, d.up3]
    if model == "all, own earlier hunts":
        X += [d.before, np.maximum(0, d.before - e), np.maximum(0, e - d.before)]
    return np.column_stack([np.asarray(x, float) for x in X])


def each_date(d):
    return 1 / d.groupby("date").date.transform("size").to_numpy(float)


def fit(X, y, w, ridge=1.0):
    """logistic forecast, every date alike, slopes pulled towards 0 on standardised columns"""
    m, sd = np.average(X, axis=0, weights=w), None
    sd = np.sqrt(np.average((X - m) ** 2, axis=0, weights=w)).clip(1e-9)
    A = np.column_stack([np.ones(len(X)), (X - m) / sd])
    b, P = np.zeros(A.shape[1]), np.diag([0.] + [ridge] * X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-(A @ b).clip(-30, 30)))
        step = np.linalg.solve((A * (w * p * (1 - p))[:, None]).T @ A + P, A.T @ (w * (y - p)) - P @ b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    fit.last = {"mean": m.tolist(), "sd": [v if v > 1e-6 else 1. for v in sd], "slopes": b.tolist()}
    return lambda Q: 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Q)), (Q - m) / sd]) @ b).clip(-30, 30)))


def unseen(d, y, model):
    """forecast for every sea from the others, and the constant of the others"""
    p, q, X = np.zeros(len(d)), np.zeros(len(d)), columns(d, model)
    for s in d.sea.unique():
        a, h = (d.sea != s).to_numpy(), (d.sea == s).to_numpy()
        w = each_date(d[a])
        p[h], q[h] = fit(X[a], y[a], w)(X[h]), np.average(y[a], weights=w)
    return p, q


def gain(d, y, p, q, rng=None, n=4000):
    """share of the squared error of the constant q that p takes off, every date alike, and its 95% range over whole dates drawn anew within each sea"""
    g = pd.DataFrame({"sea": d.sea.to_numpy(), "date": d.date.to_numpy(), "own": (p - y) ** 2, "ref": (q - y) ** 2}).groupby(["sea", "date"]).mean()
    out = 1 - g.own.mean() / g.ref.mean()
    if rng is None:
        return out
    own = ref = 0
    for _, k in g.groupby("sea"):
        i = rng.integers(len(k), size=(n, len(k)))
        own, ref = own + k.own.to_numpy()[i].sum(1), ref + k.ref.to_numpy()[i].sum(1)
    return out, *np.quantile(1 - own / ref, [.025, .975])


def say(label, d, y, p, q, rng):
    v = gain(d, y, p, q, rng)
    print(f"{label}: {len(d)} moments, {d.groupby(['tag', 'hunt']).ngroups} hunts, {d.date.nunique()} dates, happened in {np.average(y, weights=each_date(d)):.1%} | "
          f"error taken off {v[0]:+.1%} (95% {v[1]:+.1%} to {v[2]:+.1%})")
    return v


def score(d, rng):
    end = lambda x, m=AHEAD: (x.left <= m).to_numpy(float)
    d = d.reset_index(drop=True)
    print("PLANNED. Forecast for every sea from the six others, squared error against the constant of the six others")
    p, q = unseen(d, end(d), MODEL)
    one = say("1. all moments", d, end(d), p, q, rng)
    sea_gain = {s: gain(d[d.sea == s], end(d[d.sea == s]), p[d.sea == s], q[d.sea == s]) for s in sorted(d.sea.unique())}
    up = sum(v > 0 for v in sea_gain.values())
    print(f"   better than the constant in {up} of {len(sea_gain)} seas. VERDICT 1: " + ("travels" if one[1] > 0 and up >= 6 else "does not travel" if one[2] < 0 else "undecided"))
    m = d[d.deep]
    r, c = unseen(m, end(m), MODEL)
    two = say("2. still at the hunting depth", m, end(m), r, c, rng)
    print("   VERDICT 2: " + ("early" if two[1] > .1 else "hardly" if two[2] < .1 else "undecided"))

    print("\nBESIDE, no vote")
    for s in sorted(d.sea.unique()):
        k, h = d[d.sea == s], m[m.sea == s]
        own = lambda x, f: gain(x, end(x), f, np.full(len(x), np.average(end(x), weights=each_date(x))))
        print(f"   {s:15s} all moments {sea_gain[s]:+.0%}, at depth {gain(h, end(h), r[m.sea == s], c[m.sea == s]):+.0%} | against its own best constant {own(k, p[d.sea == s]):+.0%}, {own(h, r[m.sea == s]):+.0%}"
              f" | {k.date.nunique()} and {h.date.nunique()} dates")
    for name, x in (("all moments", d), ("still at the hunting depth", m)):
        clock, c = unseen(x, end(x), "clock")
        say(f"clock alone, {name}", x, end(x), clock, c, rng)
        say(f"depth and climb on top of the clock, {name}", x, end(x), unseen(x, end(x), MODEL)[0], clock, rng)
    x = m[m.before.notna()]
    say("at depth, whales with an earlier hunt: its length on top of clock and depth", x, end(x), unseen(x, end(x), "all, own earlier hunts")[0], unseen(x, end(x), MODEL)[0], rng)
    for ahead in (2, 5, 20):
        say(f"at depth, ends within {ahead} min", m, end(m, ahead), *unseen(m, end(m, ahead), MODEL), rng)
    say("at depth, one forecast for all seas, tested on dates left out", m, end(m), *unseen(m.assign(sea=m.date), end(m), MODEL), rng)

    print("\nAS AN ALARM: the first moment of a hunt at which the forecast for all moments reaches a level")
    for level in (.3, .5, .7):
        a = d[p >= level].drop_duplicates(["tag", "hunt"])
        print(f"   {level:.0%}: raised in {len(a)} of {d.groupby(['tag', 'hunt']).ngroups} hunts, the end came within 10 min after {np.mean(a.left <= 10):.0%}, median {a.left.median():.0f} min later (middle half {a.left.quantile(.25):.0f} to {a.left.quantile(.75):.0f}), "
              f"{np.mean(a.deep):.0%} of them still at the hunting depth")

    print("\nCHANCE THAT THE HUNT ENDS WITHIN 10 MIN, still at the hunting depth, every date alike")
    e = pd.cut(m.e, [9, 15, 20, 25, 30, 35, 40, 45, 50, 60, 999], labels="10-15 16-20 21-25 26-30 31-35 36-40 41-45 46-50 51-60 61+".split())
    print(m.assign(minute=e, y=end(m)).groupby(["minute", "date"], observed=True).y.mean().groupby("minute", observed=True).agg(["mean", "size"]).round(2).rename(columns={"mean": "chance", "size": "dates"}).T.to_string())


def one_world(job):
    """every hunt gets a made-up length: scattered around a common 40 minutes by a given spread, or ending at any minute alike. Depth stays that of the real hunt, so it says nothing"""
    d, spread, seed, times = job
    rng, h, v = np.random.default_rng(seed), d.groupby(["tag", "hunt"], sort=False), []
    k, n = h.ngroup().to_numpy(), h.ngroups
    for _ in range(times):
        length = 10 + rng.exponential(30, n) if spread is None else 40 * np.exp(rng.normal(0, spread, n))
        m = d.assign(left=length[k] - d.e.to_numpy())
        m = m[(m.left >= 0) & (m.e >= 10)]
        y = (m.left <= AHEAD).to_numpy(float)
        v.append(gain(m, y, *unseen(m, y, MODEL), rng, 400))
    return v


def planted(d, times=48, parts=6):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(parts) as pool:
        for spread in (None, .8, .5, .3, .2):
            v = np.array(sum(pool.map(one_world, [(d, spread, [7, i], times // parts) for i in range(parts)]), []))
            print(f"  {'ends at any minute alike' if spread is None else f'lengths spread by a factor of {np.exp(spread):.2f}'}: error taken off {v[:, 0].mean():+.1%}, "
                  f"95% range above 0 in {np.mean(v[:, 1] > 0):.0%}, below 10% in {np.mean(v[:, 2] < .1):.0%} of {len(v)} worlds", flush=True)


if __name__ == "__main__":
    data, rng = load(sys.argv[1]), np.random.default_rng(20261225)
    d = moments(data)
    if "--count" in sys.argv:
        g = d.groupby("sea")
        print(pd.DataFrame({"tags": g.tag.nunique(), "dates": g.date.nunique(), "hunts": d.drop_duplicates(["tag", "hunt"]).groupby("sea").size(), "moments": g.size(),
                            "deep stage": g.deep.sum(), "with an earlier hunt": g.before.count()}).to_string())
        print(len(data), "tags in the table without the exposed ones,", d.tag.nunique(), "with a hunt that is neither first nor last")
    if "--planted" in sys.argv:
        planted(d)
    if "--score" in sys.argv:
        score(d, rng)
    if "--fit" in sys.argv:
        import json
        w, out = d[d.sea != "Norway"].reset_index(drop=True), {}
        for name, k in ((MODEL, w), ("all, own earlier hunts", w[w.before.notna()].reset_index(drop=True))):
            for ahead in (5, 10, 20):
                fit(columns(k, name), (k.left <= ahead).to_numpy(float), each_date(k))
                out[f"{name}, {ahead} min"] = {q: [float(f"{x:.6g}") for x in v] for q, v in fit.last.items()}
        (HERE / "forecast.json").write_text(json.dumps(out, indent=1) + "\n")
