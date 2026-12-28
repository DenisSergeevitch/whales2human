"""Pace by day off eastern Canada, counted again from recordings.csv.gz alone. Needs numpy, no download.

  python3 -I recount.py           both ranges, the lower end, the stations by year and their spread. Under a minute
  python3 -I recount.py weeks     the sums of every week that go into the two ranges, as CSV
  python3 -I recount.py score     the unchanged scorer day_pace.py on this table: the text of score.txt

The first two use no other file and none of the functions of day_pace.py. The rules are those of plan.md.
"""
import csv
import datetime
import gzip
import hashlib
import io
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS = "recording station deployment week solar_hour shots unreadable whale_minutes steady pace loudness asked_minutes second_minutes use".split()
EAST = {"386": -54.19047, "507": -54.19012, "376": -53.46022, "504": -53.46050, "377": -49.19638, "506": -49.19592,
        "384": -53.27441, "510": -53.27477, "383": -48.73373, "505": -48.73358, "385": -49.38087, "509": -46.52543}
LINE = np.log(1 - 0.035)  # 5% as one hydrophone may show it
NOISY_DAY, NOISY_EVENING, COMPANY = 0.0055, 0.0032, 0.18
DRAWS, TURNS = 4000, 5000

def columns(text):
    rows = list(csv.DictReader(io.StringIO(text)))
    d = {name: np.array([r[name] for r in rows]) for name in COLUMNS}
    for name in COLUMNS[3:-1]:
        d[name] = np.array([float(v) if v else np.nan for v in d[name]])
    new_year = datetime.datetime(2016, 1, 1)
    begin = [(datetime.datetime.strptime(s.split(".")[2], "%Y%m%dT%H%M%SZ") - new_year).total_seconds() for s in d["recording"]]
    d["t"] = np.array(begin) / 3600 + 339 / 3600  # h, the middle of the recording
    solar = d["t"] + np.array([EAST[v] for v in d["deployment"]]) / 15
    d["solar"] = solar % 24
    d["share"] = np.divide(d["second_minutes"], d["asked_minutes"], out=np.full(len(rows), np.nan), where=d["asked_minutes"] > 0)
    d["place"] = np.array([f"{s} {v}" for s, v in zip(d["station"], d["deployment"])])
    for name, hours, long in (("block", d["t"], 168), ("month", d["t"], 672), ("day", solar, 24)):
        d[name] = np.array([f"{v} {int(t // long)}" for v, t in zip(d["place"], hours)])
    return d

def quiet_hour(d):
    """Fewer than 8 shots in the recording and in all of the hour before it, of which three recordings or more are there."""
    out = np.zeros(len(d["t"]), bool)
    for v in np.unique(d["place"]):
        k = np.flatnonzero(d["place"] == v)
        for i, first in enumerate(np.searchsorted(d["t"][k], d["t"][k] - 1.05)):
            out[k[i]] = d["unreadable"][k[i]] == 0 and i - first >= 3 and np.all(d["shots"][k[first:i + 1]] < 8)
    return out

def less_usual(d, value, among):
    """Each value less the mean of its deployment within 180 h, itself included, if there are five or more."""
    out = np.full(len(value), np.nan)
    for v in np.unique(d["place"][among]):
        k = np.flatnonzero(among & (d["place"] == v))
        near = abs(d["t"][k][:, None] - d["t"][k]) < 180
        out[k] = np.where(near.sum(1) >= 5, value[k] - near @ value[k] / near.sum(1), np.nan)
    return out

def both(d):
    pace = less_usual(d, d["pace"], np.isfinite(d["pace"]) & quiet_hour(d))
    return pace, less_usual(d, d["share"], np.isfinite(d["share"]))

def uses(d):
    """What a recording counts for. If for nothing, the first reason."""
    pace, second = both(d)
    shots, few = d["shots"] >= 8, d["whale_minutes"] < 3
    return np.select([np.isfinite(pace), np.isfinite(second), d["unreadable"] == 1, shots & few, few, shots & ~(d["asked_minutes"] > 0),
                      ~shots & ~(d["steady"] >= 60), ~shots & ~quiet_hour(d)],
                     ["pace", "second whale", "no: unreadable", "no: shots, whale in under 3 minutes", "no: whale in under 3 minutes", "no: shots, but no clear row of 20",
                      "no: under 60 steady intervals", "no: shots or gaps in the hour before"], "no: under 5 neighbours")

def sides(solar):
    return (solar >= 6) & (solar < 15), (solar >= 18) & (solar < 24)

def weeks(d, y, keep=True):
    """For every week of a deployment: number and sum by day, number and sum in the evening."""
    ok = keep & np.isfinite(y)
    names, g = np.unique(d["block"], return_inverse=True)
    s = np.array([np.bincount(g, v, len(names)) for m in sides(d["solar"]) for v in (ok & m, np.where(ok & m, y, 0))])
    some = s[0] + s[2] > 0
    return names[some], s[:, some]

def difference(s):
    """Mean by day less mean in the evening, its 95% range from whole weeks drawn, and the counts."""
    mean = lambda s: s[1] / s[0] - s[3] / s[2]
    n = s.shape[1]
    drawn = np.random.default_rng(0).integers(n, size=(DRAWS, n))
    with np.errstate(all="ignore"):
        low, high = np.nanpercentile(mean([v[drawn].sum(1) for v in s]), [2.5, 97.5])
    return mean(s.sum(1)), low, high, int(s[0].sum()), int(s[2].sum()), n

def percent(r):
    return "{:+.1f}% ({:+.1f} to {:+.1f})".format(*(100 * np.expm1(v) for v in r[:3]))

def answer(pace, company, slow):
    """The lower end after both corrections, and the answer by the rule of the plan."""
    lower = pace[1] + min(0, COMPANY * company[1]) - NOISY_EVENING
    if pace[5] < 10:
        return lower, "no verdict"
    if pace[1] > 0:
        return lower, "the opposite" if lower > 0 else "not clear"
    if pace[2] < 0 and (pace[2] + max(0, COMPANY * company[2]) >= -NOISY_DAY or slow[2] >= -NOISY_DAY):
        return lower, "not clear"
    if pace[2] < 0:
        return lower, "yes, but under 5%" if lower > LINE else "yes"
    return lower, "no" if lower > LINE else "not clear"

def spread(name, d, y, among=True, drop=None, block="block", late=0, alike=False):
    """How far apart are the stations, and how far if the hours of each week are turned by one random amount?

    A station in `drop` is left out only after its weeks have got their turns, as in after.py.
    """
    k = among & np.isfinite(y)
    y, solar = y[k], d["solar"][k] + late
    names, station = np.unique(d["station"][k], return_inverse=True)
    _, b = np.unique(d[block][k], return_inverse=True)
    left = names != drop
    weight = np.ones(left.sum()) if alike else np.bincount(station)[left]
    def apart(solar):
        day, evening = (np.bincount(station[m], y[m], len(names)) / np.maximum(np.bincount(station[m], minlength=len(names)), 1) for m in sides(solar))
        v = (day - evening)[left]
        return np.sqrt(np.average((v - np.average(v, weights=weight)) ** 2, weights=weight))
    r = np.random.default_rng(0)
    real, chance = apart(solar % 24), np.array([apart((solar + r.uniform(0, 24, b.max() + 1)[b]) % 24) for _ in range(TURNS)])
    print(f"  {name:44s} apart by {real:.3f}, by chance {np.median(chance):.3f}, 95% below {np.quantile(chance, 0.95):.3f}, as far or farther {(chance >= real).sum()}")

def report(d):
    pace, second = both(d)
    print("What the recordings count for")
    for name, n in zip(*np.unique(d["use"], return_counts=True)):
        print(f"  {name:40s} {n:6d}")
    print("  as worked out here from the other columns:", "the same in every row" if np.array_equal(uses(d), d["use"]) else "NOT THE SAME")

    r, c = difference(weeks(d, pace)[1]), difference(weeks(d, second)[1])
    slow = difference(weeks(d, pace, d["pace"] < np.log(1.4))[1])
    lower, verdict = answer(r, c, slow)
    print("\nAll six stations, by day less in the evening")
    print(f"  time between clicks   {percent(r)}, logarithm {r[0]:+.6f} ({r[1]:+.6f} to {r[2]:+.6f}), {r[3]} recordings by day, {r[4]} in the evening, {r[5]} weeks")
    print(f"  second whale          {100 * c[0]:+.1f} points ({100 * c[1]:+.1f} to {100 * c[2]:+.1f}), share {c[0]:+.6f} ({c[1]:+.6f} to {c[2]:+.6f}), {c[3]} by day, {c[4]} in the evening, {c[5]} weeks")
    print(f"  lower end             {r[1]:+.6f} {min(0, COMPANY * c[1]):+.6f} for company {-NOISY_EVENING:+.6f} for noise = {lower:+.6f}")
    print(f"  line of 5%            {LINE:+.6f}, room {lower - LINE:+.6f} -> {verdict}")

    print("\nEach station, both years and each")
    first = {s: d["deployment"][d["station"] == s][0] for s in np.unique(d["station"])}
    year = d["deployment"] == np.array([first[s] for s in d["station"]])
    total = np.zeros(3, int)
    for s in first:
        for name, k in ((s, True), (f"  first year, {first[s]}", year), ("  second year, " + d["deployment"][(d["station"] == s) & ~year][0], ~year)):
            v = difference(weeks(d, pace, (d["station"] == s) & k)[1])
            total += v[3:] if name != s else (0, 0, 0)
            print(f"  {name:22s} {percent(v):26s} {v[3]:5d} by day, {v[4]:5d} in the evening, {v[5]:3d} weeks")
    print("  the twelve together: {} by day, {} in the evening, {} weeks".format(*total))

    print(f"\nAre the stations apart by more than chance? All hours of a week of a deployment turned by one random amount, {TURNS} times")
    spread("six stations", d, pace)
    spread("six stations, each day turned by itself", d, pace, block="day")
    for h in (2.5, 3, 3.5, 4):
        spread(f"six stations, names {h} hours behind", d, pace, late=h)
    spread("without station 16", d, pace, drop="stn16")
    spread("without station 16, each day by itself", d, pace, drop="stn16", block="day")
    spread("without station 16, four weeks together", d, pace, drop="stn16", block="month")
    spread("without station 16, stations weighted alike", d, pace, drop="stn16", alike=True)
    spread("without station 16, first year", d, pace, year, drop="stn16")
    spread("without station 16, second year", d, pace, ~year, drop="stn16")

def print_weeks(d):
    print("measure,station,deployment,week,recordings_by_day,sum_by_day,recordings_in_evening,sum_in_evening")
    for measure, y in zip(("pace", "second whale"), both(d)):
        names, s = weeks(d, y)
        for name, (n, by_day, m, evening) in zip(names, s.T):
            print(measure, *name.split(), int(n), repr(float(by_day)), int(m), repr(float(evening)), sep=",")

def scorer(d):
    sys.path.insert(0, str(HERE))
    import day_pace

    free = (d["shots"] < 8) & (d["unreadable"] == 0)
    day_pace.score(dict(station=d["station"], device=d["deployment"], unit=d["place"], t=d["t"], solar=d["solar"], day=d["day"], free=free, calm=quiet_hour(d),
                        pace=d["pace"], loud=d["loudness"], company=d["share"]))

if __name__ == "__main__":
    text = gzip.decompress((HERE / "recordings.csv.gz").read_bytes())
    table = columns(text.decode())
    if "weeks" in sys.argv:
        print_weeks(table)
    elif "score" in sys.argv:
        scorer(table)
    else:
        print(f"recordings.csv: {len(table['t'])} recordings, SHA-256 of the unpacked text {hashlib.sha256(text).hexdigest()}\n")
        report(table)
