"""Do the density maps of sperm whales know when, or only where? plan.md says what is counted

    python3 when.py months SpermWhale_5minBin.csv     what the recorders heard, month by month -> months.csv. The table: doi.org/10.6076/D1WS32, a copy at zenodo.org/records/10017459
    python3 when.py maps FOLDER                       the maps at the places -> maps.csv. FOLDER: Rasters of EC_Sperm_whale_v8.1.zip, seamap.env.duke.edu/models/Duke/EC. Needs rasterio
    python3 when.py score                             the count of the plan
    python3 when.py spring                            looked at after the count: spring year by year, the range that the map gives itself, and the map farther out
    python3 when.py made                              made-up recorders whose answer is known, and how often the rule speaks by chance

months, score and spring with the word mended behind them: the same with the days left out for which the table has zeros and no data (EMPTY, found after the count) -> months-mended.csv

Needs numpy and pandas"""

import pathlib
import sys

import numpy as np
import pandas as pd

import empty

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS = {"WAT_HZ": "Heezen Canyon", "WAT_OC": "Oceanographer Canyon", "WAT_NC": "Nantucket Canyon", "WAT_BC": "Babylon Canyon", "WAT_WC": "Wilmington Canyon", "NFC": "Norfolk Canyon", "HAT": "Cape Hatteras", "WAT_GS": "Gulf Stream", "WAT_BP": "Blake Plateau",
           "WAT_BS": "Blake Spur", "JAX": "Jacksonville"}
CLICKS, PIECES, DAYS = 20, 288, 15  # clicks in a piece of five minutes, pieces of a whole day, whole days of a month
MOVED = "2017-05-10"  # first whole day at the new place off Cape Hatteras
RADII = {"cell": 0, "km10": 10, "km20": 20, "km50": 50, "km100": 100}
EMPTY = {x.column: (x.first, x.last) for x in empty.LIST.itertuples() if x.column != "all"}  # found after the count: zeros on days for which the table has no data, empty.csv
mended = ""  # or "-mended"
SEASONS = {"winter": (12, 1, 2), "spring": (3, 4, 5), "summer": (6, 7, 8), "autumn": (9, 10, 11)}


# ---- the tables

def years(k):
    """Years of a place: twelve months in a row with enough days, from the first one on, without overlap. The rest gets -1"""
    k = k.sort_values("month").copy()
    n, run, out = 0, [], pd.Series(-1, k.index)
    for i, m in zip(k.index, k.month):
        run = run + [i] if not run or m == k.month[run[-1]] + 1 else [i]
        if len(run) == 12:
            out[run], n, run = n, n + 1, []
    k["year"] = out
    return k


def months(*bins, clicks=CLICKS, name="months"):
    """More than one table: a piece counts if one of them has enough clicks"""
    d = pd.read_csv(bins[0])
    for f in bins[1:]:
        e = pd.read_csv(f)
        assert (e.Bin == d.Bin).all() and (e[list(COLUMNS)].isna() == d[list(COLUMNS)].isna()).all(axis=None)
        d[list(COLUMNS)] = np.maximum(d[list(COLUMNS)], e[list(COLUMNS)])
    t = pd.to_datetime(d.Bin, format="%d-%b-%Y %H:%M:%S")
    if mended:
        d = empty.mend(d)
    day = t.dt.normalize()
    out = []
    for column, place in COLUMNS.items():
        g = d[column].groupby(day).agg(pieces="count", heard=lambda x: (x >= clicks).sum())
        g = g[g.pieces == PIECES]
        g = g[g.index >= MOVED] if column == "HAT" else g
        m = g.groupby(g.index.to_period("M")).agg(days=("pieces", "size"), index=("heard", lambda x: x.mean() / PIECES), by_day=("heard", lambda x: (x > 0).mean())).rename_axis("month").reset_index()
        out.append(years(m[m.days >= DAYS].assign(place=place)))
    pd.concat(out)[["place", "month", "year", "days", "index", "by_day"]].round(6).to_csv(HERE / f"{name}{mended}.csv", index=False)


def maps(folder, name="maps.csv"):
    import rasterio
    from rasterio.warp import transform

    p = pd.read_csv(HERE / "places.csv").query("counted == 'yes'").groupby("place", sort=False).agg(region=("region", "first"), latitude=("latitude", "mean"), longitude=("longitude", "mean")).reset_index()
    out = []
    for month in range(1, 13):
        read = {}
        for kind in ("density", "5_percent", "95_percent"):
            with rasterio.open(next(pathlib.Path(folder).glob(f"*_v[0-9]*_{kind}_month{month:02d}.img"))) as r:
                read[kind], back, crs = r.read(1, masked=True), ~r.transform, r.crs
        a = read["density"]
        x, y = transform("EPSG:4326", crs, p.longitude.tolist(), p.latitude.tolist())
        row, column = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        for i, (u, v) in enumerate(zip(x, y)):
            c, w = back * (u, v)
            far = np.hypot(column + 0.5 - c, row + 0.5 - w) * 5  # km, cells of 5 km
            near = {name: (far == far.min()) if km == 0 else far <= km for name, km in RADII.items()}
            out.append((p.place[i], p.region[i], month, *(float(a[n].mean()) for n in near.values()), *(float(read[k][near["km10"]].mean()) for k in ("5_percent", "95_percent")), int((near["km10"] & ~np.ma.getmaskarray(a)).sum())))
    pd.DataFrame(out, columns=["place", "region", "month", *RADII, "low10", "high10", "cells10"]).round(6).to_csv(HERE / name, index=False)


def load(index="index", radius="km10", least=2, tables=("months", "maps.csv")):
    """heard: place -> year -> twelve values, January first. density: place -> twelve values. region: place -> region"""
    k, d = pd.read_csv(HERE / f"{tables[0]}{mended}.csv").query("year >= 0"), pd.read_csv(HERE / tables[1])
    k["m"] = k.month.str[5:].astype(int)
    heard = {p: {y: g.sort_values("m")[index].to_numpy() for y, g in x.groupby("year")} for p, x in k.groupby("place", sort=False)}
    heard = {p: v for p, v in heard.items() if len(v) >= least}
    return heard, {p: d[d.place == p].sort_values("month")[radius].to_numpy() for p in heard}, d.drop_duplicates("place").set_index("place").region.to_dict()


# ---- the count

def rho(x, y):
    x, y = pd.Series(np.asarray(x, float)).rank(), pd.Series(np.asarray(y, float)).rank()
    return np.corrcoef(x, y)[0, 1] if x.nunique() > 1 and y.nunique() > 1 else np.nan


def timing(heard, density, region):
    """For each year of each place: its rank correlation with the map there, with its own other years, and with the mean calendar of the map in the other regions"""
    part = {r: np.mean([density[p] / density[p].mean() for p in heard if region[p] == r], 0) for r in dict.fromkeys(region[p] for p in heard)}
    out = []
    for p, ys in heard.items():
        common = np.mean([v for r, v in part.items() if r != region[p]], 0) if len(part) > 1 else np.ones(12)  # one region alone has no other
        for y, a in ys.items():
            rest = [b for z, b in ys.items() if z != y]
            out.append((region[p], p, y, rho(a, density[p]), rho(a, np.mean(rest, 0)) if rest else np.nan, rho(a, common)))
    return pd.DataFrame(out, columns=["region", "place", "year", "chart", "itself", "common"])


def even(t):
    """Years of a place, places of a region, regions: each counts the same"""
    return t.groupby(["region", "place"])[["chart", "itself", "common"]].mean().groupby("region").mean().mean()


def without(r, heard, density, region):
    """The same with a region left out, its map too"""
    return even(timing({p: v for p, v in heard.items() if region[p] != r}, density, region))


def verdict(heard, density, region):
    v, less = even(timing(heard, density, region)), [without(r, heard, density, region) for r in {region[p] for p in heard}]
    if v.chart >= 0.3 and all(x.chart > 0 for x in less):
        knows = v.chart - v.common >= 0.1 and all(x.chart > x.common for x in less)
        return "HAS THE SEASON and knows the place" if knows else "HAS THE SEASON, one calendar for the coast would do"
    if v.itself >= 0.3 and v.chart <= 0.1 and all(x.itself > x.chart for x in less):
        return "MISSES a season that is there"
    return "MIXED"


def line(name, v):
    return f"   {name:<62} map {v.chart:+.2f}  itself {v.itself:+.2f}  common calendar {v.common:+.2f}"


def show(name, heard, density, region):
    t = timing(heard, density, region)
    print(line(name, even(t)) + f"   {len(heard)} places, {t.chart.notna().sum()} of {len(t)} years: {verdict(heard, density, region)}")
    return t


def ratios(x):
    """Mean of each season as a multiple of the mean of the twelve months, January first"""
    return {s: np.mean([x[m - 1] for m in ms]) / np.mean(x) for s, ms in SEASONS.items()}


def size(ys, chart):
    """The strongest and the weakest season of a place, chosen in its other years: in the year left out, and on the map"""
    out = []
    for y, a in ys.items():
        rest, here, there = ratios(np.mean([b for z, b in ys.items() if z != y], 0)), ratios(a), ratios(chart)
        top, low = max(rest, key=rest.get), min(rest, key=rest.get)
        out.append((here[top], here[low], there[top], there[low]))
    return np.mean(out, 0)


def score():
    data = heard, density, region = load()
    print("RANK CORRELATION OF THE TWELVE MONTHS OF A YEAR AT A RECORDER with the map there, with the other years there, with the mean calendar of the map in the other regions")
    t = show("ALL, regions the same", *data)
    for r in t.region.unique():
        print(line(f"   without the {r}", without(r, *data)))
    for (r, p), x in t.groupby(["region", "place"], sort=False):
        print(line(f"   {r}: {p}", x[["chart", "itself", "common"]].mean()) + "   years with the map: " + " ".join(f"{y:+.2f}" for y in x.chart))
    print("ANSWER by the rule of the plan:", verdict(*data))
    turned = [even(timing(heard, {p: np.roll(d, s) for p, d in density.items()}, region)).chart for s in range(12)]
    print("   the map later by 0 to 11 months, the same everywhere:", " ".join(f"{x:+.2f}" for x in turned), f"  the true calendar is number {1 + sum(x > turned[0] for x in turned)} of 12")
    print("SEASONS: heard and (on the map), as multiples of the mean of the year at that place")
    rows = []
    for p, ys in heard.items():
        h, d = pd.DataFrame([ratios(a) for a in ys.values()]).mean(), pd.Series(ratios(density[p]))
        rows.append((region[p], h[d.idxmax()], d.max(), h[d.idxmin()], d.min(), *size(ys, density[p])))
        print(f"   {p:<20}" + "  ".join(f"{s} {h[s]:.2f} ({d[s]:.2f})" for s in SEASONS) + f"   heard {np.mean(list(ys.values())):.1%} of the time. On the map most in {d.idxmax()}, fewest in {d.idxmin()}. Heard most in {h.idxmax()}, fewest in {h.idxmin()}")
    s = pd.DataFrame(rows, columns=["region", "top", "map_top", "low", "map_low", "loud", "quiet", "map_loud", "map_quiet"]).groupby("region").mean().mean()
    print(f"   season with most on the map: heard {s.top:.2f} (map {s.map_top:.2f}). With fewest: heard {s.low:.2f} (map {s.map_low:.2f})")
    print(f"   season that was strongest in the other years of the place: heard {s.loud:.2f} (map {s.map_loud:.2f}). Weakest: heard {s.quiet:.2f} (map {s.map_quiet:.2f})")
    print(f"WHERE: rank correlation of yearly means between the {len(heard)} places {rho([np.mean(list(y.values())) for y in heard.values()], [density[p].mean() for p in heard]):+.2f}")
    print("OTHER READINGS")
    show("the cell of the recorder alone", *load(radius="cell"))
    show("20 km", *load(radius="km20"))
    show("days with a whale", *load(index="by_day"))
    show("with the three places that have one whole year", *load(least=1))


def spring():
    heard, density, region = load(least=1)
    wide = {r: load(radius=r, least=1)[1] for r in ("km50", "km100", "low10", "high10")}
    mean = lambda x, s: np.mean([x[m - 1] for m in SEASONS[s]])
    letters = "JFMAMJJASOND"
    print("SPRING, LOOKED AT AFTER THE COUNT. March to May as a multiple of the year's mean at the place")
    for p, ys in heard.items():
        d, h = density[p], np.mean([a / a.mean() for a in ys.values()], 0)
        top = lambda x: "".join(letters[i] if v == x.max() else "." for i, v in enumerate(x))
        print(f"   {region[p]:<7}{p:<21} heard, year by year {' '.join(f'{ratios(a)['spring']:.2f}' for a in ys.values()):<15} map {ratios(d)['spring']:.2f}, within 50 km {ratios(wide['km50'][p])['spring']:.2f}, 100 km {ratios(wide['km100'][p])['spring']:.2f}"
              + f"   month of most: heard {top(h)}, map {top(d)}, month of fewest on the map {top(-d)}")
    north = [p for p in heard if region[p] == "north"]
    print(f"   north: {sum(ratios(a)['spring'] > 1 for p in north for a in heard[p].values())} of {sum(len(heard[p]) for p in north)} years with more than the mean heard in spring, {sum(ratios(density[p])['spring'] < 1 for p in north)} of {len(north)} places with less than the mean on the map")
    k = pd.read_csv(HERE / f"months{mended}.csv").set_index(["place", "month"])["index"]
    whole = [(p, y, k[p].reindex([str(m) for m in pd.period_range(f"{y}-06", f"{y + 1}-05", freq="M")])) for p in north for y in (2016, 2017, 2018)]
    whole = [(p, y, x[-3:].mean() / x.mean()) for p, y, x in whole if x.notna().all()]  # a year from June to May, its spring in one piece
    print("   north, spring in one piece, whole years from June to May: " + ", ".join(f"{p} {y + 1} {v:.2f}" for p, y, v in whole) + f". More than the mean in {sum(v > 1 for _, _, v in whole)} of {len(whole)}")
    some = {p: y for p, y in heard.items() if len(y) > 1}
    for r in dict.fromkeys(region[p] for p in some):
        moved = [np.mean([np.mean([rho(a, np.roll(density[p], -s)) for a in some[p].values()]) for p in some if region[p] == r]) for s in range(12)]
        print(f"   {r:<7}the map earlier by 0 to 11 months, places with two years or more: " + " ".join(f"{x:+.2f}" for x in moved))
    print("THE RANGE THAT THE MAP GIVES ITSELF: whales per 100 km2 within 10 km, 5% and 95%, means over the cells")
    for p in north:
        print(f"   {p:<21} " + "   ".join(f"{s} {mean(density[p], s):.2f} ({mean(wide['low10'][p], s):.2f} to {mean(wide['high10'][p], s):.2f})" for s in SEASONS)
              + f"   upper layer of spring over the lower one of summer by {mean(wide['high10'][p], 'spring') - mean(wide['low10'][p], 'summer'):+.2f}")


def made():
    rng, region = np.random.default_rng(1), dict(zip("abcdefgh", ["north"] * 4 + ["middle"] * 2 + ["south"] * 2))
    n, x = dict(zip("abcdefgh", (2, 2, 3, 3, 2, 3, 3, 3))), 2 * np.pi * np.arange(12) / 12
    season = lambda peak: 1 + 0.4 * np.cos(x - peak)
    hear = lambda truth, noise=0.3: {p: {y: np.maximum(d + rng.normal(0, noise, 12), 0) for y in range(n[p])} for p, d in truth.items()}
    own = {p: season(i * np.pi / 4) for i, p in enumerate(region)}
    for name, truth, chart, answer in (("each place has a season of its own, the map has it", own, own, "HAS THE SEASON and knows the place"),
                                       ("the map is half a year late", own, {p: np.roll(d, 6) for p, d in own.items()}, "MISSES a season that is there"),
                                       ("one season for the whole coast, the map has it", dict.fromkeys(region, season(0)), dict.fromkeys(region, season(0)), "HAS THE SEASON, one calendar for the coast would do")):
        h = hear(truth, 0.15)
        show(name, h, chart, region)
        assert verdict(h, chart, region) == answer
    peaks = dict(zip(("north", "middle", "south"), 2 * np.pi * np.array((0.13, 1.13, 5.84)) / 12))  # north and middle changed places, only the map of the south makes the common calendar look bad
    swapped = {p: season(peaks[{"north": "middle", "middle": "north"}.get(r, r)]) for p, r in region.items()}
    assert "knows the place" not in verdict(hear(swapped, 0), {p: season(peaks[r]) for p, r in region.items()}, region)
    k = years(pd.DataFrame(dict(month=[pd.Period("2016-05", "M") + i for i in range(36) if i != 13])))
    assert [str(g.month.min()) for y, g in k.groupby("year") if y >= 0] == ["2016-05", "2017-07"]
    print("HOW OFTEN THE RULE SAYS WHAT, in 500 made-up coasts each. Peaks of the year at random")
    for name, places, right in (("no season heard, the map has one for each place", None, False), ("a season for each place, the map has others", True, False), ("a season for each place, the map has it", True, True), ("one season for the coast, the map has another", False, False),
                                ("one season for the coast, the map has it", False, True)):
        said = []
        for _ in range(500):
            draw = lambda own: {p: season(q) for p, q in zip(region, rng.uniform(0, 2 * np.pi, 8) if own else np.full(8, rng.uniform(0, 2 * np.pi)))}
            truth = dict.fromkeys(region, np.ones(12)) if places is None else draw(places)
            said.append(verdict(hear(truth), truth if right else draw(places is None or places), region))
        print(f"   {name:<48}", ", ".join(f"{a} {b:.0%}" for a, b in pd.Series(said).value_counts(normalize=True).items()))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if "mended" in rest:
        rest.remove("mended")
        mended = "-mended"
    todo = {("months", 1): months, ("maps", 1): maps, ("score", 0): score, ("spring", 0): spring, ("made", 0): made}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
