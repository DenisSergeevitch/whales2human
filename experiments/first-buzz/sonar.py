"""Post hoc after the second independent review (2026-12-23). No vote; the frozen verdict stays as printed by score.py.

The tags of clall.txt that are absent from ListOfTagsUsed.txt are sonar-exposure deployments. The source supplement
(SpermWhaleCueRatesSuppPub1.Rmd at f35af43, "Data pre-processing") drops the tags marked "sonar" in the authors'
dive table before it writes the tag list, and #1953 read that table: all 32 unlisted tags are marked "sonar",
all 118 listed tags "no_sonar". We did not read the dive table ourselves. This script checks that the unlisted tags
are exactly the 32 names #1953 gives, then splits the frozen held-out score by that mark.

1. Eligible tags by split, site label as scored, and mark (listed = no known exposure, sonar = exposed at some time
   during the record; when is not marked).
2. The frozen fit (development exactly as in score.py, all 12 tags, nothing refitted): held-out gain on listed tags
   and on sonar tags, each with its own date bootstrap, for the primary outcome and for the 30 s lead (rule 4).

Usage: python3 -I -u sonar.py CLALL_TXT TAG_LIST
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd

import score as s

# the 32 tags marked "sonar" in the authors' dive table, as listed by #1953 (experiments/unlisted-tags/results/sonar.txt)
SONAR = set("""
sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a sw09_160a sw16_126a sw16_130a sw16_134b sw16_135a
sw16_136a sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a sw19_241a sw19_241b
sw19_243a sw19_245a sw19_248a sw19_248b sw19_250a sw19_253c sw19_254a sw19_255b sw19_255c sw19_259b
""".split())
COLS = ["d", "v", "e", "d0", "dmax", "g"]
rng = np.random.default_rng(11)


def date_ci(diff, dates):
    """pooled date bootstrap (sum of differences over sum of points), 2,000 draws"""
    ud, inv = np.unique(dates, return_inverse=True)
    sums, cnts = np.bincount(inv, weights=diff), np.bincount(inv)
    bs = [sums[k].sum() / cnts[k].sum() for k in (rng.integers(0, len(ud), len(ud)) for _ in range(2000))]
    return np.percentile(bs, [2.5, 97.5])


def main():
    raw = pd.read_csv(sys.argv[1], sep=" ")
    tl = pd.read_csv(sys.argv[2], sep=" ")
    sites = dict(zip(tl.tag, tl.location))
    in_table = set(raw.tag.unique())
    unlisted = in_table - set(sites)
    print(f"tags in clall.txt {len(in_table)}, in the tag list {len(in_table & set(sites))}, absent from it {len(unlisted)}; "
          f"absent tags are exactly the 32 sonar tags named by #1953: {unlisted == SONAR}")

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

    # 1. eligible tags by split, site and mark
    el = pd.DataFrame([(t, v[4], v[5], "dev" if v[5] <= 2013 else "held", "sonar" if t in SONAR else "listed")
                       for t, v in data.items()], columns=["tag", "site", "year", "split", "mark"])
    for sp, g in el.groupby("split"):
        print(f"{sp}: tags {len(g)}, years {g.year.min()}-{g.year.max()}, listed {(g.mark == 'listed').sum()}, sonar {(g.mark == 'sonar').sum()}")
        for (site, mark), h in g.groupby(["site", "mark"]):
            print(f"   {site:13s} {mark:6s} tags {len(h):2d}: {' '.join(sorted(h.tag))}")

    # 2. frozen fit, held-out gain by mark
    for gap, label in ((10.0, "primary (t+10, t+70]"), (30.0, "rule 4 (t+30, t+90]")):
        df, _ = s.build(data, gap, 60.0)
        dev, held = df[df.year <= 2013], df[df.year >= 2014].reset_index(drop=True)
        R = s.fit(s.design(dev[COLS].to_numpy(), False), dev.y.to_numpy())
        F = s.fit(s.design(dev[COLS].to_numpy(), True), dev.y.to_numpy())
        Xh, yh = held[COLS].to_numpy(), held.y.to_numpy()
        diff = s.loss(R, s.design(Xh, False), yh) - s.loss(F, s.design(Xh, True), yh)
        mark = np.where(held.tag.isin(SONAR), "sonar", "listed")
        dates, site = held.date.to_numpy(), held.site.to_numpy()
        print(f"[{label}] frozen fit, all held-out: points {len(held)}, gain {diff.mean():+.5f}")
        for m in ("listed", "sonar"):
            k = mark == m
            lo, hi = date_ci(diff[k], dates[k])
            ev = held[k & (yh == 1)].groupby(["tag", "hunt"]).ngroups
            print(f"[{label}]   {m:6s} tags {held.tag[k].nunique():2d} dates {len(set(dates[k])):2d} points {k.sum():6d} ({k.mean():.1%}) "
                  f"hunts with a first buzz {ev:3d} gain {diff[k].mean():+.5f}  95% date CI {lo:+.5f} .. {hi:+.5f}")
            for st in sorted(set(site[k])):
                kk = k & (site == st)
                print(f"[{label}]      {m:6s} {st:9s} tags {held.tag[kk].nunique():2d} points {kk.sum():6d} gain {diff[kk].mean():+.5f}")
        both = sorted(set(dates[mark == "listed"]) & set(dates[mark == "sonar"]))
        print(f"[{label}]   dates holding both listed and sonar tags: {len(both)} {' '.join(both)}")


if __name__ == "__main__":
    main()
