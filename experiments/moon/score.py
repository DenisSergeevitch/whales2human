"""Do call length and click count follow the moon? See plan.md.

Usage: python3 -I experiments/moon/score.py S02.csv S782M.csv S01.csv --planted | --real
Needs NumPy and pandas. --planted never uses the true phase of the moon.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

MONTH, NEW = 29.530588853, pd.Timestamp("2000-01-06 18:14")
NAMES = ["Pacific", "Mediterranean", "Dominica"]
SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]


def read(paths):
    """One row per location and date with its two values, its block and the age of the moon."""
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b, c = (pd.read_csv(p, low_memory=False, encoding_errors="replace") for p in paths)
    parts = [pd.DataFrame(dict(sea="Pacific", place=a["loc"], clan=a.clan_name, n=a.nclicks, length=a.duration,
                               date=pd.to_datetime(a.date, format="%Y-%m-%d", errors="coerce"))),
             pd.DataFrame(dict(sea="Mediterranean", place=b["loc"], clan=b.dialectname, n=b.nclicks, length=b.duration,
                               date=pd.to_datetime(b.date, format="%m/%d/%Y"))),
             pd.DataFrame(dict(sea="Dominica", place="DOM", clan=c.Clan, n=c.nClicks, length=c.Duration,
                               date=pd.to_datetime(c.Date.str.replace("-", "/"), format="%d/%m/%Y")))]
    d = pd.concat(parts, ignore_index=True).dropna(subset=["date"])  # S02 has rows with a year only
    d["clan"] = d.clan.fillna("none").astype(str)
    d = d[(d.length > 0) & (d.n >= 2)].copy()
    d["count"] = np.log(d.n) - np.log(d.n).groupby([d.sea, d.clan]).transform("mean")
    use = d.n.between(3, 10)
    log = np.log(d.length[use])
    d.loc[use, "tempo"] = log - log.groupby([d.sea[use], d.clan[use], d.n[use]]).transform("mean")
    g = d.groupby(["sea", "place", "date"])
    r = g.agg(tempo=("tempo", "mean"), some=("tempo", "count"), count=("count", "mean"), calls=("count", "size")).reset_index()
    r = r[(r.calls >= 5) & (r.some >= 5)].copy()
    r["block"] = r.place + r.date.dt.year.astype(str)
    r = r[r.groupby(["sea", "block"]).date.transform("size") >= 3].copy()
    r["age"] = ((r.date + pd.Timedelta(hours=12) - NEW).dt.total_seconds() / 86400) % MONTH
    return r.sort_values(["sea", "block", "date"]).reset_index(drop=True)


class Part:
    """Rows of one or more seas with fast centering inside blocks."""

    def __init__(self, r, seas):
        r = r[r.sea.isin(seas)]
        code = pd.factorize(r.sea + r.block)[0]
        self.code, self.blocks, self.age = code, code.max() + 1, r.age.values
        self.size = np.bincount(code)
        self.y = {k: self.center(r[k].values[None])[0] for k in ("tempo", "count")}

    def center(self, x):
        total = np.stack([np.bincount(self.code, row, self.blocks) for row in x])
        return x - (total / self.size)[:, self.code]

    def light(self, shift):
        """Centered illumination for each row of block shifts in days."""
        return self.center((1 - np.cos(2 * np.pi * (self.age + shift[:, self.code]) / MONTH)) / 2)

    def null(self, rng, k):
        return self.light(rng.uniform(0, MONTH, (k, self.blocks)))


def link(x, y):
    top = x @ y
    size = (x * x).sum(1)
    return top / np.sqrt(size * (y @ y)), top / size


def planted(r):
    rng = np.random.default_rng(1)
    p = Part(r, ["Pacific"])
    null = p.null(rng, 4000)
    for change in (0, .02, .05, .10, .15, .20):
        found = {}
        for k, y in p.y.items():
            hits = []
            for x in p.null(rng, 400):
                z = y + np.log(1 + change) * x
                limit = np.quantile(np.abs(link(null, z)[0]), .975)
                hits.append(abs(link(x[None], z)[0][0]) > limit)
            found[k] = round(float(np.mean(hits)), 3)
        print(f"planted change {100 * change:.0f}%  found in", found)


def real(r):
    rng = np.random.default_rng(2)
    for seas in (["Pacific"], ["Mediterranean"], ["Dominica"], NAMES[1:], NAMES):
        p = Part(r, seas)
        now, null = p.light(np.zeros((1, p.blocks))), p.null(rng, 20000)
        for k, y in p.y.items():
            (rho,), (slope,) = link(now, y)
            wrong, slopes = link(null, y)
            two = (1 + np.sum(np.abs(wrong) >= abs(rho))) / 20001
            up = (1 + np.sum(wrong >= rho)) / 20001
            half = np.quantile(np.abs(slopes - slopes.mean()), .95)
            pct = [100 * (np.exp(v) - 1) for v in (slope, slope - half, slope + half)]
            print(f"{' + '.join(seas):36} {k:5} dates {len(y):3} blocks {p.blocks:2}  r {rho:+.3f}  new to full "
                  f"{pct[0]:+.1f}% ({pct[1]:+.1f} to {pct[2]:+.1f})  p two-sided {two:.4f}  p higher {up:.4f}")
    q = r[r.sea == "Pacific"]
    big = q.block.value_counts().idxmax()
    p = Part(q[q.block != big], ["Pacific"])
    null = p.null(rng, 20000)
    for k, y in p.y.items():
        rho = link(p.light(np.zeros((1, p.blocks))), y)[0][0]
        print(f"Pacific without {big} {k:5} r {rho:+.3f}  p two-sided {np.mean(np.abs(link(null, y)[0]) >= abs(rho)):.4f}")


if __name__ == "__main__":
    rows = read(sys.argv[1:4])
    print("dates and blocks", rows.groupby("sea").agg(dates=("date", "size"), blocks=("block", "nunique")).to_dict("index"))
    (planted if "--planted" in sys.argv else real)(rows)
