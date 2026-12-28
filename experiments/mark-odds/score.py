"""Chronological conditional mark evidence and challenges chosen in the plan."""
from math import exp,fsum,log
from pathlib import Path
import runpy
import sys

api=runpy.run_path(str(Path(__file__).with_name('replay.py')))
ORDER,step,detail,train,D=(api[k] for k in ('ORDER','step','detail','train','D'))


def metrics(rows):
    total=peak=0.
    peak_at=0
    for i,(m,p) in enumerate(rows,1):
        total+=step(m.y,p)
        if total>peak:
            peak,peak_at=total,i
    return (len(rows),sum(m.y for m,p in rows),fsum(p for m,p in rows),
            total,peak,peak_at,exp(total),exp(peak),
            fsum(step(m.y,p,True) for m,p in rows))


def show(name,pairs,**kwargs):
    out=[]
    for cue in (1,0):
        entries,zero=detail([x for x in pairs if x[0].join==cue],**kwargs)
        n,y,p,s,h,j,e,u,r=metrics(entries)
        print(name,cue,n,y,f'{p:.6f}',f'{s:.6f}',f'{h:.6f}',j,f'{e:.7g}',
              f'{u:.7g}',f'{r:.6f}',*zero)
        out.append(s)
    return out


def limit(rows):
    # p shrinks monotonically as K increases. Reuse the original ratio.
    def reaches(k):
        return fsum(step(m.y,p/(p+k*(1-p))) for m,p in rows)>=log(20)
    if not reaches(1):
        return 'none'
    if reaches(1024):
        return '>=1024'
    a,b=1.,1024.
    for _ in range(44):
        mid=(a+b)/2
        if reaches(mid):
            a=mid
        else:
            b=mid
    return f'{a:.8f}'


def run(folder,script):
    parent,days=api['dates'](folder,script)
    print('roster tag valid W screened anchors censored duplicate unique ties')
    for tag in ORDER:
        print('roster',tag,*days[tag][-1])
    print('panel join n C sum_p log_end log_peak step_peak end peak log_reverse',
          'no_activity W_zero C_zero impossible')
    pairs=train(parent,days)
    scores=show('primary',pairs)
    daily=[show(tag,[v for v in pairs if v[0].tag==tag]) for tag in ORDER[3:]]
    for arm in (0,1):
        assert abs(sum(r[arm] for r in daily)-scores[arm])<1e-8
    wins=sum(r[0]>0 for r in daily)
    for year,tags in [('2015',ORDER[3:10]),('2016',ORDER[10:])]:
        show(year,[v for v in pairs if v[0].tag in tags])
    for k in (1.25,1.5,2):
        show('odds'+str(k),pairs,K=k)
    for s in (.02,.05,.1):
        show('subtract'+str(s),pairs,slack=s)
    for f in (0,.001,.1):
        show('floor'+str(f),pairs,add=f)
    for width in ('.010','.125'):
        show('timing'+width,pairs,radius=D(width))
    for filter_name in ('three','clean'):
        show(filter_name,pairs,screen=filter_name)
    for tag in ORDER[3:]:
        show('remove'+tag,train(parent,days,omit=tag))
    show('only2014',train(parent,days,fixed=True))
    for cue in (1,0):
        rows,_=detail([v for v in pairs if v[0].join==cue])
        print('largest_K',cue,limit(rows))
    print('positive joined dates',wins)
    print('prediction',scores[0]>log(20) and scores[1]<log(20) and wins>=6)


if __name__=='__main__':
    run(*sys.argv[1:])
