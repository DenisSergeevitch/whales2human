"""POST HOC AFTER THE THIRD REVIEW (26 December 2026): what does the planned test say when the phase IS a coin toss?

plan.md takes the expected collision chance p_hat from shifts of 25 to 100 ms around the actual position and leaves
out the 25 ms on either side of it. So p_hat depends on where the clicks fell. Control: move every coda of another
whale by a random -100 to +100 ms, then find overlaps, collisions, p_hat and bands again and repeat the planned test.
In such a table the phase is random by construction. The frozen rule, score.py and score.txt are unchanged.

A. Tables scored by score.py itself (build and perm, 1,000 shuffles).
B. Many more tables from a lookup of every coda at every offset of -200 to +200 ms in steps of 1 ms. At offset 0 the
   lookup must give the cases of score.py. Moves: independent per coda (main), one move per date, and independent
   moves that keep the coda over the same wearer coda.
C. p_hat of the same coda where its clicks collide and where they do not.
D. The cause, tested: the same random tables with an expected chance that does not depend on where the clicks fell
   (the share of all 201 moves that collide, one fixed number per coda).
E. The smallest detectable effect from the spread of the random tables, beside the planned one.

python3 -I experiments/cause-own-click-mask/posthoc3.py --csv PATH --out experiments/cause-own-click-mask/posthoc3.txt
"""
import argparse, hashlib, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S
import posthoc as P1

OFF = np.arange(-200, 201)
SH = np.array([s for s in range(-100, 101) if abs(s) >= 25])
COVS = ["o_n", "o_dur", "prior", "ofirst", "ltprev", "later"]


def lookup(d):
    """one row per coda of another whale that overlaps a wearer coda at some offset of -100 to +100 ms"""
    rows = []
    for rec, g in d.groupby("REC", sort=True):
        g = g.sort_values("TsTo")
        w, o = g[g.Focal == 1], g[g.Focal == 0]
        if not len(w) or not len(o):
            continue
        wc = [S.clicks(r) for _, r in w.iterrows()]
        wall = np.sort(np.concatenate(wc))
        st, en = np.array([c[0] for c in wc]), np.array([c[-1] for c in wc])
        wt = w.guy_coda_type.values
        for _, r in o.iterrows():
            oc = S.clicks(r)
            a, b = oc[0] + OFF / 1000, oc[-1] + OFF / 1000
            over = (a[:, None] < en) & (b[:, None] > st)
            use = np.where(over.any(1), len(st) - 1 - over[:, ::-1].argmax(1), -1)   # latest-starting overlapped wearer coda
            if (use[100:301] < 0).all():
                continue
            hit = (S.mindist((oc[None] + OFF[:, None] / 1000).ravel(), wall) <= .020).reshape(len(OFF), -1).any(1)
            after = np.maximum(b, np.where(use >= 0, en[use], -np.inf))
            nx = np.array([next((k for k in range(len(st)) if st[k] > x and st[k] <= y + 10), -1) for x, y in zip(after, b)])
            prev = np.array([st[k] - st[:k].max() if k > 0 and (st[:k] < st[k]).any() else np.nan for k in use])
            rows.append(dict(date=S.parse_date(r.Date).strftime("%Y-%m-%d"), otype=r.guy_coda_type, n=len(oc),
                             dur=oc[-1] - oc[0], hit=hit, use=use, a=a, first=a < st[use], prior=wt[use] == r.guy_coda_type,
                             lt=np.log(np.where(prev > 0, prev, np.nan)), has=nx >= 0, y=(nx >= 0) & (wt[nx] == r.guy_coda_type)))
    return rows


class Bank:
    def __init__(self, rows):
        A = lambda k: np.stack([r[k] for r in rows])
        self.hit, self.use, self.first, self.prior = A("hit"), A("use"), A("first"), A("prior")
        self.lt, self.has, self.y = A("lt"), A("has"), A("y")
        self.n, self.dur = np.array([r["n"] for r in rows]), np.array([r["dur"] for r in rows])
        self.date = np.array([r["date"] for r in rows])
        self.ph = np.stack([self.hit[:, 200 + m + SH].mean(1) for m in range(-100, 101)], 1)   # p_hat at every move

    def table(self, m):
        i, k = np.arange(len(m)), m + 200
        t = pd.DataFrame(dict(C=self.hit[i, k].astype(int), ph=self.ph[i, m + 100], o_n=self.n, o_dur=self.dur,
                              prior=self.prior[i, k].astype(int), ofirst=self.first[i, k].astype(int), ltprev=self.lt[i, k],
                              dstr=self.date, has=self.has[i, k], Y=self.y[i, k].astype(int)))
        t["later"] = (t.dstr >= "2015-04-01").astype(int)
        t["stratum"] = np.digitize(t.ph, S.EDGES) - 1
        return t[self.use[i, k] >= 0].reset_index(drop=True)


def stats(t):
    mh = lambda z, v, s=None: S.mh_rd(z[v].values.astype(float), z.C.values, z.stratum.values if s is None else s)
    e, pl, l = t[(t.prior == 0) & t.has], t[t.ofirst == 0], t[t.ltprev.notna()]
    b20 = np.minimum((t.ph.values * 20).astype(int), 19)
    sd = pd.factorize(t.stratum.astype(str) + t.dstr)[0]
    r = {"type gap, planned": mh(t, "prior"), "type gap, 20 bands": mh(t, "prior", b20), "type gap, inside single dates": mh(t, "prior", sd),
         "click gap, planned": mh(t, "o_n"), "click gap, 20 bands": mh(t, "o_n", b20), "click gap, inside single dates": mh(t, "o_n", sd),
         "duration gap": mh(t, "o_dur"), "started first": mh(t, "ofirst"), "log wait": mh(l, "ltprev"), "later date": mh(t, "later"),
         "placebo": mh(pl, "prior"), "effect": mh(e, "Y"), "A1 ratio": t.C.sum() / t.ph.sum(),
         "lowest band, collided minus sum of p_hat": t.C[t.stratum == 0].sum() - t.ph[t.stratum == 0].sum(),
         "same type, collided over sum of p_hat": t.C[t.prior == 1].sum() / t.ph[t.prior == 1].sum(),
         "other type, collided over sum of p_hat": t.C[t.prior == 0].sum() / t.ph[t.prior == 0].sum(),
         "clicks, sum of (C - p_hat)(x - mean) per case": ((t.C - t.ph) * (t.o_n - t.o_n.mean())).mean(),
         "same type, sum of (C - p_hat)(x - mean) per case": ((t.C - t.ph) * (t.prior - t.prior.mean())).mean()}
    return r


def planned_p(t, rng, B=1000):
    """two-sided p of the planned permutation for all six covariates, labels shuffled inside band x date"""
    out = {}
    for v in COVS:
        z = t[t[v].notna()] if v == "ltprev" else t
        y, c, s = z[v].values.astype(float), z.C.values, z.stratum.values
        T = np.tile(c, (B + 1, 1)).astype(float)
        for ix in pd.Series(np.arange(len(z))).groupby([s, z.dstr.values]).indices.values():
            if 0 < c[ix].sum() < len(ix):
                o = rng.random((B, len(ix))).argsort(1)
                T[1:, ix] = c[ix][o]
        num = den = 0.0
        for k in np.unique(s):
            j = s == k
            n1 = c[j].sum(); n0 = j.sum() - n1
            if n1 and n0:
                h = T[:, j] @ y[j]
                w = n1 * n0 / (n1 + n0)
                num = num + w * (h / n1 - (y[j].sum() - h) / n0); den += w
        q = num / den
        out[v] = (np.sum(np.abs(q[1:]) >= abs(q[0]) - 1e-12) + 1) / (B + 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert hashlib.sha256(open(a.csv, "rb").read()).hexdigest() == S.SHA
    d = pd.read_csv(a.csv)
    d = d[d.Focal.notna()].copy()
    real, _ = S.build(d)
    out = ["POST HOC AFTER THE THIRD REVIEW (26 December 2026), chosen after the score"]
    W = lambda *x: out.append(" ".join(str(v) for v in x))

    W("\nA. codas of other whales moved by a random -100 to +100 ms, scored by score.py itself")
    rng = np.random.default_rng(101)
    NA, fails, which = 40, 0, {v: 0 for v in COVS}
    for _ in range(NA):
        q = d.copy()
        f = (q.Focal == 0).values
        q.loc[f, "TsTo"] = q.TsTo[f] + rng.uniform(-.1, .1, f.sum())
        c, _ = S.build(q)
        ps = {}
        for v in COVS:
            z = c[np.isfinite(c[v].astype(float))].reset_index(drop=True)
            ps[v] = S.perm(z, z[v].astype(float).values, B=1000)[1]
            which[v] += ps[v] < .01
        fails += min(ps.values()) < .01
    W(f"A2 fails in {fails} of {NA} tables; p below .01 by covariate:", ", ".join(f"{k} {int(v)}" for k, v in which.items()))

    W("\nB. lookup")
    bank = Bank(lookup(d))
    t0 = bank.table(np.zeros(len(bank.n), int))
    key = ["dstr", "o_n", "o_dur", "C", "ph", "prior", "ofirst"]
    x = real.assign(o_dur=real.o_dur.round(6))[key].sort_values(key).reset_index(drop=True)
    y = t0.assign(o_dur=t0.o_dur.round(6))[key].sort_values(key).reset_index(drop=True)
    same = len(x) == len(y) and (x.drop(columns=["dstr", "ph"]).values == y.drop(columns=["dstr", "ph"]).values).all() and np.allclose(x.ph, y.ph)
    e = real[(real.prior == 0) & real.ntype.notna()]
    same = same and ((t0.prior == 0) & t0.has).sum() == len(e) and t0.Y[(t0.prior == 0) & t0.has].sum() == (e.ntype == e.otype).sum()
    assert same
    W(f"at offset 0 the lookup gives the {len(real)} cases of score.py: {same}")
    obs = stats(t0)
    keep = np.array([[bank.use[i, 200 + m] == bank.use[i, 200] >= 0 for m in range(-100, 101)] for i in range(len(bank.n))])
    dates = np.unique(bank.date, return_inverse=True)[1]
    base = np.flatnonzero(keep.any(1))
    pick = [np.flatnonzero(keep[i]) - 100 for i in base]

    def m_free(r): return r.integers(-100, 101, len(bank.n))
    def m_date(r): return r.integers(-100, 101, dates.max() + 1)[dates]

    def m_keep(r):
        m = np.zeros(len(bank.n), int)
        m[base] = [r.choice(p) for p in pick]
        return m
    sd_eff = {}
    for lab, mv, N, NP in [("independent moves", m_free, 4000, 400), ("one move per date", m_date, 2000, 200),
                           ("independent moves that keep the same overlap", m_keep, 2000, 200)]:
        r = np.random.default_rng(202)
        tabs, fail, n = [], 0, []
        for k in range(N):
            t = bank.table(mv(r))
            tabs.append(stats(t)); n.append(len(t))
            if k < NP:
                fail += min(planned_p(t, r).values()) < .01
        z = pd.DataFrame(tabs)
        sd_eff[lab] = z["effect"].std()
        W(f"\n{lab}: {N} tables, {np.mean(n):.0f} cases on average; A2 fails by the planned rule in {fail} of {NP}")
        W("quantity | real table | random phase, mean (95% of tables) | two-sided p about that mean")
        for c in z:
            m = z[c].mean()
            p = (np.sum(np.abs(z[c] - m) >= abs(obs[c] - m) - 1e-12) + 1) / (N + 1)
            lo, hi = np.percentile(z[c], [2.5, 97.5])
            W(f"{c} | {obs[c]:+.4f} | {m:+.4f} ({lo:+.4f} to {hi:+.4f}) | {p:.4f}")
    r = np.random.default_rng(303)
    reg = pd.DataFrame([{v: P1.ols_c(t, v) for v in ("o_n", "prior")} for t in (bank.table(m_free(r)) for _ in range(500))])
    W("\nregression on p_hat, p_hat^2 and date, 500 tables with independent moves")
    for v in reg:
        ob, m = P1.ols_c(t0, v), reg[v].mean()
        lo, hi = np.percentile(reg[v], [2.5, 97.5])
        W(f"{v} | {ob:+.4f} | {m:+.4f} ({lo:+.4f} to {hi:+.4f}) | {(np.sum(np.abs(reg[v] - m) >= abs(ob - m)) + 1) / 501:.4f}")

    W("\nC. the same coda at all moves of -100 to +100 ms that keep it over a wearer coda")
    on, H = bank.use[:, 100:301] >= 0, bank.hit[:, 100:301]
    ok = (on & H).any(1) & (on & ~H).any(1)
    diff = np.array([bank.ph[i][on[i] & H[i]].mean() - bank.ph[i][on[i] & ~H[i]].mean() for i in np.flatnonzero(ok)])
    W(f"p_hat where its clicks collide minus p_hat where they do not: mean {diff.mean():+.3f}, below zero in {(diff < 0).mean():.3f} of {ok.sum()} codas")
    q = real[real.stratum == 0]
    W(f"lowest band of the real table: {int(q.C.sum())} of {len(q)} overlaps collide, sum of p_hat {q.ph.sum():.1f}")

    W("\nD. the same tables with a fixed expected chance per coda")
    fixed = bank.hit[:, 100:301].mean(1)
    r, tabs, fail = np.random.default_rng(404), [], 0
    for k in range(2000):
        m = m_free(r)
        t = bank.table(m)
        t["ph"] = fixed[bank.use[np.arange(len(m)), m + 200] >= 0]
        t["stratum"] = np.digitize(t.ph, S.EDGES) - 1
        tabs.append({v: S.mh_rd(t[v].values.astype(float), t.C.values, t.stratum.values) for v in ("prior", "o_n")})
        if k < 400:
            fail += min(planned_p(t, r).values()) < .01
    z = pd.DataFrame(tabs)
    W(f"A2 fails in {fail} of 400; mean type gap {z.prior.mean():+.4f}, mean click gap {z.o_n.mean():+.4f} over 2000 tables")

    W("\nE. smallest detectable effect, 2.8 standard errors, and eligible cases needed")
    E, share = (e.ntype == e.otype).mean() - e.decoy.mean(), 1 - e.C.mean()
    need = lambda mde: f"{mde:.4f}; cases for a fall of {E:.4f}: {len(e) * (mde / E) ** 2:.0f}, of {E / share:.4f}: {len(e) * (mde * share / E) ** 2:.0f}"
    e = e.assign(Y=(e.ntype == e.otype).astype(int)).reset_index(drop=True)
    _, se = S.date_boot(e, lambda z: S.mh_rd(z.Y.values, z.C.values, z.stratum.values))
    W(f"planned, whole dates resampled: {need(2.8 * se)}")
    for lab, v in sd_eff.items():
        W(f"spread of the random tables, {lab}: {need(2.8 * v)}")

    txt = "\n".join(out) + "\n"
    open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
