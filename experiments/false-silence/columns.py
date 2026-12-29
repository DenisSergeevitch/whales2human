"""Do the columns of the Hawaiian table stand at the hours of the labels they were made from?

  python3 columns.py check LABELS TABLES       each column against its labels, before and after its counts are moved back, and the numbers of hours in the paper
  python3 columns.py mended LABELS TABLES      writes hawaii-hours.csv.gz: the whole table with the counts of the seven columns at their right hours, empty cells where a
                                               deployment has no file for a kind, and a column that tells where there are no labels or few
  python3 columns.py copy LABELS TABLES OUT    writes the three files of the table as they are, but for these columns. No row is left out
  python3 columns.py effect LABELS TABLES      what the slip does to the night, the months and the years off Hawaii Island
  python3 columns.py daily DAILY               whom do the author's daily counts of 2023 agree with, the released hours or the mended? DAILY is the folder with Hawaii_counts_finalData.csv and
                                               Manawai_counts_finalData.csv (doi 10.5061/dryad.3n5tb2rq4)

LABELS is the folder that `python3 labels.py get LABELS` fills, TABLES that of the three files of the table.
The slip: the columns look as if joined deployment by deployment in the order of the file names, and a deployment without a file for a kind passed over. All that came after it moved up by its hours."""

import pathlib
import sys
import numpy as np
import pandas as pd
from hawaii import DEPLOYMENTS, FEW, HERE, KINDS, MENDED, rows, silent, table
from labels import LETTERS, files, starts

SLIPPED = ["Pc", "Sb", "Tt_Pe", "Zc", "Ko"]  # at Hawaii all five, at Manawai Pc and Ko
LATE = {"Hawaii": [5, 6, 10, 17, 19, 23, 27, 29, 30], "Manawai": [9]}  # found by trying: in the later half of these the daily file has the hour from midnight on in the day before
CLASS = {"Pc": "3", "Sb": "4", "Gm": "5_6", "Tt_Pe": "9", "Md": "1", "Zc": "2", "St": "7_8", "Ko": "10"}
PAPER = {  # hours with the kind that went into the models of the paper of 2023, its Table 3
    "Hawaii": dict(Pc="141", Sb="1036", Gm="3843", Tt_Pe="678", Md="1836", Zc="234", St="17509", Ko="1612"),
    "Kauai": dict(Pc="480", Sb="4038", Gm="546", Tt_Pe="436", Md="346", Zc="<100", St="2049", Ko="170"),
    "Manawai": dict(Pc="<100", Sb="1558", Gm="358", Tt_Pe="745", Md="5343", Zc="1095", St="1233", Ko="162"),
}


def columns(folder, tables):
    """for each site and kind: the table's rows, the rows of each deployment, the column, the number of labels in each hour, the column with its counts moved back, the deployments without a file,
    and the move itself: which row each count stands in, and in which it belongs"""
    have = files(folder)
    for site, letter in LETTERS.items():
        t = table(tables, site)
        r = rows(t)
        order = sorted(r, key=lambda n: have[f"{letter}{n:02d}", "11"].name)
        for kind, c in CLASS.items():
            v, labels, back = t[f"{kind}_counts"].to_numpy(), np.zeros(len(t), int), np.zeros(len(t))
            none = [n for n in order if (f"{letter}{n:02d}", c) not in have]
            for n in order:
                if n not in none:
                    s = starts(have[f"{letter}{n:02d}", c]).floor("h").value_counts()
                    labels[r[n]] = s.reindex(pd.DatetimeIndex(t.t.to_numpy()[r[n]]), fill_value=0).to_numpy()
            belongs = np.concatenate([r[n] for n in order if n not in none])
            stands, rest = np.split(np.concatenate([r[n] for n in order]), [len(belongs)])
            assert not v[rest].any()  # the slip leaves zeros at the end
            back[belongs] = v[stands]
            yield site, kind, t, r, v, labels, back, none, (stands, belongs)


def check(folder, tables):
    paper = []
    for site, kind, t, r, v, labels, back, none, _ in columns(folder, tables):
        x, y, z = v > 0, labels > 0, back > 0
        print(f"{site:8} {KINDS[kind]:40} {x.sum():5} hours in the table, {y.sum():5} with a label, {(x & y).sum():5} the same", end="")
        print(f". Only in the table {(x & ~y).sum()}, only labels {(y & ~x).sum()}. No file of deployments {none}. With the counts moved back {(y != z).sum()} hours differ" if (x != y).any() else "")
        use = np.zeros(len(t), bool)
        for d in DEPLOYMENTS[(DEPLOYMENTS.site == site) & (DEPLOYMENTS.in_2023 == "yes")].itertuples():
            use[r[d.number]] = True
        use &= ~t.t.duplicated().to_numpy()
        paper.append(f"{site:8} {KINDS[kind]:40} paper {PAPER[site][kind]:>6}, labels {(y & use).sum():6}, table {(x & use).sum():6}")
    print("\nHours in the deployments of the paper, of an hour that stands twice the first row", *paper, sep="\n")


def slipped(folder, tables):
    return ((site, kind, t, r, v, labels, back, move) for site, kind, t, r, v, labels, back, none, move in columns(folder, tables) if ((v > 0) != (back > 0)).any())


def mended(folder, tables):
    out = {}
    for site in LETTERS:
        d = table(tables, site)
        d.insert(0, "site", site)
        d["effort"] = np.select([silent(d, site), d.deployment.isin(FEW.get(site, []))], ["no labels", "few labels"], "ok")
        out[site] = d.rename(columns={"t": "utc"} | {f"{k}_counts": k for k in KINDS}).assign(**{f"{k}_as_released": d[f"{k}_counts"] for k in SLIPPED})
    for site, kind, t, r, v, labels, back, none, _ in columns(folder, tables):
        if ((v > 0) != (back > 0)).any():
            out[site][kind] = back
        for n in none:
            out[site].loc[r[n], kind] = np.nan  # nobody can tell from the release, and a zero would say that it was not there
        if labels.any() and not v.any():
            out[site][kind] = np.nan  # goose-beaked whales at Kauai: the column is zero throughout, and there are labels
    a = pd.concat(out.values()).assign(noaa="not rated")
    for (site, n), g in pd.read_csv(HERE / "noaa.csv", parse_dates=["utc_from"]).groupby(["site", "deployment"]):
        x = (a.site == site) & (a.deployment == n)
        a.loc[x, "noaa"] = g.noaa.to_numpy()[np.maximum(np.searchsorted(g.utc_from, a.utc[x], side="right") - 1, 0)]
    have = files(folder)
    for g in pd.read_csv(HERE / "gaps.csv", parse_dates=["from_utc", "to_utc"]).itertuples():
        s = pd.DatetimeIndex(np.concatenate([starts(f) for (n, _), f in have.items() if n == f"{LETTERS[g.site]}{g.deployment:02d}"]))
        labelled = s[(s >= g.from_utc) & (s < g.to_utc)].floor("h").unique()
        if len(labelled) > 1:
            print(f"   {g.site} {g.deployment}, {g.from_utc} to {g.to_utc}: labels in {len(labelled)} hours, so there was sound that the archive does not have")
            continue
        x = (a.site == g.site) & (a.deployment == g.deployment) & (a.utc >= g.from_utc) & (a.utc + pd.Timedelta("1h") <= g.to_utc)
        a.loc[x & ~a.utc.isin(labelled), "effort"] = "no recording"
    a = a[["site", "deployment", "utc", "effort", "noaa", *KINDS, *(f"{k}_as_released" for k in SLIPPED)]]
    assert not a.drop(columns=list(KINDS)).isna().any(axis=None)
    a.to_csv(MENDED, index=False, date_format="%Y-%m-%d %H:%M", float_format="%g", compression={"method": "gzip", "mtime": 0})
    print(len(a), "rows.", a.groupby(["site", "effort"]).size().to_dict(), a.noaa.value_counts().to_dict())
    print("Empty cells:", {f"{site} {kind}": sorted(set(g.deployment[g[kind].isna()])) for site, g in a.groupby("site") for kind in KINDS if g[kind].isna().any()})


def daily(folder):
    """the author's daily counts against the hours summed by day of Hawaiian time, cell by cell"""
    hours = pd.read_csv(MENDED, parse_dates=["utc"])
    total = {}
    for site, late in LATE.items():
        d = pd.read_csv(pathlib.Path(folder) / f"{site}_counts_finalData.csv")
        d["day"], d["deployment"] = pd.Timestamp("1970-01-01") + pd.to_timedelta(d.day - 719529, unit="D"), d.dep.str.extract(r"(\d+)")[0].astype(int)
        d.loc[(site == "Hawaii") & d.day.between("2014-03-24", "2014-04-03"), "deployment"] = 17  # the file says 16, the counts are those of 17
        h = hours[hours.site == site].copy()
        h[[f"{k}_as_released" for k in KINDS if k not in SLIPPED]] = h[[k for k in KINDS if k not in SLIPPED]]
        local = h.utc - pd.Timedelta("10h")
        middle = local.groupby(h.deployment).transform(lambda x: x.min() + (x.max() - x.min()) / 2)
        back = h.deployment.isin(late) & (local.dt.hour == 0) & (local > middle)
        for name, day in (("by the clock", local.dt.normalize()), ("with that hour counted to the day before", (local - pd.to_timedelta(back.astype(int), unit="h")).dt.normalize())):
            s = h.groupby(["deployment", day.rename("day")])[[*KINDS, *(f"{k}_as_released" for k in KINDS)]].sum().reset_index()
            m = d.merge(s, on=["deployment", "day"], how="left", validate="1:1")
            for table_, tail in (("mended", ""), ("released", "_as_released")):
                x, y = m[[f"class{CLASS[k]}" for k in KINDS]].to_numpy(), m[[k + tail for k in KINDS]].to_numpy()
                assert not np.isnan(y).any()
                total[name, table_] = total.get((name, table_), 0) + np.array([x.size, (np.abs(x - y) > 0.05).sum(), ((x > 0) != (y > 0)).sum()])
    for (name, table_), (n, count, heard) in total.items():
        print(f"{table_:8} hours, {name}: of {n} days and classes {count} have another count, {heard} differ in heard or not heard")


def copy(folder, tables, out):
    raw = {site: pd.read_csv(pathlib.Path(tables) / f"{site}_allCounts.csv", dtype=str) for site in LETTERS}
    for site, kind, t, r, v, labels, back, _ in slipped(folder, tables):
        raw[site][f"{kind}_counts"] = [f"{x:.2f}" for x in back]
    pathlib.Path(out).mkdir(exist_ok=True)
    for site, d in raw.items():
        d.to_csv(pathlib.Path(out) / f"{site}_allCounts.csv", index=False)


def effect(folder, tables):
    """by Hawaiian time, night is 18:00 to 5:59"""
    away = []
    for site, kind, t, r, v, labels, back, (stands, belongs) in slipped(folder, tables):
        if site != "Hawaii":
            continue
        local = t.t - pd.Timedelta("10h")
        night, late = ((local.dt.hour >= 18) | (local.dt.hour < 6)).to_numpy(), (t.t >= "2017-07-01").to_numpy()
        far = np.abs((t.t.to_numpy()[belongs] - t.t.to_numpy()[stands]) / np.timedelta64(1, "D"))[(v[stands] > 0) & (stands != belongs)]
        away.append(far)
        print(f"{KINDS[kind]}: {len(far)} counts belong elsewhere, {far.min():.1f} to {far.max():.0f} days away, in the middle {np.median(far):.0f}")
        for name, z in (("in the table", v > 0), ("moved back  ", back > 0)):
            year, month = (100 * pd.Series(z).groupby(x.to_numpy()).mean() for x in (local.dt.year, local.dt.month))
            print(f"   {name} at night {z[night].sum() / z.sum():.0%}, from July 2017 on {z[night & late].sum() / z[late].sum():.0%} of {z[late].sum()}")
            print("          % of the hours of each year: ", " ".join(f"{a} {b:.1f}" for a, b in year.items()), "| of each month:", " ".join(f"{b:.1f}" for b in month))
    away = np.concatenate(away)
    print(f"all five: {len(away)} counts, {away.min():.1f} to {away.max():.0f} days away, in the middle {np.median(away):.0f}")


if __name__ == "__main__":
    {"check": check, "mended": mended, "copy": copy, "effect": effect, "daily": daily}[sys.argv[1]](*sys.argv[2:])
