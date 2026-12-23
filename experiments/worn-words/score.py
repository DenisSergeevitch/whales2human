"""Is a type of call shorter in the clan that uses it more? See plan.md.

Usage: python3 -I experiments/worn-words/score.py S02.csv S01.csv --planted | --real
Needs NumPy and pandas.
"""
import hashlib
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]


def read(paths):
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, c = (pd.read_csv(p, low_memory=False) for p in paths)
    a = a[(a.date.str.len() == 10) & a.clan_name.notna() & a.coda_type.notna()]
    a = pd.DataFrame(dict(group=a.clan_name, kind=a.coda_type.astype(str), day=a.date, length=a.duration))
    c = c[(c.Clan == "EC1") & ~c.CodaType.str.contains("NOISE") & (c.Unit != "ZZZ") & c.Unit.notna()]
    c = pd.DataFrame(dict(group=c.Unit, kind=c.CodaType, day=c.Date.str.replace("-", "/"), length=c.Duration))
    return {"Pacific, 7 clans": (a, 10, 3), "Dominica, units of EC1": (c, 5, 2)}


class Table:
    def __init__(self, d, calls, days):
        d = d[d.length > 0].assign(y=lambda q: np.log(q.length))
        g = d.groupby(["kind", "group"])
        cell = pd.DataFrame(dict(n=g.size(), days=g.day.nunique()))
        cell["y"] = d.groupby(["kind", "group", "day"]).y.mean().groupby(["kind", "group"]).mean()
        cell = cell[(cell.n >= calls) & (cell.days >= days)]
        cell = cell[cell.groupby("kind").n.transform("size") >= 3].reset_index()
        n = d.groupby(["group", "day", "kind"]).size().unstack(fill_value=0)
        n = n[n.sum(axis=1) >= 10]
        self.share = np.log(n.div(n.sum(axis=1), axis=0).groupby("group").mean() + .001)
        self.groups = [g for g in self.share.index if g in set(cell.group)]
        cell = cell[cell.group.isin(self.groups)]
        self.kinds = list(self.share.columns)
        self.cell, self.y = cell, cell.y.values
        self.g = cell.group.map(self.groups.index).values
        self.k = cell.kind.map(self.kinds.index).values
        self.s = self.share.loc[self.groups].values
        x = np.c_[pd.get_dummies(cell.kind).values, pd.get_dummies(cell.group).values].astype(float)
        self.clean = np.eye(len(x)) - x @ np.linalg.pinv(x)

    def slopes(self, orders, y=None):
        """Slope of length on share for each order that hands shares from one group to another."""
        x = self.s[np.asarray(orders)[:, self.g], self.k] @ self.clean
        return x @ (self.y if y is None else y) / (x * x).sum(1)

    def orders(self, rng, k=20000):
        n = len(self.groups)
        if n <= 7:
            return np.array(list(itertools.permutations(range(n))))
        return np.array([rng.permutation(n) for _ in range(k)])


def pct(slope):
    return 100 * (np.exp(slope * np.log(10)) - 1)


def main():
    rng = np.random.default_rng(1)
    for name, (d, calls, days) in read(sys.argv[1:3]).items():
        t = Table(d, calls, days)
        orders = t.orders(rng)
        same = np.arange(len(t.groups))[None]
        head = f"{name}: cells {len(t.y)}, types {t.cell.kind.nunique()}, groups {len(t.groups)}"
        if "--planted" in sys.argv:
            line = []
            some = orders[rng.integers(len(orders), size=2000)]
            for change in (0, .02, .05, .10):
                hits = []
                for o in orders[rng.integers(len(orders), size=300)]:
                    # the planted table: shares handed over in order o are the true ones
                    y = t.y + np.log(1 - change) / np.log(10) * t.s[o[t.g], t.k]
                    null = t.slopes(o[some], y)
                    hits.append(np.mean(null <= t.slopes(o[None], y)[0]) < .05)
                line.append(f"{100 * change:.0f}% found {np.mean(hits):.2f}")
            print(head, "| shorter for ten times the share:", ", ".join(line), flush=True)
            continue
        real, null = t.slopes(same)[0], t.slopes(orders)
        half = np.quantile(np.abs(null - null.mean()), .95)
        extra = 0 if len(t.groups) <= 7 else 1
        low = (extra + np.sum(null <= real + 1e-12)) / (extra + len(null))
        high = (extra + np.sum(null >= real - 1e-12)) / (extra + len(null))
        print(f"{head} | ten times the share: length {pct(real):+.1f}% ({pct(real - half):+.1f} to {pct(real + half):+.1f})  p shorter {low:.4f}  p longer {high:.4f}")
        left = [f"{g} {pct(np.linalg.lstsq(np.c_[t.s[t.g, t.k][m], pd.get_dummies(t.cell.kind[m]).values, pd.get_dummies(t.cell.group[m]).values].astype(float), t.y[m], rcond=None)[0][0]):+.1f}" for i, g in enumerate(t.groups) for m in [t.g != i]]
        print("   without one group:", ", ".join(left))


if __name__ == "__main__":
    main()
