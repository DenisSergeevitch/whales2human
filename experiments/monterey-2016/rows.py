"""The count of 2016 again from the rows in this folder, without the tables of finds, and its picture

python3 rows.py pairs IN     writes pairs.csv: 245 days of 2016 and the same day of 2015 or 2017, both with 23 recorded hours or more, and hours.csv: the recorded hours of the 472 days. IN as in count.py
python3 rows.py [OUT.png]    the numbers of the page from 2016.csv, days.csv, rows-2016.csv, chance.csv, clocks.csv, pairs.csv and hours.csv. Stops if they do not fit each other. With OUT.png the picture too
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
EARS = "2016-01-30 2016-02-16 2016-03-01 2016-06-13 2016-10-04".split()  # the authors looked and listened: whales
DEAF = "2016-04-15 2016-05-19 2016-07-20 2016-08-25 2016-09-16 2016-11-11 2016-12-09".split()  # none
A, B = "settings_of_2016", "settings_of_other_years"

if sys.argv[1:2] == ["pairs"]:
    import count

    p = pd.read_csv(pathlib.Path(sys.argv[2]) / "presence.csv")
    pd.DataFrame(count.pairs(p.date, pathlib.Path(sys.argv[2])), columns=["day_2016", "day_other"]).to_csv(HERE / "pairs.csv", index=False)
    h = count.hours(pathlib.Path(sys.argv[2]))
    days = sorted({x for f in ("proof", "2016", "other") for x in (HERE / f"days-{f}.txt").read_text().split()})
    h.reindex(days).round(3).to_csv(HERE / "hours.csv", index_label="date", header=["hours"])
    sys.exit()


def table(name):
    q = pd.read_csv(HERE / name).set_index("date")
    assert q.index.is_unique, name
    return q


def listed(name):
    return (HERE / name).read_text().split()


chance, clock = table("chance.csv"), table("clocks.csv")
yes, hours = chance.published, table("hours.csv").hours
new, day, row = table("2016.csv"), table("days.csv"), table("rows-2016.csv")
pair = pd.read_csv(HERE / "pairs.csv")
lists = {"proof": listed("days-proof.txt"), "2016": listed("days-2016.txt"), "other": listed("days-other.txt")}

# do the tables fit each other?
assert len(yes) == 2640 and set(clock.index) == set(yes.index)
assert sorted(new.index) == sorted(row.index) == sorted(lists["2016"]) and len(new) == 347
assert set(day.index) == set().union(*lists.values()) == set(hours.index) and len(day) == 472 and hours.notna().all()
assert all(set(day.index[[k in x.split() for x in day.lists]]) == set(v) for k, v in lists.items())
assert (new.published == yes[new.index]).all() and ((day.intervals_theirs > 0) == (yes[day.index] > 0)).all()
n16 = day.loc[new.index]
assert len(pair) == 245 and pair.day_2016.is_unique and pair.day_other.is_unique and (pair.day_2016.str[4:] == pair.day_other.str[4:]).all() and set(pair.day_2016) <= set(new.index)
assert ((n16.intervals_other_settings > 0) == (new.counted_alike > 0)).all() and (n16.intervals_other_settings == new[f"in_rows_{B}"]).all() and (n16.intervals_ours == new[f"in_rows_{A}"]).all()
assert ((row[f"rows_{A}"] > 0) == (n16.intervals_ours > 0)).all() and ((row[f"rows_{B}"] > 0) == (n16.intervals_other_settings > 0)).all()

x = hours[new.index]
print(f"The sound: {len(hours)} days, {(hours < 24).sum()} of them with less than 24 recorded hours. Of 2016 {len(x)} days, {(x < 24).sum()} with less than 24 hours, {(x < 12).sum()} with less than 12, together {x.sum():,.0f} hours of {hours.sum():,.0f}")
year = yes.index.str[:4]
print("\nThe authors' tables by year: finds a day, median, and percent of days with whales. By chance, if every find moves by up to half a second (shifted) or gets a new place (mixed): percent of all days, and of days without whales as published")
g, no = chance.groupby(year), chance[yes == 0].groupby(year[yes == 0])
print(
    pd.DataFrame(
        {
            "finds": g.finds.median().round(),
            "whales": 100 * g.published.mean(),
            "shifted": 100 * g.shifted.mean(),
            "mixed": 100 * g.mixed.mean(),
            "shifted_no": 100 * no.shifted.mean(),
            "mixed_no": 100 * no.mixed.mean(),
        }
    )
    .round(1)
    .to_string()
)

print("\nThe proof: the authors' finds and those of our copy with the authors' settings of each day")
bad = (day.finds_the_same < 0.999 * day[["finds_theirs", "finds_ours"]].max(axis=1)) | ((day.intervals_theirs > 0) != (day.intervals_ours > 0))
for k, most in (("proof", 0), ("2016", 3), ("other", 1)):
    g = day.loc[lists[k]]
    b = [x for x in lists[k] if bad[x]]
    print(f"   {k}: {len(g)} days, {g.finds_the_same.sum():,} of {g.finds_theirs.sum():,} finds the same, days that do not agree {len(b)}, at most {most} may: {', '.join(b)}")
    assert len(b) <= most

g = day[day.index.str[:4] != "2016"]
print(f"   all {len(g)} days of other years: {g.finds_the_same.sum():,} of {g.finds_theirs.sum():,} finds the same")

alike = yes.copy()
alike[new.index] = new.counted_alike


def share(x):
    g = x.groupby(year)
    return pd.DataFrame({"days": g.size(), "yes": g.sum(), "percent": (100 * g.mean()).round(1)})


a, b = share(yes), share(alike)
print("\nDays with whales by year, as published and with 2016 counted alike")
print(a.assign(yes_alike=b.yes, percent_alike=b.percent).to_string())
n = int(new.counted_alike.sum())
print(f"2016: {n} of 347. By the rule: " + ("it keeps the largest share" if n >= 177 else "it does not have the largest share" if n <= 170 else "too close to call"))
other = int(yes[pair.day_other].sum())
print(f"{len(pair)} pairs of days on one hydrophone: 2016 {int(yes[pair.day_2016].sum())} as published, {int(alike[pair.day_2016].sum())} counted alike, 2015 and 2017 {other}")


def ring(v, block, r):
    """Mean of as many days as there are, drawn as runs of days that follow each other, the last is followed by the first"""
    return v[((r.integers(len(v), size=-(-len(v) // block))[:, None] + np.arange(block)) % len(v)).ravel()[: len(v)]].mean()


print("\nAdded after the count, not in the plan. The lead of 2016 in points, and the middle 95% of 4,000 draws of runs of recorded days, because days beside each other are alike. No test of which year is first")
for block in (5, 10, 20):
    r, said = np.random.default_rng(2016), []
    for name, v in (("as published", yes), ("counted alike", alike)):
        d16, d18, c = v[year == "2016"].to_numpy(), v[year == "2018"].to_numpy(), v[pair.day_2016].to_numpy() - yes[pair.day_other].to_numpy()
        low, high = np.percentile([100 * (ring(d16, block, r) - ring(d18, block, r)) for _ in range(4000)], [2.5, 97.5])
        less, more = np.percentile([100 * ring(c, block, r) for _ in range(4000)], [2.5, 97.5])
        said.append(f"{name} over 2018 {100 * (d16.mean() - d18.mean()):+.1f} ({low:+.1f} to {high:+.1f}), over the paired days of 2015 and 2017 {100 * c.mean():+.1f} ({less:+.1f} to {more:+.1f})")
    print(f"   runs of {block} days: " + "; ".join(said))

month = yes.index.str[5:7]
a16, a18 = alike[year == "2016"], alike[year == "2018"]
gap = {m: 100 * (a16[a16.index.str[5:7] != m].mean() - a18[a18.index.str[5:7] != m].mean()) for m in sorted(set(month))}
print("   lead over 2018 without one month of the year:", ", ".join(f"{m} {v:+.1f}" for m, v in gap.items()))
for m in ("10",):
    x, y = a16[a16.index.str[5:7] == m], a18[a18.index.str[5:7] == m]
    print(f"   month {m}: {int(x.sum())} of {len(x)} days in 2016 and {int(y.sum())} of {len(y)} in 2018. All other months: {int(a16.sum() - x.sum())} of {len(a16) - len(x)} and {int(a18.sum() - y.sum())} of {len(a18) - len(y)}")
for y, g in pair.groupby(pair.day_other.str[:4]):
    print(f"   pairs with {y}: {len(g)}, 2016 {int(alike[g.day_2016].sum())}, {y} {int(yes[g.day_other].sum())}")

print("\nThe other way round: days of other years with the settings of 2016")
for name, g in (("the hydrophone of 2016", [x for x in lists["other"] if x < "2017-06-13"]), ("its successor", [x for x in lists["other"] if x > "2017-06-13"])):
    x, y = yes[g] > 0, day.intervals_other_settings[g] > 0
    print(
        f"   {name}: {len(g)} days ({', '.join(f'{sum(d[:4] == y for d in g)} of {y}' for y in sorted({d[:4] for d in g}))}), whales on {x.sum()} as published and on {y.sum()} with the settings of 2016, from no to yes {(~x & y).sum()}, from yes to no {(x & ~y).sum()}"
    )

both = [x for x in lists["other"] if x[:4] == "2018" and f"2016{x[4:]}" in new.index]
then = [f"2016{x[4:]}" for x in both]
print(
    f"   the {len(both)} days of 2018 among them with the same day of the calendar in 2016: with the settings of 2016 {int(yes[then].sum())} in 2016 and {int((day.intervals_other_settings[both] > 0).sum())} in 2018, with those of the other years {int(new.counted_alike[then].sum())} and {int(yes[both].sum())}"
)

print("\nThe days of 2016 that change, and those that stay yes. Rows of equal distances under the settings that gave the yes")
lost, won, kept = new.published > new.counted_alike, new.published < new.counted_alike, (new.published > 0) & (new.counted_alike > 0)
for name, k, s in (("from yes to no", lost, A), ("from no to yes", won, B), ("yes under both, settings of 2016", kept, A), ("yes under both, settings of other years", kept, B)):
    g = row[k]
    if len(g):
        r, on = g[f"rows_{s}"], g[f"rows_on_a_clock_{s}"]
        print(
            f"   {name}: {len(g)} days. Rows a day, median {r.median():.0f}, one row only on {(r == 1).sum()} days, longest row of a day, median {g[f'longest_{s}'].median():.0f} distances, only half-second rows on {(g[f'half_second_rows_{s}'] == r).sum()} days, all rows on a clock on {(on == r).sum()} days"
        )
print("   lost:", ", ".join(new.index[lost]))
few = row.loc[new.index[lost], f"rows_{A}"]
print(
    f"   of the lost {(few == 1).sum()} with one row, {(few <= 2).sum()} with at most two, most {few.max()} on {few.idxmax()}. Heard by the authors and lost: "
    + ", ".join(f"{x} with {few[x]} row, the longest of {row[f'longest_{A}'][x]} distances" for x in EARS if x in few.index)
)
print("   won:", ", ".join(new.index[won]))
print(
    "   25 to 28 July:",
    "; ".join(
        f"{x} {int(new.published[x])} to {int(new.counted_alike[x])}, rows {row[f'rows_{A}'][x]} and {row[f'rows_{B}'][x]}, on a clock {row[f'rows_on_a_clock_{A}'][x]} and {row[f'rows_on_a_clock_{B}'][x]}"
        for x in (f"2016-07-{i}" for i in (25, 26, 27, 28))
        if x in new.index
    ),
)
hand = pd.Series({**dict.fromkeys(EARS, 1), **dict.fromkeys(DEAF, 0)})
for name, x in (("as published", yes), ("2016 counted alike", alike)):
    off = hand.index[hand != x[hand.index]]
    print(f"   the authors' ears on 12 days agree with the yes or no {name} on {12 - len(off)}" + (f", not on {', '.join(off)}" if len(off) else ""))

print("\nClocks: every yes set to no if all rows of the day keep the beat of a clock, or, harder, if any clock ticks on that day. All days stay in the count of days")
minutes, on, rows = (clock[c].copy() for c in ("minutes_with_a_clock", "on_a_clock", "rows"))
was = share(yes.where(~((rows > 0) & (on == rows)), 0)), share(yes.where(minutes == 0, 0))
minutes[row.index], on[row.index], rows[row.index] = row[f"minutes_with_a_clock_{B}"], row[f"rows_on_a_clock_{B}"], row[f"rows_{B}"]
now = share(alike.where(~((rows > 0) & (on == rows)), 0)), share(alike.where(minutes == 0, 0))
print(pd.concat([was[0].days, was[0].yes, now[0].yes, was[1].yes, now[1].yes], axis=1, keys=["days", "all_rows_a_clock", "same_2016_alike", "any_clock", "any_2016_alike"]).to_string())

k = yes[year != "2016"].groupby(yes.index[year != "2016"].str[:7]).mean().mul(100)
k = k.groupby(k.index.str[5:]).mean()
print(f"\nSeason without 2016: January {k['01']:.0f}%, July {k['07']:.0f}%")
for y, v in (("2016", alike), ("2018", yes)):
    k = (v > 0) & (minutes > 0) & (year == y)
    print(f"   {y}: the harder way takes {k.sum()} days with whales away, on {(on[k] > 0).sum()} of them a row keeps such a beat")
m = pd.DataFrame({"published": yes, "alike": alike}).groupby(yes.index.str[:7]).mean().mul(100)
m = m.groupby(m.index.str[5:]).mean()
print(f"\nSeason, mean of the years: January {m.published['01']:.0f}% as published and {m.alike['01']:.0f}% with 2016 counted alike, July {m.published['07']:.0f}% and {m.alike['07']:.0f}%")

if len(sys.argv) < 2:
    sys.exit()
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, BLUE, RED = "#334155", "#1f5fa8", "#c2410c"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#94a3b8", "xtick.color": INK, "ytick.color": INK})
fig, ax = plt.subplots(figsize=(9, 4.4))
x = np.arange(len(a))
for k, y in zip(x, a.index):
    if y == "2016":
        ax.bar(k, a.percent[y], 0.7, facecolor="none", edgecolor=RED, lw=1.5, ls=(0, (4, 3)))
        ax.text(k, max(a.percent[y], b.percent[y]) + 1, f"{a.percent[y]:.0f}%\nas published", ha="center", va="bottom", color=RED, fontsize=10)
        ax.bar(k, b.percent[y], 0.7, color=RED)
        ax.text(k, b.percent[y] - 1.5, f"{b.percent[y]:.0f}%", ha="center", va="top", color="white", fontweight="bold")
    else:
        ax.bar(k, a.percent[y], 0.7, color=BLUE)
        ax.text(k, a.percent[y] - 1.5, f"{a.percent[y]:.0f}%", ha="center", va="top", color="white")
ax.set_xticks(x, [y if y != "2015" else "2015\nfrom August" for y in a.index])
ax.set(ylabel="Days with sperm whales, %", ylim=(0, 80))
ax.tick_params(axis="x", length=0)
fig.tight_layout()
fig.savefig(sys.argv[1], dpi=110)
