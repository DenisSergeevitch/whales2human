"""The lists of days, the proof of the copy, and the count

    python3 count.py draw TABLES.zip            writes the three lists of days
    python3 count.py proof OUT TABLES.zip       does the copy agree with the authors' tables, day by day?
    python3 count.py tell OUT TABLES.zip IN     2016 with the detector of the other years, once every day is there and the proof holds

TABLES.zip is Zenodo 7860426. IN holds presence.csv, NPTZ_monthly_new.csv and recording_time.mat of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4
"""

import pathlib
import re
import sys
import zipfile

import numpy as np
import pandas as pd
import scipy.io

import detector as d

HERE = pathlib.Path(__file__).resolve().parent
HARD = "2015-08-03 2015-08-04 2016-05-03 2016-09-20 2017-01-25 2017-03-11 2018-07-13".split()  # picked from the tables by GPT-6.3 Astra
USED = "2016-02-10 2018-02-18".split()  # the program was tried on these
BY_HAND = "2016-01-30 2016-02-16 2016-03-01 2016-04-15 2016-05-19 2016-06-13 2016-07-20 2016-08-25 2016-09-16 2016-10-04 2016-11-11 2016-12-09".split()
HEARD_BY_HAND = "2016-01-30 2016-02-16 2016-03-01 2016-06-13 2016-10-04".split()  # manual_audit_daily.csv of the authors


class Tables:
    def __init__(self, path):
        self.zip = zipfile.ZipFile(path)
        self.names = {f"{m[1]}-{m[2]}-{m[3]}": n for n in self.zip.namelist() if (m := re.search(r"/data/BLED/.*MARS-(\d{4})(\d\d)(\d\d)T.*txt$", n))}

    def finds(self, day, k):
        """Start and length of each find in frames"""
        rows = [r.split("\t") for r in self.zip.read(self.names[day]).decode().splitlines() if "\tSpectrogram 1\t" in r]
        t = np.array([[float(r[3]), float(r[4])] for r in rows]).reshape(-1, 2) * d.RATE
        return np.rint((t[:, 0] - (k["W"] - 1) / 2) / k["hop"]).astype(int), np.rint((t[:, 1] - t[:, 0]) / k["hop"]).astype(int)


def draw(tables):
    days = sorted(Tables(tables).names)
    r = np.random.default_rng(2016)
    free = [x for x in days if x not in HARD + USED]
    first = [x for x in free if "2015-08" <= x < "2016" or "2017" <= x < "2017-06"]  # the hydrophone of 2016
    second = [x for x in free if "2017-07" <= x <= "2018-12-10"]  # its successor, up to the days that are reserved
    a, b = r.permutation(first)[:60].tolist(), r.permutation(second)[:60].tolist()
    write("days-proof.txt", HARD + a[:10] + b[:10])
    write("days-2016.txt", r.permutation([x for x in days if x[:4] == "2016"]).tolist())
    write("days-other.txt", a + b)


def write(name, days):
    (HERE / name).write_text("\n".join(days) + "\n")
    print(name, len(days))


def listed(name):
    return (HERE / name).read_text().split()


def rows(out, day, kind):
    """Equal distances in rows on a day, more than 0 is their yes"""
    return d.whales(d.begin(np.load(out / f"{day}.npz")[f"{kind}_start"], getattr(d, kind)))


def proof(out, tables):
    """The authors' detector of each day against their table. Shows nothing of the other detector"""
    t, good = Tables(tables), True
    for name, file, least in (("days of proof", "days-proof.txt", 1), ("2016 with its own settings", "days-2016.txt", 0.99), ("other years", "days-other.txt", 0.99)):
        days, there, same, theirs, ours, bad, flips = listed(file), 0, 0, 0, 0, [], []
        for day in days:
            if not (out / f"{day}.npz").exists():
                continue
            kind = "OLD" if day[:4] == "2016" else "NEW"
            k, z = getattr(d, kind), np.load(out / f"{day}.npz")
            start, length = t.finds(day, k)
            a, b = set(zip(start.tolist(), length.tolist())), set(zip(z[f"{kind}_start"].tolist(), z[f"{kind}_length"].tolist()))
            there, same, theirs, ours = there + 1, same + len(a & b), theirs + len(a), ours + len(b)
            if len(a & b) < 0.999 * max(len(a), len(b)):
                bad.append(f"{day} theirs {len(a)} ours {len(b)} same {len(a & b)}")
            if (d.whales(d.begin(np.sort(start), k)) > 0) != (rows(out, day, kind) > 0):
                flips.append(day)
        print(
            f"{name}: {there} of {len(days)} days, {same:,} finds the same of {theirs:,} theirs and {ours:,} ours, days below 99.9% {len(bad)}, yes or no different on {len(flips)}",
            *bad,
            *flips,
            sep="\n   ",
        )
        good &= there == len(days) and len(set(flips) | {x.split()[0] for x in bad}) <= (1 - least) * len(days)
    return good


def season(yes):
    month = yes.groupby(yes.index.str[:7]).mean() * 100
    by = month.groupby(month.index.str[5:]).mean()
    return by["01"] - by["07"]


def front(yes, folder):
    """Their Figure 6 for California: percent of the days of a month against the latitude of the line of 18 °C, as it is and without the usual season"""
    line = pd.read_csv(folder / "NPTZ_monthly_new.csv", encoding="utf-8-sig")
    line = pd.Series(line.nptz_lat.to_numpy(float), [f"{y}-{m:02d}" for y, m in zip(line.year, line.month)])
    month = yes.groupby(yes.index.str[:7]).mean() * 100
    line, usual = line[month.index], month.index.str[5:]
    return month.corr(line), (month - month.groupby(usual).transform("mean")).corr(line - line.groupby(usual).transform("mean"))


def hours(folder):
    """Recorded hours of each day"""
    m = scipy.io.loadmat(folder / "recording_time.mat")["D"][0, 0]
    return pd.Series(m[1][43].sum(axis=1) / 720, pd.to_datetime(m[4].ravel() - 719529, unit="D").strftime("%Y-%m-%d"))


def pairs(index, folder):
    """The same days of the calendar on the same hydrophone, August to December 2015 and January to May 2017 beside 2016, with 23 recorded hours or more on both"""
    h = hours(folder)
    full = set(h.index[h >= 23]) & set(index)
    return [(f"2016{x[4:]}", x) for x in sorted(full) if ("2015-08" <= x < "2016" or "2017" <= x < "2017-06") and f"2016{x[4:]}" in full]


def tell(out, tables, folder):
    if not proof(out, tables):
        raise SystemExit("The proof does not hold or days are missing. Nothing is told")
    days, p = listed("days-2016.txt"), pd.read_csv(folder / "presence.csv").set_index("date")
    new, old = (pd.Series({x: rows(out, x, k) for x in days}) for k in ("NEW", "OLD"))
    was, now = p.yn.reindex(days) > 0, new > 0
    n = int(now.sum())
    print(f"\n2016: whales on {int(was.sum())} of {len(days)} days as published ({100 * was.mean():.1f}%), on {n} with the detector of the other years ({100 * n / len(days):.1f}%)")
    print(f"      from yes to no {int((was & ~now).sum())}, from no to yes {int((~was & now).sum())}. Our copy with the settings of 2016: {int((old > 0).sum())} days")
    for y, g in p.groupby("year"):
        print(f"      {y}: {100 * g.yn.mean():.1f}% of {len(g)} days as published")
    print("BY THE RULE:", "2016 keeps the largest share of days with whales" if n >= 177 else "2016 does not have the largest share once all years are counted alike" if n <= 170 else "too close to call")
    both = pairs(p.index, folder)
    a, b = [x for x, _ in both], [x for _, x in both]
    print(f"Same hydrophone, same days of the calendar, {len(both)} pairs: 2016 {int(was[a].sum())} as published and {int(now[a].sum())} counted alike, 2015 and 2017 {int(p.yn[b].sum())}")
    print(f"      the lead of 2016 goes from {int(was[a].sum() - p.yn[b].sum())} to {int(now[a].sum() - p.yn[b].sum())} days")
    hand = pd.Series({x: x in HEARD_BY_HAND for x in BY_HAND})
    print(f"The authors' own ears on 12 days of 2016: agree with the settings of 2016 on {int((hand == was[BY_HAND]).sum())}, with those of the other years on {int((hand == now[BY_HAND]).sum())}")
    print("Distances in rows an hour as published, median: days that stay", round(p.rate.reindex(days)[was & now].median(), 1), "days that change", round(p.rate.reindex(days)[was & ~now].median(), 1))
    fresh = p.yn.copy()
    fresh[days] = now.astype(int)
    for name, yes in (("published", p.yn), ("2016 counted alike", fresh), ("without 2016", p.yn[p.year != 2016])):
        r, s = front(yes, folder)
        print(f"{name}: January less July {season(yes):.1f} points, Figure 6 for California r {r:.2f}, without the usual season {s:.2f}")
    pd.DataFrame({"published": was.astype(int), "counted_alike": now.astype(int), "in_rows_settings_of_2016": old, "in_rows_settings_of_other_years": new}).sort_index().to_csv(HERE / "2016.csv", index_label="date")
    other = [x for x in listed("days-other.txt") if (out / f"{x}.npz").exists()]
    for name, g in (("the hydrophone of 2016", [x for x in other if x < "2017-06"]), ("its successor", [x for x in other if x > "2017-06"])):
        if g:
            a, b = p.yn[g] > 0, pd.Series({x: rows(out, x, "OLD") > 0 for x in g})
            print(f"Other years, {name}: whales on {int(a.sum())} of {len(g)} days as published, on {int(b.sum())} with the settings of 2016, from no to yes {int((b & ~a).sum())}, from yes to no {int((a & ~b).sum())}")


if __name__ == "__main__":
    sys.exit({"draw": draw, "proof": proof, "tell": tell}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:])) is False)
