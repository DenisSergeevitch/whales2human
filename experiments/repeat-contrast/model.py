"""Within-session regression, influence of dates, and temporal controls."""
from collections import defaultdict
from itertools import product
from math import expm1, prod, sqrt
from statistics import mean

import numpy as np

# Student critical values, two-sided 95% interval, degrees of freedom 1..13.
T = [None, 12.70620, 4.30265, 3.18245, 2.77645, 2.57058, 2.44691,
     2.36462, 2.30600, 2.26216, 2.22814, 2.20099, 2.17881, 2.16037]


def pct(b):
    return None if b is None else 100 * expm1(b)


def group_rows(rows, field="session"):
    groups = defaultdict(list)
    for r in rows:
        groups[r[field]].append(r)
    return dict(sorted(groups.items()))


def covariates(rows, spec):
    def col(k):
        return np.array([r[k] for r in rows], dtype=float)
    a = col("ca")
    g = np.log1p(col("gap"))
    t = np.log(col("duration"))
    if spec == "old":
        return np.column_stack([a, a*a, g, g*g, t, np.log1p(col("elapsed"))])
    if spec == "small":
        return np.column_stack([a, g])
    assert spec == "new"
    return np.column_stack([a, g, t, np.log1p(col("pre_own")), np.log1p(col("pre_other"))])


class Fit:
    def __init__(self, rows, flag="x", spec="new"):
        self.rows = rows
        self.x = np.array([c[flag] for c in rows], dtype=float)
        self.y = np.array([c["y"] for c in rows], dtype=float)
        self.id = np.array([c["session"] for c in rows])
        self.sessions = {key:np.flatnonzero(self.id == key) for key in np.unique(self.id)}
        self.mixed = {k:v for k,v in self.sessions.items() if len(set(self.x[v])) == 2}
        self.mdays = {rows[idx[0]]["date"] for idx in self.mixed.values()}
        self.dates = sorted({c["date"] for c in rows})
        self.beta, self.theta = None, None
        self.df, self.info, self.rank = 0, 0., 0
        if not len(rows):
            return
        self.z = covariates(rows, spec)
        # Intercepts for all sessions. Rank by SVD, including possible singletons.
        h = self.id[:,None] == np.unique(self.id)[None,:]
        fixed = np.column_stack([h, self.z])
        u,s,_ = np.linalg.svd(fixed, full_matrices=False)
        self.rank = int(sum(s > s[0]*max(fixed.shape)*np.finfo(float).eps))
        self.q = u[:,:self.rank]
        self.ry = self.resid(self.y)
        self.rx = self.resid(self.x)
        self.info = float(self.rx @ self.rx)
        self.df = len(rows)-self.rank-int(self.info >= 1e-10)
        if self.info >= 1e-10:
            self.beta = float(self.rx @ self.ry / self.info)
            if spec == "old":
                fit = np.linalg.lstsq(np.column_stack([fixed, self.x]),self.y,rcond=None)[0]
                self.theta = fit[len(self.sessions):-1]
                assert abs(self.beta-fit[-1]) < 1e-8

    def resid(self,x):
        return x-self.q@(self.q.T@x)

    def brief(self):
        return dict(n=len(self.rows), no=int(self.x.sum()), marked=int(len(self.rows)-self.x.sum()),
                    dates=len(self.dates), sessions=len(self.sessions), mixed_dates=len(self.mdays),
                    mixed_sessions=len(self.mixed), mixed_n=sum(map(len,self.mixed.values())),
                    df=self.df, residual_x_ss=self.info, beta=self.beta, pct=pct(self.beta))

    def leave(self, field, flag="x", spec="new"):
        out = []
        for v,sub in group_rows(self.rows,field).items():
            f = Fit([c for c in self.rows if c[field] != v],flag,spec)
            out.append(dict(group=v, n=len(sub), no=sum(c[flag] for c in sub),
                            marked=sum(1-c[flag] for c in sub), without=f.beta,
                            without_pct=pct(f.beta), df_remaining=f.df))
        return out


def interval(fit, leave):
    betas = [r["without"] for r in leave]
    d = len(betas)
    if d < 3 or fit.beta is None or None in betas:
        return dict(se=None, low=None, high=None, low_pct=None, high_pct=None)
    avg = mean(betas)
    se = sqrt((d-1)/d * sum((b-avg)**2 for b in betas))
    l,h = fit.beta - T[d-1]*se, fit.beta + T[d-1]*se
    return dict(se=se, low=l, high=h, low_pct=pct(l), high_pct=pct(h))


def shifts(fit):
    if fit.beta is None:
        return {"p":None, "method":"unidentified"}
    groups = list(fit.mixed.values())
    sizes = [len(v) for v in groups]
    combinations = prod(sizes)
    if combinations <= 50000:
        ks = np.array(list(product(*(range(n) for n in sizes))), dtype=int)
        correction = 0
    else:
        rng = np.random.default_rng(1132026)
        ks = np.column_stack([rng.integers(0,n,size=9999) for n in sizes])
        correction = 1
    null = []
    for offset in range(0,len(ks),512):
        positions = ks[offset:offset+512]
        draws = np.tile(fit.x, (len(positions),1))
        for j,idx in enumerate(groups):
            draws[:,idx] = fit.x[idx][(np.arange(len(idx))-positions[:,j,None]) % len(idx)]
        residual = draws-(draws@fit.q)@fit.q.T
        ss = (residual*residual).sum(axis=1)
        null.extend(np.divide(residual@fit.ry,ss,out=np.full(len(ss),np.nan),where=ss>=1e-10))
    null = np.array(null)
    valid = null[np.isfinite(null)]
    invalid = len(null)-len(valid)
    ge = int(sum(valid >= fit.beta-1e-12))
    return dict(method="exact" if not correction else "sampled", combinations=combinations,
                n=len(null), ge=ge, invalid=invalid, p=(ge+invalid+correction)/(len(null)+correction),
                q_beta=np.quantile(valid,[.025,.5,.975]).tolist() if len(valid) else None)


def group_summary(rows, flag):
    out = []
    for level in (1,0):
        g = [r for r in rows if r[flag] == level]
        if not g:
            continue
        def avg(k):
            return mean(r[k] for r in g)
        out.append(dict(no_mark=level, n=len(g), mean_gap=avg("gap"),
                        mean_own=avg("pre_own"), mean_other=avg("pre_other"),
                        mean_ca=avg("ca"), mean_cb=avg("cb"), mean_y=avg("y"),
                        change_pct=pct(avg("y")), increase=sum(r["y"]>0 for r in g),
                        overlap_a=sum(r["ov_a"] for r in g), overlap_b=sum(r["ov_b"] for r in g),
                        later_marks=sum(r["late"] or 0 for r in g)))
    return out


def decision(f, interval_result, p, leave, disjoint):
    if (f.beta is None or len(f.mdays)<5 or f.df<10 or interval_result["low"] is None
            or disjoint is None or p is None):
        return "inconclusive"
    drop = [q["without"] for q in leave]
    if interval_result["low"]>0 and min(drop)>0 and p<=0.05 and disjoint>0:
        return "preliminary_support"
    if interval_result["high"]<0 and max(drop)<0 and disjoint<0:
        return "opposite_direction"
    return "inconclusive"
