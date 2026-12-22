"""T-991. Check local peaks, delayed energies, forecasts and controls."""
import argparse
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
from itertools import pairwise, product
from math import sqrt,log,fsum
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import echo_shape as primary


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


def profile(pcm):
    power = [sum((b-a)**2 for a,b in pairwise(pcm[k:k+61])) for k in range(0,1020,60)]
    total = sum(power)
    if not total:
        return None
    u,v = sorted(range(17),key=lambda k:(-power[k],k))[:2]
    avg = sum(i*f for i,f in enumerate(power,3))/total
    q = [next(i for i in range(17) if 4*sum(power[:i+1])>=j*total) for j in (1,2,3)]
    ss = fsum((k-avg)**2*f for k,f in enumerate(power,3))
    counts = sum(a<b>c for a,b,c in zip(power,power[1:],power[2:]))
    return [u+3,avg,sqrt(ss/total),q[1]+3,q[2]-q[0],power[u]/total,
            (power[u]-power[v])/total,abs(v-u),sum(p>total/17 for p in power),
            log(total)-fsum(p*log(p) for p in power if p)/total,
            sum(p**2 for p in power)/total**2,sum(abs(b-a) for a,b in pairwise(power))/total,
            counts,sum(power[-8:])/total,fsum((k-avg)**3*f for k,f in enumerate(power,3))/total,
            sum(abs(a-b) for a,b in zip(power,reversed(power)))/(2*total),
            sum(a*b for a,b in pairwise(power))/total**2]


def check(root,manifests):
    seen = []
    counts = Counter()
    stream = primary.read(root,manifests)
    rng = np.random.default_rng(47017)
    daily = {}
    boundary = {}
    for (table,audio),(day,file,_,cases,_) in zip(primary.files(root,manifests),stream,strict=True):
        raw,fs = sf.read(audio,dtype='int32')
        assert fs==60000 and not (raw%65536).any()
        x = raw//65536
        found = {}
        rows = []
        for i,(_,times) in select(table,len(x),seen).items():
            if min(times)<2287 or len(x)-max(times)<=2286:
                continue
            picks = search(x,times,0)
            if not picks or min(b-a for a,b in pairwise(picks))<2400:
                continue
            found[i] = picks
            pcm = [list(map(int,x[j+179:j+1200])) for j in picks]
            values = [profile(y) for y in pcm]
            rail = any(max(y)==32767 or min(y)==-32768 for y in pcm)
            scores, clipped = primary.features(x,picks)
            assert clipped==rail
            if None in values:
                assert scores is None
                continue
            np.testing.assert_allclose(values,scores,rtol=1e-11,atol=1e-11)
            rows.append((picks[0],i,values,scores,rail))
        assert found==cases
        for clean in (False,True):
            selected = sorted(v for v in rows if not(clean and v[-1]))
            n = len(selected)
            if n<2:
                continue
            if not clean:
                zero = [y[-1][0]-3 for _,_,y,_,_ in selected]
                boundary.setdefault(day,[]).append((zero.count(0),fsum(zero)/n))
            ref = primary.errors(np.stack([v[3] for v in selected]))
            all_errors = []
            for j,(_,_,values,_,_) in enumerate(selected):
                predictions = []
                donor = selected[j-1][2]
                for k,(a,b,c,d,y) in enumerate(zip(*values)):
                    controls = [median([a,b,c,d]),d,fsum([a,b,c,d])/4,
                                median(old[k] for old in donor[:4])]
                    predictions.append([abs(v-y) for v in controls])
                all_errors.append(list(zip(*predictions)))
            np.testing.assert_allclose(ref,all_errors,rtol=1e-10,atol=1e-10)
            daily.setdefault((clean,day),[]).append(np.mean(all_errors,axis=0))
            counts[clean,day]+=n
    for day,items in boundary.items():
        print("boundary",day,sum(n for n,_ in items),fsum(v for _,v in items)/len(items))
    for key,group in sorted(daily.items()):
        print("sample",*key,len(group),counts[key])
        files = np.array(group)
        gains = files[:,1:]-files[:,:1]
        boot = np.empty((9999,3,17))
        for start in range(0,9999,500):
            end = min(start+500,9999)
            idx = rng.choice(len(group),size=(end-start,len(group)))
            boot[start:end] = gains[idx].mean(1)
        omitted = [np.delete(gains,j,axis=0).mean(0) for j in range(len(group))]
        for i,label in enumerate(primary.KEYS):
            print('result',*key,label,*files.mean(0)[:,i],*gains.mean(0)[:,i],
                  *np.percentile(boot[:,:,i],2.5,axis=0),*np.percentile(boot[:,:,i],97.5,axis=0),
                  *np.min(omitted,axis=0)[:,i])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--manifests',type=Path,default=HERE)
    args=p.parse_args()
    check(args.root,args.manifests)
