"""Do sites of one clan differ more when they are farther apart? See plan.md.

Usage: python3 -I experiments/dialect-map/score.py S02.csv --planted | --real
Needs NumPy and pandas.
"""
import hashlib
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
FAR = np.log(10100) - np.log(600)


def read(path):
    """Sites and, for every pair of sites of one clan, the two differences."""
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected version of S02")
    a = pd.read_csv(path, low_memory=False)
    a = a[(a.date.str.len() == 10) & a.clan_name.notna() & a.coda_type.notna()].copy()
    a["lat"], a["lon"] = pd.to_numeric(a.latitude, errors="coerce"), pd.to_numeric(a.longitude, errors="coerce")
    sites = []
    for (clan, place), g in a.groupby(["clan_name", "loc"]):
        if len(g) < 30:
            continue
        form = {}
        for kind, q in g.groupby("coda_type"):
            if len(q) >= 5:
                n = int(q.nclicks.median())
                form[kind] = np.log(q.loc[q.nclicks == n, [f"ICI{i}" for i in range(1, n)]].median().values.astype(float))
        sites.append(dict(clan=clan, place=place, n=len(g), year=g.year.mean(), lat=np.radians(g.lat.median()), lon=np.radians(g.lon.median()), form=form, share=g.coda_type.value_counts(normalize=True)))
    pairs = []
    for i, j in itertools.combinations(range(len(sites)), 2):
        s, t = sites[i], sites[j]
        if s["clan"] == t["clan"]:
            both = [k for k in s["form"] if k in t["form"]]
            form = np.mean([np.sqrt(((s["form"][k] - t["form"][k]) ** 2).mean()) for k in both]) if len(both) >= 3 else np.nan
            pairs.append((i, j, s["clan"], form, s["share"].sub(t["share"], fill_value=0).abs().sum() / 2, np.sqrt(1 / s["n"] + 1 / t["n"]), np.sqrt(abs(s["year"] - t["year"]))))
    return sites, pd.DataFrame(pairs, columns=["i", "j", "clan", "form", "choice", "noise", "years"])


def km(sites):
    lat, lon = (np.array([s[k] for s in sites]) for k in ("lat", "lon"))
    h = np.sin((lat[:, None] - lat) / 2) ** 2 + np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(h))


class Test:
    def __init__(self, sites, pairs, name):
        p = pairs[pairs[name].notna()].reset_index(drop=True)
        p = p[p.groupby("clan").i.transform("size") >= 2]
        x = np.c_[pd.get_dummies(p.clan).values, p.noise, p.years].astype(float)
        self.clean = np.eye(len(p)) - x @ np.linalg.pinv(x)
        self.i, self.j, self.y, self.log = p.i.values, p.j.values, p[name].values, np.log(km(sites) + 100)
        clan = np.array([s["clan"] for s in sites])
        self.members = [np.flatnonzero(clan == c) for c in np.unique(clan)]
        self.p = p

    def slope(self, where, y=None):
        x = self.clean @ self.log[where[self.i], where[self.j]]
        return x @ (self.y if y is None else y) / (x @ x)

    def deal(self, rng):
        where = np.arange(len(self.log))
        for m in self.members:
            where[m] = rng.permutation(m)
        return where


def show(t, label, rng, k=5000):
    home = np.arange(len(t.log))
    real, null = t.slope(home), np.array([t.slope(t.deal(rng)) for _ in range(k)])
    half, mean = np.quantile(np.abs(null - null.mean()), .95), t.y.mean()
    pct = [100 * v * FAR / mean for v in (real - null.mean(), real - null.mean() - half, real - null.mean() + half)]
    print(f"{label:34} pairs {len(t.y):3}, sites {len(set(t.i) | set(t.j)):2}, mean difference {mean:.3f}  500 to 10,000 km {pct[0]:+.0f}% ({pct[1]:+.0f} to {pct[2]:+.0f})  p {(1 + np.sum(np.abs(null - null.mean()) >= abs(real - null.mean()))) / (k + 1):.4f}")


def main():
    rng = np.random.default_rng(1)
    sites, pairs = read(sys.argv[1])
    for name in ("form", "choice"):
        t = Test(sites, pairs, name)
        if "--planted" in sys.argv:
            line = []
            for size in (0, .05, .1, .2, .4):
                hits = 0
                for _ in range(200):
                    true = t.deal(rng)
                    y = t.y + size * t.y.mean() / FAR * t.log[true[t.i], true[t.j]]
                    null = np.array([t.slope(t.deal(rng), y) for _ in range(200)])
                    hits += abs(t.slope(true, y) - null.mean()) > np.quantile(np.abs(null - null.mean()), .975)
                line.append(f"{100 * size:.0f}% found {hits / 200:.2f}")
            print(f"{name}: pairs {len(t.y)} |", ", ".join(line), flush=True)
            continue
        show(t, name, rng)
        for label, keep in (("Short clan alone", pairs.clan == "SH"), ("without the Short clan", pairs.clan != "SH"), ("less than 5 years apart", pairs.years < 5 ** .5)):
            show(Test(sites, pairs[keep], name), f"  {name}, {label}", rng, 2000)


if __name__ == "__main__":
    main()
