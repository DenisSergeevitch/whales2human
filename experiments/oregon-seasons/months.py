"""Both counts together, month by month, seen after the counts: python3 months.py table writes months.csv, python3 months.py OUT.png draws it. python3 months.py tried: other recordings of the same days. From the tables here, no sound"""

import sys

import pandas as pd

import tell
from fetch import outside, save

INK, OREGON, MONTEREY = "#334155", "#1f5fa8", "#c2410c"
YEARS = {"August 2016 to July 2017": ("2016-08", "2017-07"), "August 2021 to July 2022": ("2021-08", "2022-07"), "August 2022 to July 2023": ("2022-08", "2023-07")}


def table():
    """A row for each month: days, recordings, those with a whale by the rule and those that both reviewers confirm, the mean share of a day's recordings with each, and off Monterey the share of the same days, as far as there is an answer"""
    first = tell.heard()[1]
    import winter  # it puts its own lists into tell and pilot

    q = pd.concat([first, winter.mended(tell.heard()[1], lambda *_: None)[0]])
    k = pd.concat([pd.read_csv(tell.HERE / f"{f}.csv") for f in ("judged", "judged-rest", "winter-judged", "winter-judged-rest")])
    k = pd.concat([k[~k.date.between(*winter.FAULT)], pd.read_csv(tell.HERE / winter.MENDED)])  # of a mended recording what was said of its mended sound
    k = k[k.yes == 1]
    assert sorted(zip(k.date, k.time)) == sorted(zip(q.date[q.yes == 1], q.time[q.yes == 1])), "not every recording with a whale was looked at once"
    k = k[(k.a == "sperm whale") & (k.b == "sperm whale")]
    both = set(zip(k.date, k.time))
    q = q.assign(both=[int(x in both) for x in zip(q.date, q.time)])
    m = pd.concat([pd.read_csv(tell.HERE / f) for f in ("monterey.csv", "winter-monterey.csv")]).drop_duplicates("date").set_index("date").yes
    d = q.groupby("date").agg(sum=("yes", "sum"), size=("yes", "size"), both=("both", "sum"))
    d = d.assign(share=100 * d["sum"] / d["size"], sure=100 * d.both / d["size"], there=100 * m.reindex(d.index), month=d.index.str[:7])
    t = d.groupby("month").agg(
        days=("share", "size"),
        recordings=("size", "sum"),
        with_a_whale=("sum", "sum"),
        both_reviewers=("both", "sum"),
        oregon_percent=("share", "mean"),
        both_reviewers_percent=("sure", "mean"),
        monterey_days=("there", "count"),
        monterey_percent=("there", "mean"),
    )
    return t.round(1).reset_index()


def picture(t, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "text.color": INK, "axes.edgecolor": "#94a3b8", "xtick.color": INK, "ytick.color": INK})
    fig, axes = plt.subplots(3, 1, figsize=(9, 7.4), sharex=True)
    for a, (name, (first, last)) in zip(axes, YEARS.items()):
        g = t[t.month.between(first, last)]
        g = g.set_index((g.month.str[5:].astype(int) - 8) % 12)
        a.axvspan(6.5, 11.5, color="#e2e8f0", alpha=0.6, lw=0)
        for column, days, colour, label in (("monterey_percent", "monterey_days", MONTEREY, "Off Monterey, 37° north: days with sperm whales"), ("oregon_percent", "days", OREGON, "Off Oregon, 44° north: recordings marked by the program")):
            v = g[column].where(g[days] >= 5).reindex(range(12))
            a.plot(v.index, v, "o-", color=colour, lw=2.2, ms=6, label=label)
        v = g.both_reviewers_percent.where(g.days >= 5).reindex(range(12))
        a.plot(v.index, v, "--", color=OREGON, lw=1.4, label="only those that both AI reviewers confirm")
        a.set(xlim=(-0.5, 11.5), ylim=(0, 88), yticks=[0, 25, 50, 75], yticklabels=["0", "25%", "50%", "75%"])
        a.grid(axis="y", color="#cbd5e1", lw=0.7)
        a.set_axisbelow(True)
        a.tick_params(length=0)
        a.set_title(name, loc="left", fontsize=11, color=INK)
    axes[-1].set_xticks(range(12), ["Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"])
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", frameon=False)
    fig.tight_layout(h_pad=1.0, rect=(0, 0, 1, 0.9))
    fig.savefig(outside(out), dpi=110)


def tried():
    """tried.csv has all recordings that the two tests of hearing opened (pilot.py lay). The first twelve of each season and half of the day were tried whatever they hold. In how many of these does the rule hear a whale?"""
    q = pd.read_csv(tell.HERE / "tried.csv")
    q = q[(q["rank"] < 12) & (q.heard != "short")]
    month, whale = q.date.str[5:7].astype(int), q.heard == "a whale"
    other = ~q.time.str[3:5].isin(["00", "20", "40"])
    kinds = {name: q.season.str.contains(name) for name in ("autumn", "spring", "winter", "summer")} | {"March to July": month.between(3, 7), "September to February": (month >= 9) | (month <= 2)}
    for name, k in kinds.items():
        print(f"{name}: a whale in {whale[k].sum()} of {k.sum()}, of those that do not begin at 00, 20 or 40 minutes in {whale[k & other].sum()} of {(k & other).sum()}")


if __name__ == "__main__":
    if sys.argv[1] == "tried":
        raise SystemExit(tried())
    t = table()
    if sys.argv[1] == "table":
        save(t, "months.csv")
        month = t.month.str[5:].astype(int)
        for name, k in (("March to July", month.between(3, 7)), ("September to February", (month >= 9) | (month <= 2))):
            g = t[k]
            print(f"{name}: {g.oregon_percent @ g.days / g.days.sum():.1f}% of the recordings with a whale, {g.both_reviewers_percent @ g.days / g.days.sum():.1f}% that both reviewers confirm, {g.days.sum()} days")
    else:
        picture(t, sys.argv[1])
