"""One row per place and date with the call measures. Shared by fetch.py and score.py. See plan.md."""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]


def repeats(g):
    """Share of neighbors of one type minus the share for a random order of the same calls."""
    k = g.sort_values("order", kind="stable").kind.values
    n = len(k)
    if n < 20 or g.order.isna().any():
        return np.nan
    c = pd.Series(k).value_counts().values
    return np.mean(k[1:] == k[:-1]) - np.sum(c * (c - 1)) / (n * (n - 1))


def read(paths):
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b, c = (pd.read_csv(p, low_memory=False, encoding_errors="replace") for p in paths)
    b = b[b.codacontam == "clean"]
    place = lambda v: pd.to_numeric(v, errors="coerce")
    parts = [pd.DataFrame(dict(sea="Pacific", place=a["loc"], clan=a.clan_name, kind=a.coda_type, n=a.nclicks, length=a.duration, lat=place(a.latitude), lon=place(a.longitude),
                               order=a.coda_number.astype(str).str.extract(r"(\d+)$")[0].astype(float), date=pd.to_datetime(a.date, format="%Y-%m-%d", errors="coerce"))),
             pd.DataFrame(dict(sea="Mediterranean", place=b["loc"], clan=b.dialectname, kind=b.codatype, n=b.nclicks, length=b.duration, lat=b.lat, lon=b.long,
                               order=b.codanum, date=pd.to_datetime(b.date, format="%m/%d/%Y"))),
             pd.DataFrame(dict(sea="Dominica", place="DOM", clan=c.Clan, kind=c.CodaType, n=c.nClicks, length=c.Duration, lat=15.4, lon=-61.6,
                               order=np.nan, date=pd.to_datetime(c.Date.str.replace("-", "/"), format="%d/%m/%Y")))]
    d = pd.concat(parts, ignore_index=True).dropna(subset=["date"])
    d["clan"] = d.clan.astype(object).where(d.clan.notna(), "none").astype(str)
    # S02 names calls of 3 to 10 clicks only. The others get their number of clicks as type (see T-1479).
    d["kind"] = d.kind.astype(object).where(d.kind.notna(), d.n.astype(int).astype(str) + " clicks").astype(str)
    d = d[(d.length > 0) & (d.n >= 2)].copy()
    d["count"] = np.log(d.n) - np.log(d.n).groupby([d.sea, d.clan]).transform("mean")
    use = d.n.between(3, 10)
    log = np.log(d.length[use])
    d.loc[use, "tempo"] = log - log.groupby([d.sea[use], d.clan[use], d.n[use]]).transform("mean")
    # the same with the type held as well, for types with 5 calls; asked for in review
    kinds = log.groupby([d.sea[use], d.clan[use], d.n[use], d.kind[use]])
    d.loc[use, "tempo_type"] = (log - kinds.transform("mean")).where(kinds.transform("size") >= 5)
    g = d.groupby(["sea", "place", "date"])
    r = g.agg(tempo=("tempo", "mean"), some=("tempo", "count"), count=("count", "mean"), calls=("count", "size"), lat=("lat", "median"), lon=("lon", "median"), tempo_type=("tempo_type", "mean")).reset_index()
    r["day_lat"], r["day_lon"] = r.lat, r.lon
    r["repeats"] = [repeats(q) for _, q in g]
    r = r[(r.calls >= 5) & (r.some >= 5)].copy()
    r["block"] = r.place + r.date.dt.year.astype(str)
    r = r[r.groupby(["sea", "block"]).date.transform("size") >= 3].copy()
    for k in ("lat", "lon"):
        r[k] = r.groupby(["sea", "block"])[k].transform("median")
    return r.sort_values(["sea", "block", "date"]).reset_index(drop=True)
