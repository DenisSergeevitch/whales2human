"""Post-score challenges to the primary conditional separation."""
from math import fsum
from pathlib import Path
import runpy
import sys

main=runpy.run_path(str(Path(__file__).with_name('compare.py')))
geo=main['geo']


class Smooth:
    def __init__(self,clock,k):
        self.base=clock
        self.k=k
        self.newcomer=clock.newcomer

    def curve(self,*args):
        v=self.base.curve(*args)[:120]
        return [(1-self.k)*x+self.k*(v[max(0,j-1)]+v[min(119,j+1)])/2
                for j,x in enumerate(v)]+[0.]


def rebuild(study,weight,offset):
    result=[]
    for k in study.cases:
        lo,hi,y,top=main['counts'](k,.25,False)
        rates=main['variable_rates'](k,Smooth(study.clocks(k.date),weight),lo,hi)
        seq=[(z,(w+offset,c+offset)) for z,(w,c) in rates]
        W,C=[fsum(dt*r[j] for dt,r in seq) for j in (0,1)]
        assert max(W,C)>0
        sets={'shared':geo['region'](W,C),'variable':geo['varying']([r for _,r in seq])}
        result.append((k.cue,k.date,y,top,sets,int(W==0),int(C==0)))
    return result


def relax(group,law):
    polys=[r[4][law] for r in group]
    lo,hi=[[sum(r[j][i] for r in group) for i in (0,1)] for j in (2,3)]
    score=geo['separation'](polys,lo,hi)
    if score[0]<1e-7:
        return 0,0
    normal=score[5:7]
    free=[(0,1),(1,0),(1,1)]
    def bound(p):
        return min(geo['dot'](normal,x) for x in p)
    gains=[bound(p)-bound(free) for p in polys]
    order=sorted(range(len(group)),key=lambda i:-gains[i])
    total=0.
    low=0
    while total<score[0]-1e-7:
        total+=gains[order[low]]
        low+=1
    for j,i in enumerate(order,1):
        polys[i]=free
        if j>=low and geo['separation'](polys,lo,hi)[0]<1e-7:
            return low,j
    raise AssertionError('fully relaxed box')


def brief(name,rows):
    for cue in (1,0):
        group=[r for r in rows if r[0]==cue]
        for law in ['shared','variable']:
            v=main['values'](group,law)
            print(name,cue,law,len(group),sum(r[5] for r in group),
                  sum(r[5]*r[2][0] for r in group),sum(r[6] for r in group),
                  *(f'{x:.7f}' for x in v[4:6]),flush=True)


def run(folder,reader):
    api,study=main['inputs'](folder,reader)
    old=main['roster'](api,study,multi=True)
    rows=rebuild(study,0,0)
    for law in ['shared','variable']:
        for cue in (1,0):
            a,b=(main['values']([r for r in rr if r[0]==cue],law) for rr in [rows,old])
            assert max(abs(x-y) for x,y in zip(a[:10],b[:10]))<1e-7
            print('exception_bounds',cue,law,*relax([r for r in rows if r[0]==cue],law))
    print('test join law n zero_W observed_W_on_zero zero_C raw edge')
    brief('primary',rows)
    brief('positive',[r for r in rows if not (r[5] or r[6])])
    for a in (.25,.5,1):
        brief('mix'+str(a),rebuild(study,a,0))
    for b in (.001,.01,.1,1):
        brief('add'+str(b),rebuild(study,0,b))


if __name__=='__main__':
    run(*sys.argv[1:])
