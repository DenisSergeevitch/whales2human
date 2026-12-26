"""What do the pages leave open? Written after the score, asked by @solucas1 and @storozhukkk in #2964.

python3 -I rest.py CLALL S101B PAGES.npz S160W S148M [FOLDER]

Prints
1. the marks of 2005 to 2017 (S148M) against the buzz table that the same team published on its own (S101B);
2. the minutes of 2019 that no page draws, how many of them a whole click list covers, and how many of those start a
   listed buzz without a mark, beside the same count on drawn minutes;
3. every dive of 2019 of ten minutes and 200 m or more that has no mark, with its plotted and listed buzzes.
With FOLDER it writes FOLDER/third, the table that @solucas1 tried: sw19_255b gets its marks from its click list, and
the dives of sw19_244a that lost five marks or more leave the baseline. No mark in it comes from a plot. The plots
still choose the dives.

Inputs as in lists.py and plots.py. About a minute.
"""
import csv
import datetime as dt
import io
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))     # python3 -I leaves this folder out
from lists import FOREIGN, SHORT, load, runs, second_zero  # noqa: E402
from plots import MINUTE, TWIN, Plots, dives, hit_dives, save, tables  # noqa: E402


def say(x):
    return f"{dt.datetime.fromtimestamp(x, dt.UTC):%d %b %H:%M}"


def old_marks(s148m, s101b):
    """Both tables count seconds since tag on. Their clocks differ by up to 3 s: the shift that agrees best is taken."""
    import rdata
    m = rdata.read_rda(s148m)["mtab"]
    z = zipfile.ZipFile(s101b)
    name = next(n for n in z.namelist() if n.endswith("btab.csv") and "__MACOSX" not in n)
    starts = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open(name), "utf-8")):
        if r["sfromtot"] not in ("", "NA"):
            starts.setdefault(r["ind"], []).append(float(r["sfromtot"]))
    total = np.zeros(4, int)
    for k, g in m.groupby(m["Tag_ID"].astype(str)):
        s, y = (g[c].to_numpy(dtype=float, na_value=np.nan) for c in ("sfromtot", "nBUZZ"))
        b, rows = np.sort(starts[k]), []
        for o in np.arange(-3, 3.01, .25):
            n = np.searchsorted(b, s + o + MINUTE) - np.searchsorted(b, s + o)
            rows.append([int(v.sum()) for v in (np.isfinite(y), (y > 0) & (n > 0), (y > 0) & (n == 0),
                                                (y == 0) & (n > 0))])
        total += min(rows, key=lambda r: r[2] + r[3])
    print(f"1. {m['Tag_ID'].astype(str).nunique()} recordings of 2005 to 2017: minutes with a value, marked in both "
          "tables, in S148M alone, in S101B alone:", *total)


def listed(plots, lists, k):
    """Listed buzzes and clicks of a whale in Unix time, or None. Of two tags on one whale the whole list counts."""
    for name in (k, TWIN.get(k), next((a for a, b in TWIN.items() if b == k), None)):
        if name in lists and name in plots.tab and name not in (FOREIGN, *SHORT):
            zero = second_zero(lists[name], plots.tab[name])[0]
            return runs(lists[name]) + zero, lists[name][:, 0] + zero
    return None


def main(clall, s101b, npz, new, old, folder=None):
    old_marks(old, s101b)
    plots, lists = Plots(npz, tables(new, old)), load(clall)
    recordings = [k for k in sorted(plots.tab) if k.startswith("sw19")]
    whole = {k: listed(plots, lists, k) for k in recordings}

    print("\n2. minutes of 2019 with a value: recording, all, on no page, on neither page nor whole list | on a whole "
          "list and without a mark: drawn, of them with a listed start | not drawn, the same")
    total = np.zeros(7, int)
    for k in recordings:
        t, _, y, _ = plots.tab[k]
        value, page = np.isfinite(y), plots.minutes(k)[1]
        row = [value.sum(), (value & ~page).sum(), 0 if whole[k] else (value & ~page).sum(), 0, 0, 0, 0]
        if whole[k]:
            q = np.sort(whole[k][0][:, 0])
            start, empty = np.searchsorted(q, t + MINUTE) > np.searchsorted(q, t), (y == 0) & ~plots.lost(k)
            row[3:] = [(empty & v).sum() for v in (page, page & start, ~page, ~page & start)]
        total += np.array(row, int)
        print("  ", k, *row[:3], *(("|", *row[3:5], "|", *row[5:]) if whole[k] else ("| no whole list",)))
    print("   all", *total[:3], "|", *total[3:5], "|", *total[5:])

    print("\n3. dives of 10 minutes and 200 m or more without a mark, a value in every minute")
    seen = 0
    for k in recordings:
        t, z, y, _ = plots.tab[k]
        circle, page = plots.starts(k)[0], plots.minutes(k)[1]
        for a, b in dives(z):
            if b - a < 10 or not np.nanmax(z[a:b]) >= 200:
                continue
            seen += 1
            if (y[a:b] == 0).all():
                inside = lambda s, a=t[a], b=t[b - 1] + MINUTE: int(((s >= a) & (s < b)).sum())
                heard = "no whole list"
                if whole[k]:
                    heard = f"{inside(whole[k][0][:, 0])} listed buzzes in {inside(whole[k][1])} clicks"
                print(f"   {k} {say(t[a])}, {b - a} min, {np.nanmax(z[a:b]):.0f} m, {page[a:b].mean():.0%} of it "
                      f"drawn: {inside(circle)} circles, {heard}")
    print("   of", seen, "such dives with and without marks")

    if folder:
        t, _, y, _ = plots.tab["sw19_255b"]
        q = np.sort(whole["sw19_255b"][0][:, 0])
        add = (y == 0) & (np.searchsorted(q, t + MINUTE) > np.searchsorted(q, t))
        print()
        save(new, folder, dict(third=({"sw19_255b": add}, {"sw19_244a": hit_dives(plots, "sw19_244a")})))


if __name__ == "__main__":
    if "--help" in sys.argv or len(sys.argv) not in (6, 7):
        print(__doc__)
        sys.exit(0 if "--help" in sys.argv else 1)
    main(*sys.argv[1:])
