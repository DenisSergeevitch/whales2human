"""Does the length of one call type creep over the years? See plan.md.

Usage: python3 -I experiments/tempo-decades/score.py S28V.xlsx S782M.csv S02.csv --shuffled | --real
Needs NumPy, pandas and openpyxl.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"]


def years(d):
    """Mean over years of means over dates with at least 3 calls. Columns: clan, year, y."""
    g = d.groupby(["clan", "year", "date"]).y.agg(["mean", "size"]).reset_index()
    g = g[g["size"] >= 3]
    return g.groupby(["clan", "year"])["mean"].mean().rename("y").reset_index()


def read(paths):
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    v = pd.read_excel(paths[0], sheet_name="FULL")
    v = v[(v.NumClicks == 5) & (v[["ICI1", "ICI2", "ICI3", "ICI4"]] > 0).all(axis=1)]
    v = v.assign(clan="all", year=v.Year, date=v.LocName.fillna("no place").astype(str) + v.Year.astype(str) + "-" + v.Month.astype(str) + "-" + v.Day.astype(str),
                 y=np.log(v[["ICI1", "ICI2", "ICI3", "ICI4"]].sum(axis=1)))
    gaps = v[["ICI1", "ICI2", "ICI3", "ICI4"]]
    out = {"Caribbean 1+1+3": v[(v.ICI1 / v.ICI3 > 1.4) & (v.ICI2 / v.ICI4 > 1.4)], "Caribbean even": v[gaps.max(axis=1) < 1.4 * gaps.min(axis=1)]}
    m = pd.read_csv(paths[1], low_memory=False)
    m = m[(m.codacontam == "clean") & (m.nclicks == 4) & (m[["ICI1", "ICI2", "ICI3"]] > 0).all(axis=1)]
    m = m.assign(clan="all", y=np.log(m[["ICI1", "ICI2", "ICI3"]].sum(axis=1)))
    out["Balearic"], out["Hellenic"] = m[m["loc"] == "BAL"], m[m["loc"] == "HEL"]
    a = pd.read_csv(paths[2], low_memory=False)
    a = a[(a.date.str.len() == 10) & a.nclicks.between(3, 10) & (a.duration > 0)]
    y = np.log(a.duration)
    a = a.assign(clan=a.clan_name, date=a["loc"] + a.date, y=y - y.groupby([a.clan_name, a.nclicks]).transform("mean"))
    out["Pacific"] = a
    return {k: years(d) for k, d in out.items()}


class Series:
    def __init__(self, t):
        t = t[t.groupby("clan").year.transform("size") >= 3]
        self.t, self.code = t, pd.factorize(t.clan)[0]
        self.parts = [np.flatnonzero(self.code == c) for c in range(self.code.max() + 1)]
        self.y = self.centre(t.y.values.astype(float))
        self.x = self.centre(t.year.values / 10.)

    def centre(self, v):
        v = v.copy()
        for i in self.parts:
            v[i] -= v[i].mean()
        return v

    def slope(self, y):
        return y @ self.x / (self.x @ self.x)

    def orders(self, rng, k, y=None):
        """Years in random order inside each clan."""
        y = self.y if y is None else y
        out = np.empty((k, len(y)))
        for i in self.parts:
            out[:, i] = rng.permuted(np.tile(y[i], (k, 1)), axis=1)
        return out


def joint(z):
    return np.abs(z.mean(0)), (z ** 2).mean(0)


def shuffled(series):
    rng = np.random.default_rng(1)
    null = {k: s.slope(s.orders(rng, 20000)) for k, s in series.items()}
    sd = {k: v.std() for k, v in null.items()}
    limit = [np.quantile(j, .95) for j in joint(np.array([null[k] / sd[k] for k in series]))]
    print({k: f"{len(s.t)} years in {len(s.parts)} clans" if len(s.parts) > 1 else f"{len(s.t)} years" for k, s in series.items()})
    for creep in (0, 2, 5, 10):
        add = np.log(1 + creep / 100)
        one = {k: s.slope(s.orders(rng, 1000)) + add for k, s in series.items()}
        a, b = joint(np.array([one[k] / sd[k] for k in series]))
        print(f"creep {creep:2}% per decade: D1 {np.mean(a > limit[0]):.2f}  D2 {np.mean(b > limit[1]):.2f}  alone at p < .01", {k: round(float(np.mean(np.abs(one[k]) > np.quantile(np.abs(null[k]), .99))), 2) for k in series})


def real(series):
    rng = np.random.default_rng(2)
    pct = lambda v: 100 * (np.exp(v) - 1)
    z, z0 = [], []
    for k, s in series.items():
        now, null = s.slope(s.y), s.slope(s.orders(rng, 20000))
        half = np.quantile(np.abs(null), .95)
        z.append(now / null.std())
        z0.append(null / null.std())
        print(f"{k:16} years {len(s.t):2}  {pct(now):+.1f}% per decade ({pct(now - half):+.1f} to {pct(now + half):+.1f})  p {(1 + np.sum(np.abs(null) >= abs(now))) / 20001:.4f}")
        if k == "Caribbean 1+1+3" or k == "Caribbean even":
            late = Series(s.t[s.t.year >= 2005])
            n, e = late.slope(late.y), late.slope(late.orders(rng, 20000))
            w = np.quantile(np.abs(e), .95)
            print(f"{'  from 2005':16} years {len(late.t):2}  {pct(n):+.1f}% per decade ({pct(n - w):+.1f} to {pct(n + w):+.1f})  p {(1 + np.sum(np.abs(e) >= abs(n))) / 20001:.4f}")
        print("    ", " ".join(f"{a}:{1000 * np.exp(b):.0f}" if len(s.parts) == 1 else "" for a, b in zip(s.t.year, s.t.y)).strip()[:400])
    a, b = joint(np.array(z)[:, None])
    a0, b0 = joint(np.array(z0))
    print(f"D1 mean {np.mean(z):+.2f}  p {(1 + np.sum(a0 >= a[0])) / 20001:.4f}    D2 {b[0]:.2f}  p {(1 + np.sum(b0 >= b[0])) / 20001:.4f}")


if __name__ == "__main__":
    found = {k: Series(t) for k, t in read(sys.argv[1:4]).items()}
    (shuffled if "--shuffled" in sys.argv else real)(found)
