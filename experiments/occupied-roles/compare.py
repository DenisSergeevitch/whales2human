"""Two role totals in the observed first occupied interval."""
from collections import Counter
from decimal import Decimal, ROUND_CEILING
from hashlib import sha256
from math import fsum
from pathlib import Path
import runpy
import sys

import numpy as np


geo=runpy.run_path(str(Path(__file__).with_name('geometry.py')))
Q=Decimal('.25')


def inputs(directory,reader):
    if sha256(Path(reader).read_bytes()).hexdigest()!='edfbc27d6257eec3672ca0a76f601b8a7d850fcdbc4abcd70ed6e2d62f0247cf':
        raise ValueError('Use the pinned forecast.py')
    api=runpy.run_path(str(reader))
    return api,api['load'](directory)


def counts(k,h,half):
    step=Decimal(str(h))
    offset=step/2 if half else Decimal(0)
    start=k.t+1
    j=((k.next.t-start+offset)/step).to_integral_value(rounding=ROUND_CEILING)
    lo=max(Decimal(0),step*(j-1)-offset)
    hi=min(Decimal(15),step*j-offset)
    assert lo<k.next.t-start<=hi
    marks=k.home.between(k.next.t,start+hi)
    roles={m.focal for m in marks}
    point=(int(1 in roles),int(0 in roles))
    assert point[k.y] and sum(point)>0
    edge=None in roles or start+hi>k.home.t[-1]
    return lo,hi,point,((1,1) if edge else point)


def variable_rates(k,clock,lo,hi):
    # Preserve even very short positive pieces by taking all cuts in Decimal.
    cuts={lo,hi}
    tracks=[]
    for voice in k.home.voices.values():
        past=[x for x in voice if x.t<=k.t+1]
        if not past:
            continue
        x=past[-1]
        age=k.t+1-x.t
        if age>30 or x.focal is None:
            continue
        side=1-x.focal
        tracks.append((side,age,clock.curve(side,x.prev,x.recent)))
        cuts.update(j*Q-age for j in range(1,121) if lo<j*Q-age<hi)
    assert len(tracks)==len(k.run)
    cuts=sorted(cuts)
    for x,y in zip(cuts,cuts[1:]):
        rates=[0.,clock.newcomer]
        for side,age,curve in tracks:
            rates[side]+=curve[min(int((age+x)/Q),120)]
        yield float(y-x),tuple(rates)


def roster(api,study,h=.25,half=False,three=False,omit=None,multi=False,label="standard"):
    out=[]
    impossible=Counter()
    for k in study.cases:
        if k.date==omit or (three and not api['visible'](k)):
            continue
        lo,hi,point,upper=counts(k,h,half)
        assert point==api['actual'](k,h,half)[:2]
        clock=study.clocks(k.date,omit) if omit else study.clocks(k.date)
        w,c=api['integrated'](k,clock,np.array([float(lo),float(hi)]))[:,0]
        if not max(w,c)>0:
            impossible[k.cue]+=1
            continue
        panels={'shared':geo['region'](w,c)}
        if multi:
            rates=list(variable_rates(k,clock,lo,hi))
            for j,total in enumerate((w,c)):
                assert abs(fsum(length*r[j] for length,r in rates)-total)<1e-9
            panels['variable']=geo['varying']([r for length,r in rates])
            for model in ['fixed','separate']:
                panels[model]=geo['region'](w,c,model)
        out.append((k.cue,k.date,point,upper,panels,int(w==0),int(c==0)))
    for cue,n in sorted(impossible.items()):
        print("impossible-occupancy",label,h,half,three,omit,cue,n,"omitted from remaining comparison")
    return out


def values(rows,mode,equal=False):
    dates=Counter(row[1] for row in rows)
    weights=[1/(len(dates)*dates[row[1]]) if equal else 1 for row in rows]
    polys=[[(w*x,w*y) for x,y in row[4][mode]] for w,row in zip(weights,rows)]
    point,high=[[fsum(w*row[j][i] for w,row in zip(weights,rows)) for i in range(2)]
                for j in (2,3)]
    raw=geo['separation'](polys,point,point)[0]
    stats=geo['separation'](polys,point,high)
    assert raw+1e-7>=stats[0]
    return (*point,*high,raw,*stats)


def show(name,rows,models=('shared',),date=None,equal=False):
    for cue in (1,0):
        group=[r for r in rows if r[0]==cue and (not date or date==r[1])]
        if not group:
            print(name,cue,'empty')
            continue
        result={}
        for mode in models:
            vals=values(group,mode,equal)
            result[mode]=vals[5]
            print(name,cue,mode,len(group),len(set(r[1] for r in group)),
                  sum(r[5] for r in group),sum(r[6] for r in group),
                  *(format(v,'.8f') for v in vals),flush=True)
        if 'fixed' in result:
            assert result['fixed']+1e-7>=result['shared']>=result['variable']-1e-7
            assert result['separate']<=result['variable']+1e-7


def run(folder,script):
    api,study=inputs(folder,script)
    print('panel join law n dates zero_W zero_C W C W_top C_top gap_raw gap_box',
          'W_min W_max C_min C_max normal_W normal_C support box_max fit_W fit_C obs_W obs_C')
    main=roster(api,study,multi=True)
    assert len(main)==806
    show('step0.25',main,['fixed','shared','variable','separate'])
    for h in (.05,.1,.5,1,2.5,5,15):
        show('step'+str(h),roster(api,study,h=h))
    show('half',roster(api,study,half=True))
    show('three',roster(api,study,three=True))
    show('pooled',roster(api,api['load'](folder,True),label='pooled'))
    show('equal',main,equal=True)
    for d in study.dates:
        show('date'+d,main,date=d)
    for d in study.dates:
        show('omit'+d,roster(api,study,omit=d))


if __name__=='__main__':
    run(*sys.argv[1:])
