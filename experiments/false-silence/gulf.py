"""Two open tables of the same recorders in the Gulf of Mexico, set against each other.

  python3 gulf.py SPERM.zip DOLPHINS.zip

SPERM.zip is GRIIDC R4.x267.180:0012 (S397G): every five minutes of a recorder with its clicks and its seconds of effort. DOLPHINS.zip is R6.x805.000:0016 (S2752P): the pieces with clicks of
six other kinds, and in the head of each file when the recorder was on. Both download without a login from https://data.griidc.org/download/dataset/2324 and /3662"""

import pathlib
import re
import sys
import zipfile
import numpy as np
import pandas as pd

ONE = re.compile(rb"<Detection>\s*<Start>([^<]{19})[^<]*</Start>\s*<Count>([^<]*)</Count>.*?<Bin_Effort_sec>([^<]*)<", re.S)
HEAD = re.compile(rb"<Effort>\s*<Start>([^<]{16})[^<]*</Start>\s*<End>([^<]{16})", re.S)
FIVE = pd.Timedelta("5min")


def sperm(path):
    z, out = zipfile.ZipFile(path), {}
    for n in sorted(n for n in z.namelist() if n.endswith(".xml")):
        out.setdefault(n.split("/")[-1][:2], []).extend((a.decode(), float(b), float(c)) for a, b, c in ONE.findall(z.read(n)))
    return {s: pd.DataFrame(v, columns=["t", "clicks", "effort"]).assign(t=lambda d: pd.to_datetime(d.t)).drop_duplicates("t").sort_values("t").reset_index(drop=True) for s, v in out.items()}


def others(path):
    z, on, rows = zipfile.ZipFile(path), {}, {}
    for n in sorted(n for n in z.namelist() if n.endswith(".xml")):
        b = z.read(n)
        s = re.search(r"_(\w\w)_\d+\.xml", n)[1]
        on.setdefault(s, set()).add(tuple(pd.Timestamp(x.decode()) for x in HEAD.search(b).groups()))
        rows.setdefault(s, []).extend(x.decode() for x in re.findall(rb"<Detection>\s*<Start>([^<]{19})", b))
    return {s: sorted(v) for s, v in on.items()}, {s: pd.DatetimeIndex(v) for s, v in rows.items()}


def main(a, b):
    S, (on, heard) = sperm(a), others(b)
    for s in ("MC", "GC", "DT"):
        d = S[s]
        inside = np.zeros(len(d), bool)
        for x, y in on[s]:
            inside |= ((d.t + FIVE > x) & (d.t < y)).to_numpy()
        print(f"{s}: {len(d)} pieces {d.t.min()} to {d.t.max()}, clicks in {(d.clicks > 0).mean():.1%}")
        o = d[~inside & (d.t < max(y for _, y in on[s]))]
        for _, g in o.groupby((o.t.diff() > pd.Timedelta("6h")).cumsum()):
            if len(g) >= 60:
                print(f"   on by the first table, off by the second: {g.t.min()} to {g.t.max()}, {len(g)} pieces, {(g.effort >= 299).sum() / 288:.1f} days in full, clicks in {(g.clicks > 0).sum()}")
        for x, y in on[s]:
            want = pd.date_range(x.ceil("5min"), y, freq="5min")
            miss = pd.Series(want[~want.isin(d.t)])
            for _, g in miss.groupby((miss.diff() > pd.Timedelta("30min")).cumsum()):
                if len(g) >= 288:
                    h = heard[s][(heard[s] >= g.min()) & (heard[s] <= g.max())]
                    print(
                        f"   on by the second table, no row in the first: {g.min()} to {g.max()}, {len(g) / 288:.1f} days, other kinds heard on days: {' '.join(sorted({str(t)[5:10] for t in h})) or 'none'}"
                    )
        g = d.groupby(d.t.dt.floor("D")).agg(n=("t", "size"), full=("effort", lambda e: (e == 300).sum()), heard=("clicks", lambda c: (c > 0).sum()))
        g = g.reindex(pd.date_range(g.index.min(), g.index.max()), fill_value=0)
        flat = (g.n == 288) & (g.full == 288)
        k = (flat != flat.shift()).cumsum()[flat]
        r = [(len(v), str(v.index[0])[:10], int(g.heard[v.index].sum())) for _, v in k.groupby(k)]
        print("   longest runs of days without a second taken out for ships:", "; ".join(f"{n} from {x}, clicks in {h} pieces" for n, x, h in sorted(r, reverse=True)[:4]))
    d = S["GC"]
    d = d[d.effort >= 299]
    bad = pd.Series(False, index=d.index)
    s = pd.read_csv(pathlib.Path(__file__).resolve().with_name("silences.csv"), parse_dates=["first_utc", "last_utc"])
    for r in s[(s.source == "S397G") & (s.site == "GC")].itertuples():
        bad |= d.t.between(r.first_utc, r.last_utc)
    f = lambda x: 100 * (x.clicks > 0).mean()
    for name, pick in (("May 2015", lambda x: x[x.t.dt.strftime("%Y-%m") == "2015-05"]), ("the year 2015", lambda x: x[x.t.dt.year == 2015]), ("all years", lambda x: x)):
        print(f"GC, whole pieces with clicks, {name}: {f(pick(d)):.1f}% as it stands, {f(pick(d[~bad])):.1f}% without the rows of silences.csv")
    m = lambda x: x[x.t.dt.month == 5].groupby(x.t.dt.year).apply(f)
    print(
        "GC, May of each year:",
        " ".join(f"{y} {v:.1f}" for y, v in m(d).items()),
        "| 2015 without the rows of silences.csv",
        round(m(d[~bad])[2015], 1),
        "| mean of the years",
        round(m(d).mean(), 1),
        "and",
        round(m(d[~bad]).mean(), 1),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
