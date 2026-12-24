"""T-1140. Paired measurement errors using exact-component WhAM backgrounds."""
from collections import Counter
from pathlib import Path
from runpy import run_path
import sys

import numpy as np


def examples(wav, directory):
    archive = run_path(str(directory/"recipient/clips.py"))
    archive["check"](wav)
    groups = archive["components"](wav)
    stats = Counter()
    for key in sorted(groups):
        rate, x = archive["pcm"](wav,key)
        if x.shape[1]!=2:
            stats["channels"]+=1
            continue
        if len(x)<8192:
            stats["short"]+=1
            continue
        z = x[:8192].T.astype(float)
        if abs(z).max()>=32735:
            stats["rail"]+=1
            continue
        if not np.ptp(z.reshape(2,2,4096),axis=2).all():
            stats["constant"]+=1
            continue
        a = z[:,:4096]
        z = (z-a.mean(axis=1,keepdims=True))/a.std(axis=1,keepdims=True)
        rand = np.random.default_rng(key)
        d,e = int(rand.integers(-8,9)),int(rand.integers(6,19))
        j = np.arange(48)
        h = np.cos(2*np.pi*.17*j)*np.exp(-j/10)
        other = np.cos(2*np.pi*.29*j)*np.exp(-j/10)
        stats[rate]+=1
        yield key,rate,z,d,e,h,other
    print("inventory",dict(stats))


def compare(z,d,e,h,other):
    bg = z[:,4096:4608]
    out = {}
    for amp in (3,0):
        a,b = bg.copy()
        a[180:228]+=4*h
        b[180+d:228+d]+=4*h
        b[180+d+e:228+d+e]+=amp*h
        v = a[164:260]
        lags = np.arange(-12,29)
        windows = b[lags[:,None]+np.arange(164,260)]
        scores = (windows@v)/(np.linalg.norm(v)*np.linalg.norm(windows,axis=1))
        k = scores.argmax()
        alt = max(scores[abs(lags-lags[k])>=4])
        out[f"lag{amp}"] = (scores[k],(scores[k]-alt)/max(abs(scores[k]),.01),abs(lags[k]-d)>2)
    for offset in (3,0,3.11):  # 3.11 is a post-score nonintegral-step sensitivity.
        losses = []
        for sign in (1,-1):
            v = bg.copy()
            v[0,160:208]+=6*h
            v[1,240:288]+=sign*2*h
            v = np.rint((v+np.array([[offset],[-offset]]))*4)/4
            data = np.stack([v[0,160:208],v[1,240:288]])
            local = np.array([v[0,96:160].mean(),v[1,176:240].mean()])
            sets = [data-np.median(v,axis=1)[:,None],data-local[:,None],np.diff(data,axis=1)]
            losses.append([sign*(x@y)<=0 for x,y in sets])
        out[f"sign{offset}"] = np.mean(losses,axis=0)
    peak = 4160+np.argmax(abs(z[0,4160:8128]))
    if abs(z[0,peak])>=4:
        v = z[0,8:4088]
        delays = np.arange(-8,9)
        donors = z[1,delays[:,None]+np.arange(8,4088)]
        lag = delays[abs(np.corrcoef(np.vstack([v,donors]))[0,1:]).argmax()]
        reg = np.polyfit(z[1,8+lag:4088+lag],v,1)
        matrix = np.lib.stride_tricks.sliding_window_view(z[0,:4096],9)
        ar = np.linalg.lstsq(matrix[:,:8],matrix[:,8],rcond=None)[0]
        for width in (16,8,32):
            start,stop = peak-width//2,peak+width//2
            left = z[0,start:stop]
            copied = np.polyval(reg,z[1,start+lag:stop+lag])
            line = np.linspace(z[0,start-1],z[0,stop],width+2)[1:-1]
            history = list(z[0,start-8:start])
            for _ in range(width):
                history.append(ar@history[-8:])
            def order(x):
                return np.sign(np.argmax(x)-np.argmin(x))
            out[f"repair{width}"] = [order(x)==order(left) for x in (line,history[8:],copied)]
    for level in (6,9):
        v = bg.copy()
        v[:,128:176]+=6*h
        v[:,384:432]+=level*h
        v[0,256:]*=2
        energy,noise,peak_power = [],[],[]
        for i in (128,384):
            u = v[:,i:i+48]
            energy.append((u[0]**2).sum())
            noise.append(np.mean(v[:,i-96:i]**2,axis=1))
            peak_power.append(abs(u).max(axis=1)**2)
        def ratio(values):
            return np.prod([values[1][0],values[0][1]])/(values[0][0]*values[1][1])
        out[f"gain{level}"] = abs(np.log(4/np.array([1,ratio(noise),ratio(peak_power)])))
    values = []
    for k in (0,3):
        u = bg[0,200:264].copy()
        u[:48]+=12*h
        u[e:e+48]+=k*other[:64-e]
        use = abs(h)>=.15
        med = np.median(u[:48][use]/h[use])
        values.append([max(abs(u-g*np.pad(h,(0,16)))) for g in (u[0],med,12)])
    out["subtract"] = values
    return out


def rank(v,ids,k):
    return np.lexsort((ids,-v))[:k]


def summarize(records):
    for key in sorted(set(k for _,_,r in records for k in r)):
        ids, rates, values = zip(*[(i,f,r[key]) for i,f,r in records if key in r])
        a = np.array(values)
        n = len(ids)
        if key.startswith("lag"):
            selected = np.zeros((n,2),bool)
            for j in range(2):
                selected[rank(a[:,j],ids,3*n//4),j]=True
            a = np.where(selected,a[:,2,None],np.nan)
            def gain(v):
                return v[0]-v[1]
        elif key=="subtract":
            flags = []
            for j in range(3):
                k = rank(a[:,1,j],ids,4*n//5)[-1]
                controls = a[:,:,j]
                yes = ((controls>controls[k,1]) |
                       ((controls==controls[k,1]) & (np.array(ids)[:,None]<=ids[k])))
                assert yes[:,1].sum()==4*n//5
                flags.append(yes[:,0])
            a = np.column_stack(flags)
            def gain(v):
                return v[0]-v[1]
        elif key.startswith("repair"):
            def gain(v):
                return v[2]-max(v[:2])
        else:
            def gain(v):
                return min(v[0],v[2])-v[1]
        s = np.nanmean(a,axis=0)
        drops = [gain(np.nanmean(a[np.array(rates)!=f],axis=0)) for f in sorted(set(rates))]
        print(key,n,"den",np.isfinite(a).sum(axis=0),"sum",np.round(np.nansum(a,axis=0),7),
              "means",np.round(s,7),"gain + drop range",np.round([gain(s),min(drops),max(drops)],7))
        for j in (0,1):
            rows = np.flatnonzero(a[:,j]>a[:,1-j])
            if len(rows):
                i = rows[0]
                print("example",key,ids[i],np.round(a[i].astype(float),5))


def run(compare):
    directory = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    summarize([(i,rate,compare(*args)) for i,rate,*args in examples(Path(sys.argv[1]),directory)])


if __name__=="__main__":
    run(compare)
