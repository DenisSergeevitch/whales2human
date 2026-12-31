"""The count of plan.md, from the tables in this folder. No sound needed

python3 tell.py power                how often would the rule hold on made-up seasons, drawn from the days of 2023 and 2024 (T-1778)?
python3 tell.py oregon               the rule for Oregon, once, from slots-files.csv
python3 tell.py judged               the same once two judges have looked at ten files of each season (judges.py)
python3 tell.py both MONTEREY.csv    the same days off Monterey, date and yes or no
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import pilot

HERE = pathlib.Path(__file__).resolve().parent
PAIRS = pilot.PAIRS
SLOTS, HOURS, JUDGED = "slots", "hours.csv", "judged.csv"  # winter.py takes others
MORE = 15  # points


def shares(q):
    """Mean over the days of a season of the share of a day's files with a whale, percent"""
    return 100 * q.groupby(["season", "date"]).yes.mean().groupby("season").mean()


def verdict(diff):
    return min(diff) > 0 and np.mean(diff) > MORE


def alike(a, b):
    """Difference in points within three classes of noise with as many files each, and their mean"""
    edge = np.quantile(np.r_[a.floor_db, b.floor_db], (1 / 3, 2 / 3))
    k, m = np.digitize(a.floor_db, edge), np.digitize(b.floor_db, edge)
    d = [100 * (b.yes[m == i].mean() - a.yes[k == i].mean()) for i in range(3) if (m == i).any() and (k == i).any()]
    return np.mean(d)


def heard():
    """The files that count. Stops if one of slots.csv is missing, stands there twice or has no answer. A file under 290 s is no silence, it is left out, and with it a day that keeps fewer than two. So is a day with less than 23 recorded hours off Monterey (hours.csv)"""
    q, s = pd.read_csv(HERE / f"{SLOTS}-files.csv"), pd.read_csv(HERE / f"{SLOTS}.csv")
    assert sorted(zip(q.season, q.date, q.time)) == sorted(zip(s.season, s.date, s.time)) and not q.duplicated(["date", "time"]).any(), "not every file is there once"
    assert q.train.isin([0, 1]).all() and q.knocks.isin([0, 1]).all() and np.isfinite(q.seconds).all() and np.isfinite(q.floor_db).all()
    q["yes"] = q.train * (1 - q.knocks)
    q["whole"] = q.seconds >= pilot.WHOLE
    if HOURS:
        h = pd.read_csv(HERE / HOURS).set_index("date").hours
        assert h.index.is_unique and set(h.index) == set(q.date) and h.between(0, 24.01).all(), "hours.csv does not fit"
    q["sea"] = q.date.map(h) >= 23 if HOURS else True
    return q, q[q.whole & q.sea & (q.groupby("date").whole.transform("sum") >= 2)]


def longest(g):
    """The days of the longest stay in a season: a run of files with a whale, at most 24 hours from one to the next, as in T-1778"""
    at = pd.to_datetime(g.date + " " + g.time)[g.yes == 1].sort_values()
    if not len(at):
        return []
    stay = (at.diff() > pd.Timedelta(hours=24)).cumsum()
    k = at.groupby(stay).agg(lambda v: v.max() - v.min()).idxmax()
    return g.date[at[stay == k].index].unique()


def counted(every, q):
    """Days and files of each season, and what was left out"""
    g = every.groupby("season")
    print(
        pd.DataFrame(
            {
                "days": g.date.nunique(),
                "files": g.size(),
                "under_290_s": g.size() - g.whole.sum(),
                "days_short_off_monterey": every.date[~every.sea].groupby(every.season).nunique().reindex(g.size().index, fill_value=0),
                "with_a_train": g.train.sum(),
                "dropped_for_knocking": g.train.sum() - g.yes.sum(),
                "knocking": g.knocks.sum(),
                "many_clicks_but_no": every[(every.yes == 0) & (every.clicks >= pilot.DENSE)].groupby("season").size().reindex(g.size().index, fill_value=0),
                "days_that_count": q.groupby("season").date.nunique(),
                "files_that_count": q.groupby("season").size(),
                "with_a_whale": q.groupby("season").yes.sum(),
            }
        ).to_string()
    )


def rule(q, w=None, part=None):
    """The rule for a pair of seasons in each of three years. w: what is left of the second season with the ears of the first. part: what the judges leave of each season"""
    a, w = shares(q) * (1 if part is None else part), w or {y: 1 for _, y in PAIRS}
    diff = [w[y] * a[y] - a[x] for x, y in PAIRS]
    for (x, y), d in zip(PAIRS, diff):
        print(f"{x} {a[x]:.1f}%, {y} {w[y] * a[y]:.1f}%, {d:+.1f} points")
    held = bool(np.isfinite(diff).all()) and verdict(diff)
    print(f"mean {np.mean(diff):+.1f} points:", "holds" if held else "does not hold")
    return held


def oregon():
    ready = len(pilot.usable(PAIRS)) == len(PAIRS)
    every, q = heard()
    counted(every, q)
    print("as counted")
    rule(q)
    print("spring with the ears of autumn")
    held = rule(q, pilot.ears()) and ready
    print(f"THE RULE, all three pairs pass the test of hearing, spring above autumn in all three and by more than {MORE} points in the mean, with the ears of autumn:", "held, if it does after the judges too" if held else "open")
    beside(every, q)


def beside(every, q):
    print("\nBeside it, no verdict")
    month = q.assign(month=q.date.str[5:7]).groupby(["season", "month", "date"]).yes.mean().groupby(["season", "month"]).agg(["mean", "size"])
    print((100 * month["mean"]).round(1).to_frame("percent").assign(days=month["size"]).to_string())
    b = 100 * month["mean"].groupby("season").mean()
    print("every month with the same weight:", ", ".join(f"{b[y] - b[x]:+.1f}" for x, y in PAIRS))
    v = pilot.laid_in()
    v = v.pivot_table(index="season", columns="level", values="found").min()
    v = v.sort_index(ascending=False).cummin().sort_index()  # no louder level may do worse
    loud = v.index[v >= 0.9]
    if not len(loud):
        print("no level at which 90% of the trains are found in every season, and at all louder ones")
    else:
        c = shares(q.assign(yes=q.yes * (q.loudest_db >= loud[0])))
        print(f"only trains of {loud[0]} dB or more (at this level and all louder ones that we laid in 90% or more are found in every season):", ", ".join(f"{c[y] - c[x]:+.1f}" for x, y in PAIRS))
    early = q.time.str[:2].astype(int).between(3, 12)
    for name, k in (("from 03:00 to 12:59 UTC", early), ("at other hours", ~early)):
        c = shares(q[k])
        print(f"only files {name}:", ", ".join(f"{c[y] - c[x]:+.1f}" for x, y in PAIRS))
    c = shares(q[~q.date.isin(np.concatenate([longest(g) for _, g in q.groupby("season")]))])
    print("without the longest stay of each season:", ", ".join(f"{c[y] - c[x]:+.1f}" for x, y in PAIRS))
    first = set(pd.read_csv(HERE / "pilot.csv").date) & set(q.date)
    if first:
        c, k = shares(q[~q.date.isin(first)]), q[~q.date.isin(first)].groupby("season").date.nunique()
        print("without the days of the first test:", ", ".join(f"{c[y] - c[x]:+.1f} ({k[x]} and {k[y]} days)" for x, y in PAIRS))
    print("within three classes of the same noise:", ", ".join(f"{alike(q[q.season == x], q[q.season == y]):+.1f}" for x, y in PAIRS))
    c = 100 * every.groupby(["season", "date"]).yes.mean().groupby("season").mean()
    print("all files and days counted, the short ones too:", ", ".join(f"{c[y] - c[x]:+.1f}" for x, y in PAIRS))
    days = q.groupby(["season", "date"]).yes.max().groupby("season").mean() * 100
    print("share of days with a whale in any file:", ", ".join(f"{days[x]:.0f} to {days[y]:.0f}" for x, y in PAIRS))


def confirmed(q):
    """The part of the files drawn from each season that both judges call sperm whale. Stops if they are not ten different files with a whale, or all of them if there are fewer. A season without a whale has no part, its share is 0"""
    k = pd.read_csv(HERE / JUDGED)
    k = k[k.yes == 1]
    whales = q[q.yes == 1]
    assert not k.duplicated(["date", "time"]).any() and set(zip(k.season, k.date, k.time)) <= set(zip(whales.season, whales.date, whales.time)), "a judged file has no whale here"
    assert k.groupby("season").size().to_dict() == whales.groupby("season").size().clip(upper=10).to_dict(), "not ten files of each season"
    return ((k.a == "sperm whale") & (k.b == "sperm whale")).groupby(k.season).mean().reindex(sorted(set(q.season)), fill_value=0)


def judged():
    """Each share times the part of its ten that both judges call sperm whale. The rule must hold before that and after it"""
    q, w = heard()[1], pilot.ears(lambda *_: None)
    part = confirmed(q)
    print("both judges say sperm whale:", {k: f"{v:.0%}" for k, v in part.items()})
    print("as counted, after the judges")
    rule(q, None, part)
    print("with the ears of autumn, before the judges and after them")
    before, after = rule(q, w), rule(q, w, part)
    print("THE RULE, before the judges and after them:", "held" if before and after and len(pilot.usable(PAIRS)) == len(PAIRS) else "open")


def both(name):
    days = heard()[1].drop_duplicates("date").set_index("date").season
    m = pd.read_csv(name).set_index("date").yes
    assert m.index.is_unique and set(days.index) <= set(m.index), "days off Monterey are missing or double"
    m = m[days.index]
    assert m.isin([0, 1]).all()
    june = days.index.str.startswith("2017-06")
    a, c = 100 * m.groupby(days).mean(), 100 * m[~june].groupby(days[~june]).mean()
    diff = [a[y] - a[x] for x, y in PAIRS]
    for (x, y), d in zip(PAIRS, diff):
        print(f"Monterey, the same days: {x} {a[x]:.1f}%, {y} {a[y]:.1f}%, {d:+.1f} points")
    print(f"mean {np.mean(diff):+.1f}. Monterey by itself, spring below autumn in the mean and in two of three:", "yes" if np.mean(diff) < 0 and sum(d < 0 for d in diff) >= 2 else "no", "(opposite seasons need the rule for Oregon too)")
    print(f"without June 2017, when the hydrophone was replaced: {c['2017 spring'] - c['2016 autumn']:+.1f} points")


def power(times=4000):
    """Runs of days as they follow each other in the files of T-1778's autumn of 2023 and spring of 2024 (the last is followed by the first), one hydrophone alone, days and files as many as in slots.csv"""
    f = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
    f = f.assign(yes=f.train_105 * (1 - f.knocking_105))
    old = {s: f[f["sample"] == s].groupby("date").yes.mean() for s in ("autumn", "spring")}
    old["autumn"] = old["autumn"][old["autumn"].index >= "2023-10-01"]
    print("autumn 2023 and spring 2024:", {k: f"{100 * v.mean():.1f}% on {len(v)} days" for k, v in old.items()})
    files = pd.read_csv(HERE / "slots.csv").groupby(["season", "date"]).size()

    def season(r, n, part, block, kept=1):
        """A share for each of the days of n: runs of days, a part of the runs from the spring and the rest from the autumn. Of the files with a whale a part is kept"""
        p = []
        while len(p) < len(n):
            v = old["spring" if r.random() < part else "autumn"].to_numpy()
            p += v[(r.integers(len(v)) + np.arange(block)) % len(v)].tolist()
        return 100 * np.mean(r.binomial(n, kept * np.array(p[: len(n)])) / n)

    for name, a, b, kept in (
        ("no difference, both half and half", 0.5, 0.5, 1),
        ("no difference, both as in the autumn", 0, 0, 1),
        ("no difference, both as in the spring", 1, 1, 1),
        ("half of the difference of 2023 to 2024", 0.25, 0.75, 1),
        ("the difference of 2023 to 2024", 0, 1, 1),
        ("no difference, but a quarter of the files with a whale missed in autumn", 0.5, 0.5, 0.75),
        ("no difference, but half of them missed in autumn", 0.5, 0.5, 0.5),
    ):
        held = []
        for block in (5, 10, 20):
            r = np.random.default_rng([520, block])
            held.append(100 * np.mean([verdict([season(r, files[y].to_numpy(), b, block) - season(r, files[x].to_numpy(), a, block, kept) for x, y in PAIRS]) for _ in range(times)]))
        print(f"{name}: holds in " + ", ".join(f"{h:.1f}" for h in held) + "% with runs of 5, 10 and 20 days", flush=True)


if __name__ == "__main__":
    {"power": power, "oregon": oregon, "judged": judged, "both": both}[sys.argv[1]](*sys.argv[2:])
