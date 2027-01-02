"""Retrospective test on erased annotations. See hidden-pulse-plan.md.

Use Python 3.13, NumPy 2.5.5 and SciPy 1.18.1. No input files are changed.
Run without arguments for synthetic checks, or append the data directory.
"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import chain
from pathlib import Path
from statistics import median
from types import SimpleNamespace
import runpy
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks


def source():
    p = Path(__file__).with_name("hidden_pulse_data.py")
    if (not __debug__ or p.is_symlink() or p.stat().st_size>100_000 or
        sha256(p.read_bytes()).hexdigest() !=
        'b38241056f103549b48ddc129329c1cab909868664f921211edcd314cabb8f71'):
        raise ValueError("Check input module and enable assertions")
    return SimpleNamespace(**runpy.run_path(str(p)))


a = source()
times, FS = a.times, a.FS
sos = butter(4, [2000,45000], btype="bandpass", fs=FS, output="sos")


def scan(pcm,raw,distance=360):
    x=pcm.astype(float)/32768
    y=x if raw else sosfiltfilt(sos,x,axis=0)
    floor=np.median(abs(y),axis=0)
    amp=abs(y).sum(axis=1)
    peak=find_peaks(amp,distance=distance)[0]
    fits={}
    for p in peak:
        if p<1200 or p>=len(x)-1200:
            continue
        reason="ok"
        tick=None
        if abs(x[p-60:p+61]).max()>=.999:
            reason="clipping"
        elif np.any(abs(y[p-3:p+4]).max(axis=0)<=10*floor):
            reason="weak"
        else:
            tick,corr=a.m1(y[p-60:p+60])
            if abs(tick)==153 or corr<.7:
                reason="lag"
        fits[int(p)]=(amp[p],tick,reason)
    return fits


def competitors(rows,i):
    left=Q(rows[i]['start_text'])-Q(1,2)
    return sorted((Q(r['start_text'])+t-left)*FS for j,r in rows.items() if j!=i for t in times(r))


def score(fits,compet,guard,kept,truth=None,floor=.25):
    anchor=[]
    def clean(p):
        return bisect_left(compet,p-guard)==bisect_right(compet,p+guard)
    def order(p):
        return -fits[p][0],p
    first=next(j for j in range(3) if kept[j+1]-kept[j]==max(v-u for u,v in zip(kept,kept[1:])))
    mid=round(Q(kept[first]+kept[first+1],2))
    ans=dict(mid=truth is not None and abs(mid-truth)<=240,edge=truth is not None and min(abs(p-truth) for p in kept)<1200,
             ready=False,base=[],lag=[],reasons=[])
    for mark in kept:
        p=min((p for p in fits if abs(p-mark)<=240),key=order,default=None)
        if p is None:
            ans['reasons'].append("missing")
            continue
        amp,tick,reason=fits[p]
        if reason!='ok':
            ans['reasons'].append(reason)
        elif not clean(p):
            ans['reasons'].append("overlap")
        else:
            anchor.append(p)
    if len(anchor)<4:
        return ans
    ans['ready']=True
    lag=median(fits[p][1] for p in anchor)
    level=median(fits[p][0] for p in anchor)
    ans.update(delay=lag,level=level,anchors=anchor)
    for p in sorted(fits,key=order):
        amp,tick,reason=fits[p]
        if (reason!='ok' or not kept[0]<p<kept[-1] or min(abs(p-k) for k in kept)<1200
            or not clean(p) or amp<floor*level):
            continue
        ans['base'].append(p)
        if abs(tick-lag)*10**6<=4*FS*32:
            ans['lag'].append(p)
    return ans


def synthetic():
    x=np.zeros((160000,2),dtype=np.int16)
    frames=[20000,48000,70000,90000,116000]
    for p in frames:
        x[p,:]=12000
    fit=scan(x,True)
    result=score(fit,[],360,frames[:2]+frames[3:],frames[2])
    assert result['lag']==[70000]
    x[54000,:]=15000
    result=score(scan(x,True),[],360,frames[:2]+frames[3:],frames[2])
    assert result['lag']==[54000,70000]
    assert score(scan(x,True),[54000+360],360,frames[:2]+frames[3:],frames[2])['lag']==[70000]
    print('Synthetic echo and competitor test passed')


def stats(items,omit):
    tab=defaultdict(Counter)
    for i,r,shape,records in items:
        if i in omit:
            continue
        for label in ('all',('focal' if r else 'other')+('-H' if shape else '-nonH')):
            c=tab[label]
            c['N']+=1
            c['ready']+=all(d['ready'] for d in records)
            c["unique all"]+=all(len(d["lag"])==1 and abs(d["lag"][0]-d["truth"])<=240 for d in records)
            c['mid']+=all(d['mid'] for d in records)
            c['edge']+=sum(d['edge'] for d in records)
            c['anchors']+=sum(d['ready'] for d in records)
            for k in ('lag','base'):
                good=[]
                for rank,d in enumerate(records,2):
                    y=d['truth']
                    leaders=d[k]
                    hit=bool(leaders and abs(leaders[0]-y)<=240)
                    c[k+str(rank)]+=hit
                    c[k+'wrong']+=bool(leaders and not hit)
                    c[k+'multi']+=len(leaders)>1
                    c[k+'unique']+=len(leaders)==1 and hit
                    c[k+'decoy']+=any(abs(v-y)>240 for v in leaders)
                    c[k+'found']+=any(abs(v-y)<=240 for v in leaders)
                    good.append(hit)
                c[k+'all']+=all(good)
                c[k+'any']+=any(good)
    for label,c in sorted(tab.items()):
        print(label," ".join(str(t)+"="+str(c[t]) for t in c))


def attenuate(x,center,gain,inner=360,outer=600):
    if gain==1:
        return x
    assert outer<=center<len(x)-outer
    y=x.astype(float)
    j=abs(np.arange(-outer,outer+1))
    fade=(1-np.cos(np.pi*np.clip(j-inner,0,outer-inner)/(outer-inner)))/2
    y[center-outer:center+outer+1]*=(gain+(1-gain)*fade)[:,None]
    return y


def insert(rel,p):
    t=Q(p-60000,FS)
    marks=sorted([*rel,t])
    g=tuple(y-x for x,y in zip(marks,marks[1:]))
    return min(g)>=Q(1,100) and a.shape(g)


def repaired(d,rel,fit,y=None,j=None):
    peaks=d['lag']
    h=[insert(rel,p) for p in peaks]
    result=dict(ready=d['ready'],any=bool(peaks),multi=len(peaks)>1,
                top=bool(h and h[0]),anyH=any(h),solo=len(h)==1 and h[0],
                ratio=fit[peaks[0]][0]/d['level'] if peaks else 0.)
    if y is not None:
        ok=bool(peaks and abs(peaks[0]-y)<=240)
        rivals=[p for p in peaks if abs(p-y)>240]
        result.update(level=bool(d['base'] and abs(d['base'][0]-y)<=240),
            ok=ok,wrong=bool(peaks and not ok),wrongH=result['top'] and not ok,
            truthH=result['top'] and ok,decoyH=any(insert(rel,p) for p in rivals),
            different=bool(peaks and sum(t<Q(peaks[0]-60000,FS) for t in rel)!=j))
        result["wrong_rank_H"]=result["wrongH"] and result["different"]
    return result


def frozen(d,fit,y,g):
    if not d['lag']:
        return False
    scores=[(fit[p][0]*(g if abs(p-y)<=240 else 1),-p) for p in d['lag']]
    amp,q=max(scores)
    return 4*amp>=d['level'] and abs(-q-y)<=240


def verify_g():
    x=np.zeros((160000,2),dtype=np.int16)
    frames=[20000,48000,70000,90000,116000]
    for p in frames:
        x[p,:]=12000
    x[54000,:]=6000
    kept=frames[:2]+frames[3:]
    for g in (1,.5,.25,.125,0):
        z=attenuate(x,70000,g)
        assert np.all(z[70000]==12000*g) and np.all(z[54000]==6000)
        # Exact ties go to the earlier copy.
        fit=scan(z,True)
        d=score(fit,[],360,kept,70000)
        assert d['lag'][0]==(70000 if g>.5 else 54000)
    print("Attenuation tests passed")


def compact(cases):
    return {k:sum(item[k] for item in cases) for k in cases[0] if k!='ratio'}


def summaries(by,controls,parts):
    print("Controls",len(controls),compact(controls))
    for gain,items in by.items():
        print('Gain',gain)
        for label in ('all','focal-H','other-H','focal-nonH','other-nonH'):
            subset=[(i,r) for i,(tag,r) in items.items() if tag==label or label=='all']
            views=[x for _,r in subset for x in r]
            metrics=('ok','level','score_only','truthH','ready')
            hits={k:{i for i,r in subset if all(x[k] for x in r)} for k in metrics}
            old={i for i,r in subset if all(x['ok'] for x in by[1][i][1])}
            print(label,len(subset),"rows",*(k+'='+str(len(hits[k])) for k in metrics),
                  "retained",len(old & hits['ok']),"views",compact(views))
            if label=='all':
                for metric in ('ok','level','truthH','score_only'):
                    ratios=[Q(len(hits[metric]-p),len({i for i,r in subset}-p)) for p in parts]
                    print('omit',metric, min(ratios),max(ratios))
                differences=[Q(len(hits['ok']-p)-len(hits['level']-p),len({i for i,r in subset}-p))
                             for p in parts]
                print("difference", min(differences),max(differences))
            if label=='other-H':
                # Include every strongest ratio, even if the H rule already fails.
                cuts=sorted({.25,float('inf'),*(r['ratio'] for r in views+controls if r['ratio']>=.25)})
                for goodonly in (False,True):
                    subsetC=[x for x in controls if x['ready'] or not goodonly]
                    if not subsetC:
                        print('empty control sample')
                        continue
                    frontier=[]
                    for t in cuts:
                        fp=sum(x['top'] and x['ratio']>=t for x in subsetC)
                        rows=sum(all(x['truthH'] and x['ratio']>=t for x in r) for _,r in subset)
                        if fp*20<=len(subsetC):
                            frontier.append((rows,t,fp))
                    print('anchor-only controls, N, optimum and first passing cutoff',goodonly,len(subsetC),
                          max(frontier,key=lambda z:z[0]),frontier[0])
        sys.stdout.flush()



def gather(rows,clips,five,four,parts):
    """Use one call at a time. Store only accepted candidate summaries."""
    controls=[]
    by={g:{} for g in (1,.5,.25,.125,0)}
    cases={}
    for i in four+five:
        row=rows[i]
        rel=times(row)
        frames=[60000+round(t*FS) for t in rel]
        comp=competitors(rows,i)
        orig=scan(clips[i],False)
        role,shape=row['role'],a.shape(tuple(map(Q,row['gaps_text'])))
        label=('focal' if role else 'other')+('-H' if shape else '-nonH')
        out={}
        if i in five:
            for g in by:
                by[g][i]=(label,[])
        # Numeric keys 10/20 denote wider quarter gain, 11/21 wider zeros.
        for g in ((*by,10,11,20,21) if i in five else (1,)):
            views=[]
            for j in ((1,2,3) if i in five else (None,)):
                if j is None:
                    kept,r,y=frames,rel,None
                else:
                    kept,r,y=frames[:j]+frames[j+1:],rel[:j]+rel[j+1:],frames[j]
                width=(10 if g<20 else 20) if g>1 else 0
                gain=(0 if g in (11,21) else .25) if width else g
                bounds=(width*120,(width+5)*120) if width else (360,600)
                fit=orig if g==1 else scan(attenuate(clips[i],y,gain,*bounds),False)
                d=score(fit,comp,360,kept,y,floor=0)
                leads=[]
                if d['ready']:
                    for p in d['base']:
                        amp,tick,_=fit[p]
                        leads.append((int(2*abs(tick-d['delay'])),float(amp/d['level']),
                                      bool(y is not None and abs(p-y)<=240),insert(r,p),p))
                upper=(d['ready'] and y is not None and
                       any(abs(p-y)<=240 and v[0]*4>=d['level'] for p,v in fit.items()))
                views.append((leads,bool(upper),d.get('anchors')))
                if g not in by:
                    continue
                chosen=score(fit,comp,360,kept,y)
                if i in four:
                    controls.append(repaired(chosen,r,fit))
                    continue
                baseline=score(orig,comp,360,kept,y)
                result=repaired(chosen,r,fit,y,j)
                result.update(score_only=frozen(baseline,orig,y,g),
                              ready_flip=chosen['ready']!=baseline['ready'],
                              anchor_change=chosen.get('anchors')!=baseline.get('anchors'))
                by[g][i][1].append(result)
            out[g]=views
        cases[i]=(role,shape,out)
    summaries(by,controls,parts)
    return cases


def lead(v,cut,ratio=0):
    return next((a for a in v[0] if a[0]<=cut and a[1]>=ratio),None)


def attainable(v):
    best=999
    for lag,x,hit,shape,_ in v[0]:
        if hit and lag<best:
            return True
        best=min(lag,best)
    return False


def cap(a):
    assert a
    # Require a ratio strictly above this boundary. -1 means no floor.
    return sorted(a,reverse=True)[len(a)//20]


def tradeoff(grid, targets, controls):
    # At fixed D a cutoff between adjacent positive target scores cannot
    # beat the largest cutoff retaining the same successes. Ties stay tied.
    ranked=sorted(targets)
    refs=[sorted(c) for c in controls]
    for r in set(ranked):
        if r<=0:
            continue
        hits=len(ranked)-bisect_left(ranked,r)
        limits=tuple(len(c)-bisect_left(c,r) for c in refs)
        grid[limits]=max(grid[limits],hits)


def frontier(grid):
    # Minimum exposures giving each improvement. Include abstention.
    for axis in range(grid.ndim):
        np.maximum.accumulate(grid,axis=axis,out=grid)
    keep=grid>0
    for axis in range(grid.ndim):
        keep &= grid>np.roll(grid,1,axis=axis)*(np.indices(grid.shape)[axis]>0)
    return [(v,int(grid[v])) for v in zip(*[x.tolist() for x in np.where(keep)])]


def test_tradeoff():
    z=np.zeros((4,3),int)
    tradeoff(z,[.1,.2,.2,-1],[[.1,.1,.2],[.3,.4]])
    assert frontier(z)==[((1,2),2),((3,2),3)]
    assert z[0,2]==0 and z[2,2]==2 and z[3,2]==3


def sweep(cases):
    """Extra two crossed width comparisons after seeing the joint changes."""
    five={i:r for i,r in cases.items() if len(r[2])>1}
    four={i:r for i,r in cases.items() if len(r[2])==1}
    for g,ctrl in [(v,0) for v in (1,.5,.25,.125,0)]+[(10,11),(20,21),(.25,None),(.25,11),(10,0)]:
        print('target and zero keys',g,ctrl)
        V={i:r[2][g] for i,r in five.items()}
        print('any lag by view rows',sum(all(map(attainable,v)) for v in V.values()),
              'upper amplitude', sum(all(z[1] for z in v) for v in V.values()),
              'upper amplitude views',sum(z[1] for z in chain.from_iterable(V.values())),
              'changing anchors',sum(z[2]!=a[2] for i,v in V.items() for z,a in zip(v,five[i][2][1])))
        for ratio in (.25,0):
            w=[[bool(y and y[2]) for y in (lead(z,30,ratio) for z in v)] for v in V.values()]
            print('lag 4us ratio',ratio,'rows any views',sum(map(all,w)),sum(map(any,w)),sum(map(sum,w)))
        results=defaultdict(list)
        grids={}
        print("row maxima, D in half ticks, strict ratio boundary (-1 off), control counts")
        for D in range(613):  # absolute differences in half ticks
            def response(v):
                q=lead(v,D)
                return q[1] if q and q[3] else -1
            def reward(v):
                q=lead(v,D)
                return q[1] if q and q[2] and q[3] else -1
            unbound=sum(all(bool(l and l[2]) for l in (lead(z,D) for z in v)) for v in V.values())
            results['all correct'].append((unbound,D))
            scores={i:min(reward(v) for v in r) for i,r in V.items() if five[i][1]}
            other=[a for i,a in scores.items() if not five[i][0]]
            direct=[response(r[2][1][0]) for r in four.values()]
            clean=[response(r[2][1][0]) for r in four.values() if r[2][1][0][2]]
            removed={i:max(response(z) for b in ([ctrl] if ctrl is not None else [0,11,21]) for z in w[2][b]) for i,w in five.items()}
            out=[v for i,v in removed.items() if not five[i][0]]
            def rec(k,targets,*controls):
                if controls:
                    if k not in grids:
                        grids[k]=np.zeros(tuple(len(c)+1 for c in controls),int)
                    tradeoff(grids[k],targets,controls)
                bound=max(map(cap,controls),default=-1)
                assert all(20*sum(t>float(repr(bound)) for t in c)<=len(c) for c in controls)
                results[k].append((sum(v>bound for v in targets), D, bound,
                                   *(sum(v>bound for v in c) for c in controls)))
            rec('H all',scores.values())
            rec('H all p0',scores.values(),list(removed.values()))
            rec('H outside',other)
            rec('H outside direct',other,direct)
            rec('H outside clean',other,clean)
            rec('H outside direct p0',other,direct,out)
            rec('H outside clean p0',other,clean,out)
        for name,rows in results.items():
            print(name,max(rows,key=lambda x:x[0]),'at 4us',rows[30],'limit',rows[-1])
        for name,z in grids.items():
            print("frontier",name,frontier(z))
            assert z[tuple((n-1)//20 for n in z.shape)]==max(v[0] for v in results[name])
        sys.stdout.flush()



def ranges(cases,rows):
    for g0,g in ((0,.25),(11,10),(21,20)):
        c=Counter()
        for i,(role,H,out) in cases.items():
            if len(out)==1: continue
            for j,(baseline,v,z) in enumerate(zip(out[1],out[g],out[g0]),1):
                y=60000+round(times(rows[i])[j]*FS)
                c['anchor change']+=z[2]!=baseline[2]
                top=lead(z,30,.25)
                c['quarter correct']+=bool((q:=lead(v,30,.25)) and q[2])
                if top is None:continue
                c['any']+=1
                if not top[3]:continue
                c['H']+=1
                delta=top[-1]-y
                c['after' if delta>0 else 'before']+=1
                for ms in (5,10,20):
                    c[ms]+=abs(delta)<=ms*120
                same=next((x for x in baseline[0] if x[0]<=30 and x[1]>=.25 and abs(x[-1]-y)>600),None)
                if same and same[3] and abs(same[-1]-top[-1])<=2:
                    c['matched']+=1
                    c['beyond']+=abs(delta)>600
        print("Zero and quarter",g0,g,c)


def offsets(rows,clips,four,groups):
    peaks=[]
    ref=set()
    initial={}
    for distance,guard in [(360,360),(360,1200),(120,360),(600,360)]:
        print("distance/guard",distance,guard)
        groups0=set()
        c=Counter()
        matching=set()
        for i in four:
            r=rows[i]
            rel=times(r)
            nominal=[60000+round(t*FS) for t in rel]
            origin=Q(r['start_text'])-Q(1,2)
            rivals=sorted(((Q(v['start_text'])+t-origin)*FS,j,k) for j,v in rows.items()
                          if i!=j and abs(v['start']-r['start'])<150 for k,t in enumerate(times(v)))
            comp=competitors(rows,i)
            fit=scan(clips[i],False,distance)
            d=score(fit,comp,guard,nominal)
            state=repaired(d,rel,fit)
            c.update({k:v for k,v in state.items() if k!='ratio'})
            c['extras']+=len(d['lag'])
            lead=d['lag'][0] if d['lag'] else None
            if (distance,guard)==(360,360):
                initial[i]=lead
            if lead!=initial[i]:
                c['lead changes']+=1
                c['H changes']+=int((lead is not None and insert(rel,lead))!=(initial[i] is not None and insert(rel,initial[i])))
            if not d['lag']:
                continue
            group=next(k for k,g in enumerate(groups) if i in g)
            for p in d['lag']:
                if not insert(rel,p):
                    continue
                groups0.add(group)
                u,j,k=min(rivals,key=lambda z:(abs(z[0]-p),z[1],z[2]))
                assert min(abs(p-w) for w in comp)==abs(u-p)
                q=min((v for v in fit if abs(v-u)<=240),key=lambda v:(-fit[v][0],v),default=None)
                tick=fit[p][1]
                def us(t):return round(t*10**6/FS/32,3)
                offset=float((p-u)/120)
                c['H peaks']+=1
                print('extra',i,p,'top',p==lead,'other',j,k+1,rows[j]['role'],
                      'ms',round(offset,5),None if q is None else round((p-q)/120,5),
                      'delay us',us(tick),us(d['delay']),None if q is None else (fit[q][2],us(fit[q][1]) if fit[q][1] is not None else None))
                if (distance,guard)==(360,360):
                    assert q is not None and fit[q][2]=='ok'
                    peaks.append((group,i,j,k+1,(p-u)/120,p-q))
                    ref.add((i,p))
                for row,w in ref:
                    if row==i and abs(w-p)<=2:
                        matching.add((row,w))
        print("summary",len(groups0),len(matching),dict(c))
    return peaks



def baseline(rows,clips,five,parts):
    for raw,guard in [(False,360),(False,1200),(True,360)]:
        print("Raw",raw,"guard",guard,flush=True)
        items=[]
        for i in five:
            row=rows[i]
            rel=times(row)
            frames=[60000+round(t*FS) for t in rel]
            fit=scan(clips[i],raw)
            comp=competitors(rows,i)
            records=[]
            for j in (1,2,3):
                rec=score(fit,comp,guard,frames[:j]+frames[j+1:],frames[j])
                rec['truth']=frames[j]
                records.append(rec)
            items.append((i,row['role'],a.shape(tuple(map(Q,row['gaps_text']))),records))
        stats(items,set())
        print('omit largest')
        stats(items,parts[0])


def side_test(cases,rows,clips):
    """Fixed detectors. Reuse earlier symmetric results and rerun both hybrids."""
    rows5={i:w for i,w in cases.items() if len(w[2])>1}
    rows4=[w[2][1][0] for w in cases.values() if len(w[2])==1]
    designs=[('other',False,14,.05281655809155157),
             ('all',True,14,.081257838918633),
             ('other original',False,30,np.nextafter(.25,0.)),
             ('all original',True,30,np.nextafter(.25,0.))]

    def value(v,D,need_hit=False):
        q=lead(v,D)
        return q[1] if q and q[3] and (q[2] or not need_hit) else -1

    edits=Counter()
    for i,(_,_,versions) in rows5.items():
        rel=times(rows[i])
        marks=[60000+round(t*FS) for t in rel]
        comp=competitors(rows,i)
        versions['after']=[]
        versions['before']=[]
        for j,y in enumerate(marks[1:4],1):
            kept=marks[:j]+marks[j+1:]
            r=rel[:j]+rel[j+1:]
            short=attenuate(clips[i],y,0)
            long=attenuate(clips[i],y,0,1200,1800)
            for name,left,right in [('after',short,long),('before',long,short)]:
                fit=scan(np.concatenate([left[:y],right[y:]]),False)
                d=score(fit,comp,360,kept,y,floor=0)
                peaks=[]
                for p in d['base']:
                    amp,tick,_=fit[p]
                    peaks.append((int(2*abs(tick-d['delay'])),float(amp/d['level']),
                                  abs(p-y)<=240,insert(r,p),p))
                versions[name].append((peaks,None,d.get('anchors')))
                for key in (0,11):
                    edits[name,key]+=d.get('anchors')!=versions[key][j-1][2]
    print('Hybrid anchor changes',edits)
    for name,pool,D,b in designs:
        tests={i:h for i,(f,h,w) in rows5.items() if pool or not f}
        direct=[value(v,D) for v in rows4]
        wide=[max(value(z,D) for z in rows5[i][2][11]) for i in tests]
        local=max(cap(wide),-1 if pool else cap(direct))
        for boundary in dict.fromkeys([b,local] if D==14 else [b]):
            hits=sum(h and all(value(v,D,True)>boundary for v in rows5[i][2][.25])
                     for i,h in tests.items())
            controls=None if pool else sum(s>boundary for s in direct)
            print('Detector',name,'boundary',float(boundary),'N',len(tests),
                  'target hits',hits,'observed four exposures',controls)
            masks={k:{i for i in tests if any(value(v,D)>boundary for v in rows5[i][2][k])}
                   for k in (0,'after','before',11)}
            for k,selected in masks.items():
                print('mask',k,'exposed',len(selected),'gains and losses vs short and long',
                      [(len(selected-masks[u]),len(masks[u]-selected)) for u in (0,11)])


def main(root):
    rows,clips,text=a.load(root)
    five=a.roster(root,rows,clips,text)
    four=[i for i in clips if len(rows[i]['gaps_text'])==3 and rows[i]['end'] is not None and
          min(map(Q,rows[i]['gaps_text']))>=Q(1,100)]
    print("Other fours and role",len(four),Counter(rows[i]['role'] for i in four))
    assert len(five)==102 and len(four)==46
    shortest=min(round(t*FS)-round(u*FS) for i in five
                 for u,t in zip(times(rows[i]), times(rows[i])[1:]))
    print("Shortest gap in frames",shortest)
    assert shortest>1200+240
    parts=a.clusters(rows,clips)
    print("First largest group",sorted(parts[0]))
    print("Tag rows and competitor times",len(rows),sum(len(times(r)) for r in rows.values()))
    other={i for i in five if not rows[i]["role"] and a.shape(tuple(map(Q,rows[i]["gaps_text"])))}
    recs=sorted({rows[i]["chunk"] for i in other})
    print("Nonfocal H and observed fours in each H excerpt",
          [(sum(rows[i]["chunk"]==s for i in other),sum(rows[i]["chunk"]==s for i in four))
           for s in recs])
    print("Groups with both",sum(bool(g&set(four) and g&other) for g in parts))
    baseline(rows,clips,five,parts)
    cases=gather(rows,clips,five,four,parts)
    ranges(cases,rows)
    sweep(cases)
    offsets(rows,clips,four,parts)
    side_test(cases,rows,clips)


if __name__=='__main__':
    synthetic()
    verify_g()
    test_tradeoff()
    if len(sys.argv)>1:
        main(Path(sys.argv[1]))
