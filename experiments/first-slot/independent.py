"""Cross-check #3476 using the alternate reader, integer onset ticks and reverse sums."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np


def primary(folder,reader):
    if sha256(Path(reader).read_bytes()).hexdigest()!='ec6594f13b2d6b3a4b1e33322280d6ef9c60e5cf1fe85e92c904e2a9b9522f7b':
        raise ValueError('Use the checked copy of T-3462 check.py')
    api=runpy.run_path(reader)
    tick=api['T']
    records=api['marks'](Path(folder))[1]
    index={r[1]:(r[0]+tick,sorted(rows)) for rows in records.values() for r in rows}
    training,cases=api['choices'](Path(folder))
    clocks={t:api['train'](t,training,cases) for t in api['VIEWS']}
    out=[]
    for tag,line,cue,active,wait,y,_ in cases:
        time,rates,_=api['curves'](active,clocks[tag])
        # Intersections of each slot with all piecewise-constant rate intervals.
        low=np.arange(60)[:,None]/4
        dt=np.maximum(0,np.minimum(low+.25,time[1:])-np.maximum(low,time[:-1]))
        hazards=dt@rates
        t0,rows=index[line]
        buckets=[set() for _ in range(60)]
        for t,_,who,*_ in rows:
            if t0<t<=t0+15*tick:
                buckets[((t-t0)*4-1)//tick].add(int(who!=1))
        i=next((j for j,g in enumerate(buckets) if g),None)
        assert (i is None)==(y is None)
        if i is not None:
            assert y in buckets[i]
            c,w=1 in buckets[i],0 in buckets[i]
            edge=not c and rows[-1][0]<t0+(i+1)*tick//4
        else:
            c=w=edge=False
        out.append((cue,tag,line,i is not None,c,w,edge,hazards))
    return out


def totals(curves,factor=1,how=0):
    # Start with no later starts. Work back one slot at a time.
    a=1-np.exp(-curves*np.array([factor,1/factor]))
    w,c=a.transpose(2,1,0)
    r=[np.clip(1-w-c,0,1),(1-w)*(1-c),np.minimum(1-w,1-c)][how]
    num=den=0
    for u,v in zip(c[::-1],r[::-1]):
        num=u+v*num
        den=(1-v)+v*den
    return num.sum(),(num/den).sum()


def main(folder,script):
    data=primary(folder,script)
    assert len(data)==846
    for cue in (1,0):
        cases=[row for row in data if row[0]==cue]
        valid=[r for r in cases if r[3]]
        c,w,e=(sum(row[i] for row in valid) for i in (4,5,6))
        H=np.array([row[-1] for row in valid])
        raw=totals(np.array([row[-1] for row in cases]))[0]
        vals=[totals(H,1,j)[1] for j in (0,1,2)]
        other=[totals(H[:,:,::-1],1,j)[1] for j in (0,1,2)]
        lo,hi=1,16
        for _ in range(45):
            k=(lo+hi)/2
            if totals(H,k)[1]>c+e:
                lo=k
            else:
                hi=k
        print('joined',cue,'n',len(valid),'C W both edge',c,w,c+w-len(valid),e)
        print('C low ind high, W low ind high, raw C low, factor')
        print(*(f'{x:.8f}' for x in vals+other+[raw,hi]))
        assert (c,w,e)==((120,182,6) if cue else (342,245,15))
        goal=[139.978408,146.555574,203.787969,122.021592,128.974769,189.156489,143.194942,1.13338854] if cue else [
              349.656118,355.776316,409.128788,194.343882,203.301965,278.776350,365.665517,1]
        assert all(abs(a-b)<1e-6 for a,b in zip(vals+other+[raw,hi],goal,strict=True))


if __name__=='__main__':
    main(*sys.argv[1:])
