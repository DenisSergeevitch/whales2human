"""T-1248. Predict the difference between two adjacent peak indicators."""
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = [("199a","199b","199c"), ("182a","182b"), ("186a","186b")]


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S148M version")
    m = rdata.read_rda(path)["mtab"]
    tags = {}
    for names in GROUPS:
        for name in names:
            g = m[m.Tag_ID == ("sw05_" if name.startswith("199") else "sw17_")+name]
            t = g.Start_UTC.to_numpy(float)
            assert len(t) and np.allclose(np.diff(t), 60, rtol=0, atol=.0001)
            g = g.assign(base=g.Session == "Baseline")
            cols = ["depth_first","fl_rate","nBUZZ","RC_prop","BUZZ_prop","base"]
            tags[name] = t, g[cols].to_numpy(float, na_value=np.nan), g.index.to_numpy(int)
            print(name, len(g), pd.to_datetime(t[[0,-1]], unit="s", utc=True).round("s"))
    return tags


def history(v, k, caller):
    w = v[k-5:k]
    if k < 5 or not (w[:,5] == 1).all() or not np.isfinite(w).all() or not np.isfinite(v[k,0]):
        return
    z = v[k-5:k+1,0]
    a = w[:-1] if caller else w
    return [z[-1], *np.diff(z), *w[:,1], *a[:,3], *a[:,4], *(a[:,2] > 0)]


def masked(v, k):
    prefix = v[:k+1].copy()
    prefix[k,1:] = np.nan
    return prefix


def peak(s, k):
    return int(s[k] >= max(s[k-1], s[k+1])+2)


def sample(tags, shift):
    rows, h, c = [], [], []
    for names in GROUPS:
        counts = Counter()
        for b in names:
            bt, v, br = tags[b]
            s = v[:,1]
            for j, t in enumerate(bt):
                bh = history(v, j, False)
                if bh is None or bh[0] < 20:
                    counts["B history/depth"] += 1
                    continue
                choices = []
                for a in names:
                    if a == b:
                        continue
                    at, w, ar = tags[a]
                    i = at.searchsorted(t-shift-30, side="right")-1
                    if i >= 5 and t-at[i]-shift < 90:
                        ah = history(w, i, True)
                        if ah is not None:
                            choices.append((t-at[i]-shift, a, i, ah))
                if not choices:
                    counts["no A"] += 1
                    continue
                lag, a, i, ah = min(choices)
                _, w, ar = tags[a]
                if w[i-2,2] > 0:
                    counts["10/11"] += 1
                    continue
                x = int(w[i-1,2] > 0)
                assert history(masked(w, i), i, True) == ah
                assert history(masked(v, j), j, False) == bh
                if j+3 > len(v) or not (v[j:j+3,5] == 1).all() or not np.isfinite(s[j:j+3]).all():
                    counts[f"lost{x}"] += 1
                    continue
                counts[f"kept{x}"] += 1
                h.append(bh)
                c.append(bh+ah+[abs(ah[0]-bh[0]), lag])
                pre = np.nan
                if j >= 6 and v[j-6,5] == 1 and np.isfinite(s[j-6]):
                    pre = peak(s,j-5)-peak(s,j-4)
                rows.append(dict(group=b[:3], A=a, B=b, cue=ar[i-1], start=br[j],
                                 lag=lag, block=int(t//1800), x=x, pre=pre,
                                 quiet=s[j-1] <= s[j-2] and (v[j-2:j,4] == 0).all(),
                                 no_next=w[i,5] == 1 and w[i,2] == 0,
                                 y=peak(s,j)-peak(s,j+1)))
        if not shift:
            print(names, counts)
    d = pd.DataFrame(rows)
    for group in d.group.unique():
        train = (d.group != group).to_numpy()
        for label, matrix, target in [("H", h, "y"), ("C", c, "y"), ("q", c, "x")]:
            X = np.asarray(matrix)
            sd = X[train].std(0)
            Z = (X-X[train].mean(0))/np.where(sd == 0, 1, sd)
            y = d[target].to_numpy()[train]
            coef = np.linalg.solve(Z[train].T@Z[train]+10*np.eye(Z.shape[1]), Z[train].T@(y-y.mean()))
            d.loc[~train,label] = y.mean()+Z[~train]@coef
    d["q"] = d.q.clip(0,1)
    d["F"] = d.C+.05*(d.x-d.q)
    for label in "HCF":
        d["err"+label] = (d.y-d[label])**2
    d["gain"] = d.errC-d.errF
    return d


def report(d):
    print(pd.crosstab([d.group,d.x],d.y))
    print("lag",d.lag.min(),d.lag.max(),"unique A marks",d[d.x==1].cue.nunique())
    scores = d.groupby("group")[["errH","errC","errF","gain"]].mean()
    print(scores, scores.mean(), "omit", (scores.gain.sum()-scores.gain)/2)
    for name, sub, target in [("full",d,"y"), ("pre",d.dropna(subset=["pre"]),"pre"),
                              ("quiet",d[d.quiet],"y"), ("no_next",d[d.no_next],"y")]:
        g = sub.groupby(["group","x"])[target]
        diff = g.mean().unstack()[1]-g.mean().unstack()[0]
        if name == "full":
            raw = diff.mean()
        print(name, g.size().tolist(), diff.to_dict(), diff.mean(),
              "forecast gain",sub.groupby("group").gain.mean().mean() if target=="y" else "-")
    print("hurt", (d.gain<0).sum())
    print(d[d.x==1].nsmallest(2,"gain").to_string(index=False))
    rng = np.random.default_rng(1241)
    parts = list(d.groupby(["A","B","block"], sort=True).indices.values())
    x = d.x.to_numpy()
    weight = 1/(3*d.groupby("group").x.transform("size").to_numpy())
    err = (d.y-d.C+.05*d.q).to_numpy()
    loss = lambda v: weight@((err-.05*v)**2)
    alt = x.copy()
    tail = 0
    for _ in range(1999):
        for idx in parts:
            alt[idx] = np.roll(x[idx],rng.integers(len(idx)))
        tail += loss(alt) <= loss(x)
    print("rotatable",sum(len(i) for i in parts if np.ptp(x[i])),tail,(tail+1)/2000)
    support = len(scores)==3 and all(g.x.sum() >= 15 and (g.x==0).sum() >= 30
                                    and (g.x*g.y.abs()).sum() >= 2 for _,g in d.groupby("group"))
    passed = min(scores.errH.mean(),scores.errC.mean())-scores.errF.mean() >= .0001
    passed &= (scores.gain>0).sum() >= 2 and raw>0
    robust = scores.gain.sum()>scores.gain.max() and tail<100
    print("INCONCLUSIVE" if not support else "RETIRE" if not passed else
          "CANDIDATE" if robust else "INCONCLUSIVE")


if __name__ == "__main__":
    tags = load(Path(sys.argv[1]))
    d = sample(tags,0)
    d.to_csv(sys.argv[2],index=False)
    report(d)
    for shift in [-20,20]:
        alt = sample(tags,shift)
        print(shift,len(alt),len(alt.merge(d,on=["cue","start"])),
              alt.groupby("group").gain.mean().mean())
