"""Second program for the held counts of tail_views.py (post hoc, 2026-12-25).

Separately written in pandas and numpy, but with the same rules 1-7 of the
plan: the same shifts tried, tolerance, bins, tie rule, mutual-best links and
caller-label join. It is a check of the code and not an independent method,
and it repeats the label-join error described in theories/current/tail-views.md.

It recomputes for the held dates: rows, accepted file pairs, N, T, H, NF, F,
Nr, the two sign tests and the sample minimum. It adds exact binomial bounds
(calls taken as independent) and the held rows outside every accepted file
pair. It does not recompute the bootstrap bounds, calls with equal counts,
interior differences, closeness of the marks, the coverage table or any
development number, and it would not print a verdict above the minimum.

Docstring corrected 2026-12-26; it said "Independent recount" and "different
matching". The code is unchanged.

python3 -I experiments/tail_views_recount.py S01.csv S19A.csv
"""
import sys
from collections import Counter
from math import comb

import numpy as np
import pandas as pd

HELD = {"sw091": "2015-04-01", "sw100": "2015-04-10", "sw133": "2016-05-12"}
TOL, BIN, WIN = 0.005, 0.2, 0.5


def clicks(df):
    out = []
    for _, r in df.iterrows():
        n = int(r.nClicks)
        ici = r[[f"ICI{i}" for i in range(1, n)]].to_numpy(float)
        out.append(r.TsTo + np.concatenate([[0.0], np.cumsum(ici)]))
    return out


def votes(ta, tb):
    """For every candidate shift, number of a-clicks with a b-click within TOL."""
    best = (0, np.inf, None)
    for s in (ta[:, None] - tb[None, :]).ravel():
        d = np.abs(ta[:, None] - (tb[None, :] + s)).min(axis=1)
        m = int((d <= TOL).sum())
        r = float(d[d <= TOL].sum())
        if m > best[0] or (m == best[0] and r < best[1]):
            best = (m, r, s)
    return best


def upper_cp(x, n, a=0.05):
    """One-sided exact (Clopper-Pearson) upper bound for x events in n."""
    if x >= n:
        return 1.0
    lo, hi = x / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        cdf = sum(comb(n, i) * mid**i * (1 - mid) ** (n - i) for i in range(x + 1))
        lo, hi = (mid, hi) if cdf > a else (lo, mid)
    return hi


def main(s01, s19a):
    d = pd.read_csv(s01)
    d["line"] = np.arange(2, len(d) + 2)
    d["tag"] = d.REC.str[:6]
    d = d[d.tag.str[:5].isin(HELD)].copy()
    d["date"] = d.tag.str[:5].map(HELD)
    d["file"] = d.REC.str[:9]
    f = pd.read_csv(s19a, usecols=["REC", "TsTo", "Focal"], low_memory=False)
    f["k"] = f.REC + "|" + f.TsTo.round(3).astype(str)
    d["k"] = d.REC + "|" + d.TsTo.round(3).astype(str)
    d = d.merge(f[["k", "Focal"]].drop_duplicates("k"), on="k", how="left")
    d["t"] = clicks(d)
    print("held rows", len(d))
    cands = []
    for date, g in d.groupby("date"):
        tags = sorted(g.tag.unique())
        for i, A in enumerate(tags):
            for B in tags[i + 1:]:
                ga, gb = g[g.tag == A], g[g.tag == B]
                for ra in ga.itertuples():
                    ia = np.diff(ra.t)
                    for rb in gb.itertuples():
                        ib = np.diff(rb.t)
                        if not (np.abs(ia[:, None] - ib[None, :]) <= 2 * TOL).any():
                            continue
                        m, res, s = votes(ra.t, rb.t)
                        if m >= 3:
                            cands.append(dict(a=ra, b=rb, m=m, res=res, s=s,
                                              fp=(ra.file, rb.file)))
    links, accepted = [], set()
    for fp in sorted({c["fp"] for c in cands}):
        cs = [c for c in cands if c["fp"] == fp]
        h = Counter(int(round(c["s"] / BIN)) for c in cs)
        mode = min(h, key=lambda k: (-h[k], k))
        sup = h[mode] + max(h.get(mode - 1, 0), h.get(mode + 1, 0))
        sec = max([v for k, v in h.items() if abs(k - mode) > 1], default=0)
        if sup < 5 or sup < 3 * sec:
            continue
        accepted.add(fp)
        ok = [c for c in cs if abs(c["s"] - mode * BIN) <= WIN]
        key = lambda c: (c["m"], -c["res"])
        for c in ok:
            pa = sorted((x for x in ok if x["a"].line == c["a"].line), key=key, reverse=True)
            pb = sorted((x for x in ok if x["b"].line == c["b"].line), key=key, reverse=True)
            if pa[0] is c and pb[0] is c and (len(pa) == 1 or key(pa[1]) != key(c)) \
                    and (len(pb) == 1 or key(pb[1]) != key(c)):
                links.append(c)
    print("accepted file pairs", sorted(accepted))
    k = Counter()
    for c in links:
        ta, tb = c["a"].t, c["b"].t + c["s"]
        used, ia, ib = set(), [], []
        for i, t in enumerate(ta):
            dd = [(abs(t - u), j) for j, u in enumerate(tb) if j not in used and abs(t - u) <= TOL]
            if dd:
                j = min(dd)[1]
                used.add(j)
                ia.append(i)
                ib.append(j)
        hA, hB = min(ia), min(ib)
        tA, tB = len(ta) - 1 - max(ia), len(tb) - 1 - max(ib)
        k["N"] += 1
        k["T"] += tA != tB
        k["H"] += hA != hB
        k["Tonly"] += tA != tB and hA == hB
        k["Honly"] += hA != hB and tA == tB
        fa, fb = c["a"].Focal == 1, c["b"].Focal == 1
        if fa != fb:
            tn, tf = (tA, tB) if fa else (tB, tA)
            k["NF"] += 1
            k["F"] += tf < tn
            k["Nr"] += tn < tf
            k["NF_" + c["a"].tag + "/" + c["b"].tag] += 1
        k["N_" + c["a"].date] += 1
    print(dict(sorted(k.items())))
    p1 = sum(comb(k["Tonly"] + k["Honly"], i) for i in range(k["Tonly"], k["Tonly"] + k["Honly"] + 1)) / 2 ** (k["Tonly"] + k["Honly"])
    p2 = sum(comb(k["F"] + k["Nr"], i) for i in range(k["F"], k["F"] + k["Nr"] + 1)) / 2 ** (k["F"] + k["Nr"])
    print(f"sign p1 {p1:.4f}  p2 {p2:.4f}")
    print(f"exact one-sided 95% upper: far-ends-first share {k['F']}/{k['NF']} <= {upper_cp(k['F'], k['NF']):.4f}; "
          f"tail-differs share {k['T']}/{k['N']} <= {upper_cp(k['T'], k['N']):.4f}")
    dates = sum(1 for x in k if x.startswith("N_"))
    enough = k["N"] >= 100 and k["NF"] >= 40 and dates >= 2
    print("verdict:", "NO VERDICT (sample below the frozen minimum)" if not enough else "see plan")
    inside = d.apply(lambda r: any(r.file in fp for fp in accepted), axis=1)
    print("held rows outside every accepted file pair:", int((~inside).sum()), "by tag:",
          d[~inside].groupby("tag").size().to_dict())
    print("held wearer-credited rows outside:", int(((~inside) & (d.Focal == 1)).sum()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
