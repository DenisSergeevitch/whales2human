"""Post hoc after review (2026-12-23). No vote; the frozen verdict stays as printed by score.py.

1. Real events: hunts (not grid points) with a first buzz in the risk set, by split; abstentions by split.
2. Site sensitivity: the tags absent from ListOfTagsUsed.txt were assigned to Norway by the author;
   score with those tags labelled "unlisted", and with them removed.
3. Campaign bootstrap: held-out dates grouped by site-year (adjacent days may be the same animals).
4. Stale cue on the same rows as the primary cue (rows where both windows have >= 5 usual gaps).

Usage: python3 -I -u review.py CLALL_TXT TAG_LIST
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd

import score as s


def main():
    raw = pd.read_csv(sys.argv[1], sep=" ")
    tl = pd.read_csv(sys.argv[2], sep=" ")
    sites = dict(zip(tl.tag, tl.location))
    data = {}
    for tag, v in raw.groupby("tag"):
        v = v.drop_duplicates("sss").sort_values("sss")
        tt, zz = v.sss.to_numpy(float), v.z.to_numpy(float)
        ok = np.isfinite(tt) & np.isfinite(zz)
        tt, zz = tt[ok], zz[ok]
        ons, hs = s.buzz_onsets(tt), s.hunts(tt, zz)
        nb = [((ons >= tt[a]) & (ons <= tt[b - 1])).sum() for a, b in hs]
        site, year = s.site_year(tag, sites)
        if len(hs) >= 3 and np.median(nb) >= 4:
            data[tag] = (tt, zz, hs, ons, site, year)
    listed = {t for t in data if t in sites}

    # 1. events and abstentions by split
    for name, keep in (("dev", lambda y: y <= 2013), ("held", lambda y: y >= 2014)):
        sub = {k: v for k, v in data.items() if keep(v[5])}
        df, ab = s.build(sub, 10.0, 60.0)
        ev = df[df.y == 1].groupby(["tag", "hunt"]).ngroups
        print(f"{name}: points {len(df)}, positive points {int(df.y.sum())}, hunts contributing {df.groupby(['tag', 'hunt']).ngroups}, "
              f"hunts with a first buzz in the risk set {ev}, abstained points {ab}")

    df, _ = s.build(data, 10.0, 60.0)
    # 2. site sensitivity
    d2 = df.copy()
    d2.loc[~d2.tag.isin(listed), "site"] = "unlisted"
    s.score(d2, "unlisted tags kept, labelled unlisted", extra=False)
    d3 = df[df.tag.isin(listed)]
    print(f"listed tags only: {d3.tag.nunique()} tags")
    s.score(d3, "unlisted tags removed", extra=False)

    # 3. campaign bootstrap on the primary
    dev, held = df[df.year <= 2013], df[df.year >= 2014]
    cols = ["d", "v", "e", "d0", "dmax", "g"]
    R = s.fit(s.design(dev[cols].to_numpy(), False), dev.y.to_numpy())
    F = s.fit(s.design(dev[cols].to_numpy(), True), dev.y.to_numpy())
    diff = s.loss(R, s.design(held[cols].to_numpy(), False), held.y.to_numpy()) - s.loss(F, s.design(held[cols].to_numpy(), True), held.y.to_numpy())
    camp = (held.site + ":" + held.year.astype(str)).to_numpy()
    uc = np.unique(camp)
    sums = np.array([diff[camp == c].sum() for c in uc])
    cnts = np.array([(camp == c).sum() for c in uc])
    rng = np.random.default_rng(7)
    bs = [sums[k].sum() / cnts[k].sum() for k in (rng.integers(0, len(uc), len(uc)) for _ in range(2000))]
    print(f"campaign bootstrap ({len(uc)} site-years): gain {diff.mean():+.5f}, 95% {np.percentile(bs, 2.5):+.5f} .. {np.percentile(bs, 97.5):+.5f}")
    for c, a, n in zip(uc, sums, cnts):
        print(f"   {c:14s} points {n:6d} gain {a / n:+.5f}")

    # 4. stale cue on the same rows as the primary
    st, _ = s.build(data, 10.0, 60.0, stale=True)
    key = ["tag", "hunt", "e"]
    both = df.merge(st[key + ["g"]].rename(columns={"g": "g_stale"}), on=key)
    print(f"same rows for current and stale cue: {len(both)}")
    s.score(both, "current cue, common rows", extra=False)
    s.score(both.assign(g=both.g_stale), "stale cue, common rows", extra=False)


if __name__ == "__main__":
    main()
