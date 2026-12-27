"""Own-click masking as a natural experiment (Stage 5 Cause). See plan.md.

python3 -I experiments/cause-own-click-mask/score.py --csv PATH/dswp-2014-2016-retagged-maor-2025.csv --out experiments/cause-own-click-mask/score.txt
"""
import argparse, hashlib, json
import numpy as np, pandas as pd

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHIFTS = np.array([s for s in range(-100, 101) if abs(s) >= 25]) / 1000.0  # 152 offsets
EDGES = [0, .2, .4, .6, .8, 1.0000001]
LATER = pd.Timestamp("2015-04-01")


HEB = {"מרץ": "03", "מאי": "05"}  # Hebrew month names in Date: March, May


def parse_date(s):
    dd, mm, yy = s.split("-")
    return pd.Timestamp(f"{yy}-{HEB.get(mm, mm)}-{dd}")


def clicks(row):
    n = min(int(row.nClicks), 41)  # the table stores at most 40 gaps
    ici = [row[f"ICI{i}"] for i in range(1, n)]
    return row.TsTo + np.concatenate([[0.0], np.cumsum(ici)])


def mindist(a, b):
    """for each element of a, the distance to the nearest element of sorted b"""
    i = np.searchsorted(b, a)
    lo = np.abs(a - b[np.clip(i - 1, 0, len(b) - 1)])
    hi = np.abs(a - b[np.clip(i, 0, len(b) - 1)])
    return np.minimum(lo, hi)


def build(d, win=0.020, only_1_20=False):
    cases, excl = [], {"duplicate_or_echo": 0}
    for rec, g in d.groupby("REC", sort=True):
        g = g.sort_values("TsTo")
        w = g[g.Focal == 1]
        o = g[g.Focal == 0]
        if not len(w) or not len(o):
            continue
        wc = {i: clicks(r) for i, r in w.iterrows()}
        wall = np.sort(np.concatenate(list(wc.values())))
        wst = {i: c[0] for i, c in wc.items()}
        for oi, orow in o.iterrows():
            oc = clicks(orow)
            ov = [i for i, c in wc.items() if oc[0] < c[-1] and oc[-1] > c[0]]
            if not ov:
                continue
            dup = False
            for i in ov:
                c = wc[i]
                if len(c) == len(oc):
                    lag = oc - c
                    if abs(lag[0]) < 0.1 and np.all(np.abs(lag - lag[0]) <= 0.002):
                        dup = True
            if dup:
                excl["duplicate_or_echo"] += 1
                continue
            W = max(ov, key=lambda i: wst[i])
            wrow = w.loc[W]
            md = mindist(oc, wall)

            def coll(m):
                if only_1_20:
                    return bool(np.any((m >= 0.001) & (m <= win)))
                return bool(np.any(m <= win))

            C = coll(md)
            ph = np.mean([coll(mindist(oc + s, wall)) for s in SHIFTS])
            # previous own coda before W
            prevw = w[(w.TsTo < wrow.TsTo)]
            tprev = (wrow.TsTo - (prevw.TsTo.max())) if len(prevw) else np.nan
            # next own coda
            oend, wend = oc[-1], wc[W][-1]
            nxt = w[(w.TsTo > max(oend, wend)) & (w.TsTo <= oend + 10.0)]
            ntype = nxt.sort_values("TsTo").iloc[0].guy_coda_type if len(nxt) else None
            # decoy pool: same Tag, other REC or same REC > 600 s away, Focal 0, type != W type
            tag = orow.Tag
            pool = d[(d.Tag == tag) & (d.Focal == 0) & (d.guy_coda_type != wrow.guy_coda_type) &
                     ((d.REC != rec) | ((d.TsTo - orow.TsTo).abs() > 600))]
            decoy = np.mean(pool.guy_coda_type.values == ntype) if (ntype is not None and len(pool)) else np.nan
            # hidden-click gaps (O with >= 4 clicks)
            hid_obs = hid_exp = 0.0
            if len(oc) >= 4:
                gaps = np.diff(oc)
                for k in range(len(gaps)):
                    other = np.delete(gaps, k)
                    if gaps[k] >= 1.7 * np.median(other):
                        mid = oc[k] + gaps[k] / 2
                        hid_obs += float(mindist(np.array([mid]), wall)[0] <= 0.020)
                        hid_exp += np.mean([mindist(np.array([mid + s]), wall)[0] <= 0.020 for s in SHIFTS])
            # mark-pair distance bins (observed vs shift expectation)
            bins = np.array([0, .001, .005, .010, .020, .040])
            hobs = np.histogram(md, bins)[0]
            hexp = np.mean([np.histogram(mindist(oc + s, wall), bins)[0] for s in SHIFTS], axis=0)
            cases.append(dict(
                rec=rec, tag=tag, date=parse_date(orow.Date), orow=oi, wrow=W,
                C=int(C), ph=ph, ostart=oc[0], o_n=len(oc), o_dur=oc[-1] - oc[0],
                otype=orow.guy_coda_type, wtype=wrow.guy_coda_type,
                prior=int(orow.guy_coda_type == wrow.guy_coda_type),
                ofirst=int(oc[0] < wc[W][0]), ltprev=np.log(tprev) if tprev == tprev and tprev > 0 else np.nan,
                ntype=ntype, decoy=decoy, any_sub1=int(np.any(md < 0.001)),
                hid_obs=hid_obs, hid_exp=hid_exp, hobs=hobs, hexp=hexp))
    c = pd.DataFrame(cases)
    c["later"] = (c.date >= LATER).astype(int)
    c["dstr"] = c.date.dt.strftime("%Y-%m-%d")
    c["stratum"] = np.digitize(c.ph, EDGES) - 1
    return c, excl


def mh_rd(y, t, s):
    num = den = 0.0
    for k in np.unique(s):
        m = s == k
        n1, n0 = t[m].sum(), (1 - t[m]).sum()
        if n1 == 0 or n0 == 0:
            continue
        wgt = n1 * n0 / (n1 + n0)
        num += wgt * (y[m & (t == 1)].mean() - y[m & (t == 0)].mean())
        den += wgt
    return num / den if den else np.nan


def date_boot(c, fn, B=2000, seed=1):
    rng = np.random.default_rng(seed)
    dates = c.dstr.unique()
    groups = {k: g for k, g in c.groupby("dstr")}
    out = []
    for _ in range(B):
        pick = rng.choice(dates, len(dates), replace=True)
        out.append(fn(pd.concat([groups[k] for k in pick], ignore_index=True)))
    out = np.array(out, float)
    out = out[np.isfinite(out)]
    return np.percentile(out, [2.5, 97.5]), out.std(ddof=1)


def perm(c, y, B=5000, seed=2, side="two"):
    rng = np.random.default_rng(seed)
    t = c.C.values.copy()
    s = c.stratum.values
    blocks = [np.where((c.stratum.values == k) & (c.dstr.values == dd))[0]
              for k, dd in sorted(set(zip(c.stratum.values, c.dstr.values)))]  # sorted: same draws every run
    obs = mh_rd(y, t, s)
    cnt = 0
    for _ in range(B):
        tp = t.copy()
        for b in blocks:
            tp[b] = rng.permutation(tp[b])
        v = mh_rd(y, tp, s)
        cnt += (v <= obs) if side == "less" else (abs(v) >= abs(obs))
    return obs, (cnt + 1) / (B + 1)


def smd(x, t, s):
    x = np.asarray(x, float)
    sd = np.sqrt((np.nanvar(x[t == 1]) + np.nanvar(x[t == 0])) / 2)
    return mh_rd(x, t, s) / sd if sd > 0 else np.nan


def analyse(c, out, label, full=True):
    P = lambda *a: out.append(" ".join(str(x) for x in a))
    P(f"\n=== {label} ===")
    P("cases", len(c), "dates", c.dstr.nunique(), "tags", c.tag.nunique(), "C=1", int(c.C.sum()),
      "sum p_hat", round(c.ph.sum(), 2))
    R = c.C.sum() / c.ph.sum()
    ci, _ = date_boot(c, lambda z: z.C.sum() / z.ph.sum())
    a1 = bool(ci[0] <= 1 <= ci[1])
    P(f"A1 R = {R:.3f}  95% date CI {ci[0]:.3f} to {ci[1]:.3f}  pass={a1}")
    res = dict(R=R, R_ci=list(ci), A1=a1)
    if full:
        hobs = np.sum(np.stack(c.hobs.values), axis=0); hexp = np.sum(np.stack(c.hexp.values), axis=0)
        P("mark distance bins (ms) 0-1,1-5,5-10,10-20,20-40 observed:", list(map(int, hobs)),
          "expected:", [round(x, 1) for x in hexp], "ratio:", [round(a / b, 2) for a, b in zip(hobs, hexp)])
        P(f"hidden-click gaps near a wearer click: observed {c.hid_obs.sum():.0f} expected {c.hid_exp.sum():.1f}")
        P("cases with a mark pair under 1 ms:", int(c.any_sub1.sum()))
    # A2
    t, s = c.C.values, c.stratum.values
    pmin = 1.0
    covs = ["o_n", "o_dur", "prior", "ofirst", "ltprev", "later"]
    for v in covs:
        cc = c[np.isfinite(c[v].astype(float))].reset_index(drop=True)
        obs, p = perm(cc, cc[v].astype(float).values, B=5000 if full else 1000)
        P(f"A2 {v:7s} n={len(cc)} diff={obs:+.4f} SMD={smd(cc[v].values, cc.C.values, cc.stratum.values):+.3f} perm p={p:.4f}")
        pmin = min(pmin, p)
    a2 = pmin >= 0.01
    P(f"A2 pass={a2} (min p {pmin:.4f})")
    res.update(A2=a2, A2_pmin=pmin)
    # outcome
    e = c[(c.prior == 0) & c.ntype.notna()].reset_index(drop=True)
    P("eligible (W type != O type):", int((c.prior == 0).sum()), "with next wearer coda:", len(e),
      "abstain (no next coda in 10 s):", int(((c.prior == 0) & c.ntype.isna()).sum()))
    e["Y"] = (e.ntype == e.otype).astype(int)
    P("Y rate C=1:", f"{e.Y[e.C == 1].mean():.3f} (n={int((e.C == 1).sum())})",
      "C=0:", f"{e.Y[e.C == 0].mean():.3f} (n={int((e.C == 0).sum())})")
    rdfn = lambda z: mh_rd(z.Y.values, z.C.values, z.stratum.values)
    rd = rdfn(e)
    ci, se = date_boot(e, rdfn)
    _, p1 = perm(e, e.Y.values, B=5000 if full else 1000, side="less")
    P(f"OUTCOME MH risk difference {rd:+.4f}  95% date CI {ci[0]:+.4f} to {ci[1]:+.4f}  SE {se:.4f}  one-sided perm p={p1:.4f}")
    mde = 2.8 * se
    ee = e[e.decoy.notna()]
    efn = lambda z: z.Y.mean() - z.decoy.mean()
    E = efn(ee); eci, _ = date_boot(ee, efn)
    P(f"F copy excess E = {E:+.4f} (Y {ee.Y.mean():.4f} vs decoy {ee.decoy.mean():.4f}, n={len(ee)})  95% date CI {eci[0]:+.4f} to {eci[1]:+.4f}")
    P(f"F MDE = {mde:.4f}  verdict = {'too weak' if E < mde else 'room for an effect'}")
    pl = c[c.ofirst == 0].reset_index(drop=True)
    plfn = lambda z: mh_rd(z.prior.values.astype(float), z.C.values, z.stratum.values)
    prd = plfn(pl); pci, _ = date_boot(pl, plfn)
    P(f"PLACEBO (W starts first, W type == O type) n={len(pl)} RD {prd:+.4f}  95% date CI {pci[0]:+.4f} to {pci[1]:+.4f}")
    found = a1 and a2 and ci[1] < 0 and p1 <= 0.05 and pci[0] <= 0 <= pci[1]
    P(f"STAGE 5 found passes: {found}")
    res.update(RD=rd, RD_ci=list(ci), p1=p1, E=E, E_ci=list(eci), MDE=mde, placebo=prd, placebo_ci=list(pci), found=found,
               n_elig=len(e))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sha = hashlib.sha256(open(a.csv, "rb").read()).hexdigest()
    assert sha == SHA, sha
    d = pd.read_csv(a.csv)
    out = [f"input sha256 {sha}", f"rows {len(d)}, missing Focal excluded {int(d.Focal.isna().sum())}"]
    d = d[d.Focal.notna()].copy()
    c, excl = build(d)
    out.append(f"excluded duplicate/echo listings: {excl['duplicate_or_echo']}")
    res = {"primary": analyse(c, out, "PRIMARY 20 ms, all dates")}
    out.append("\nper date: date cases C=1 sum_p_hat eligible_with_next Y_C1 Y_C0")
    for k, g in c.groupby("dstr"):
        e = g[(g.prior == 0) & g.ntype.notna()]
        y = (e.ntype == e.otype)
        out.append(f"{k} {len(g)} {int(g.C.sum())} {g.ph.sum():.1f} {len(e)} "
                   f"{y[e.C == 1].sum()}/{(e.C == 1).sum()} {y[e.C == 0].sum()}/{(e.C == 0).sum()}")
    top = c.dstr.value_counts().index[0]
    first_tag = c.groupby("dstr").tag.min()
    subsets = [
        ("development dates (before 2015-04-01)", c[c.later == 0]),
        ("later dates (2015-04-01 on)", c[c.later == 1]),
        ("one tag per date", c[c.tag == c.dstr.map(first_tag)]),
        (f"without dominant date {top}", c[c.dstr != top]),
        ("drop cases with a mark pair under 1 ms", c[c.any_sub1 == 0]),
    ]
    for lab, sub in subsets:
        res[lab] = analyse(sub.reset_index(drop=True), out, lab, full=False)
    for lab, kw in [("window 10 ms", dict(win=0.010)), ("window 30 ms", dict(win=0.030)),
                    ("C counts only 1-20 ms", dict(only_1_20=True))]:
        cc, _ = build(d, **kw)
        res[lab] = analyse(cc, out, lab, full=False)
    txt = "\n".join(out) + "\n"
    open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
