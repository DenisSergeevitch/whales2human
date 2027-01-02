"""A second reading of the same recorders: weekly hours with sperm whales and with Risso's dolphins in the laboratory's reports of 2018 to 2020, from the bars of their figures. Looked at after the counts

    python3 older.py read 632.pdf 640.pdf 629.pdf 634.pdf     technical memoranda of the Marine Physical Laboratory, sperm whales in figures 67 and 68, 67 and 68, 72, 69 -> older.csv, Risso's dolphins in 75 and 76, 75 and 76, 58, 55 -> older-risso.csv. Needs pdfimages (poppler) and pillow
    python3 older.py score                                    spring in this reading, in the table of Cohen and others, and on the map

cetus.ucsd.edu/docs/reports: MPLTM632-2018, MPLTM640-2020, MPLTM629-2018, MPLTM634-2019. Needs numpy, pandas and scipy"""

import pathlib
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

import when

HERE = when.HERE
HZ, OC, NC, BC, WC, NFC, GS, BP, BS = (when.COLUMNS[c] for c in ("WAT_HZ", "WAT_OC", "WAT_NC", "WAT_BC", "WAT_WC", "NFC", "WAT_GS", "WAT_BP", "WAT_BS"))
# report, page, picture on it, frame in pixels (top, foot, left, right), hours at the top, place
SPERM = [("632", 63, 0, 24, 327, 69, 1013, 90, HZ), ("632", 63, 1, 21, 325, 72, 1016, 90, NC), ("632", 63, 2, 35, 447, 102, 1404, 90, OC), ("632", 63, 3, 33, 449, 101, 1403, 90, BC),
          ("632", 64, 0, 37, 433, 91, 1393, 30, WC), ("632", 64, 1, 37, 419, 94, 1396, 30, BS), ("632", 64, 2, 28, 453, 81, 1383, 4, BP), ("632", 64, 3, 32, 445, 100, 1402, 30, GS),
          *(("640", 69, 0, t, f, 191, 1333, 50, p) for (t, f), p in zip(((33, 391), (471, 830), (910, 1268), (1349, 1707)), (HZ, OC, NC, BC))),
          *(("640", 70, 0, t, f, 191, 1333, h, p) for (t, f), h, p in zip(((33, 391), (471, 830), (910, 1268), (1349, 1707)), (50, 8, 8, 8), (WC, GS, BP, BS)))]
RISSO = [("632", 71, 0, 22, 313, 88, 1003, 100, HZ), ("632", 71, 1, 25, 314, 88, 1003, 100, OC), ("632", 71, 2, 23, 312, 80, 984, 100, NC), ("632", 71, 3, 21, 311, 83, 991, 100, BC),
         ("632", 72, 0, 33, 449, 116, 1418, 100, WC), ("632", 72, 1, 37, 451, 110, 1412, 5, GS), ("632", 72, 2, 32, 457, 107, 1409, 5, BP), ("632", 72, 3, 32, 449, 105, 1407, 5, BS),
         *(("640", 78, 0, t, f, 191, 1333, 28, p) for (t, f), p in zip(((33, 395), (478, 840), (922, 1284), (1367, 1729)), (HZ, OC, NC, BC))),
         *(("640", 79, 0, t, f, 191, 1333, h, p) for (t, f), h, p in zip(((33, 395), (478, 840), (922, 1284), (1367, 1729)), (3, 28, 3, 3), (GS, WC, BP, BS)))]
# the two on Norfolk Canyon: first day at the left edge, pixels a day
SPERM_NORFOLK = [("629", 65, 1, 11, 198, 42, 595, 64, "2016-04-24", 466 / 365), ("634", 62, 0, 34, 539, 116, 1604, 80, "2017-06-27", 1326 / 304)]
RISSO_NORFOLK = [("629", 58, 1, 7, 196, 39, 595, 72, "2016-04-24", 507 / 395), ("634", 55, 0, 31, 535, 122, 1610, 16, "2017-06-27", 1462 / 335)]
STARTS = {"632": "2016-05-01", "640": "2017-07-01"}  # the first mark of a month on the axis


def picture(pdf, page, number):
    from PIL import Image

    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", pdf, d + "/x"], check=True)
        return np.asarray(Image.open(sorted(pathlib.Path(d).glob("x*.png"))[number]).convert("L")).astype(int)


def marks(g, top, left, right):
    """The marks of the months under the upper frame, middle of each in pixels"""
    x = np.where((g[top + 3:top + 9, left + 2:right - 1] < 140).mean(0) > 0.8)[0] + left + 2
    return [np.mean(v) for v in np.split(x, np.where(np.diff(x) > 3)[0] + 1)]


def read(*pdfs):
    pdfs = dict(zip(("632", "640", "629", "634"), pdfs))
    for name, panels, norfolk in (("older.csv", SPERM, SPERM_NORFOLK), ("older-risso.csv", RISSO, RISSO_NORFOLK)):
        out = []
        for report, page, number, top, foot, left, right, high, place in panels:
            g = picture(pdfs[report], page, number)
            t = marks(g, top, left, right)
            a_day = (t[-1] - t[0]) / 396 if report == "632" else (t[-1] - t[0]) / 335  # to 1 June of the next year
            out += bars(g, place, top, foot, left, right, high, pd.Timestamp(STARTS[report]), t[0], a_day)
        for report, page, number, top, foot, left, right, high, first, a_day in norfolk:
            out += bars(picture(pdfs[report], page, number), NFC, top, foot, left, right, high, pd.Timestamp(first), left, a_day)
        d = pd.DataFrame(out, columns=["place", "day", "hours"]).drop_duplicates(["place", "day"])
        empty = {when.COLUMNS[c]: [pd.Timestamp(x).normalize() for x in v] for c, v in when.EMPTY.items()}
        d = d[[p not in empty or not empty[p][0] <= day <= empty[p][1] for p, day in zip(d.place, d.day)]]  # an empty week in the figures too
        m = d.groupby(["place", d.day.dt.to_period("M").rename("month")]).hours.agg(days="size", hours_a_week="mean").reset_index()
        m[m.days >= when.DAYS].round(2).to_csv(HERE / name, index=False)


def bars(g, place, top, foot, left, right, high, first, x0, a_day):
    """Day by day the height of the bar of its week. Days on grey ground had no recording"""
    out = []
    for day in pd.date_range(first - pd.Timedelta(days=12), first + pd.Timedelta(days=430)):
        x = int(round(x0 + ((day - first).days + 0.5) * a_day))
        if left + 2 <= x < right - 1 and not ((g[top + 12:top + 40, x] > 170) & (g[top + 12:top + 40, x] < 225)).mean() > 0.8:
            c = g[top + 12:foot - 1, x][::-1] < 110
            out.append((place, day, (len(c) if c.all() else int(np.argmin(c))) / (foot - top) * high))
    return out


def score():
    show("SPERM WHALES", "older.csv", "months-mended.csv", "maps.csv")
    show("RISSO'S DOLPHINS, by Cohen click Gg1", "older-risso.csv", "control-rissogg1-months-mended.csv", "control-risso-maps.csv")


def show(animal, *tables):
    o, c, chart = (pd.read_csv(HERE / x) for x in tables)
    k = o.merge(c, on=["place", "month"])
    k["m"] = k.month.str[5:].astype(int)
    k = k.merge(chart.rename(columns={"month": "m"})[["place", "m", "km10", "region"]], on=["place", "m"])
    rank = lambda x, a, b: x[a].corr(x[b], method="spearman")
    rows = []
    for p in when.COLUMNS.values():
        for a, b in (("2016-05", "2017-04"), ("2017-07", "2018-05")):
            x = k[(k.place == p) & (k.month >= a) & (k.month <= b)]
            if len(x) >= 11:
                s = {v: x[x.m.isin(when.SEASONS["spring"])][v].mean() / x[v].mean() for v in ("hours_a_week", "index", "km10")}
                rows.append((x.region.iloc[0], p, a, len(x), *s.values(), rank(x, "hours_a_week", "index"), rank(x, "hours_a_week", "km10"), rank(x, "index", "km10")))
    r = pd.DataFrame(rows, columns=["region", "place", "from", "months", "older", "cohen", "chart", "older_cohen", "older_map", "cohen_map"])
    print(f"{animal}, MARCH TO MAY as a multiple of the mean of the same 11 or 12 months: older reports, Cohen, map. Rank correlation of the months: older with Cohen, older with the map, Cohen with the map")
    for x in r.itertuples():
        print(f"   {x.region:<7}{x.place:<21} {x[3]}, {x.months} months   {x.older:.2f} {x.cohen:.2f} {x.chart:.2f}   {x.older_cohen:+.2f} {x.older_map:+.2f} {x.cohen_map:+.2f}")
    n = r[r.region == "north"]
    print(f"   north: above the mean in {(n.older > 1).sum()} of {len(n)} stretches of 11 or 12 months by the older reports, {(n.cohen > 1).sum()} by Cohen, {(n.chart > 1).sum()} on the map. Means {n.older.mean():.2f}, {n.cohen.mean():.2f}, {n.chart.mean():.2f}. Months with the map: older {n.older_map.mean():+.2f}, Cohen {n.cohen_map.mean():+.2f}, older with Cohen {n.older_cohen.mean():+.2f}")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    todo = {("read", 4): read, ("score", 0): score}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
