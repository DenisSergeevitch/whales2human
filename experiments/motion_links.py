"""T-966. Paired movement summaries on T-916 windows, adapted from rhythm-tests/movement."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import log, sin, cos
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat


SEC = 10_000_000
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Call(NamedTuple):
    row: int
    rec: str
    start: int
    gaps: tuple
    identity: int
    focal: bool
    other: bool

    @property
    def known(self):
        return self.focal and self.identity != 9999

    @property
    def end(self):
        return self.start + sum(self.gaps)


def read(root):
    path = Path(root) / "S19A" / "retag.csv"
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S19A input version")
    days = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            day = date(int(y), int(m), int(d))
            tag = r["Tag"]
            if int(tag[2:5]) != day.timetuple().tm_yday:
                raise ValueError(f"Inconsistent date on S19A row {row}")
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{i}"] or 0)*SEC) for i in range(1, min(n, 41)))
            if not 3 <= n <= 41 or min(gaps) <= 0:
                gaps = ()
            identity = int(r["IDN"])
            focal = r["Whale"] == "1" and r["Focal"] == "1.0" and identity > 0
            other = r["Whale"] == "2" and r["Focal"] == "0.0" and identity == 0
            call = Call(row, r["REC"], round(float(r["TsTo"])*SEC), gaps,
                        identity, focal, other)
            days[day.isoformat()][tag].append(call)
    return days


TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
END = {'061b': 26830, '078a': 35600, '085a': 34260, '106a': 30655, '119a': 33470}


def anchors(tags, tag):
    calls = sorted(tags[tag], key=lambda c: (c.start, c.row))
    counts = Counter((x.rec,x.start) for x in calls)
    others = [x for name,lst in tags.items() if name!=tag for x in lst if x.focal and x.gaps]
    own = [r.start for r in calls if r.focal]
    prior = {}
    out = []
    for a in calls:
        if '_' not in a.rec or counts[a.rec,a.start]>1 or len(a.gaps)<3 or min(a.gaps[:3])<SEC//100:
            continue
        q = a.start+sum(a.gaps[:3])
        if a.known:
            if not any(len(x.gaps)==len(a.gaps) and
                       max(abs(u-v) for u,v in zip(x.gaps,a.gaps))<SEC//500 for x in others):
                prior.setdefault(a.rec,[]).append(a)
        elif a.other and not any(a.start-SEC<=s<=q for s in own):
            p = next((p for p in reversed(prior.get(a.rec,[]))
                      if p.start+sum(p.gaps[:3])<a.start and a.start-p.start<=60*SEC),None)
            if p is not None:
                out.append((q,p,a))
    return sorted(out, key=lambda row:(row[0],row[2].row))


def cases(root, files=Path(__file__).resolve().parent/'translator/sensors.sha256'):
    files = Path(files)
    if sha256(files.read_bytes()).hexdigest()!='5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35':
        raise ValueError(files)
    pins = {s[5:9]:(s,h) for h,s in map(str.split,files.read_text().splitlines())}
    for day,tags in sorted(read(root).items()):
        for tag in sorted(tags):
            k = tag[2:]
            if k not in TAGS:
                continue
            name, digest = pins[k]
            file = Path(root)/'S06'/name
            if sha256(file.read_bytes()).hexdigest()!=digest:
                raise ValueError(file)
            x = loadmat(file, squeeze_me=True, variable_names=['fs','p','pitch','roll','head','A'])
            assert x['fs']==10
            dims = [x[i] for i in ('p','pitch','roll','head')]
            n = min(len(x["A"]), *(len(z) for z in dims), int(10*(END.get(k,1e9)-30)))
            last = -100*SEC
            proposals = anchors(tags,tag)
            kept = 0
            rejected = Counter()
            for q,p,a in proposals:
                j = q*10//SEC
                if j<120 or j+61>=n:
                    rejected["coverage"]+=1
                    continue
                if q-last<61*SEC//10:
                    rejected["spacing"]+=1
                    continue
                raw = np.array([z[j-120:j+62] for z in dims],float)
                if not np.isfinite(raw).all():
                    rejected["missing"]+=1
                    continue
                acc = np.asarray(x["A"][j-120:j+62],float)
                if acc.shape!=(182,3) or not np.isfinite(acc).all():
                    rejected["acceleration"]+=1
                    continue
                yield day,p,a,raw,acc
                last = q
                kept += 1
            print("selection",day,tag,len(proposals),kept,dict(rejected),file=sys.stderr)


KEYS = [a+'-'+b for a in ('pressure','pitch','roll','heading')
        for b in ('overlap','lag','concordance','joint')]



def activity(raw,acc):
    delta = np.diff(raw,axis=1)
    delta[1:] = np.diff(np.unwrap(raw[1:],axis=1),axis=1)
    steps = np.vstack([np.linalg.norm(np.diff(acc,axis=0),axis=1),abs(delta)])
    bins = steps.reshape(5,6,10).sum(2)
    totals = bins.sum(1)
    x,*ys = (v/t if t else np.ones(6)/6 for v,t in zip(bins,totals))
    out = []
    for y in ys:
        sign = sum(np.sign(x[i]-x[j])*np.sign(y[i]-y[j]) for i,j in combinations(range(6),2))
        out.extend([np.minimum(x,y).sum(),(y-x)@np.arange(6),sign/15,max(x*y)])
        # Independent identities for overlap, lead/lag, concordance and concentration.
        ii,jj = np.triu_indices(6,1)
        arr = (x[ii]-x[jj])*(y[ii]-y[jj])
        checks = [1-abs(x-y).sum()/2, np.cumsum(x-y).sum(),
                  ((arr>0).sum()-(arr<0).sum())/15, np.diag(np.outer(x,y)).max()]
        np.testing.assert_allclose(out[-4:], checks, atol=1e-11)
    return out,np.log1p(totals)


def make(d,p,a,raw,acc,maximum=True):
    v = np.log(np.asarray(p.gaps[:3])/SEC)
    w = np.log(np.asarray(a.gaps[:3])/SEC)
    u,m,t = w-v
    cue = [-np.ptp(w-v),t-u,-abs(u-2*m+t),m-(u+t)/2]*4
    hist = [log((a.start-p.start)/SEC),log(sum(p.gaps[:3])/SEC),
            log(sum(a.gaps[:3])/SEC),*v,*w]
    for i,s in enumerate(raw[:,60:121]):
        z = np.degrees(np.unwrap(s)) if i else s
        level = [sin(s[-1]),cos(s[-1])] if i==3 else [np.degrees(s[-1]) if i else s[-1]]
        hist.extend(level+[z[-1]-z[0],abs(np.diff(z)).sum()])
    # Keep the largest previous step from the original movement-spectrum history.
    if maximum:
        hist.append(np.log1p(np.linalg.norm(np.diff(acc[60:121],axis=0),axis=1).max()))
    old,travel = activity(raw[:,60:121],acc[60:121])
    target,_ = activity(raw[:,121:],acc[121:])
    return d,(p.row,a.row),hist+list(travel),cue,target,old


def baseline(hist,repeat,j):
    # The last five history columns are X travel and travel for each of the four Y channels.
    return np.c_[hist[:,:-4],hist[:,-4+j//4],repeat[:,j]]


def fit(x, y, train):
    """Ridge with a free intercept. Cross-check using augmented least squares."""
    mean, sd = x[train].mean(0), x[train].std(0)
    sd[sd < 1e-12] = 1
    z = (x[train]-mean)/sd
    m = y[train].mean()
    beta = np.linalg.solve(z.T@z+10*np.eye(len(sd)), z.T@(y[train]-m))
    u = np.c_[np.ones(len(x)),x]
    penalty = np.diag(np.r_[0., np.sqrt(10)*sd])
    other = np.linalg.lstsq(np.vstack([u[train],penalty]),
                            np.r_[y[train],np.zeros(len(penalty))], rcond=None)[0]
    pred = m+((x-mean)/sd)@beta
    np.testing.assert_allclose(u@other,pred,atol=1e-8,rtol=0)
    np.testing.assert_allclose(other[1:]*sd,beta,atol=1e-8,rtol=0)
    return pred, beta[-1], other[-1]


def enough(v, ds):
    return (len(v)-max(Counter(v).values()) >= 8 and
            sum(len(set(v[ds==d]))>1 for d in set(ds))>=5)


def evaluate(rows,key,j,thin,audit=None):
    d, loc, hist, cue, target, repeat = zip(*rows)
    d, hist, cue, target, repeat = map(np.asarray,(d,hist,cue,target,repeat))
    x = baseline(hist, repeat, j)
    c, y, old = cue[:,j],target[:,j],repeat[:,j]
    daily, slopes, misses = [], [], []
    for day in sorted(set(d)):
        idx = np.flatnonzero(d==day)
        tr = d!=day
        prev = fit(x,y,tr)[0][idx]
        pred, b, coef = fit(np.c_[x,c],y,tr)
        const = np.median(y[tr])
        moved = np.array([[c[l] for l in idx if l!=i] for i in idx])
        shifts = pred[idx,None]+coef*(moved-c[idx,None])
        scores = np.column_stack([abs(prev-y[idx]),abs(pred[idx]-y[idx]),
                                  abs(const-y[idx]),abs(old[idx]-y[idx]),
                                  abs(shifts-y[idx,None]).mean(1)])
        if audit is not None:
            audit(day,idx,prev,pred[idx],shifts,scores)
        daily.append(scores.mean(0))
        slopes.append(b)
        print("day","wearer",thin,key,day,len(idx),*daily[-1],b)
        for i,row,v in zip(idx,scores,prev):
            misses.append((row[1]-row[0],str(day),str(loc[i]),y[i],v,pred[i]))
    print("miss","wearer",thin,key,*max(misses))
    scores = np.asarray(daily)
    gains = scores[:,[0,2,3,4]]-scores[:,[1]]
    n = len(daily)
    slope = np.mean(slopes)
    supported = len(rows)>=30 and n>=5 and enough(c,d) and enough(y,d)
    ix = np.random.default_rng(4401).integers(n,size=(9999,n))
    bounds = np.quantile(gains[ix].mean(1),(.025,.975),axis=0)
    dropped = (gains.sum(0)-gains)/(n-1)
    lo,omit = bounds[0].min(),dropped.min()
    print("bounds","wearer",thin,key,*bounds.ravel(),*dropped.min(0),*dropped.max(0))
    means = scores.mean(0)
    best = min(means[[0,2,3,4]])
    fail = slope<=0 or means[1]>=best
    win = not fail and means[1]<=.99*best and min(lo,omit)>0
    verdict = 'low' if not supported else 'fail' if fail else 'pass' if win else 'mixed'
    return [len(d),n,*means,slope,sum(gains[:,0]>0),lo,omit,verdict]


def select(rows,thin):
    counts = Counter()
    used = set()
    kept = []
    for row in rows:
        if thin and row[1][0] in used:
            continue
        used.add(row[1][0])
        kept.append(row)
        counts[row[0]]+=1
    return [r for r in kept if counts[r[0]]>=2]


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("data",type=Path)
    parser.add_argument("manifest",nargs="?",type=Path,
                        default=Path(__file__).resolve().parent/"translator/sensors.sha256")
    parser.add_argument("--omit-maximum",action="store_true")
    return parser.parse_args()


def main():
    args = arguments()
    rows = [make(*t,maximum=not args.omit_maximum) for t in cases(args.data,args.manifest)]
    scores = {}
    for thin in (False,True):
        kept = select(rows,thin)
        print("selected",thin,len(kept),len({r[1][0] for r in kept}),Counter(r[0] for r in kept))
        for j,key in enumerate(KEYS):
            scores[thin,key] = evaluate(kept,key,j,thin)
    for (thin,key),result in scores.items():
        if not thin and result[-1]=="pass":
            single = scores[True,key]
            if single[-1]=="low" or single[3]>=single[2]:
                result[-1] = "mixed"
        print("summary","wearer",thin,key,*result)


if __name__=="__main__":
    main()
