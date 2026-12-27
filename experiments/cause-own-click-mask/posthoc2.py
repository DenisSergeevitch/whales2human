"""POST HOC AFTER THE SECOND REVIEW (26 December 2026). Every number here was chosen after score.txt was seen.
The frozen rule, score.py and score.txt are unchanged, and nothing here replaces the verdict. See README.md.

A. Do the A2 gaps survive when whole dates are resampled? Planned statistic, finer bands, regression, and the
   gap inside single dates. Also with dates joined when they share a wearer (IDN).
B. Where do the shuffled values of the planned permutation centre? (Labels are shuffled inside band x date, the
   statistic is weighted over bands only.) Exact centre, and a p value measured from that centre.
C. Copy excess after clean and after collided overlaps, the ceiling a collision could remove, and cases needed.
D. A made-up table in which near misses are entered at one time and every collision label stays right.
E. The planned gates without disputed wearer credits, without time off the whale, and the tags per date.
F. The one case that differs between score.py and check2.py with the 10 ms window.

python3 -I experiments/cause-own-click-mask/posthoc2.py --csv PATH --out experiments/cause-own-click-mask/posthoc2.txt
"""
import argparse, csv, hashlib, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score as S
import posthoc as P1

DEP = os.path.join(HERE, "..", "behaviour-labels", "deployments.csv")
DEP_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
BINS = np.array([0, .001, .005, .010, .020, .040])
COVS = ["o_n", "prior", "o_dur", "ofirst", "ltprev", "later"]


def mh(z, v, s=None):
    return S.mh_rd(z[v].values.astype(float), z.C.values, z.stratum.values if s is None else s)


def in_date(z, v):
    return mh(z, v, pd.factorize(z.stratum.astype(str) + "|" + z.dstr)[0])


def centre(z, v):
    """exact mean of the planned statistic over all shuffles of C inside band x date"""
    num = den = 0.0
    for _, g in z.groupby("stratum"):
        n1, n0 = int(g.C.sum()), int((1 - g.C).sum())
        if not n1 or not n0:
            continue
        d = sum((h.C.sum() / n1 - (1 - h.C).sum() / n0) * h[v].astype(float).mean() for _, h in g.groupby("dstr"))
        w = n1 * n0 / (n1 + n0)
        num += w * d
        den += w
    return num / den


def shuffles(z, v, B=5000, seed=2):
    rng = np.random.default_rng(seed)
    y, s, t0 = z[v].values.astype(float), z.stratum.values, z.C.values
    blocks = [g.values for _, g in pd.Series(np.arange(len(z))).groupby([s, z.dstr.values])]
    out = np.empty(B)
    for b in range(B):
        t = t0.copy()
        for k in blocks:
            t[k] = rng.permutation(t[k])
        out[b] = S.mh_rd(y, t, s)
    return out


def row_lists(d, c):
    """wearer rows credited to two wearers on one date; next wearer row of every case; twins of a row on other tags"""
    G = d[[f"ICI{i}" for i in range(1, 41)]].to_numpy(float)
    pos = {i: k for k, i in enumerate(d.index)}
    day = d.Date.map(S.parse_date)
    n = d.nClicks.astype(int)

    def twins(i, focal=None):
        k = min(int(n[i]), 41) - 1
        q = d.index[(day == day[i]) & (d.Tag != d.Tag[i]) & (n == n[i])]
        if focal is not None:
            q = [j for j in q if d.Focal[j] == focal]
        return [j for j in q if np.all(np.abs(G[pos[j], :k] - G[pos[i], :k]) <= .002)]

    disputed = {i for i in d.index[d.Focal == 1] if twins(i, 1)}
    nxt = []
    for r in c.itertuples():
        o, w = S.clicks(d.loc[r.orow]), S.clicks(d.loc[r.wrow])
        q = d[(d.REC == r.rec) & (d.Focal == 1) & (d.TsTo > max(o[-1], w[-1])) & (d.TsTo <= o[-1] + 10.0)]
        nxt.append(q.sort_values("TsTo").index[0] if len(q) else -1)
    return disputed, np.array(nxt), twins


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert hashlib.sha256(open(a.csv, "rb").read()).hexdigest() == S.SHA
    d = pd.read_csv(a.csv)
    all_dates = d.Date.map(S.parse_date).nunique()
    d = d[d.Focal.notna()].copy()
    c, _ = S.build(d)
    out = ["POST HOC AFTER THE SECOND REVIEW (26 December 2026), chosen after the score"]
    W = lambda *x: out.append(" ".join(str(v) for v in x))
    sets = [("all dates", c), ("development dates", c[c.later == 0]), ("later dates", c[c.later == 1]),
            ("without 2015-03-02", c[c.dstr != "2015-03-02"])]
    sets = [(k, z.reset_index(drop=True)) for k, z in sets]

    W("\nA. gap (collided minus clean) with whole dates resampled, 2,000 draws, 95% interval")
    for lab, z in sets:
        for v in COVS if lab == "all dates" else COVS[:2]:
            q = z[np.isfinite(z[v].astype(float))].reset_index(drop=True)
            ci, _ = S.date_boot(q, lambda x: mh(x, v))
            W(f"{lab}: {v:6s} planned statistic {mh(q, v):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")
        for v in COVS[:2]:
            ci, _ = S.date_boot(z, lambda x: in_date(x, v))
            W(f"{lab}: {v:6s} inside single dates {in_date(z, v):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")
            ci, _ = S.date_boot(z, lambda x: P1.ols_c(x, v))
            W(f"{lab}: {v:6s} regression on p_hat, p_hat^2 and date {P1.ols_c(z, v):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")
    for nb in (10, 20):
        q = c.copy()
        q["stratum"] = np.minimum((q.ph * nb).astype(int), nb - 1)
        for v in COVS[:2]:
            ci, _ = S.date_boot(q, lambda x: mh(x, v))
            W(f"all dates, {nb} bands: {v:6s} {mh(q, v):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")
    idn = d[d.Focal == 1].groupby("Tag").IDN.first()
    grp = {k: k for k in c.dstr.unique()}
    for _, g in c.assign(idn=c.tag.map(idn)).groupby("idn"):
        ks = sorted({grp[k] for k in g.dstr.unique()})
        grp = {k: (ks[0] if v in ks else v) for k, v in grp.items()}
    q = c.assign(dstr0=c.dstr, dstr=c.dstr.map(grp))
    W(f"dates joined when they share a wearer IDN: {q.dstr.nunique()} groups from {c.dstr.nunique()} dates:",
      "; ".join(" + ".join(sorted(g.dstr0.unique())) for _, g in q.groupby("dstr") if g.dstr0.nunique() > 1))
    for v in COVS[:2]:
        ci, _ = S.date_boot(q, lambda x: mh(x, v))
        W(f"joined groups resampled: {v:6s} planned statistic {mh(q, v):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")

    W("\nB. centre of the shuffled values of the planned permutation (5,000 shuffles, seed 2)")

    def elig(z):
        e = z[(z.prior == 0) & z.ntype.notna()].reset_index(drop=True)
        return e.assign(Y=(e.ntype == e.otype).astype(int))
    for lab, z in sets:
        for v in COVS + ["Y"]:
            if v == "later" and lab != "all dates" and z.later.nunique() < 2:
                continue
            q = elig(z) if v == "Y" else z[np.isfinite(z[v].astype(float))].reset_index(drop=True)
            obs, m, sh = mh(q, v), centre(q, v), shuffles(q, v)
            plain = (np.sum(np.abs(sh) >= abs(obs) - 1e-12) + 1) / 5001
            cent = (np.sum(np.abs(sh - m) >= abs(obs - m) - 1e-12) + 1) / 5001
            W(f"{lab}: {v:6s} n={len(q)} observed {obs:+.4f} centre {m:+.4f} spread {sh.std():.4f} "
              f"two-sided p about zero {plain:.4f}, about the centre {cent:.4f}; inside single dates {in_date(q, v):+.4f}")
    e = elig(c)
    for lab, z in [("all dates", e), ("later dates", e[e.later == 1]), ("without 2015-03-02", e[e.dstr != "2015-03-02"])]:
        z = z.reset_index(drop=True)
        ci, _ = S.date_boot(z, lambda x: in_date(x, "Y"))
        W(f"outcome inside single dates, {lab}: n={len(z)} {in_date(z, 'Y'):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")

    W("\nC. room for an effect")
    fn = lambda z: z.Y.mean() - z.decoy.mean()
    ex = {}
    for lab, z in [("all", e), ("after a collision", e[e.C == 1]), ("after a clean overlap", e[e.C == 0])]:
        ci, _ = S.date_boot(z, fn)
        ex[lab] = (fn(z), *ci)
        W(f"copy excess {lab}: n={len(z)} {fn(z):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")
    _, se = S.date_boot(e, lambda z: mh(z, "Y"))
    mde, share = 2.8 * se, 1 - e.C.mean()
    W(f"clean share of eligible cases {share:.3f}; smallest detectable effect {mde:.4f}")
    for lab, E in zip(("estimate", "lower end", "upper end"), ex["all"]):
        W(f"overall excess at its {lab} {E:+.4f}: cases needed {len(e) * (mde / E) ** 2:.0f}; if a collision removed all "
          f"copying the clean excess would be {E / share:+.4f}, cases needed {len(e) * (mde * share / E) ** 2:.0f}")

    W("\nD. made-up table: phase from the 152 shifts, near pairs entered at one time at the rates that give the observed bins")
    wall = {r: np.sort(np.concatenate([S.clicks(x) for _, x in g[g.Focal == 1].iterrows()]))
            for r, g in d.groupby("REC") if (g.Focal == 1).any()}
    md = [np.array([S.mindist(S.clicks(d.loc[r.orow]) + s, wall[r.rec]) for s in S.SHIFTS]) for r in c.itertuples()]
    hobs, hexp = np.sum(np.stack(c.hobs.values), 0), np.sum(np.stack(c.hexp.values), 0)
    W(f"marks within 20 ms: observed {hobs[:4].sum()} expected {hexp[:4].sum():.1f}; under 1 ms {hobs[0]} against "
      f"{hexp[0]:.1f}; 1 to 20 ms {hobs[1:4].sum()} against {hexp[1:4].sum():.1f}")
    rate = np.r_[0, np.maximum(0, 1 - hobs[1:4] / hexp[1:4]), 0]
    ph = c.ph.values
    ph1 = np.array([((m >= .001) & (m <= .020)).any(1).mean() for m in md])
    rng = np.random.default_rng(5)
    res = []
    for i in range(len(S.SHIFTS)):
        C, sub, only, h = [], [], [], np.zeros(5)
        for m in md:
            x = m[i]
            k = np.digitize(x, BINS) - 1
            y = np.where(rng.random(len(x)) < rate[np.minimum(k, 4)], 0.0, x)
            C.append((y <= .020).any())
            sub.append((y < .001).any())
            only.append(((y >= .001) & (y <= .020)).any())
            h += np.histogram(y, BINS)[0]
        C, sub, only = map(np.array, (C, sub, only))
        res.append((C.sum() / ph.sum(), only.sum() / ph1.sum(), C[~sub].sum() / ph[~sub].sum(), *h))
    res = np.array(res)
    W("mean marks per bin in the made-up table:", [float(round(x, 1)) for x in res[:, 3:].mean(0)], "observed", [int(x) for x in hobs])
    for j, lab, ob in [(0, "A1 ratio", c.C.sum() / ph.sum()), (1, "only 1 to 20 ms counted", None),
                       (2, "overlaps with a mark under 1 ms dropped", c.C[c.any_sub1 == 0].sum() / ph[c.any_sub1 == 0].sum())]:
        if ob is None:
            ob = sum(((m >= .001) & (m <= .020)).any() for m in
                     (S.mindist(S.clicks(d.loc[r.orow]), wall[r.rec]) for r in c.itertuples())) / ph1.sum()
        lo, hi = np.percentile(res[:, j], [2.5, 97.5])
        W(f"{lab}: real table {ob:.3f}, made-up table mean {res[:, j].mean():.3f} (95% of 152 shifts {lo:.3f} to {hi:.3f})")
    none = [np.array([(m[i] < .001).any() for m in md]) for i in range(152)]
    cc = [np.array([(m[i] <= .020).any() for m in md]) for i in range(152)]
    W(f"no fault at all, overlaps with a mark under 1 ms dropped: {np.mean([x[~s].sum() / ph[~s].sum() for x, s in zip(cc, none)]):.3f}")

    W("\nE. credits, attachment and tags per date")
    disputed, nxt, twins = row_lists(d, c)
    raw = open(DEP, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == DEP_SHA
    worn = {("20" + r["tag"][2:4], "sw" + r["tag"][5:]): (float(r["on_whale_s"]), float(r["off_whale_s"]))
            for r in csv.DictReader(raw.decode().splitlines())}
    has = nxt >= 0
    dw, dn = c.wrow.isin(disputed).values, np.isin(nxt, list(disputed))
    off = []
    for r, j in zip(c.itertuples(), nxt):
        on, of = worn[(r.dstr[:4], r.tag)]
        end = max(r.ostart + r.o_dur, d.TsTo[j] + d.Duration[j] if j >= 0 else 0)
        off.append(min(r.ostart, d.TsTo[r.wrow]) < on or end > of)
    off = np.array(off)
    W(f"wearer rows credited to two wearers on one date: {len(disputed)} of {int((d.Focal == 1).sum())}; "
      f"cases using one as W {dw.sum()}, as next coda {(dn & has).sum()}, either {(dw | dn).sum()}")
    W(f"cases reaching into time off the whale: {off.sum()}", c.dstr[off].value_counts().to_dict())
    key = set(zip(c.orow, c.wrow))
    same = swap = 0
    for o, w in key:
        tw = [(x, y) for x in twins(o) for y in twins(w) if d.Tag[x] == d.Tag[y]]
        same += any(k in key for k in tw)
        swap += any((y, x) in key for x, y in tw)
    W(f"cases whose overlap is also a case on another tag: same roles {same}, roles swapped {swap}")
    one = c[c.tag == c.dstr.map(c.groupby("dstr").tag.min())]
    W(f"one tag per date: {len(one)} cases, most tags on one date {one.groupby('dstr').tag.nunique().max()}; "
      f"dates in the table {all_dates}, dates with Focal {d.Date.map(S.parse_date).nunique()}, dates with a case {c.dstr.nunique()}")
    for lab, keep in [("without disputed wearer credits", ~(dw | dn)), ("without time off the whale", ~off),
                      ("without either", ~(dw | dn | off))]:
        z = c[keep].reset_index(drop=True)
        S.analyse(z, out, "planned gates " + lab, full=False)
        for v in COVS[:2]:
            ci, _ = S.date_boot(z, lambda x: mh(x, v))
            W(f"{v} gap with whole dates resampled {mh(z, v):+.4f} ({ci[0]:+.4f} to {ci[1]:+.4f})")

    W("\nF. the 10 ms window in the two programs")
    import check2 as K
    c10, _ = S.build(d, win=.010)
    k10 = pd.DataFrame(K.cases(K.load(a.csv), win=.010)[0])
    x = c10.sort_values(["dstr", "tag", "o_n", "o_dur", "ltprev"]).reset_index(drop=True)
    y = k10.sort_values(["date", "tag", "n", "dur", "ltp"]).reset_index(drop=True)
    assert ((x.dstr == y.date) & (x.tag == y.tag) & (x.o_n == y.n) & ((x.o_dur - y.dur).abs() < 1e-6) & (x.C == y.C)).all()
    for i in np.flatnonzero((x.ph - y.ph).abs() > 1e-9):
        W(f"one case with {x.ph[i] * 152:.0f} of 152 shifts colliding in score.py and {y.ph[i] * 152:.0f} in check2.py; "
          f"band {x.stratum[i]} against {y.s[i]} (limit 0.6 = {0.6 * 152:.1f} shifts)")
    W(f"cases in different bands: {(x.stratum != y.s).sum()}; cases with p_hat exactly 0.4: {(np.abs(x.ph - .4) < 1e-9).sum()}")
    txt = "\n".join(out) + "\n"
    open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
