"""Do sperm whales go with the warm front of the year, or with the calendar? See plan.md

  python3 front.py line SST...   the latitude of 18 degrees at the surface, mean over 180 to 160 W, month by month, from tables of ERDDAP -> front.csv
  python3 front.py old IN        the 73 months of the paper in the Gulf of Alaska, known before the plan
  python3 front.py count IN      the two counts of the plan
  python3 front.py beside IN     what is told beside them
  python3 front.py after IN      added after the count: the slope in the Gulf with hours counted in other ways and without one year at a time
  python3 front.py alike IN 2016.csv   California with 2016 counted like the other years, 2016.csv of ../monterey-2016

IN holds presence.csv, NPTZ_monthly_new.csv, NPTZ_monthly_goa_new.csv and goa_perc.csv of github.com/woestreich/cachalot_seasonal (commit 3b83f194c4), and AllSites_HourlyBinaryData.csv
(doi 10.5061/dryad.4tmpg4fg2). inputs.sha256 has what we used."""

import pathlib
import sys
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent


def name(year, month):
    return [f"{int(y)}-{int(m):02d}" for y, m in zip(year, month)]


def line(files):
    def north(lat, sst):
        d = sst - 18
        k = np.flatnonzero((d[:-1] >= 0) & (d[1:] < 0))[-1]
        return lat[k] + (lat[k + 1] - lat[k]) * d[k] / (d[k] - d[k + 1])

    out = {}
    for f in files:
        d = pd.read_csv(f, skiprows=[1])
        d["longitude"] %= 360
        d = d[d.longitude.between(180, 200)]
        d["month"] = pd.to_datetime(d.time).dt.strftime("%Y-%m")
        out[pathlib.Path(f).stem] = {
            m: np.mean([north(p.index.to_numpy(float), p[c].to_numpy(float)) for c in p]) for m, g in d.groupby("month") for p in [g.pivot(index="latitude", columns="longitude", values=d.columns[-2])]
        }
    pd.DataFrame(out).sort_index().round(3).to_csv(HERE / "front.csv", index_label="month")


def series(folder, new=None):
    """the whales by month, the front as the authors have it, how much of each month was recorded, and the slope by days"""
    folder = pathlib.Path(folder)
    p = pd.read_csv(folder / "presence.csv")
    if new is not None:
        assert set(new.index) == set(p.date[p.year == 2016])
        p["yn"] = p.date.map(new).fillna(p.yn)
    p["m"] = name(p.year, p.month)
    h = pd.read_csv(folder / "AllSites_HourlyBinaryData.csv")
    t = pd.to_datetime(h.tbin, format="mixed")
    h["m"], h["day"], h["recorded"] = t.dt.strftime("%Y-%m"), t.dt.floor("D"), h.Effort_Sec.clip(upper=3600) / 3600
    share = lambda d: 100 * d.groupby("m").PreAbs.sum() / d.groupby("m").recorded.sum()
    slope = h[h.Site == "CB"]
    g = pd.read_csv(folder / "goa_perc.csv", encoding="utf-8-sig").dropna(subset=["perc"])
    whales = {"California": 100 * p.groupby("m").yn.mean(), "Gulf of Alaska, slope": share(slope), "Gulf of Alaska, all sites": share(h[h.Region == "GOA"])}
    whales["Gulf of Alaska, the paper"] = pd.Series(g.perc.to_numpy(float), index=pd.Index(name(g.year, g.month)))
    theirs = pd.concat(
        [pd.Series(d.nptz_lat.to_numpy(float), index=name(d.year, d.month)) for d in (pd.read_csv(folder / f, encoding="utf-8-sig") for f in ("NPTZ_monthly_new.csv", "NPTZ_monthly_goa_new.csv"))]
    )
    long = lambda x: pd.PeriodIndex(x.index, freq="M").days_in_month
    n, hours = p.groupby("m").yn.count(), slope.groupby("m").day.count()
    covered = {"California": n / long(n), "Gulf of Alaska, slope": hours / long(hours) / 24}
    d = slope.groupby("day").agg(m=("m", "first"), hours=("PreAbs", "size"), heard=("PreAbs", "max"))
    d = d[d.hours >= 12]
    return whales, theirs, covered, 100 * d.groupby("m").heard.mean()


def without(x, months, trend=False, step=None, years=False):
    """what is left of x without the mean of each calendar month, and if wanted without a straight trend in time, a step at one month, or the mean of each year"""
    columns = [(months.str[5:] == m).astype(float) for m in sorted(set(months.str[5:]))]
    if trend:
        columns.append(pd.PeriodIndex(months, freq="M").asi8 - pd.Period(months[0], "M").ordinal)
    if step:
        columns.append((months >= step).astype(float))
    if years:
        columns += [(months.str[:4] == y).astype(float) for y in sorted(set(months.str[:4]))[1:]]
    c = np.column_stack(columns)
    return x - c @ np.linalg.lstsq(c, x, rcond=None)[0]


def moved(front, months, years=0, before=0):
    """the front of these months, moved by whole years, or that of some months before"""
    p = pd.PeriodIndex(months, freq="M") + 12 * years - before
    return front.reindex(p.strftime("%Y-%m")).to_numpy(float)


def ranks(whales, front, sign, before=0, **how):
    """r in the right years, how many of the other years have one at least as far in the expected direction, and all of them"""
    months, all_ = whales.index, {}
    w = without(whales.to_numpy(float), months, **how)
    for y in range(-80, 81):
        f = moved(front, months, y, before)
        if not np.isnan(f).any():
            all_[y] = np.corrcoef(w, without(f, months, **how))[0, 1]
    wrong = {y: v for y, v in all_.items() if abs(y) > 1}
    return all_[0], sum(sign * v >= sign * all_[0] for v in wrong.values()), wrong


def tell(place, whales, front, sign, note="", **how):
    v, n, wrong = ranks(whales, front, sign, **how)
    plain = np.corrcoef(whales, moved(front, whales.index, 0, how.get("before", 0)))[0, 1]
    print(
        f"{place}{note}: {len(whales)} months, r as they are {plain:+.2f}, without the usual season {v:+.2f}. As far {'above' if sign > 0 else 'below'} 0: {n} of {len(wrong)} other years ({n / len(wrong):.0%}), moved by {min(wrong)} to {max(wrong)}"
    )
    return v


def forecast(place, whales, front, leave=()):
    """each year left out in turn: the calendar alone against the calendar and the front"""
    d = pd.DataFrame({"w": whales, "f": moved(front, whales.index)}, index=whales.index)
    d.index.name = None
    d["year"], d["m"] = d.index.str[:4], d.index.str[5:]
    d = d[~d.year.isin(leave)]
    out = []
    for y, test in d.groupby("year"):
        train = d[d.year != y]
        mean = train.groupby("m")[["w", "f"]].mean()
        a = train[["w", "f"]] - mean.loc[train.m].to_numpy()
        slope = (a.w * a.f).sum() / (a.f**2).sum()
        test = test[test.m.isin(mean.index)]
        base = mean.loc[test.m]
        out.append(pd.DataFrame({"year": y, "calendar": test.w.to_numpy() - base.w.to_numpy(), "front": test.w.to_numpy() - base.w.to_numpy() - slope * (test.f.to_numpy() - base.f.to_numpy())}))
    e = pd.concat(out)
    root = lambda x: np.sqrt((x**2).mean())
    print(
        f"{place}, forecast{' without ' + ', '.join(leave) if leave else ''}: error with the calendar alone {root(e.calendar):.1f}, with the front {root(e.front):.1f} points. By year:",
        ", ".join(f"{y} {root(g.calendar):.0f}/{root(g.front):.0f}" for y, g in e.groupby("year")),
    )


def planted(place, whales, front, sign):
    """how often would the rule of 5% find a relation of this strength? Planted into the whales with the front of each wrong year"""
    months = whales.index
    w = without(whales.to_numpy(float), months)
    f = {y: without(v, months) for y in range(-80, 81) if not np.isnan(v := moved(front, months, y)).any()}
    wrong = {y: x for y, x in f.items() if abs(y) > 1}
    for target in (0.3, 0.5, 0.7):
        found = 0
        for y, x in wrong.items():
            x = x / x.std()
            rest = w - (w * x).mean() * x
            n = rest + sign * x * rest.std() * target / np.sqrt(1 - target**2)  # r is now the target
            others = [np.corrcoef(n, v)[0, 1] for k, v in f.items() if abs(k - y) > 1]
            found += np.mean([sign * v >= target for v in others]) <= 0.05
        print(f"{place}: a planted r of {sign * target:+.1f} is found by the rule in {found} of {len(wrong)} cases ({found / len(wrong):.0%})")


SIGN = {"California": -1, "Gulf of Alaska, slope": 1, "Gulf of Alaska, all sites": 1, "Gulf of Alaska, the paper": 1}
TWO = ("California", "Gulf of Alaska, slope")


def after(folder, california):
    """The count divides hours with whales by the time recorded, and its checks of coverage counted rows of the table. What if both go by time, or both by rows?"""
    h = pd.read_csv(pathlib.Path(folder) / "AllSites_HourlyBinaryData.csv")
    h = h[h.Site == "CB"]
    t = pd.to_datetime(h.tbin, format="mixed")
    h = h.assign(m=t.dt.strftime("%Y-%m"), day=t.dt.floor("D"), hour=t.dt.floor("h"), recorded=h.Effort_Sec.clip(upper=3600) / 3600)
    front = pd.read_csv(HERE / "front.csv", index_col="month").ersst
    print(f"{len(h)} rows, {h.hour.duplicated().sum()} hours stand there twice, {(h.Effort_Sec < 3600).sum()} rows with less than an hour recorded")
    g = h.groupby("m")
    time, rows = 100 * g.PreAbs.sum() / g.recorded.sum(), 100 * g.PreAbs.mean()
    full = g.recorded.sum() / (pd.PeriodIndex(time.index, freq="M").days_in_month * 24) >= 0.8
    d = h.groupby("day").agg(m=("m", "first"), recorded=("recorded", "sum"), heard=("PreAbs", "max"))
    once = h.sort_values("PreAbs").drop_duplicates("hour", keep="last").groupby("m")
    place = "Gulf of Alaska, slope"
    tell(place, time, front, 1, ", as counted")
    tell(place, time[full], front, 1, ", months with 80% of the time recorded")
    tell(place, 100 * d[d.recorded >= 12].groupby("m").heard.mean(), front, 1, ", percent of days with 12 hours recorded")
    tell(place, 100 * once.PreAbs.sum() / once.recorded.sum(), front, 1, ", each hour once")
    tell(place, rows, front, 1, ", share of rows")
    tell(place, rows[full], front, 1, ", share of rows, months with 80% of the time recorded")
    for y in sorted(set(time.index.str[:4])):
        tell(place, time[time.index.str[:4] != y], front, 1, f", without {y}")
    ten = (time.index >= "2012-05") & (time.index <= "2013-02")
    tell(place, time[~ten], front, 1, ", without May 2012 to February 2013, when 10 minutes of every 12 were recorded")
    tell(place, time, front, 1, ", without the mean of each year too", years=True)
    tell("California", california, front, -1, ", without the mean of each year too", years=True)


if __name__ == "__main__":
    if sys.argv[1] == "line":
        line(sys.argv[2:])
        sys.exit()
    if sys.argv[1] == "after":
        after(sys.argv[2], series(sys.argv[2])[0]["California"])
        sys.exit()
    if sys.argv[1] == "alike":
        c, front = series(sys.argv[2], pd.read_csv(sys.argv[3], index_col="date").counted_alike)[0]["California"], pd.read_csv(HERE / "front.csv", index_col="month")
        tell("California", c, front.ersst, -1, ", 2016 counted like the other years")
        tell("California", c, front.ersst, -1, ", trend taken out", trend=True)
        tell("California", c.drop("2017-06"), front.ersst, -1, ", trend and a step at the new hydrophone taken out", trend=True, step="2017-07")
        tell("California", c, front.hadisst, -1, ", HadISST")
        forecast("California", c, front.ersst)
        sys.exit()
    fronts = pd.read_csv(HERE / "front.csv", index_col="month")
    whales, theirs, covered, days = series(sys.argv[2])
    old = "Gulf of Alaska, the paper"
    if sys.argv[1] == "old":
        tell(old, whales[old], fronts.ersst, 1)
        f = theirs.reindex(whales[old].index)
        print(f"   with the authors' own front {np.corrcoef(without(whales[old].to_numpy(), f.index), without(f.to_numpy(), f.index))[0, 1]:+.2f}")
    if sys.argv[1] == "count":
        for place in TWO:
            tell(place, whales[place], fronts.ersst, SIGN[place])
    if sys.argv[1] == "beside":
        print("How strong must a relation be to be seen?")
        for place in TWO:
            planted(place, whales[place], fronts.ersst, SIGN[place])
        print("\nA forecast, percent of days (California) or of hours (Gulf)")
        for place in TWO:
            forecast(place, whales[place], fronts.ersst)
        forecast("California", whales["California"], fronts.ersst, ["2016"])
        print("\nWhat could make a false yes or no")
        c, g = whales["California"], whales["Gulf of Alaska, slope"]
        tell("California", c.drop("2017-06"), fronts.ersst, -1, ", trend and a step at the new hydrophone taken out", trend=True, step="2017-07")
        tell("California", c, fronts.ersst, -1, ", trend taken out", trend=True)
        tell("California", c[c.index > "2017-06"], fronts.ersst, -1, ", after June 2017")
        tell("California", c[covered["California"].reindex(c.index) >= 0.8], fronts.ersst, -1, ", months with 80% of the days")
        tell("California", c[c.index.str[:4] != "2016"], fronts.ersst, -1, ", without 2016")
        tell("Gulf of Alaska, slope", g, fronts.ersst, 1, ", trend taken out", trend=True)
        tell("Gulf of Alaska, slope", g[covered["Gulf of Alaska, slope"].reindex(g.index) >= 0.8], fronts.ersst, 1, ", months with 80% of the hours")
        tell("Gulf of Alaska, slope", days, fronts.ersst, 1, ", percent of days")
        for y in sorted(set(g.index.str[:4])):
            print(f"   the slope without {y}: r {ranks(g[g.index.str[:4] != y], fronts.ersst, 1)[0]:+.2f}", end="")
        print()
        for y in sorted(set(c.index.str[:4])):
            print(f"   California without {y}: r {ranks(c[c.index.str[:4] != y], fronts.ersst, -1)[0]:+.2f}", end="")
        print("\n\nOther series of the front")
        for place in TWO:
            tell(place, whales[place], fronts.hadisst, SIGN[place], ", HadISST")
        f = theirs.reindex(c.index)
        print(f"California, the authors' own front: r {np.corrcoef(without(c.to_numpy(), c.index), without(f.to_numpy(), c.index))[0, 1]:+.2f}")
        print("\nOther months of the whales")
        tell(old, whales[old], fronts.ersst, 1)
        tell("Gulf of Alaska, all sites", whales["Gulf of Alaska, all sites"], fronts.ersst, 1)
        print("\nThe front some months before the whales, exploratory")
        for place in TWO:
            for k in (1, 2, 3):
                tell(place, whales[place], fronts.ersst, SIGN[place], f", {k} months before", before=k)
        print("\nMonths and what was recorded")
        for place in TWO:
            x = covered[place]
            print(f"{place}: {len(x)} months, recorded in the middle {x.median():.0%}, below 80%:", ", ".join(f"{m} {v:.0%}" for m, v in x[x < 0.8].items()))
