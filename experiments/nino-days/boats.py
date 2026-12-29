"""Were beaked whales off Hawaii Island met more in El Nino, by the boats and by the recorder? The same measures for both, and the same with the index of other years. Not planned.

  python3 boats.py HOURS NOAA    HOURS is hawaii-hours.csv.gz (experiments/false-silence, T-4540), NOAA the folder with meiv2.data. Reads three tables of the boats from the authors' repository, 15 MB

The boats: Barrios, Baird and Kratofil 2024 (doi 10.3354/meps14742), sightings and hours of effort in 45 field periods, 2002 to 2022. Their repository has no licence, so nothing of it is kept here.
The recorder: hours with the class off Hawaii Island, 2008 to 2019, in all deployments that have labels of the class. El Nino is an index of 0.5 or more, La Nina -0.5 or less, as in their paper. The range
leaves out one field period or one deployment at a time (approximate 95%, jackknife). The rank test is theirs: Kruskal and Wallis on the rates of the periods in the three phases."""

import pathlib
import sys
import numpy as np
import pandas as pd
from scipy import stats

FOLDER = "https://raw.githubusercontent.com/dannybarrios/enso_beaked/c2a87d44a894bb02ba412af886f1fb594ce81096/CSVs/"
WHALES = {
    "goose-beaked whale": ("goosebeaked", "Cuvier's beaked whale", "Zc"),
    "Blainville's beaked whale": ("Blainville", "Blainville's beaked whale", "Md"),
}
index = {}
for row in (x.split() for x in open(pathlib.Path(sys.argv[2]) / "meiv2.data")):
    if len(row) == 13 and row[0].isdigit():
        index |= {(int(row[0]), m): float(v) if float(v) > -99 else np.nan for m, v in enumerate(row[1:], 1)}


def phase(value):
    return np.select([value >= 0.5, value <= -0.5, value > -0.5], ["nino", "nina", "neutral"], "")


def rates(met, effort, unit, value):
    """how often in each phase, and El Nino over La Nina with its range"""
    d = pd.DataFrame({"met": np.asarray(met, float), "effort": np.asarray(effort, float), "unit": np.asarray(unit), "phase": phase(value)})
    s = d[d.phase != ""].groupby(["unit", "phase"])[["met", "effort"]].sum().unstack(fill_value=0)
    each = {p: (s["met"][p], s["effort"][p]) for p in ("nina", "neutral", "nino")}

    def ratio(keep):
        a, b, c, e = (x[keep].sum() for x in (*each["nino"], *each["nina"]))
        return a * e / (b * c) if b and c else np.nan

    r = ratio(np.ones(len(s), bool))
    j = np.log([ratio(np.arange(len(s)) != i) for i in range(len(s))])
    j = j[np.isfinite(j)]
    half = 1.96 * np.sqrt((len(j) - 1) / len(j) * ((j - j.mean()) ** 2).sum())
    return {p: 100 * m.sum() / e.sum() for p, (m, e) in each.items()}, (r, r * np.exp(-half), r * np.exp(half))


def rank(rate, value):
    p = phase(value)
    return stats.kruskal(*(rate[p == x] for x in ("nina", "neutral", "nino") if (p == x).any()))


def tell(name, met, effort, unit, value, year, month, shifts):
    per, (r, low, high) = rates(met, effort, unit, value)
    print(f"   {name}: La Nina {per['nina']:.2f}, neutral {per['neutral']:.2f}, El Nino {per['nino']:.2f}. El Nino over La Nina {r:.2f} ({low:.2f} to {high:.2f})")
    at = {k: np.array([index.get((y + k, m), np.nan) for y, m in zip(year, month)]) for k in [0, *shifts]}
    if shifts:
        x = {k: rates(met, effort, unit, v)[1][0] for k, v in at.items()}
        print(f"      with NOAA's index of today {x[0]:.2f}. As high in {sum(v >= x[0] for k, v in x.items() if k)} of {len(shifts)} other years")
    return at


boats = pd.read_csv(FOLDER + "hawaii_sighting_rates_by_consecutive_times_justsearching.csv")
seen = pd.read_csv(FOLDER + "Allsightings_biasremoved_perbelow30hradj_oneffort_375m_HI_Island.csv")
track = pd.read_csv(FOLDER + "Effort_Oct2022_GIS_Enso_comb_beaked_oneffort_375m_HI_Island.csv", usecols=["Date_", "Year", "month", "Time_min_sec"], dtype=str)
track = track.assign(day=pd.to_datetime(track.Date_, format="%m/%d/%Y"), line=track.index + 2).astype({"Year": int, "month": int})
seen = seen.assign(day=pd.to_datetime(seen.Date, format="%d-%b-%y"), line=seen.index + 2)

print(f"The search of the boats: {len(track):,} points, one every five minutes of search, {track.day.min().date()} to {track.day.max().date()}")
periods = track.groupby(["Year", "month"]).agg(points=("day", "size"), first=("day", "min"), last=("day", "max"), top=("line", "min"), end=("line", "max"))
assert (track.groupby("day")[["Year", "month"]].nunique() == 1).all(axis=None)  # no day belongs to two periods
own = periods.loc[list(zip(boats.year, boats.month))]
print(f"{len(boats)} field periods. In {(own.points.to_numpy() == boats.EffCount).sum()} the points of the same year and month are as many as stand behind the hours of the table")
for sighted, species, _ in WHALES.values():
    n = seen[seen.Species == species].groupby(["year", "month"]).size().reindex(own.index, fill_value=0)
    print(f"   {species}: in {(n.to_numpy() == boats[sighted]).sum()} periods the table counts the sightings that have the same year and month in the list")
home = periods.reindex(pd.MultiIndex.from_frame(seen[["year", "month"]]))
inside = (home["first"].to_numpy() <= seen.day) & (seen.day <= home["last"].to_numpy())
lost = seen[~inside].merge(track.groupby("day")[["Year", "month"]].first().rename(columns={"month": "Month"}), left_on="day", right_index=True, how="left")
print(f"{len(seen)} sightings, {inside.sum()} of them on a day within the period of their own year and month. The other {len(lost)}, by line of the list:")
for x in lost.itertuples():
    on = track[track.day == x.day]
    if on.empty:
        print(f"   {x.line}: {x.day.date()}, {x.Species}, month {x.month}. No search on this day, the points end on {track.day.max().date()}")
        continue
    p, start = periods.loc[x.Year, x.Month], pd.Timestamp(f"{x.day.date()} {seen.loc[x.Index, 'Start.time']}")
    far = (pd.to_datetime(on.Date_ + " " + on.Time_min_sec, format="%m/%d/%Y %H:%M") - start).abs().min()
    counted = ", ".join(f"{int(boats.loc[(boats.year == x.Year) & (boats.month == x.Month), k].iloc[0])} {s}" for k, s, _ in WHALES.values())
    print(
        f"   {x.line}: {start:%Y-%m-%d %H:%M}, {x.Species}, month {x.month}. {len(on)} points of search on this day (lines {on.line.min()} to {on.line.max()}), the nearest {far.seconds // 60} min away, all with the month {x.Month:.0f}"
    )
    where = f"The period {x.Year:.0f}, month {x.Month:.0f}: lines {p.top} to {p.end} of the search, {p.points:,} points or {p.points / 12:.0f} hours, {p['first'].date()} to {p['last'].date()}. The table counts {counted}"
print(where + ". Below each lost sighting is put into the period of its day")
uncued = seen[seen.Sighting_Cue != "Splash, blow, or fin"]
print("Without a visual cue, by which the paper chose:", ", ".join(f"{s}, {m}/{y}, cue '{c}'" for s, m, y, c in uncued[["Species", "month", "year", "Sighting_Cue"]].itertuples(index=False)), "\n")
hours = pd.read_csv(sys.argv[1], parse_dates=["utc"])
hours = hours[(hours.site == "Hawaii") & (hours.effort == "ok") & (hours.noaa != "unusable")]
for name, (sighted, species, heard) in WHALES.items():
    print(name)
    found = lost[(lost.Species == species) & lost.Year.notna()]
    n = len(found)
    back = boats[sighted] + [((found.Year == y) & (found.Month == m)).sum() for y, m in zip(boats.year, boats.month)]
    cued = back.copy()
    for s in uncued[uncued.Species == species].itertuples():
        cued -= (boats.year == s.year) & (boats.month == s.month)
    ways = [("as in their table", boats[sighted]), (f"with {n} lost sightings back", back)] + [("and without the one that has no visual cue", cued)] * bool((cued != back).any())
    for label, met in ways:
        at = tell(f"boats, sightings in 100 hours, {label}", met, boats.eff_hours, boats.index, boats.MEI.to_numpy(), boats.year, boats.month, [*range(-23, -1), *range(2, 5)])
        rate = (met / boats.eff_hours).to_numpy()
        h = {k: rank(rate, v).statistic for k, v in at.items()}
        print(
            f"      rank test of the three phases p {rank(rate, boats.MEI.to_numpy()).pvalue:.3f}, with NOAA's index of today {rank(rate, at[0]).pvalue:.3f}. As strong in {sum(v >= h[0] for k, v in h.items() if k)} of {len(h) - 1} other years"
        )
    labelled = hours[hours[heard].notna()]
    for label, out, shifts in ((f"in {labelled.deployment.nunique()} deployments", [], [*range(-29, -1), *range(2, 8)]), ("without Hawaii 10", [10], [])):
        h = labelled[~labelled.deployment.isin(out)]
        local = h.utc - pd.Timedelta(hours=10)
        season = local + pd.to_timedelta(np.where(local.dt.day >= 16, 20, 0), unit="D")
        value = np.array([index[y, m] for y, m in zip(season.dt.year, season.dt.month)])
        tell(f"recorder, hours of 100 with a click, {label}", h[heard] > 0, np.ones(len(h)), h.deployment, value, season.dt.year, season.dt.month, shifts)
