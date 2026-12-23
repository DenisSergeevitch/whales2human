"""T-1202. Independent input, eligibility, labels and fit. Share only the printed score summary."""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

S = 10**9
PAIRS = [("sw14_119","ab",187017), ("sw15_078","bc",124262),
         ("sw15_090","ab",144972), ("sw15_061","bc",383384),
         ("sw18_140","ab",209346), ("sw19_241","ab",423011),
         ("sw21_215","ab",1357005)]


def load(p):
    if sha256(p.read_bytes()).hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Wrong clall.txt")
    tags = {d+a:{} for d,v,_ in PAIRS for a in v}
    with p.open() as f:
        next(f)
        for line in f:
            key, value, name, z = line.split()
            name = name.strip('"')
            if name in tags:
                t = round(Decimal(value)*S)
                tags[name].setdefault(t,(float(z) if z!="NA" else np.nan,int(key.strip('"'))))
    for name, rows in tags.items():
        t = sorted(rows)
        z, ids = zip(*(rows[k] for k in t))
        tags[name] = np.array(t),np.array(z),np.array(ids)
    return tags


def periods(t,z,n):
    gaps = np.lib.stride_tricks.sliding_window_view(np.diff(t),n)
    regular = np.all((gaps>=200000000)&(gaps<=1500000000),axis=1)
    deep = np.isfinite(z[n:])&np.isfinite(z[:-n])&(z[n:]>=100)
    rate = np.median(gaps,axis=1)/S
    return np.r_[np.zeros(n,bool),regular&deep], np.r_[np.zeros(n,bool),regular], np.r_[np.zeros(n),rate]


def shared(x,y,q):
    a,b = [t[np.searchsorted(t,q-20*S,side="right"):np.searchsorted(t,q,side="right")] for t in (x,y)]
    diff = (a[:,None]-b).ravel()
    ordered = np.sort(diff[abs(diff)<=3*S]).tolist()
    best = first = 0
    for last, v in enumerate(ordered):
        while v-ordered[first]>4000000:
            first += 1
        best = max(best,last-first+1)
    m = min(len(a),len(b))
    return best>=4 and best*5>=m, best>=3 and best*10>=m


def collect(left,right,modes,out):
    x,z,_ = left
    y,w,ids = right
    lo,hi = max(x[0],y[0]),min(x[-1],y[-1])
    mid = (lo+hi)//2
    ok,_,_ = periods(x,z,5)
    valid,full,rate = periods(y,w,8)
    ends = y[:-1][np.diff(y)>120*S]
    def calibrate(end):
        ix = np.flatnonzero(valid&(y<=end))
        bins = np.floor_divide(w[ix],200).astype(int)
        signs = w[ix]>w[ix-8]
        table = {}
        for b,s in set(zip(bins,signs)):
            group = rate[ix[(bins==b)&(signs==s)]]
            if len(group)>=10:
                table[b,s] = np.median(group)
        return table
    old = calibrate(max(ends[ends<mid],default=-1))
    ref = calibrate(max(ends[ends<=mid-120*S],default=-1))
    times = np.arange(((lo+30*S-1)//(10*S))*10*S,hi-20*S,10*S,dtype=np.int64)
    i = np.searchsorted(x,times,side="right")-1
    j = np.searchsorted(y,times,side="right")-1
    take = (times>=mid)&ok[i]&valid[j]&(times-x[i]<7*S)&(times-y[j]<1500000000)
    for a,b,q in zip(i[take],j[take],times[take]):
        reject, strict = shared(x,y,q)
        if reject:
            continue
        key = int(w[b]//200), w[b]>w[b-8]
        for mode in modes:
            if mode=="strict" and strict:
                continue
            base = (old if mode=="leaked" else ref).get(key)
            if base is None:
                continue
            k = b+(8 if mode in ("leaked","fixed","age") else 9)
            outcome = 2
            if k<len(y) and full[k]:
                if mode in ("leaked","fixed","age","skip") or y[k]<=q+20*S:
                    outcome = int(rate[k]>=base)
            out[mode].append([outcome,rate[b],rate[b]-base,int(rate[b]>=base),
                              w[b],w[b]-w[b-8],z[a],z[a]-z[a-5],int(z[a]>z[a-5]),
                              int(q-x[a]>=2*S),(q-y[b])/S,ids[b]])


def build(path):
    data = load(path)
    modes = ("leaked","fixed","age","skip","future","strict","minus","plus")
    panels = {k:{} for k in modes}
    for day,pair,delay in PAIRS:
        x = data[day+pair[0]]
        y,w,ids = data[day+pair[1]]
        rows = {k:[] for k in modes}
        for sec, keys in [(0,modes[:6]),(-1,["minus"]),(1,["plus"])]:
            b = y+(delay+100*sec)*(S//100),w,ids
            collect(x,b,keys,rows)
            collect(b,x,keys,rows)
        for name in modes:
            panels[name][day] = np.array(rows[name],float).reshape(-1,12)
    return panels


def fit(train,test,age):
    def table(t):
        b = [1,2,3,4,5]+([10] if age else [])
        return np.c_[t[:,b], t[:,6:10], t[:,6]*t[:,9]]
    x = table(train)
    z = table(test)
    y = (train[:,:1]==np.arange(3)).astype(float)
    sd = x.std(0)
    sd[sd==0] = 1
    z = (z-x.mean(0))/sd
    x = (x-x.mean(0))/sd
    results = []
    for n in [x.shape[1]-k for k in (5,2,1,0)]:
        design = np.vstack([x[:,:n], np.sqrt(10)*np.eye(n)])
        target = np.vstack([y-y.mean(0), np.zeros((n,3))])
        coef = np.linalg.lstsq(design,target,rcond=None)[0]
        p = np.clip(z[:,:n]@coef+y.mean(0),.001,None)
        results.append(p/p.sum(1)[:,None])
    return np.stack(results,axis=1)


if __name__=="__main__":
    name = "main.py" if Path(__file__).name=="check.py" else "coda_1202.py"
    show = run_path(str(Path(__file__).with_name(name)))["report"]
    show(build(Path(sys.argv[1])),fit)
