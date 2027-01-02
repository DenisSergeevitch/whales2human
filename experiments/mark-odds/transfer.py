"""Compare isolated versus pooled training and learn a shift within each date."""
from collections import defaultdict
from math import fsum,exp,log,log1p
from pathlib import Path
from statistics import median
import runpy
import sys

lib=runpy.run_path(str(Path(__file__).with_name('profile.py')))
r=lib['replay']
gain=lib['gain']
ORDER=r['ORDER']


def exposure_check(rows,clock):
    """Reconstruct all-start training curves by direct age-bin exposure."""
    voices=defaultdict(list)
    for row in rows:
        voices[row.tag,row.rec,row.voice].append(row)
    last={}
    for c in rows:
        last[c.tag,c.rec]=max(last.get((c.tag,c.rec),c.t),c.t)
    grouped=defaultdict(list)
    for series in voices.values():
        items=sorted(series,key=lambda c:(c.t,c.line))
        for j,c in enumerate(items):
            if c.disputed:
                continue
            previous=float(c.t-items[j-1].t) if j else None
            end=items[j+1].t if j+1<len(items) else last[c.tag,c.rec]
            delta=float(end-c.t)
            event=j+1<len(items) and delta<30
            grouped[1-c.focal].append((previous,min(30.,delta),event))
    for side,data in grouped.items():
        cut=median(a for a,_,_ in data if a is not None and a<=15)
        assert cut==clock.median[side]
        parts=[[] for _ in range(3)]
        for a,t,e in data:
            parts[2 if a is None or a>15 else int(a>cut)].append((a,t,e))
        def table(sample):
            for i in range(120):
                active=[(t,e) for a,t,e in sample if t>=i/4]
                ends=[int(e) for t,e in active if t<(i+1)/4]
                yield sum(ends),len(active)-ends.count(0)/2
        baseline=[h/s if s else 0. for h,s in table(data)]
        for k,group in enumerate(parts):
            for j,(h,s) in enumerate(table(group)):
                curve=-4*log1p(-min(.99,(h+10*baseline[j])/(s+10)))
                assert abs(curve-clock.rate[side,k][j])<1e-10


def update(rows,use_join):
    """Predict first, then update. Compare to a direct sum over complete sequences."""
    shifts=[j*log(2)/2 for j in range(-2,3)]
    prior=[1/16,4/16,6/16,4/16,1/16]
    weights=prior.copy()
    path=[]
    direct=[[] for _ in shifts]
    for m,p in rows:
        x=log(p)-log1p(-p)-use_join*m.join*log(2)
        forecast=[lib['sigmoid'](x+b) for b in shifts]
        prob=fsum(a*w for a,w in zip(forecast,weights))
        path.append(log(prob) if m.y else log1p(-prob))
        post=[w*(a if m.y else 1-a) for a,w in zip(forecast,weights)]
        scale=fsum(post)
        weights=[w/scale for w in post]
        for j,b in enumerate(shifts):
            direct[j].append(gain((x+b)*(2*m.y-1)))
    total=fsum(path)
    full=log(fsum(v*exp(fsum(t)) for v,t in zip(prior,direct)))
    assert abs(full-total)<1e-9
    return total


def evaluate(api,days,clean):
    codas,cases,allrows,points=[],[],[],[]
    label='isolated' if clean else 'all'
    for tag in ORDER:
        current,keys,events,_=days[tag]
        if tag in ORDER[3:]:
            clocks=api.Clocks(codas,cases,clean=clean)
            sample=[v for v in codas if not v.disputed and (not clean or v.clean)]
            if not clean:
                exposure_check(codas,clocks)
            rates=[(m,clocks) for m in events]
            rows,_=r['detail'](rates)
            allrows.extend(rows)
            points.extend(rates)
            print('train',label,tag,sum(x.focal==1 for x in sample),
                  sum(x.focal==0 for x in sample))
        codas.extend(current)
        cases.extend(keys)
    print('arm training subset joined n C sum_p log_end zero_W zero_C')
    logs=[]
    for name,tags in [('combined',ORDER[3:]),('2015',ORDER[3:10]),('2016',ORDER[10:])]:
        for cue in (1,0):
            items=[i for i in points if i[0].tag in tags and i[0].join==cue]
            rows,_=r['detail'](items)
            _,zero=r['detail'](items,add=0)
            assert not zero[0]
            value=fsum(r['step'](m.y,p) for m,p in rows)
            logs.append(value)
            print('arm',label,name,cue,len(rows),sum(m.y for m,p in rows),
                  f'{fsum(p for m,p in rows):.6f}',f'{value:.7f}',*zero[1:3])
    for cue in (1,0):
        signs=[]
        for t in ORDER[3:]:
            v=fsum(r['step'](m.y,p) for m,p in allrows if m.tag==t and m.join==cue)
            signs.append('+' if v>0 else '-' if v<0 else '0')
        print('date_signs',label,cue,''.join(signs),signs.count('+'))
    for key,group in [('one',lambda t:0),('date',lambda t:t[0].tag)]:
        _,s=lib['panel'](allrows,group)
        print('profile',label,key,f'{s:.7f}',f'{exp(s):.7g}')
    for signal in (False,True):
        delta=0
        for t in ORDER[3:]:
            rows=[z for z in allrows if z[0].tag==t]
            ref=lib['shifted']([(log(p)-log1p(-p),m.y) for m,p in rows])
            delta+=update(rows,signal)-ref
        if not signal:
            assert delta<=1e-7
        print('adaptive_shift',label,int(signal),f'{delta:.7f}',f'{exp(delta):.7g}')
    return logs[0],[(m.tag,m.anchor,m.line,m.join,m.y) for m,p in allrows]


def run(folder,script):
    api,days=r['dates'](folder,script)
    print('train training date sampled_W sampled_C')
    x,a=evaluate(api,days,True)
    y,b=evaluate(api,days,False)
    assert a==b and len(a)==767
    print('training prediction',y<x/2)


if __name__=='__main__':
    run(*sys.argv[1:])
