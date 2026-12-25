"""Turn-back forecast. Read only the pinned measurement archive; no network or data export."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = (("241a","241b"), ("244a","245a"), ("255b","255c"), ("259a","259b"))
MIN = 60000

@dataclass
class Tag:
    t: np.ndarray
    d: np.ndarray
    z: np.ndarray
    ok: np.ndarray
    row: np.ndarray

@dataclass
class Case:
    group: int
    a: str
    b: str
    ar: int
    br: int
    t: int
    lag: float
    layer: float
    before: float
    after: float
    e: int
    y: int
    x: list

def load(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected archive: use Wensveen et al. revision in experiments/README.md")
    raw = rdata.read_rda(path)
    f = raw["mtab"].copy()
    f["row"] = np.arange(1, len(f) + 1)  # 1-based data rows, no header
    f["baseline"] = raw["fitBool_baseline"]
    tags = {}
    for pair in PAIRS:
        for name in pair:
            g = f[f.ind == "sw19_" + name].sort_values("datetime")
            t = np.rint(g.datetime.to_numpy() * 1000).astype(np.int64)
            assert len(g) and np.all(np.diff(t) == MIN)
            d, z = g[["depth_first","BUZZ_pres"]].to_numpy(dtype=float, na_value=np.nan).T
            tags[name] = Tag(t, d, z, g.baseline.to_numpy(bool), g.row.to_numpy())
    return tags

def collect(tags):
    rows, counts = [], Counter()
    for group, pair in enumerate(PAIRS):
        for an, bn in [pair, pair[::-1]]:
            a, b = tags[an], tags[bn]
            for i, t in enumerate(b.t):
                j = int(np.searchsorted(a.t, t - 2*MIN, side="right") - 1)
                if i < 3 or i+2 >= len(b.t):
                    counts["B edge"] += 1
                    continue
                if j < 3 or j+1 >= len(a.t) or not (MIN <= t - a.t[j+1] < 2*MIN):
                    counts["A outside clock coverage"] += 1
                    continue
                wa, wb = slice(j-3,j+2), slice(i-3,i+3)
                if not (a.ok[wa].all() and b.ok[wb].all()):
                    counts["outside baseline masks"] += 1
                    continue
                if not (np.isfinite(a.d[wa]).all() and np.isfinite(b.d[wb]).all()
                        and np.isin(a.z[j-3:j+1], [0,1]).all()
                        and np.isin(b.z[i-3:i], [0,1]).all()):
                    counts["missing measurement"] += 1
                    continue
                if a.z[j-1] != 0:
                    counts["previous A minute buzz-positive"] += 1
                    continue
                L, d = (a.d[j]+a.d[j+1])/2, b.d[i]
                if min(L,d) < 100:
                    counts["layer or B shallower than 100 m"] += 1
                    continue
                if abs(L-d) < 50:
                    counts["layers closer than 50 m"] += 1
                    continue
                v1, v2 = d-b.d[i-1], d-b.d[i-2]
                away = np.sign(d-L)
                if away*v1 < 10 or away*v2 <= 0:
                    counts["B not moving away"] += 1
                    continue
                target = abs(d-L)-abs(b.d[i+2]-L) >= 10
                x = [d,L,abs(L-d),v1,v2,a.d[j+1]-a.d[j],sum(b.z[i-3:i]),sum(a.z[j-3:j-1]),int(L>d)]
                rows.append(Case(group,an,bn,a.row[j],b.row[i],t,(t-a.t[j+1])/1000,
                                 L,d,b.d[i+2],int(a.z[j]),int(target),x))
                counts["scored"] += 1
    assert sum(counts.values()) == sum(len(v.t) for v in tags.values())
    return rows, counts

def logits(x, y, u):
    m,s = x.mean(axis=0),x.std(axis=0)
    s[s == 0] = 1
    def design(v): return np.column_stack((np.ones(len(v)), (v-m)/s))
    X = design(x)
    def fg(w):
        p = X@w
        residual = expit(p)-y
        return float(np.logaddexp(0,p).sum()-y@p + 0.5*w[1:]@w[1:]), X.T@residual + np.r_[0,w[1:]]
    fit = minimize(fg,np.zeros(X.shape[1]),method="L-BFGS-B",jac=True,
                   options=dict(ftol=1e-14,gtol=1e-8,maxiter=3000))
    if not fit.success: raise RuntimeError(fit.message)
    return design(u)@fit.x

def score(rows, verbose=False):
    x = np.asarray([r.x for r in rows]); y = np.asarray([r.y for r in rows])
    e = np.asarray([r.e for r in rows]); g = np.asarray([r.group for r in rows])
    p, q = np.zeros(len(rows)), np.zeros(len(rows))
    group_ids = sorted(set(g))
    if len(group_ids) < 2: raise ValueError("Less than two deployment groups")
    for h in group_ids:
        train, test = g!=h, g==h
        if len(set(y[train])) != 2: raise ValueError("Single training outcome")
        p[test] = logits(x[train],y[train],x[test]); q[test] = np.mean(e[train])
    base = expit(p)
    def updated(cue): return expit(p+np.log(1.5)*(cue-q))
    def diff(cue): return (base-y)**2 - (updated(cue)-y)**2
    def bypair(values,mask):
        return np.asarray([values[mask & (g==j)].mean() for j in group_ids if np.any(mask & (g==j))])
    allrows = np.ones(len(rows), dtype=bool)
    gains = bypair(diff(e),allrows)
    print("PAIR  N0 y0  N1 y1  BASE  CUE  SAVED")
    for k in group_ids:
        m = g==k
        no, yes = m & (e==0), m & (e==1)
        print("/".join(PAIRS[k]), no.sum(), y[no].sum(), yes.sum(), y[yes].sum(),
              *(f"{v:.9f}" for v in [np.mean((base[m]-y[m])**2),
                  np.mean((updated(e)[m]-y[m])**2),np.mean(diff(e)[m])]))
    print("equal-pair Brier baseline, cue, saved:", *(f"{v:.9f}" for v in
          [bypair((base-y)**2,allrows).mean(),bypair((updated(e)-y)**2,allrows).mean(),gains.mean()]))
    print("delete-one-pair savings (fixed held-out predictions):",
          " ".join(f"{np.delete(gains,k).mean():.9f}" for k in range(len(gains))))
    directions = [np.array([i for i,r in enumerate(rows) if r.b==b]) for pair in PAIRS for b in pair]
    rng = np.random.default_rng(20261220); rotations = []
    for _ in range(999):
        fake = e.copy()
        for ii in directions:
            if len(ii)>1:
                fake[ii] = np.roll(e[ii],rng.integers(1,len(ii)))
        rotations.append(bypair(diff(fake),allrows).mean())
    print("rotated >= actual, draws, add-one tail, mean rotated saving:",
          sum(v>=gains.mean() for v in rotations),len(rotations),
          f"{(1+sum(v>=gains.mean() for v in rotations))/1000:.3f}",
          f"{np.mean(rotations):.9f}")
    keep = np.zeros(len(rows),dtype=bool)
    for ii in directions:
        end = -np.inf
        for i in ii:
            if rows[i].t >= end:
                keep[i] = True
                end = rows[i].t+2*MIN
    b0, b1 = [bypair((v-y)**2,keep).mean() for v in (base,updated(e))]
    print("non-overlap n, Brier baseline, cue, saved:",keep.sum(),*(f"{v:.9f}" for v in (b0,b1,b0-b1)))
    print("min/max lag from A minute end (s):", min(r.lag for r in rows),max(r.lag for r in rows))
    print("distinct donor bins, echoes/reception NOT checked:",len({(r.a,r.ar) for r in rows}))
    if verbose:
        print("DETAIL A A_Rrow B B_Rrow lag_s layer_m B_now_m B_plus2_m E Y p_base p_cue")
        for i,r in enumerate(rows):
            print("CASE",r.a,r.ar,r.b,r.br,f"{r.lag:.3f}",*(f"{v:.3f}" for v in (r.layer,r.before,r.after)),
                  r.e,r.y,f"{base[i]:.9f}",f"{updated(e)[i]:.9f}")
    return base, updated(e)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path); parser.add_argument("--details",action="store_true")
    args = parser.parse_args()
    rows, counts = collect(load(args.archive))
    print("disjoint exclusions:",dict(counts))
    if rows: score(rows,args.details)
    else: print("No eligible forecasts. Inconclusive.")
if __name__ == "__main__": main()
