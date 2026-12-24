"""Do calls differ at the weekend? See plan.md.

Usage: python3 -I experiments/weekend/score.py S02.csv S782M.csv S01.csv
Needs NumPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]


def read(paths):
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b, c = (pd.read_csv(p, low_memory=False) for p in paths)
    parts = [pd.DataFrame(dict(sea="Pacific", place=a["loc"], clan=a.clan_name, n=a.nclicks, length=a.duration,
                               date=pd.to_datetime(a.date, format="%Y-%m-%d", errors="coerce"))),
             pd.DataFrame(dict(sea="Mediterranean", place=b["loc"], clan=b.dialectname, n=b.nclicks, length=b.duration,
                               date=pd.to_datetime(b.date, format="%m/%d/%Y"))),
             pd.DataFrame(dict(sea="Dominica", place="DOM", clan=c.Clan, n=c.nClicks, length=c.Duration,
                               date=pd.to_datetime(c.Date.str.replace("-", "/"), format="%d/%m/%Y")))]
    d = pd.concat(parts, ignore_index=True).dropna(subset=["date"])
    d["clan"] = d.clan.fillna("none").astype(str)
    d = d[(d.length > 0) & (d.n >= 2)].copy()
    d["Count"] = np.log(d.n) - np.log(d.n).groupby([d.sea, d.clan]).transform("mean")
    use = d.n.between(3, 10)
    log = np.log(d.length[use])
    d.loc[use, "Tempo"] = log - log.groupby([d.sea[use], d.clan[use], d.n[use]]).transform("mean")
    r = d.groupby(["sea", "place", "date"]).agg(Tempo=("Tempo", "mean"), some=("Tempo", "count"), Count=("Count", "mean")).reset_index()
    r = r[r.some >= 5].copy()
    r["block"] = r.place + r.date.dt.year.astype(str)
    r = r[r.groupby(["sea", "block"]).date.transform("size") >= 3].copy()
    for k in ("Tempo", "Count"):
        r[k] -= r.groupby(["sea", "block"])[k].transform("mean")
    r["day"] = (r.date - pd.Timestamp("2000-01-03")).dt.days % 7  # 0 is Monday
    return r.reset_index(drop=True)


def gap(y, free):
    n = free.sum(-1)
    with np.errstate(all="ignore"):
        return (free * y).sum(-1) / n - (~free * y).sum(-1) / (len(y) - n)


def main():
    rng = np.random.default_rng(1)
    r = read(sys.argv[1:4])
    for sea in ("Dominica", "Mediterranean", "Pacific"):
        g = r[r.sea == sea]
        day, block = g.day.values, pd.factorize(g.block)[0]
        turned = (day + rng.integers(0, 7, (20000, block.max() + 1))[:, block]) % 7
        for k in ("Count", "Tempo"):
            y = g[k].values
            for label, first in (("weekend", 5), ("Sunday", 6)):
                real, fake = gap(y, day >= first), gap(y, turned >= first)
                fake = fake[np.isfinite(fake)]
                c = fake.mean()
                half = np.quantile(np.abs(fake - c), .95)
                pct = [100 * (np.exp(v) - 1) for v in (real, real - half, real + half)]
                print(f"{sea:13} {k:5} {label:7} dates {np.sum(day >= first):2} of {len(y):3}  {pct[0]:+.1f}% ({pct[1]:+.1f} to {pct[2]:+.1f})  p {(1 + np.sum(np.abs(fake - c) >= abs(real - c))) / (len(fake) + 1):.4f}")
        print("   by day, Monday first, Count %", [f"{100 * (np.exp(g.Count[g.day == q].mean()) - 1):+.0f} (n {np.sum(day == q)})" for q in range(7)])


if __name__ == "__main__":
    main()
