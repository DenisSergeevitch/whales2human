"""Check full May detectors via local direct searches and a second grid calculation."""
import argparse
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
from itertools import combinations, pairwise, product
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import sound_grid as primary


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


def flags(g):
    return (int(any(a==b for a,b in combinations(g[:3],2))),
            int(any(a==b for a,b in product(g[:3],g[3:]))))


def count(t):
    g = [v-u for u,v in pairwise(t)]
    native = flags(g)
    rounded = flags([v//60+int(v%60>=30) for v in g])
    if all(isinstance(n,int) for n in t):
        # Weight all 60 integer clock origins equally.
        totals = [0,0]
        for j in range(60):
            exact = [(n+j)//60 for n in t]
            a,b = flags([v-u for u,v in pairwise(exact)])
            totals[0]+=a
            totals[1]+=b
        clock = [F(q,60) for q in totals]
    else:
        # Fractional worksheet times. Integrate between change points.
        cuts = sorted({0,60,*((-v)%60 for v in t)})
        clock = [F(0),F(0)]
        for l,r in pairwise(cuts):
            origin = F(l+r,2)
            q = [(v+origin)//60 for v in t]
            a,b = flags([v-u for u,v in pairwise(q)])
            clock[0]+=(r-l)*a/60
            clock[1]+=(r-l)*b/60
    return tuple(zip(native,rounded,clock))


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


def check(root,manifests):
    seen,totals = [],Counter()
    extra = {}
    stream = primary.read(root,manifests,extra=extra)
    for (table,audio),(day,file,found) in zip(primary.files(root,manifests),stream,strict=True):
        data,fs = sf.read(audio,dtype='int32')
        assert fs==60000 and not (data%65536).any()
        x = data//65536
        kept = select(table,len(x),seen)
        assert file==table.stem and kept.keys()==found.keys()
        for i,(exact,times) in kept.items():
            assert found[i][:2]==(exact,times)
            totals['rows']+=1
            for t in (exact,times):
                assert count(t)==primary.metric(t)
                totals['label sets']+=1
            for k,shift in enumerate((0,-1020,1020)):
                for j in (0,1):
                    locations = search(x,times,shift,bool(j))
                    assert locations==found[i][2][k][j]
                    totals['searches']+=1
                    if locations:
                        assert count(locations)==primary.metric(locations)
                        totals['label sets']+=1
            expanded = extra[day,file,i]
            if min(times)<2287 or len(x)-max(times)<=2286:
                assert expanded is None
                continue
            trials = {j:search(x,times,60*j) for j in range(-25,26) if j==0 or abs(j)>=3}
            assert trials==expanded[0]
            totals['extended searches']+=len(trials)
            clip = any(x[m] in (-32768,32767) for k in trials[0] for m in range(k-7,k+8))
            assert clip==expanded[1]
            def magnitude(z):
                return median(sum((int(x[q])-int(x[q-1]))**2 for q in range(n-6,n+7)) for n in z)
            if trials[0] and trials[17]:
                a,b = (magnitude(trials[q]) for q in (0,17))
                assert (a>b)-(a<b)==expanded[2]
    print('verified',dict(totals))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--manifests',type=Path,default=HERE)
    args = p.parse_args()
    check(args.root,args.manifests)
