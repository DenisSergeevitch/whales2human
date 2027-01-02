"""Do neighboring calls of S01 still resemble each other when the calls are put in order by a clock?

Usage: python3 -I experiments/s01-clock-neighbors/clock.py DominicaCodas.csv S19A.csv
Written from the plans of T-4158 to T-4162 and T-4201 to T-4206, not from their programs. S01 has no times. S19A has a
clock for the same calls of 2014 to 2016, matched by codaNUM2018. On every date only the tag with the most calls is used.
The score of a date is the Spearman correlation of a call with the next one, minus its mean over 1,000 shuffles of the date.
The plans use 200, which moves the result by up to about 0.01.
"""
import itertools
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

rng = np.random.default_rng(7)
PAGES = [("T-4158 duration", None, "dur", .5647), ("T-4159 number of clicks", None, "clicks", .6992),
         ("T-4160 mean gap", None, "mean", .6181), ("T-4162 last gap", None, "last", .4976),
         ("T-4201 1+1+3 duration", "1+1+3", "dur", .5406), ("T-4203 1+1+3 first gap", "1+1+3", "first", .4332),
         ("T-4204 1+1+3 ratio", "1+1+3", "ratio", .4210), ("T-4205 5R1 duration", "5R1", "dur", .2779),
         ("T-4206 5R1 last to first gap", "5R1", "rubato", .2436)]


def rho(x):
    """Spearman correlation of each row with itself one step later."""
    a, b = rankdata(x[:, :-1], axis=1), rankdata(x[:, 1:], axis=1)
    a, b = a - a.mean(1, keepdims=True), b - b.mean(1, keepdims=True)
    with np.errstate(invalid="ignore"):
        return (a * b).sum(1) / np.sqrt((a * a).sum(1) * (b * b).sum(1))


def excess(x):
    """One date. No value if all its calls are alike."""
    r = rho(x[None])[0]
    return r if np.isnan(r) else r - np.nanmean(rho(rng.permuted(np.tile(x, (1000, 1)), axis=1)))


def flip(x):
    """Two-sided sign-flip p: exact up to 16 dates, else 20,000 draws."""
    x = np.asarray(x)
    if len(x) <= 16:
        s = np.array(list(itertools.product([-1, 1], repeat=len(x))))
        return np.mean(np.abs(s @ x) >= abs(x.sum()) - 1e-12)
    s = rng.choice([-1, 1], size=(20000, len(x)))
    return (1 + np.sum(np.abs(s @ x) >= abs(x.sum()) - 1e-12)) / 20001


def scores(d, column, order, least=8):
    return pd.Series({k: excess(q.sort_values(order, kind="stable")[column].to_numpy(float))
                      for k, q in d.groupby("d") if len(q) >= least}).dropna()


def say(x):
    p = flip(x)
    return f"{x.mean():.3f} ({len(x)} dates, {int((x > 0).sum())} above zero, p {'< 0.0001' if p < 1e-4 else f'{p:.4f}'})"


def main():
    c, s = pd.read_csv(sys.argv[1], low_memory=False), pd.read_csv(sys.argv[2])
    g = c[[k for k in c.columns if k.startswith("ICI")]].apply(pd.to_numeric, errors="coerce").to_numpy(float).copy()
    g[~(g > 0)] = np.nan
    c["n"], c["dur"] = np.sum(~np.isnan(g), 1), np.nansum(g, 1)
    c["clicks"], c["mean"] = c.n + 1.0, c.dur / c.n.clip(lower=1)
    c["last"] = [r[~np.isnan(r)][-1] if (~np.isnan(r)).any() else np.nan for r in g]
    c["first"], c["ratio"], c["rubato"] = g[:, 0], np.log((g[:, 0] + g[:, 1]) / (g[:, 2] + g[:, 3])), np.log(g[:, 3] / g[:, 0])
    c["d"] = c.Date.astype(str).str.replace("-", "/")  # the table spells four dates in two ways
    c["y"] = c.d.str[-4:].astype(int)
    c = c[c.n >= 2].merge(s[["codaNUM2018", "Tag", "TsTo"]], on="codaNUM2018", how="left")
    print(f"S01 calls: {len(c)}. With a clock in S19A: {c.Tag.notna().sum()}, years {', '.join(map(str, sorted(c.y[c.Tag.notna()].unique())))}")
    m = c[c.Tag.notna()]
    best = m.groupby(["d", "Tag"]).size().reset_index(name="k").sort_values("k").groupby("d").tail(1)
    m = m.merge(best[["d", "Tag"]], on=["d", "Tag"])
    print(f"One tag per date: {len(m)} calls on {m.d.nunique()} dates. Calls that share a start time: {m.duplicated(['Tag', 'TsTo'], keep=False).sum()}")
    for name, kind, col, published in PAGES:
        q = c if kind is None else c[(c.CodaType == kind) & (c.n == 4)]
        k = m if kind is None else m[(m.CodaType == kind) & (m.n == 4)]
        every, early = scores(q, col, "codaNUM2018"), scores(q[q.y <= 2010], col, "codaNUM2018")
        listed, clock = scores(k, col, "codaNUM2018"), scores(k, col, "TsTo")
        used = k.groupby("d").size()
        print(f"\n{name}: published {published:.4f}, here {say(every)}\n  2005 to 2010, list  {say(early)}\n"
              f"  2014 to 2016, list  {say(listed)}, {used[used >= 8].sum()} calls\n  2014 to 2016, clock {say(clock)}\n"
              f"  list minus clock    {say((listed - clock).dropna())}")


main()
