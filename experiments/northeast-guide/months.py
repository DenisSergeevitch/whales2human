"""When are sperm whales heard, month by month, from the Gulf of Alaska to southern California? From open tables, one line for each place and month

python3 months.py table IN OUT.csv      months.csv from the seven tables in IN (inputs.sha256 says what they are and where they come from)
python3 months.py picture IN OUT.png    the picture of the guide, from the same tables

OUT is a file outside the repository. The column samples counts days, for the hours of the slope hours, and for the two series of the open sea months. Off Oregon each day gives the share of its two or three recordings.
"""

import hashlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LEAST = 10  # days that a month of a year needs to count


def read(folder, name, **how):
    pins = dict(line.split()[::-1] for line in (HERE / "inputs.sha256").read_text().splitlines() if line and line[0] != "#")
    raw = (folder / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pins[name]:
        raise SystemExit(f"{name} is not the table that we read")
    return pd.read_csv(io.BytesIO(raw), **how)


def outside(path):
    if HERE.parents[1] in path.resolve().parents:
        raise SystemExit("OUT is a file outside the repository")
    return path


def by_month(yes, date, samples_a_day=1):
    """Percent of the samples with a yes, which is a detection and no count of whales: first in each month of each year, then the mean of the years. A month of a year with fewer than ten days of samples is left out"""
    q = pd.DataFrame({"yes": np.asarray(yes, float), "year": date.dt.year.to_numpy(), "month": date.dt.month.to_numpy()})
    g = q.groupby(["month", "year"]).yes.agg(["mean", "size"]).reset_index()
    g = g[g["size"] >= LEAST * samples_a_day]
    return g.groupby("month").agg(percent=("mean", lambda v: 100 * v.mean()), years=("year", "nunique"), samples=("size", "sum")).reset_index()


def months(folder):
    out = []

    def add(place, lat, lon, group, unit, first, last, source, m):
        out.append(m.assign(place=place, latitude=lat, longitude=lon, group=group, unit=unit, first=first, last=last, source=source))

    sea = read(folder, "goa_perc.csv", encoding="utf-8-sig").dropna(subset=["perc"])
    for ref, name, paper in (("mellinger", "Gulf of Alaska, open sea, the earlier series", "Mellinger and others 2004"), ("diogou", "Gulf of Alaska, Ocean Station PAPA", "Diogou and others 2019")):
        g = sea[sea.ref == ref]
        m = g.groupby("month").agg(percent=("perc", "mean"), years=("year", "nunique"), samples=("perc", "size")).reset_index()
        add(name, 50.0, -145.0, "all", "percent of days", int(g.year.min()), int(g.year.max()), f"{paper}, as read off a figure by Oestreich and others 2024. The samples are months", m)
    h = read(folder, "AllSites_HourlyBinaryData.csv")
    h = h[(h.Site == "CB") & (h.Effort_Bin > 0)]
    when = pd.to_datetime(h.tbin)
    k = h.assign(day=when.dt.normalize(), hour=when.dt.hour).groupby("day").agg(max=("PreAbs", "max"), hours=("hour", "nunique"))
    k = k[k.hours == 24]  # a day counts if there is some sound in each of its hours. On three days of March one hour stands there twice and another is missing
    add("Gulf of Alaska, slope", 58.67, -148.03, "all", "percent of days", k.index.year.min(), k.index.year.max(), "Posdaljian and others 2024", by_month(k["max"], k.index.to_series()))
    for group, column in (("all", "PreAbs"), ("presumed adult males", "PreAbsM"), ("presumed middle sizes", "PreAbsJ"), ("presumed females and young", "PreAbsF")):
        add("Gulf of Alaska, slope", 58.67, -148.03, group, "percent of hours", when.dt.year.min(), when.dt.year.max(), "Posdaljian and others 2024", by_month(h[column], when, 24))
    o, hours = read(folder, "slots-files.csv"), read(folder, "hours.csv").set_index("date").hours
    o = o[o.date.map(hours) >= 23]  # as T-5004 does: 23 hours of sound or more off Monterey on the same day
    o = o[o.seconds >= 290].assign(yes=lambda v: v.train * (1 - v.knocks))
    o = o.groupby("date").yes.agg(["mean", "size"])
    o = o[o["size"] >= 2]  # recordings of five minutes, two or three on a day
    when = pd.to_datetime(o.index.to_series())
    add("Off Oregon", 44.37, -124.95, "all", "percent of recordings that a program marks", when.dt.year.min(), when.dt.year.max(), "T-5004, autumn and spring only", by_month(o["mean"], when))
    p, again = read(folder, "presence.csv"), read(folder, "2016.csv")
    d = pd.concat([p[~p.date.str.startswith("2016")][["date", "yn"]], again.rename(columns={"counted_alike": "yn"})[["date", "yn"]]])
    d = d[d.date < "2023"]
    add("Off Monterey", 36.71, -122.19, "all", "percent of days", 2015, 2022, "Oestreich and others 2024, with 2016 counted again (T-4915)", by_month(d.yn, pd.to_datetime(d.date)))
    c = read(folder, "days.csv")
    add("Off southern California", 33.48, -122.53, "all", "percent of days", 2016, 2017, "Baumann-Pickering and others 2026 (T-4595)", by_month(c.sperm_whale_min >= 1, pd.to_datetime(c.date)))
    q = pd.concat(out)[["place", "latitude", "longitude", "first", "last", "group", "unit", "month", "percent", "years", "samples", "source"]]
    q["percent"] = q.percent.round(1)
    return q


def table(folder, out):
    q = months(folder)
    q.to_csv(outside(out), index=False)
    print(q[q.group == "all"].pivot_table(index=["place", "unit"], columns="month", values="percent", sort=False).to_string())
    print(q[q.group != "all"].pivot_table(index="group", columns="month", values="percent", sort=False).to_string())


def picture(folder, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, colour = "#334155", "#1f5fa8"
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "text.color": ink, "axes.edgecolor": "#94a3b8", "xtick.color": ink, "ytick.color": ink})
    q = months(folder)
    q = q[(q.group == "all") & (q.unit != "percent of hours")]
    places = q.drop_duplicates("place").sort_values("latitude", ascending=False, kind="stable")
    fig, axes = plt.subplots(len(places), 1, figsize=(9, 1.75 * len(places)), sharex=True)
    for a, r in zip(axes, places.itertuples()):
        g = q[q.place == r.place].set_index("month").percent.reindex(range(1, 13))
        a.fill_between(range(1, 13), 0, g, color=colour, alpha=0.15, linewidth=0)
        a.plot(range(1, 13), g, "o-", color=colour, lw=2, ms=5)
        a.set(ylim=(0, 100), yticks=[0, 50, 100], xlim=(0.7, 12.3))
        a.grid(axis="y", color="#e2e8f0", lw=0.8)
        a.set_axisbelow(True)
        a.tick_params(length=0)
        years = f"{r.first}" if r.first == r.last else f"{r.first} to {r.last}"
        a.set_title(f"{r.place}, {r.latitude:.0f}° north, {years}: {r.unit}", loc="left", fontsize=11, color=ink)
    axes[-1].set_xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    fig.tight_layout(h_pad=1.2)
    fig.savefig(outside(out), dpi=110)


if __name__ == "__main__":
    {"table": table, "picture": picture}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:4]))
