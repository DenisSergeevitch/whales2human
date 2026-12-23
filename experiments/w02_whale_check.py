"""Separate check of experiments/w02_whale.py (same author, different method).

Reads the wearer names with pandas, builds each whale's null by enumerating
every choice of fast positions (itertools.combinations) instead of the
hypergeometric formula, and recomputes the verdict, the leave-one-whale-out
values and the whale bootstrap with NumPy.

    python3 -I experiments/w02_whale_check.py --retag RETAG.csv
"""
import argparse
import hashlib
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def whale_null(df, col):
    """Exact hit distribution {hits: count} by enumerating label positions."""
    n, k = len(df), int(df[col].sum())
    away = df["away"].to_numpy()
    out = {}
    for pos in combinations(range(n), k):
        lab = np.zeros(n, int)
        lab[list(pos)] = 1
        h = int((lab == away).sum())
        out[h] = out.get(h, 0) + 1
    return out


def combine(dists):
    tot = {0: 1}
    for d in dists:
        nxt = {}
        for a, x in tot.items():
            for b, y in d.items():
                nxt[a + b] = nxt.get(a + b, 0) + x * y
        tot = nxt
    return tot


def score(ev, col):
    dists = [whale_null(g, col) for _, g in ev.groupby("whale")]
    tot = combine(dists)
    total = sum(tot.values())
    exp = Fraction(sum(h * c for h, c in tot.items()), total)
    obs = int((ev[col] == ev["away"]).sum())
    p = Fraction(sum(c for h, c in tot.items() if h >= obs), total)
    return obs, float(exp), float(p)


def check(ev, note):
    print(f"-- {note}: {len(ev)} events, {ev.whale.nunique()} whales")
    for col in ("fast", "descending"):
        o, e, p = score(ev, col)
        print(f"   {col}: hits {o}, within-whale expected {e:.2f}, p {p:.2e}")
    info = [w for w, g in ev.groupby("whale") if 0 < g.fast.sum() < len(g)]
    below = [w for w, g in ev.groupby("whale") if w in info and score(g, "fast")[0] < score(g, "fast")[1] - 1e-9]
    loo = {w: score(ev[ev.whale != w], "fast") for w in sorted(ev.whale.unique())}
    worst = max(loo, key=lambda w: loo[w][2])
    for w in sorted(loo):
        o, e, p = loo[w]
        print(f"   without {w}: {o}/{e:.2f} p {p:.2e}")
    names = np.array(sorted(ev.whale.unique()))
    rng = np.random.default_rng(20261221)
    d = []
    groups = {w: g for w, g in ev.groupby("whale")}
    for _ in range(10000):
        s = pd.concat([groups[w] for w in rng.choice(names, len(names))])
        f, sl = s[s.fast == 1].away, s[s.fast == 0].away
        if len(f) and len(sl):
            d.append(f.mean() - sl.mean())
    lo, hi = np.percentile(d, [2.5, 97.5])
    print(f"   informative {len(info)}, below expected {below or 'none'}, worst LOO {worst} p {loo[worst][2]:.2e}")
    print(f"   whale bootstrap (numpy generator, not the scorer's stream) 95%: {lo:.3f} to {hi:.3f}")
    p = score(ev, "fast")[2]
    v = ("NO WITHIN-WHALE SUPPORT" if p > 0.01 else
         "SPREAD OVER WHALES" if len(info) >= 4 and not below and loo[worst][2] <= 0.05 else
         "CARRIED BY FEW WHALES")
    print(f"   VERDICT {v}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    a = ap.parse_args()
    raw = Path(a.retag).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    s19 = pd.read_csv(a.retag, usecols=["Tag", "Name"], encoding="utf-8-sig", dtype=str)
    ev = pd.read_csv(HERE / "dive-events.csv", dtype={"dialogue_row": str})
    nm = s19[s19.Tag.isin(ev.tag)].drop_duplicates()
    assert nm.Tag.is_unique, nm
    ev = ev.merge(nm.rename(columns={"Tag": "tag", "Name": "whale"}), on="tag", how="left")
    assert ev.whale.notna().all()
    print(ev.groupby("whale").size().sort_values(ascending=False).to_dict())
    check(ev, "all events")
    check(ev[~ev.dialogue_row.isin(["2100", "2152"])], "without 2100 and 2152")


if __name__ == "__main__":
    main()
