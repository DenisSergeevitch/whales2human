"""T-1140 check. Shared PCM reader. Separate performance calculations."""
from pathlib import Path
from runpy import run_path
from statistics import median
import sys
import numpy as np


def trial(z,d,e,h,q):
    scores = {}
    x,y = z[:,4096:4608].copy()
    lh = np.pad(h,(180,284))
    rh = np.roll(lh,d)
    for level in (0,3):
        left = (x+4*lh)[164:260]
        right = y+4*rh+level*np.roll(rh,e)
        c = []
        for shift in range(-12,29):
            segment = right[164+shift:260+shift]
            c.append((left@segment)/np.sqrt((left@left)*(segment@segment)))
        a = max(c)
        k = c.index(a)
        b = max(u for j,u in enumerate(c) if abs(j-k)>=4)
        scores[f"lag{level}"] = [a,(a-b)/max(.01,abs(a)),abs(k-12-d)>2]
    for offset in (0,3,3.11):
        count = np.zeros(3)
        for sign in [-1,1]:
            l = np.round(4*(x+np.roll(lh,-20)*6+offset))
            r = np.round(4*(y+np.roll(lh,60)*sign*2-offset))
            def center(a,k):
                s = a[k:k+48]
                return [s-median(a), s-a[k-64:k].mean(),s[1:]-s[:-1]]
            for j,(a,b) in enumerate(zip(center(l,160),center(r,240))):
                count[j]+=int(sign*(a@b)<=0)
        scores[f"sign{offset}"]=count/2
    a,b = z
    j = np.argmax(a[4160:8128]**2)+4160
    if abs(a[j])>=4:
        u = a[8:4088]
        def fit(s):
            v = b[8+s:4088+s]
            v0,u0 = v-v.mean(),u-u.mean()
            beta = (u0@v0)/(v0@v0)
            return (abs(u0@v0)/np.linalg.norm(v0),beta,u.mean()-beta*v.mean())
        best = max(range(-8,9),key=lambda s:fit(s)[0])
        _,beta,intercept = fit(best)
        reg = np.column_stack([a[k:k+4088] for k in range(8)])
        coef = np.linalg.pinv(reg)@a[8:4096]
        for width in (8,16,32):
            start = j-width//2
            idx = start+np.arange(width)
            ramp = np.interp(idx,[start-1,start+width],a[[start-1,start+width]])
            predicted = np.zeros(width+8)
            predicted[:8] = a[start-8:start]
            for k in range(width):
                predicted[k+8]=coef@predicted[k:k+8]
            v = beta*b[idx+best]+intercept
            def ordering(w):
                return np.sign(list(w).index(max(w))-list(w).index(min(w)))
            scores[f"repair{width}"] = [ordering(m)==ordering(a[idx]) for m in (ramp,predicted[8:],v)]
    for size in (6,9):
        reference = z[:,4096:4608].copy()
        reference[:,128:176]+=6*h
        reference[:,384:432]+=size*h
        damaged = reference.copy()
        damaged[0,256:]*=2
        def ratio(v):
            return np.sum(v[0,384:432]**2)/np.sum(v[0,128:176]**2)
        a,b = damaged
        powers = [(a[j-96:j]@a[j-96:j])/(b[j-96:j]@b[j-96:j]) for j in (128,384)]
        peaks = [(max(abs(a[j:j+48]))/max(abs(b[j:j+48])))**2 for j in (128,384)]
        corrections = [1,powers[0]/powers[1],peaks[0]/peaks[1]]
        scores[f"gain{size}"] = [abs(np.log(ratio(damaged)*c/ratio(reference))) for c in corrections]
    scores["subtract"] = []
    for extra in (0,3):
        a = x.copy()
        a[200:248]+=12*h
        a[200+e:248+e]+=extra*q
        robust = median(a[200+j]/v for j,v in enumerate(h) if abs(v)>=.15)
        scores["subtract"].append([max(abs(a[200:248]-k*h).max(),abs(a[248:264]).max())
                                   for k in (a[200],robust,12)])
    return scores


def run():
    name = "main.py" if Path(__file__).name=="check.py" else "coda_1140.py"
    source = run_path(str(Path(__file__).with_name(name)))
    directory = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    waves = source["examples"](Path(sys.argv[1]),directory)
    rows = [(i,trial(*x)) for i,_,*x in waves]
    for k in sorted({key for _,r in rows for key in r}):
        v = [(i,r[k]) for i,r in rows if k in r]
        n = len(v)
        if k.startswith("lag"):
            result = [sum(r[2] for i,r in sorted(v,key=lambda t:(-t[1][j],t[0]))[:3*n//4])
                      for j in range(2)]
        elif k=="subtract":
            result = []
            for j in range(3):
                limit = sorted((r[1][j],-i) for i,r in v)[-(4*n//5)]
                result.append(sum((r[0][j],-i)>=limit for i,r in v))
        else:
            result = np.sum([r for _,r in v],axis=0)
        print(k,n,"sum",np.round(result,7))


if __name__=="__main__":
    run()
