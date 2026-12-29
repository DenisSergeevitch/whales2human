"""What becomes of the quiet years 2014 and 2018 off Hawaii Island when the empty weeks are left out? See plan.md.

  python3 years.py bars TABLES     which hours stand behind Figure 9 of Ziegenhorn and others 2023, by the height of its bars
  python3 years.py made TABLES     made-up tables without any quiet year: do the empty weeks make one, and does leaving them out mend it?
  python3 years.py score TABLES    the plan's second question
  python3 years.py again TABLES    the same with the counts of the five columns that slipped at their right hours. Not planned

figure9.csv holds the height of the bars in pixels, summed over the eight panels of the figure."""

import sys
import numpy as np
import pandas as pd
from hawaii import DAY, DEPLOYMENTS, HERE, KINDS, mend, stretches, table

YEARS = [y for y in range(2009, 2020) if y != 2012]
NAMED = [(k, y) for k in ("Gm", "Sb", "Md", "Zc") for y in (2014, 2018)] + [("Tt_Pe", 2018), ("St", 2014)]  # quieter than 2016 by the paper
DRAWS = 400


def hours(folder, out_of_place=False):
    """hours of the deployments that the paper lists. bad is the year of the empty stretch that an hour lies in, or 0. The 262 hours of recorder 16 from 23 March 2014 18:00 on, when the archive calls it
    unusable, are left out from the start unless out_of_place is set: the bar of 2014 in Figure 9 says that the paper left them out too"""
    d = table(folder, "Hawaii")
    d["local"] = d.t - pd.Timedelta("10h")
    use = np.zeros(len(d), bool)
    d["bad"] = 0
    for r in DEPLOYMENTS[(DEPLOYMENTS.site == "Hawaii") & (DEPLOYMENTS.in_2023 == "yes")].itertuples():
        use |= ((d.t >= r.first) & (d.t < r.last + DAY)).to_numpy()
    s = stretches(folder)
    s = s[s.counts & (s.site == "Hawaii") & (s.number != 16)]  # recorder 16 has its own rule, below
    for r in s.itertuples():
        d.loc[(d.t >= r.first) & (d.t < r.last + DAY), "bad"] = r.first.year
    if not out_of_place:
        use &= ~(
            (d.duplicated("t", keep="last") & (d.t >= "2014-03-25") & (d.t < "2014-04-04")) | ((d.t >= "2014-03-23 18:00") & (d.t < "2014-03-25"))
        ).to_numpy()  # the first of two rows for an hour is that of recorder 16
    d["year"] = d.local.dt.year
    return d[use & d.year.isin(YEARS).to_numpy()].reset_index(drop=True)


def cells(d, marks):
    """hours and marked hours for each week and hour of the day, and the columns of the model: a value for each year, two waves for the hour and two for the day of the year"""
    w = ((d.local - pd.Timestamp("2009-01-01")).dt.days // 7).to_numpy()
    key = pd.DataFrame({"year": d.year, "week": w, "hour": d.local.dt.hour})
    g = key.assign(n=1, day=d.local.dt.dayofyear, **marks).groupby(["year", "week", "hour"]).agg({"n": "sum", "day": "mean", **{k: "sum" for k in marks}}).reset_index()
    a, b = 2 * np.pi * g.hour.to_numpy() / 24, 2 * np.pi * g.day.to_numpy() / 365.25
    return g, np.column_stack([(g.year == y).to_numpy(float) for y in YEARS] + [f(m * v) for v in (a, b) for m in (1, 2) for f in (np.cos, np.sin)])


def fit(X, n, k, start=None):
    b = np.r_[np.full(len(YEARS), np.log((k.sum() + 0.5) / (n.sum() - k.sum() + 0.5))), np.zeros(8)] if start is None else start.copy()
    R = np.diag([1e-3] * len(b))  # a hair of a penalty, for years without a single mark
    for _ in range(30):
        p = 1 / (1 + np.exp(-(X @ b)))
        W = n * p * (1 - p)
        s = np.linalg.solve(X.T @ (X * W[:, None]) + R, X.T @ (k - n * p) - R @ b)
        b += np.clip(s, -2, 2)
        if abs(s).max() < 1e-5:
            break
    return b


def share(b):
    """mean share of hours over all hours of a day and days of a year"""
    a, d = np.meshgrid(2 * np.pi * np.arange(24) / 24, 2 * np.pi * np.arange(0, 365, 7) / 365.25)
    w = np.column_stack([f(m * v.ravel()) for v in (a, d) for m in (1, 2) for f in (np.cos, np.sin)]) @ b[len(YEARS) :]
    return {y: float((1 / (1 + np.exp(-(w + b[i])))).mean()) for i, y in enumerate(YEARS)}


CUTS = {"as it stands": (), "without the empty weeks of that year": "target", "without those of 2016": (2016,), "without any": (2014, 2015, 2016, 2018)}


def paired(d, marks, kinds, rng, draws=DRAWS):
    """for each cut of the table the fit of each kind, and draws of weeks within years that are the same for all cuts"""
    out, w = (
        {},
        d.assign(week=(d.local - pd.Timestamp("2009-01-01")).dt.days // 7)[["year", "week"]].drop_duplicates().sort_values(["year", "week"]).reset_index(drop=True),
    )  # a week over New Year is two
    W = np.zeros((draws, len(w)))
    for _, g in w.groupby("year"):
        W[:, g.index] = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), draws)
    at = {(y, k): i for i, (y, k) in enumerate(zip(w.year, w.week))}
    for bad in ((), (2014,), (2016,), (2018,), (2014, 2015, 2016, 2018)):
        keep = ~d.bad.isin(bad).to_numpy()
        g, X = cells(d[keep], {k: marks[k][keep] for k in kinds})
        n = g.n.to_numpy(float)
        w = W[:, [at[x] for x in zip(g.year, g.week)]]
        for k in kinds:
            c = g[k].to_numpy(float)
            b = fit(X, n, c)
            out[k, bad] = b, np.array([fit(X, n * v, c * v, b) for v in w])
    return out


def pick(out, kind, year, cut):
    b, B = out[kind, (year,) if CUTS[cut] == "target" else CUTS[cut]]
    i, j = YEARS.index(year), YEARS.index(2016)
    return b[i] - b[j], B[:, i] - B[:, j]


def bars(folder):
    d = hours(folder)
    f = pd.read_csv(HERE / "figure9.csv").set_index("year").bar
    f = f[f > 0]
    count = lambda x: x.groupby("year").size()
    every, a, b = count(hours(folder, True)), count(d), count(d[d.bad == 0])
    same = [y for y in YEARS if every[y] == b[y]]
    s = f[same].sum() / a[same].sum()
    print("scale from the years in which all three are the same:", same, f"{s:.4f} pixels an hour")
    print(
        pd.DataFrame(
            {
                "bar": f,
                "hours in the table": every,
                "bar over them": (f / s / every).round(2),
                "less recorder 16 out of its place": a,
                "bar over this": (f / s / a).round(2),
                "and less the empty weeks": b,
                "bar over that": (f / s / b).round(2),
            }
        ).to_string()
    )


def made(folder, tables=60):
    d = hours(folder)
    rng = np.random.default_rng(1)
    wrong, mended = [], []
    for _ in range(tables):
        t = np.exp(rng.normal(0, 0.5, int(((d.local - d.local.min()).dt.days // 3).max()) + 1))[((d.local - d.local.min()).dt.days // 3).to_numpy()]  # busy and quiet spells of three days
        p = np.clip(0.06 * (1 + 0.4 * np.cos(2 * np.pi * d.local.dt.hour.to_numpy() / 24)) * (1 + 0.3 * np.cos(2 * np.pi * d.local.dt.dayofyear.to_numpy() / 365.25)) * t / 1.13, 0, 0.9)
        m = {"x": (rng.random(len(d)) < p) & (d.bad == 0).to_numpy()}
        o = paired(d, m, ["x"], rng, 200)
        for y in (2014, 2018):
            for cut, v in (("as it stands", wrong), ("without any", mended)):
                D, B = pick(o, "x", y, cut)
                lo, hi = np.percentile(B, [2.5, 97.5])
                v.append((D, hi < 0, lo > 0))
    for n, v in (("as it stands", wrong), ("without the empty weeks", mended)):
        v = np.array(v, float)
        print(
            f"{tables} made-up tables with all years alike, {n}: D of 2014 and 2018 is {v[:, 0].mean():+.2f} on average, called quieter than 2016 in {v[:, 1].mean():.0%} of the {len(v)}, busier in {v[:, 2].mean():.0%}"
        )


def score(folder, right=False):
    d = mend(hours(folder)) if right else hours(folder)
    marks = {k: (d[f"{k}_counts"] > 0).to_numpy() for k in KINDS}
    rng = np.random.default_rng(20261228)
    o = paired(d, marks, list(KINDS), rng)
    tally = {}
    print(len(d), "hours of", len(YEARS), "years, left out:", d.bad[d.bad > 0].value_counts().sort_index().to_dict())
    print("D: 2014 or 2018 less 2016, on the scale of log odds, with 95% from", DRAWS, "draws of weeks. The kinds and years that the paper calls quiet first")
    for k, y in NAMED + [(k, y) for k in KINDS for y in (2014, 2018) if (k, y) not in NAMED]:
        r = []
        for cut in CUTS:
            D, B = pick(o, k, y, cut)
            lo, hi = np.percentile(B, [2.5, 97.5])
            r.append(f"{cut} {D:+.2f} ({lo:+.2f} to {hi:+.2f})")
            now = "stands" if hi < 0 else "turned round" if lo > 0 else "inconclusive"
            if (k, y) in NAMED:
                tally.setdefault(cut, []).append(now)
        D0, B0 = pick(o, k, y, "as it stands")
        D1, B1 = pick(o, k, y, "without any")
        c = np.percentile(B1 - B0, [2.5, 97.5])
        print(f"{'named ' if (k, y) in NAMED else '      '}{KINDS[k]}, {y}: " + "; ".join(r) + f"; change {D1 - D0:+.2f} ({c[0]:+.2f} to {c[1]:+.2f}): {now}")
    for cut, v in tally.items():
        print(f"of the {len(NAMED)} named: {cut}, {v.count('stands')} are quieter than 2016 with their whole range, {v.count('inconclusive')} inconclusive, {v.count('turned round')} turned round")
    print("Share of hours in %, evened over the day and the year, as it stands and without the empty weeks")
    print("year " + " ".join(f"{y:>11}" for y in YEARS))
    for k in KINDS:
        a, b = share(o[k, ()][0]), share(o[k, (2014, 2015, 2016, 2018)][0])
        print(
            f"{k:5}" + " ".join(f"{100 * a[y]:5.2f} {100 * b[y]:5.2f}" for y in YEARS),
            "| two quietest of 2013 to 2019:",
            sorted(sorted((y for y in YEARS if y > 2012), key=a.get)[:2]),
            "and",
            sorted(sorted((y for y in YEARS if y > 2012), key=b.get)[:2]),
        )
    print("Share of hours with any kind by month in %, as it stands and without the empty weeks")
    g = lambda x: 100 * x.groupby(x.local.dt.month)["any"].mean()
    print(pd.DataFrame({"as it stands": g(d), "without": g(d[d.bad == 0])}).round(1).T.to_string())


if __name__ == "__main__":
    {"bars": bars, "made": made, "score": score, "again": lambda folder: score(folder, True)}[sys.argv[1]](sys.argv[2])
