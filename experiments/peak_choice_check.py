"""T-982. Check eligibility by local search from T-972 and score by direct sums."""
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
import peak_choice as primary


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
        times = tuple(int(v.to_integral_value(rounding=ROUND_HALF_UP)) for v in t[:8])
        if times[0]<1807 or n-times[-1]<=1806:
            continue
        if any(abs(u-v)<=120 for k,marks in rows.items() if k!=i for u,v in product(marks,t[:8])):
            continue
        kept[i] = (tuple(map(F,t[:8])),times)
    return kept


def recalc(x,picks):
    shapes,marks,energies = [],[],[]
    clipped = False
    for k in picks:
        pcm = list(map(int,x[k-55:k+55]))
        clipped |= min(pcm)==-32768 or max(pcm)==32767
        all_diff = [v-u for u,v in pairwise(pcm)]
        v=all_diff[24:-24]
        power = lambda seq:sum(y*y for y in seq)
        e = power(v)
        central = power(v[24:37])
        peak = max(map(abs,v))
        energies.append(e)
        shapes.append([abs(a)/sqrt(e) for a in v])
        distance = sum((j-30)**2*y*y for j,y in enumerate(v))
        tv = sum(map(abs,v))
        adjacent = [b-a for a,b in pairwise(v)]
        marks.append([central,central/e,peak,e,peak**2/e,
                      sum(a**4 for a in v)/(e**2),-distance/e,tv,
                      central/(power(all_diff[:48])+1),central/(power(all_diff[-48:])+1),
                      (power(v[-24:])-power(v[:24]))/e,power(adjacent)/e,
                      -abs(sum(v))/tv,sum(a*b<0 for a,b in pairwise(v))/60])
    cos = fsum(fsum(a*b for a,b in zip(w,z)) for w,z in pairwise(shapes))
    jump = fsum(abs(log(a/b)) for a,b in pairwise(energies))
    return [-picks[0],*map(median,zip(*marks)),min(energies),
            log(min(energies)/max(energies)),cos/(len(picks)-1),-jump/(len(picks)-1)],clipped


def check(root,manifests):
    seen,counts = [],Counter()
    grouped = {}
    data = primary.read(root,manifests)
    for (table,audio),(day,file,_,cases,exclude) in zip(primary.files(root,manifests),data,strict=True):
        raw,fs = sf.read(audio,dtype='int32')
        assert fs==60000 and not (raw%65536).any()
        x = raw//65536
        found = {}
        for i,(_,times) in select(table,len(x),seen).items():
            if min(times)<2287 or len(x)-max(times)<=2286:
                continue
            matched = search(x,times,0)
            counts['eligible']+=1
            if not matched:
                continue
            counts['marked']+=1
            choices={search(x,times,60*j) for j in range(-25,26) if abs(j)>=3}
            rivals = sorted(choices-{(),matched})
            if not rivals:
                continue
            found[i] = [matched,*rivals]
            scores,clipped = zip(*(recalc(x,t) for t in found[i]))
            wins = [1/len(scores)]+[float(all(z<target for z in other)) for target,*other in zip(*scores)]
            official,rail,_ = primary.score(x,found[i])
            assert rail==any(clipped)
            np.testing.assert_allclose(official,wins,rtol=0,atol=0)
            for t,expected in zip(found[i],scores):
                np.testing.assert_allclose(primary.features(x,t)[0],expected,rtol=1e-11,atol=1e-12)
            grouped.setdefault(day,{}).setdefault(file,[]).append(wins)
            counts[day,'trains']+=len(scores)
            counts[day,'sets']+=1
        assert cases==found
    print("checked",dict(counts))
    for day,files in grouped.items():
        dayscores = [list(map(lambda col:fsum(col)/len(col),zip(*rows))) for rows in files.values()]
        values = [fsum(c)/len(c) for c in zip(*dayscores)]
        print("mean",day,*values)
        print("passed all point controls",day,[k for k,m in zip(primary.KEYS[3:],values[3:]) if m>max(values[:3])])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--manifests',type=Path,default=HERE)
    args=p.parse_args()
    check(args.root,args.manifests)
