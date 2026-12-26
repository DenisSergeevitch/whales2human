"""Exploratory, written after the frozen result (NOT HELD). No vote.

Why did a cue that helped on development sites fail on held-out tags?
1. Held-out slope: refit R and F on the held-out points themselves (in-sample gain, slope sign).
2. Relative pace: cue = log median gap in (t-30, t] minus log median of all usual gaps of the hunt before t-30
   (removes tag- and site-level differences in clicking pace), dev fit -> held score.

Usage: python3 -I -u explore.py CLALL_TXT TAG_LIST
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd

import score as s


def relative(data):
    out = []
    for tag, (tt, zz, hs, ons, site, year) in data.items():
        for n, (a, b) in enumerate(hs):
            t_, z_ = tt[a:b], zz[a:b]
            inside = ons[(ons >= t_[0]) & (ons <= t_[-1])]
            fb = inside[0] if len(inside) else np.inf
            rows, _ = s.points(t_, z_, fb, 10.0, 60.0)
            for r in rows:
                t = t_[0] + r[2]
                k = np.searchsorted(t_, t - 30.0, "right")
                g = np.diff(t_[:k])
                g = g[(g >= s.USUAL[0]) & (g <= s.USUAL[1])]
                if len(g) < 5:
                    continue
                r = list(r)
                r[5] = r[5] - np.log(np.median(g))
                out.append((tag, site, year, f"{site}:{tag[:8]}", n) + tuple(r))
    return pd.DataFrame(out, columns=["tag", "site", "year", "date", "hunt", "d", "v", "e", "d0", "dmax", "g", "y"])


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
    df, _ = s.build(data, 10.0, 60.0)
    cols = ["d", "v", "e", "d0", "dmax", "g"]
    for name, part in (("dev", df[df.year <= 2013]), ("held", df[df.year >= 2014])):
        X, y = part[cols].to_numpy(), part.y.to_numpy()
        R, F = s.fit(s.design(X, False), y), s.fit(s.design(X, True), y)
        g = (s.loss(R, s.design(X, False), y) - s.loss(F, s.design(X, True), y)).mean()
        print(f"in-sample {name}: slope of log gap {F[2][-1] / F[1][-1]:+.3f}, in-sample gain {g:+.5f} nats/pt, mean log gap {part.g.mean():+.3f}")
    for site in sorted(df.site.unique()):
        p = df[df.site == site]
        print(f"  site {site:13s} mean log gap {p.g.mean():+.3f} (median gap {np.exp(p.g.median()):.3f} s), event rate {p.y.mean():.3f}")
    rel = relative(data)
    print(f"relative-pace risk set {len(rel)} points")
    s.score(rel, "exploratory relative pace", extra=True)


if __name__ == "__main__":
    main()
