"""Within-click spacing diagnostics. See hidden-pulse-intervals.md."""
import csv
from collections import Counter, defaultdict
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import permutations
from pathlib import Path
from statistics import median, mean
from types import SimpleNamespace
import sys
import runpy

import numpy as np


def lower(order, frames, interval, ref, radius):
    # Units of 1/120 ms. Test the corners to establish that one multiple
    # stays closest over the rectangle of allowed offsets and intervals.
    a = interval * 120
    for v in (a-radius,a+radius,ref):
        for x in (frames-2,frames+2):
            assert all(abs(x-order*v)<abs(x-k*v) for k in range(1,6) if k!=order)
    return min(max(0,abs(x-order*a)-order*radius)-abs(x-order*ref)
               for x in (frames-2,frames+2))


def compare(peaks, intervals, roles, donors):
    """Use one benchmark per donor row. Weight each selected PCM group equally."""
    med = {i:median(d.values()) for i,d in intervals.items() if len(d)>=3}
    reference = [med[i] for i in donors if roles[i] and i in med]
    ref = median(reference)
    print("Focal medians in other groups",len(reference),float(ref))
    examples = []
    for group,i,j,k,offset,frames in peaks:
        u = intervals[j][k]
        alt = [v for rank,v in intervals[j].items() if rank!=k]
        assert len(alt)>=2
        period = dict(table=u,other=median(alt),ref=ref,adjusted=u-Q(1,50),
                      nominal=Q('3.08'),detector=Q(3),target=med[i],row=med[j])
        examples.append((group,j,offset,frames,period))
    print("Neighboring marks, rows, groups",len({(j,k) for _,_,j,k,_,_ in peaks}),
          len({x[1] for x in examples}),len({x[0] for x in examples}))

    def error(delay,v):
        return min((abs(delay-v*k),k) for k in range(1,6))

    # After seeing the wider uncertainty bound, exhibit a feasible reversal.
    proposed={(14,4):371,(14,3):373,(102,2):375,(104,2):377,(108,3):374,(116,3):378}
    reverse=defaultdict(list)
    assert abs(ref*120-371)<=1
    for group,i,j,k,offset,frames in peaks:
        u=intervals[j][k]
        print("line, neighbor, rank, error ms",i,j,k,float(error(Q(frames,120),u)[0]))
        v=proposed[j,k]
        assert abs(u*120-v)<=1
        reverse[group].append(error(frames+2,v)[0]-error(frames+2,371)[0])
    diff=mean(mean(map(Q,part)) for part in reverse.values())
    print("Reversal in frames",diff)
    assert diff==-Q(1,2)

    def score(key, omit=None, table=None, nominal=False):
        groups = defaultdict(list)
        count = 0
        for group,j,offset,frames,period in examples:
            if group==omit:
                continue
            t = offset if nominal else Q(frames,120)
            e,k = error(t,period[key] if table is None else table[j])
            groups[group].append(e)
            count += e<=Q(1,10)
        return mean(mean(g) for g in groups.values()),count

    for key in examples[0][-1]:
        print(key,"nominal and detected",
              *[(float(v),n) for v,n in (score(key,nominal=True),score(key))])
    for omit in sorted({x[0] for x in examples}):
        print("omit",omit,*(float(score(k,omit)[0]) for k in ("table","nominal","ref")))
    ids=sorted({x[1] for x in examples})
    vals=[score("row",table=dict(zip(ids,p)))[0] for p in permutations([med[j] for j in ids])]
    print("row median permutations, as good or better",len(vals),sum(x<=score("row")[0] for x in vals))
    for radius in (Q(1,2),Q(1)):
        for b in (ref*120-radius,ref*120+radius):
            groups=defaultdict(list)
            for group,j,offset,frames,period in examples:
                u=period["table"]
                k=error(Q(frames,120),u)[1]
                groups[group].append(lower(k,frames,u,b,radius))
            print("radius and benchmark frames, lower excess ms",radius,b,
                  float(mean(mean(g) for g in groups.values())/120))


def energy(power, center, ms):
    def at(j):
        assert j>=12 and j+12<len(power)
        return power[j-12:j+13].sum()
    a=at(center)
    assert a>0
    values=[]
    for h in range(1,6):
        n=round(120*h*float(ms))
        values.append([at(center+k)/a for k in (n,n-60,n+60,-n)])
    return np.array(values)


def pulse_energy(m,rows,clips,groups,donors,intervals):
    marks=sorted((Q(r['start_text'])+v)*m.FS for r in rows.values() for v in m.times(r))
    counts=Counter()
    values=defaultdict(lambda:defaultdict(list))
    for i in donors:
        r=rows[i]
        role=r['role']
        y=m.sosfiltfilt(m.sos,clips[i].astype(float)/32768,axis=0)
        level=abs(y).sum(axis=1)
        power=(y*y).sum(axis=1)
        for k,t in enumerate(m.times(r),1):
            counts[role,'all']+=1
            u=intervals[i].get(k)
            if u is None or not 2<=u<=5:
                continue
            counts[role,'interval']+=1
            c=(Q(r['start_text'])+t)*m.FS
            if bisect_right(marks,c+3600)-bisect_left(marks,c-3600)!=1:
                continue
            counts[role,'isolated']+=1
            start=60000+round(t*m.FS)-240
            center=start+int(level[start:start+481].argmax())
            for key,ms in [('table',u),('3.08',3.08),('3.00',3),('adjusted',float(u)-.020)]:
                values[role,key][groups[i]].append(energy(power,center,ms))
    print("energy sample",counts)
    print("Shared energy groups",len(set(values[0,"table"]) & set(values[1,"table"])))
    for skip in (0,1):
        contrasts={}
        for key,bins in sorted(values.items()):
            v=np.stack([np.mean(bins[g],axis=0)[skip:] for g in sorted(bins)]).mean(axis=1)
            c=np.stack([v[:,0]-(v[:,1]+v[:,2])/2,v[:,0]-v[:,3]])
            print("skip",skip,key,len(v),"positive vs both",np.all(c>0,axis=0).sum(),v.mean(axis=0))
            contrasts[key]=c
        for (role,k),c in contrasts.items():
            if k!='3.00':
                print(role,k,"better and positive",np.all((c>contrasts[role,'3.00']) & (c>0),axis=0).sum())


def main(root):
    p=Path(__file__).with_name('hidden_pulse.py')
    if p.is_symlink() or p.stat().st_size>100_000 or sha256(p.read_bytes()).hexdigest()!='9babee58b0b74012df3b8829eece16b4f77fa723aaac1c3e8b02214aed62f19d':
        raise ValueError("Check detector")
    m=SimpleNamespace(**runpy.run_path(str(p)))
    rows,clips,text=m.a.load(root)
    groups={i:k for k,g in enumerate(m.a.clusters(rows,clips)) for i in g}
    data={i:r for i,r in enumerate(csv.DictReader(StringIO(text)),2) if i in clips}
    four=[i for i in clips if len(rows[i]['gaps_text'])==3 and rows[i]['end'] is not None
          and min(map(Q,rows[i]['gaps_text']))>=Q(1,100)]
    donors=[i for i in clips if groups[i] not in {groups[v] for v in four}]
    ipi={i:{k:Q(r[f'IPI{k}']) for k in range(1,min(40,int(Q(r['nClicks'])))+1)
            if r[f'IPI{k}'] and 0<Q(r[f'IPI{k}'])<65535} for i,r in data.items()}
    print("Invalid or absent IPI",sum(min(40,int(Q(r['nClicks'])))-len(ipi[i]) for i,r in data.items()))
    print("Missing IPI by line and rank",[(i,k) for i,r in data.items()
          for k in range(1,min(40,int(Q(r['nClicks'])))+1) if k not in ipi[i]])
    peaks=m.offsets(rows,clips,four,m.a.clusters(rows,clips))
    print("Neighboring REC excerpts",len({rows[j]["chunk"] for _,_,j,*_ in peaks}))
    compare(peaks,ipi,{i:r['role'] for i,r in rows.items()},donors)
    pulse_energy(m,rows,clips,groups,donors,ipi)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    x=np.zeros(20001)
    x[10000:10000+6*372:372]=1
    assert np.array_equal(energy(x,10000,3.10),np.array([[1.,0.,0.,0.]]*5))
    print("Pulse test passed")
    if len(sys.argv)>1:
        main(Path(sys.argv[1]))
