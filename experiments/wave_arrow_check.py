"""T-1023. Recount after reversing PCM. Reuse the T-1009 local picker."""
import argparse
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
from itertools import pairwise, product
from math import fsum
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import wave_arrow as primary


def local_peak(x,c,step):
    # If a peak within 60 samples is unique within 120 of itself,
    # it must win against the entire 121-sample search window.
    diff = np.diff(x[c-787:c+787].astype(np.int64))
    if step:
        sig = np.abs(diff[6:-6])
    else:
        cs = np.r_[0,np.cumsum(diff*diff)]
        sig = cs[13:]-cs[:-13]
    idx = 720+int(sig[720:841].argmax())
    v = int(sig[idx])
    if v<=max(sig[idx-120:idx].max(),sig[idx+1:idx+121].max()):
        return None
    background = [int(sig[idx+j]) for j in range(-720,721,60) if abs(j)>=300]
    return c+idx-780 if v>=4*median(background) else None


def search(x,times,shift,step=False):
    picks = []
    for t in times:
        p = local_peak(x,t+shift,step)
        if p is None or (picks and p<picks[-1]+60):
            return ()
        picks.append(p)
    return tuple(picks)


def select(table, n, seen):
    wb = xlrd.open_workbook(str(table))
    sh = wb.sheet_by_name(wb.sheet_names()[0])
    rows = {i+1:[D(str(sh.cell_value(i,k)))*60000 for k in range(4,sh.ncols)
                 if sh.cell_value(i,k)!=''] for i in range(1,sh.nrows)}
    kept = {}
    for i,t in rows.items():
        gaps = tuple(b-a for a,b in pairwise(t))
        if len(gaps)<4 or min(gaps[:7])<60:
            continue
        if any(file[:5]==table.stem[:5] and file[:6]!=table.stem[:6] and
               len(gaps)==len(g) and max(abs(a-b) for a,b in zip(gaps,g))<120
               for file,g in seen):
            continue
        seen.append((table.stem,gaps))
        times = tuple(int(v.to_integral_value(rounding=ROUND_HALF_UP)) for v in t[:5])
        if times[0]<1807 or n-times[-1]<=1806:
            continue
        if any(abs(u-v)<=120 for k,marks in rows.items() if k!=i for u,v in product(marks,t[:5])):
            continue
        kept[i] = (tuple(map(F,t[:5])),times)
    return kept


# Fourier projection by a real-valued circular convolution matrix.
dt = np.subtract.outer(np.arange(240),np.arange(240))
filters = [sum(np.cos(dt*(2*np.pi*j/240)) for j in band)/120
           for band in (range(8,32),range(32,72))]


def profile(pcm):
    x = pcm.astype(float)-fsum(pcm)/len(pcm)
    d = x[1:]-x[:-1]
    g = x[2:]-2*x[1:-1]+x[:-2]
    sums = [[fsum(x[k:k+m]**2) for k in range(0,240,m)] for m in (4,12,60)]
    desc = [abs(d),d**2,abs(g),g**2,x,abs(x),x*x,np.sign(x),
            (abs(x)+x)/2,(abs(x)-x)/2,np.sqrt(abs(x)),abs(x*x*x),
            *sums,*[(mat@x)**2 for mat in filters]]
    return [np.array(v)/(np.sqrt(np.dot(v,v)) or 1) for v in desc]


def independent(a,b):
    out = []
    # Distances to the two unit-norm alternatives replace dot products.
    for seen,control in zip(a,b):
        v = np.array(seen)
        first,last = v[-2:]
        def choose(template):
            d = (np.sum((last-template)**2)-np.sum((first-template)**2))/2
            return .5 if abs(d)<=1e-12 else float(d>0)
        out.append([choose(v[:4].sum(0)/4),choose(v[3]),
                    choose(np.array(control[:4]).sum(0)/4)])
    p = a[6][4]
    d = fsum(p[120:])-fsum(p[:120])
    return np.column_stack((out,np.repeat(.5 if abs(d)<=1e-12 else float(d>0),17)))


def cases(root,manifest):
    seen = []
    for table,audio in primary.files(root,manifest):
        v,fs = sf.read(audio,dtype='int32')
        assert fs==60000 and not (v%65536).any()
        x = v//65536
        book = xlrd.open_workbook(str(table)).sheet_by_index(0)
        candidates = []
        for i,(_,times) in select(table,len(x),seen).items():
            if times[0]<2287 or times[-1]>=len(x)-2286:
                continue
            flag = book.cell_value(i-1,1)
            if flag not in (0,1):
                continue
            picks = search(x,times,0)
            if not picks or min(np.diff(picks))<2400:
                continue
            pcm = [x[j-120:j+120] for j in picks]
            rail = any(q.max()==32767 or q.min()==-32768 for q in pcm)
            if all(q.min()!=q.max() for q in pcm):
                candidates.append((int(flag),picks[0],i,picks,rail,tuple(zip(*map(profile,pcm+[pcm[4][::-1]])))))
        for f in (0,1):
            z = [q for q in sorted(candidates) if q[0]==f]
            for j in range(1,len(z),2):
                a,b = z[j-1:j+1]
                if abs(np.subtract.outer(a[3],b[3])).min()<240:
                    continue
                day = {140:20,143:23}[int(table.stem[2:5])]
                for a,b in ((a,b),(b,a)):
                    yield (day,table.stem,f,a[2],b[2]),a[4] or b[4],independent(a[-1],b[-1])


def recheck(data,rng):
    files = sorted({k[1] for k,_,_ in data})
    def per_file(file,clean):
        scores = [v for key,rail,v in data if key[1]==file and (not clean or not rail)]
        if not scores:
            return
        return np.sum(scores,axis=0)/len(scores)
    avg = np.stack([per_file(f,False) for f in files])
    clean = np.stack([v for f in files if (v:=per_file(f,True)) is not None])
    draws = rng.choice(len(files),(19999,len(files)))
    freq = np.stack([np.bincount(d,minlength=len(files)) for d in draws])
    def delta(a):
        return np.stack((a[:,0]-a[:,1],a[:,0]-a[:,2],a[:,0]-a[:,3],a[:,0]-.5),axis=1)
    y = avg.mean(0)
    omit = [delta(np.delete(avg,k,axis=0).mean(0)) for k in range(len(files))]
    sampled = (freq@avg.reshape(len(files),-1)/len(files)).reshape(-1,17,4)
    gains = np.stack([delta(a) for a in sampled])
    # Linear interpolation between order statistics.
    r = .05*19998/136
    i = int(r)
    q = np.sort(gains,axis=0)
    return y,delta(y),np.min(omit,axis=0),q[i]+(r-i)*(q[i+1]-q[i]),delta(clean.mean(0))


def check(root,manifest):
    observed = list(primary.pairs(root,manifest))
    independent_rows = list(cases(root,manifest))
    for (k,r,x),(key,rail,y) in zip(observed,independent_rows,strict=True):
        assert (k,r)==(key,rail)
        np.testing.assert_array_equal(x,y)
    rng,again = (np.random.default_rng(49017) for _ in range(2))
    for day in (20,23):
        measured = [z for z in observed if z[0][0]==day]
        rebuilt = [z for z in independent_rows if z[0][0]==day]
        s = primary.stats(measured,rng)
        alt = recheck(rebuilt,again)
        for u,v in zip(s,alt):
            np.testing.assert_allclose(u,v,rtol=0,atol=1e-12)
        print(day,'decisions',len(measured),'rail decisions',sum(r for _,r,_ in measured),
              'roles',Counter(k[2] for k,_,_ in measured),'accuracy sums',
              np.array([x[0] for _,_,x in measured]).sum(0))
        print('passing point comparisons',int(np.sum(s[1].min(1)>1e-12)))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('--manifests',type=Path,default=HERE)
    args = parser.parse_args()
    check(args.root,args.manifests)
