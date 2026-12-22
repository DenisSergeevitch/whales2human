"""Interleaved openings. See two-offsets-plan.md. Python 3.11+, standard library."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from statistics import median, mean
from typing import NamedTuple
import sys


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PANELS = ['106a 114b 119a 061b 078a 085a 090a'.split(),
          '091a 097a 100a 103a 115b 133a 134a'.split()]
REPLACE = dict(zip("106a 119a 078a 090a 091a 100a".split(),
                   "106b 119b 078c 090b 091b 100b".split(), strict=True))
# Exact decimal milliseconds. Fail rather than rounding a new input.
U = 10**19


def ms(s):
    v = Q(s)*1000*U
    assert v.denominator == 1
    return int(v)


def read(path, digest):
    if path.is_symlink() or path.stat().st_size>16_000_000:
        raise ValueError("Check file")
    data = path.read_bytes()
    if sha256(data).hexdigest()!=digest:
        raise ValueError("Check release")
    return DictReader(data.decode().splitlines())


class Row(NamedTuple):
    line: int
    rec: str
    focal: str
    marks: tuple

    def gap(self, i):
        if len(self.marks)<=i:
            return None
        return self.marks[i]-self.marks[i-1]


def inputs(root):
    recs=defaultdict(set)
    for r in read(root/'S01/sperm-whale-dialogues.csv', S01):
        recs[r['REC'][:6],ms(r['TsTo'])].add(r['REC'])
    restored=Counter()
    tags=defaultdict(list)
    for i,r in enumerate(read(root/'S19A/retagged.csv', S19A),2):
        tag,rec=r['Tag'],r['REC']
        t=ms(r['TsTo'])
        if rec=='sw061b00':
            rec,=recs[tag,t]
            restored[rec]+=1
        marks=[t]
        for j in range(1,min(40,int(r['nClicks']))):
            v=r[f'ICI{j}']
            if not v or Q(v)<=0:
                break
            marks.append(marks[-1]+ms(v))
        tags[tag[2:]].append(Row(i,rec,r['Focal'],tuple(marks)))
    assert sorted(restored.values())==[40,74,724]
    return tags


class Case(NamedTuple):
    day: str
    a: int
    b: int
    x: int
    y: int
    opening: int
    third: int | None
    history: Q
    typical: Q | None
    previous: int
    after: bool

    @property
    def d(self):
        return self.x-self.y


def ok(gap):
    return gap is not None and 10*U<=gap<=600*U


def past(rows,start):
    available = sorted((v.marks[0],v.line,v.gap(2)-v.gap(1),v.gap(1)) for v in rows
                       if v.focal=='1.0' and ok(v.gap(1)) and ok(v.gap(2))
                       and start-60000*U<=v.marks[0]<start and v.marks[2]<start)
    return (median([Q(x[2]) for x in available[-3:]]) if available else Q(0),
            median([Q(x[3]) for x in available[-3:]]) if available else None,
            min(3,len(available)))


def ordered(rows):
    marks=sorted((t,r.line,k) for r in rows for k,t in enumerate(r.marks,1))
    return marks, [x[0] for x in marks]


def roster(tag,rows,screen):
    reasons=Counter()
    by_id={r.line:r for r in rows}
    local=defaultdict(list)
    for r in rows:
        local[r.rec].append(r)
    index={k:ordered(v) for k,v in local.items()}
    full,clock=ordered(rows)
    cases=[]
    for b in rows:
        if b.focal!='1.0':
            continue
        if not ok(b.gap(1)):
            reasons['opening']+=1
            continue
        first,second=b.marks[:2]
        marks,t=index[b.rec]
        start=first-500*U
        lo,hi=bisect_left(t,start),bisect_right(t,second)
        other=[p for p in marks[lo:hi] if p[1]!=b.line]
        if len(other)!=2:
            reasons['count']+=1
            continue
        (u,i,k),(v,j,l)=other
        a=by_id[i]
        if i!=j or a.focal!='0.0' or (k,l)!=(1,2):
            reasons['rank']+=1
            continue
        if not ok(a.gap(1)):
            reasons['A']+=1
            continue
        x,y=first-u,second-v
        assert x-y==a.gap(1)-b.gap(1)
        x0,y0=(25,20) if screen=='loose' else (32,82)
        if x<x0*U or v-first<25*U or y<y0*U:
            reasons['offset']+=1
            continue
        if screen=='tag' and any(by_id[line].rec!=b.rec for _,line,_ in
                                 full[bisect_left(clock,start):bisect_right(clock,second)]):
            reasons['extra']+=1
            continue
        history,typical,n=past(local[b.rec],first)
        after=any(line!=b.line for _,line,_ in marks[hi:bisect_right(t,second+10*U)])
        cases.append(Case(tag,i,b.line,x,y,b.gap(1),b.gap(2),history,typical,n,after))
        reasons['kept']+=1
    assert sum(reasons.values())==sum(r.focal=='1.0' for r in rows)
    return cases,reasons


def physical(z,r=15,p=5):
    m=Q(1000*r,1385)
    def low(t):
        return Q(t*10000,U*10001)-2*p
    return (low(z.x)-2*m,low(z.opening-z.y)-m,low(z.y)-2*m)


def certain(g):
    return g[0]>0 and g[1]>0 and g[2]>=50


def clip(v,limit):
    return min(limit,max(-limit,v))


def errors(z):
    target = min(z.third if z.third is not None else 600*U,600*U)
    delta=Q(z.d,4)
    c=clip(delta,10*U)
    step=Q(min(z.x,150*U)-min(z.y,150*U),4)
    choices=[0,c,-c,delta,step,z.history,z.history+c]
    return [Q(abs(min(600*U,max(0,z.opening+v))-target),U) for v in choices]


def by_day(cases):
    groups=defaultdict(list)
    for z in cases:
        groups[z.day].append(z)
    return groups


def average(rows):
    return tuple(map(mean,zip(*rows)))


def losses(cases):
    return average([errors(z) for z in cases])


def benefits(v):
    return v[0]-v[1],v[3]-v[1],v[4]-v[1],v[5]-v[6]


def show(xs):
    return ' '.join(f'{float(v):.5f}' for v in xs)


def ranges(vectors):
    return ' '.join(f'{float(min(v)):.5f}..{float(max(v)):.5f}' for v in zip(*vectors))


def forecast(cases,details):
    if not cases:
        print("No forecasts")
        return
    groups=by_day(cases)
    values=[losses(rows) for rows in groups.values()]
    print("Forecast N, days",len(cases),len(groups),"equal dates",show(average(values)),
          "advantages",show(benefits(average(values))))
    print("Pooled", show(losses(cases)),"wins ties losses",
          Counter((e[0]>e[1])-(e[0]<e[1]) for e in map(errors,cases)))
    print("missing or capped",sum(z.third is None for z in cases),
          sum(z.third is not None and z.third>=600*U for z in cases),
          "prior",Counter(z.previous for z in cases),
          "competitor after",sum(z.after for z in cases),
          "A uses",Counter(Counter(z.a for z in cases).values()))
    if details:
        for day,rows in groups.items():
            print("Day",day,len(rows),show(losses(rows)),show(benefits(losses(rows))))
        for r,p in [(15,5),(10,5),(20,5),(15,1),(15,10)]:
            v=[physical(z,r,p) for z in cases]
            print("Margins",r,p,sum(map(certain,v)),show(map(min,zip(*v))))
        assert all(certain(physical(z)) for z in cases)
    observed=[z for z in cases if z.third is not None and z.third<600*U]
    if observed:
        print("Observed",len(observed),show(average([losses(v) for v in by_day(observed).values()])))
    for omit in (list(groups),cases):
        if len(omit)<2:
            continue
        drop=[]
        for item in omit:
            keep=[z for z in cases if item not in (z.day,z)]
            drop.append(benefits(average([losses(rows) for rows in by_day(keep).values()])))
        print("Omit","case" if omit is cases else "date",ranges(drop))


def sensitivity(cases):
    def previous(z):
        target=min(z.third or 600*U,600*U)
        change=clip(Q((z.typical or z.opening)-z.opening,4),10*U)
        return Q(abs(min(600*U,max(0,z.opening+change))-target),U)

    print("Past pace",show([mean(mean(map(previous,g)) for g in by_day(cases).values())]))
    good=[z for z in cases if z.third is not None and 5*U<z.third<595*U]
    if not good:
        return
    savings=[]
    for step in (-5,0,5):
        h=step*U
        moved=[z._replace(opening=z.opening+h,y=z.y+h,third=z.third-h) for z in good]
        v=average([losses(rows) for rows in by_day(moved).values()])
        savings.append([e[0]-e[1] for e in map(errors,moved)])
        print("B2",len(good),step,show([*v[:2],v[0]-v[1]]))
    n=Counter(z.day for z in good)
    print("Free shifts",show(sum(op(v)/n[z.day] for z,v in zip(good,zip(*savings)))/len(n)
                            for op in (min,max)))


# Coordinates in units of 1/U ms. Edge costs in units of 1/(4U) ms.
def graph(rows,mode='separate',saturation=10,slope=1):
    same=mode=='common'
    xs={z.x for z in rows}
    ys={z.y for z in rows}
    sets=[xs|ys] if same else [xs,ys]
    levels=[sorted(s) for s in sets]
    index={(i,x):j for j,(i,x) in enumerate((i,x) for i,s in enumerate(levels) for x in s)}
    fixed=[]
    if mode!='free':
        for i,s in enumerate(levels):
            for x,y in zip(s,s[1:]):
                u,v=index[i,x],index[i,y]
                fixed.extend([(u,v,(y-x)*slope),(v,u,0)])
    hits=[]
    for z in rows:
        c=z.d if saturation is None else clip(z.d,saturation*4*U)
        hits.append((index[0,z.x],index[0 if same else 1,z.y],c))
    return len(index),fixed,hits


def distances(n,edges):
    """Distances from an implicit zero source, or one negative cycle."""
    value=[0]*n
    parent=[None]*n
    for _ in range(n):
        changed=None
        for i,(u,v,c) in enumerate(edges):
            if value[u]+c<value[v]:
                value[v]=value[u]+c
                parent[v]=i
                changed=v
        if changed is None:
            assert all(value[v]-value[u]<=c for u,v,c in edges)
            return value,[]
    v=changed
    for _ in range(n):
        v=edges[parent[v]][0]
    start=v
    cycle=[]
    while True:
        j=parent[v]
        cycle.append(j)
        v=edges[j][0]
        if v==start:
            break
    assert sum(edges[j][2] for j in cycle)<0
    return None,cycle


def worst(net,limit=10):
    """Return exact bracketing endpoints in thousandths of a millisecond."""
    n,fixed,hits=net
    def trial(e):
        tol=e*4*U//1000
        edges=fixed.copy()
        for u,v,c in hits:
            edges.extend([(v,u,c+tol),(u,v,tol-c)])
        value,bad=distances(n,edges)
        if bad:
            # Compact witness in terms of observation edges and their signs.
            ids=[j-len(fixed) for j in bad if j>=len(fixed)]
            assert ids
            return [(1 if j%2==0 else -1)*(1+j//2) for j in ids]
        assert all(abs(value[u]-value[v]-c)<=tol for u,v,c in hits)
        return []
    bad=trial(0)
    if not bad:
        return 0,0,[]
    a,b=0,limit*1000
    assert not trial(b)
    while b-a>1:
        m=(a+b)//2
        witness=trial(m)
        if witness:
            a,bad=m,witness
        else:
            b=m
    assert bool(trial(1000))==(a>=1000)
    return a,b,bad


def closest(net,rows,wt=None):
    """Exact minimum weighted mean absolute discrepancy by circulation."""
    from math import lcm
    n,fixed,hits=net
    count=Counter(z.day for z in rows)
    per=lcm(*count.values())
    weights=[per//count[z.day] for z in rows]
    total=per*len(count)
    if wt is not None:
        assert sum(wt)==1 and min(wt)>=0
        total=lcm(*(w.denominator for w in wt))
        weights=[int(w*total) for w in wt]
    assert total==sum(weights)>0
    # Edges are independent, even when endpoints coincide.
    arcs=[(u,v,c,2*total+1) for u,v,c in fixed]
    for (u,v,c),w in zip(hits,weights,strict=True):
        arcs.extend([(v,u,c,w),(u,v,-c,w)])
    flow=[0]*len(arcs)
    while True:
        available=[]
        directions=[]
        for i,(u,v,c,cap) in enumerate(arcs):
            if flow[i]<cap:
                available.append((u,v,c))
                directions.append((i,1,cap-flow[i]))
            if flow[i]>0:
                available.append((v,u,-c))
                directions.append((i,-1,flow[i]))
        p,bad=distances(n,available)
        if not bad:
            break
        delta=min(directions[j][-1] for j in bad)
        assert delta>0
        for j in bad:
            i,sign,_=directions[j]
            flow[i]+=sign*delta
    balance=[0]*n
    dual=0
    for amount,(u,v,c,cap) in zip(flow,arcs):
        assert 0<=amount<=cap
        balance[v]+=amount
        balance[u]-=amount
        dual-=amount*c
    assert not any(balance) and all(p[v]-p[u]<=c for u,v,c in fixed)
    primal=sum(w*abs(p[u]-p[v]-c) for (u,v,c),w in zip(hits,weights))
    assert primal==dual
    return Q(primal,total*4*U),p


def check(rows,key,details=False):
    if not rows:
        return
    print('Design',key,len(rows),flush=True)
    for mode in ('separate','common','free'):
        assert worst(graph(rows,mode,None))[1]==0
        def bound(limit,slope):
            net=graph(rows,mode,limit,slope)
            a,b,ids=worst(net,limit)
            cycle=[('+' if j>0 else '-')+str(rows[abs(j)-1].b) for j in ids]
            return f'{a}..{b}',','.join(cycle) or 'exact'
        for cap,speed in [(10,1),(5,1),(20,1),(10,4)] if details else [(10,1)]:
            if speed==4 and mode=='free':
                continue
            interval,cycle=bound(cap,speed)
            v=''
            if cap==10:
                value,_=closest(graph(rows,mode,cap,speed),rows)
                v=f'{float(value):.8f}'
            print("Fit",key,mode,cap,speed,interval,cycle,v)


def synthetic():
    def case(x,y,i):
        return Case("day",0,i,x*U,y*U,200*U,150*U,Q(0),None,0,False)
    triangle=[case(180,140,1),case(140,100,2),case(180,100,3)]
    rectangle=[case(x,y,j) for j,(x,y) in enumerate([(140,100),(140,140),
                                                       (180,100),(180,140)],1)]
    for rows,mode,expected in [(triangle,'common',Q(10,3)),(rectangle,'free',Q(5,2)),
                               (rectangle,'separate',Q(5,2))]:
        for sample in [rows,rows+rows,list(reversed(rows))]:
            net=graph(sample,mode)
            a,b,_=worst(net)
            assert a<expected*1000<=b and b-a==1
            assert closest(net,sample)[0]==expected
            assert worst(graph(sample,mode,None))[1]==0
    assert certain(physical(case(32,82,1)))
    print("Hand controls passed")


def family(rows,key,each=False):
    """Mixture over the knots of a concave positive branch."""
    limits=sorted({0,*[abs(z.d) for z in rows]})
    for mode in ('separate','common'):
        n,fixed,points=graph(rows,mode,None)
        for equal in ([False,True] if each else [False]):
            weight_rows=[z._replace(day='all') for z in rows] if equal else rows
            best=[]
            for lim in limits:
                hits=[(u,v,clip(d,lim)) for u,v,d in points]
                e,_=closest((n,fixed,hits),weight_rows)
                best.append((e,lim))
            value,cut=max(best)
            print("Family",key,mode,"case" if equal else "date",len(limits),
                  float(Q(cut,4*U)),value,float(value),flush=True)


def move(z,h):
    r=z.third-h
    p=z.opening+h
    c=clip(Q(z.d-h,4),10*U)
    part=min(600*U,max(0,p+c))
    repeat=min(600*U,max(0,p))
    return Q(abs(repeat-r)-abs(part-r),U)


def changes(z):
    end=5*U
    knots={-end,end,0}
    knots.update((z.d-40*U,z.d+40*U))
    # Three untruncated formulae for the capped-pull forecast.
    for slope,base in [(1,z.opening-10*U),(1,z.opening+10*U),
                       (Q(3,4),z.opening+Q(z.d,4)),(1,z.opening)]:
        knots.add(Q(z.third-base,1+slope))
        for wall in (0,600*U):
            knots.add(Q(wall-base,slope))
    return {v for v in knots if -end<=v<=end}


def timing(rows):
    a=[z for z in rows if z.third is not None and 5*U<z.third<595*U]
    if not a:
        return
    n=Counter(z.day for z in a)
    def weighted(values):
        return sum(v/n[z.day] for v,z in zip(values,a,strict=True))/len(n)
    v=[{h:move(z,h) for h in changes(z)} for z in a]
    both=[weighted([move(z,h) for z in a]) for h in set().union(*v)]
    print("B2 continuous common and individual",len(a),
          show([min(both),max(both),*(weighted([op(d.values()) for d in v]) for op in (min,max))]))
    # B2 is a picked arrival. Shift by up to 5 ms in true elapsed time.
    # B1 and A2 retain their respective independent 5 ms errors.
    print("Order retained",sum(certain(physical(z)) for z in a))
    err=20+Q(45000,1385)+Q(1200,9999)
    print("Heard gap error ms",float(err),"sign, saturated sign",
          sum(abs(z.d)>U*err for z in rows),sum(abs(z.d)>=(40+err)*U for z in rows))


def simultaneous(net,rows):
    """Minimize the larger of the two panel losses. Return a sharp bracket."""
    n,fixed,hits=net
    counts=Counter(z.day for z in rows)
    panel=[int(z.day in PANELS[1]) for z in rows]
    days=[len({z.day for z,k in zip(rows,panel) if k==v}) for v in range(2)]
    base=[Q(1,days[v]*counts[z.day]) for z,v in zip(rows,panel)]
    def pair(values):
        assert all(values[v]-values[u]<=cost for u,v,cost in fixed)
        totals=[Q(0),Q(0)]
        for w,k,(u,v,c) in zip(base,panel,hits):
            totals[k]+=w*abs(values[u]-values[v]-c)/(4*U)
        return totals
    def solve(p):
        weights=[w*(p if k==0 else 1-p) for w,k in zip(base,panel)]
        opt,q=closest(net,rows,weights)
        left,right=pair(q)
        assert p*left+(1-p)*right==opt
        return right,left-right,q
    inc=solve(Q(0))
    if inc[1]<=0:
        return inc[0],Q(0)
    dec=solve(Q(1))
    if dec[1]>=0:
        return dec[0]+dec[1],Q(1)
    while True:
        p=(dec[0]-inc[0])/(inc[1]-dec[1])
        assert 0<p<1
        fit=solve(p)
        lower=fit[0]+p*fit[1]
        upper=inc[0]+p*inc[1]
        assert lower<=upper
        if lower==upper:
            lam=-dec[1]/(inc[1]-dec[1])
            q=[lam*x+(1-lam)*y for x,y in zip(inc[2],dec[2])]
            assert max(pair(q))==lower
            return lower,p
        if fit[1]==0:
            return lower,p
        if fit[1]>0:
            inc=fit
        else:
            dec=fit


def design(rows):
    # This quartet was selected from the observed 10 ms pooled witness.
    q=[z._replace(day='all') for z in rows if z.b in (3099,1755,2584,1420)]
    assert len(q)==4
    net=graph(q)
    print("Selected quartet",worst(net),float(closest(net,q)[0]))
    weights=dict(zip(sorted({z.day for z in rows},key=lambda d:sum(PANELS,[]).index(d)),
                     (6,46,18,13,0,0,12,7),strict=True))
    count=Counter(z.day for z in rows)
    wt=[Q(weights[z.day],102*count[z.day]) for z in rows]
    assert sum(wt)==1
    print("All dates lower",closest(graph(rows),rows,wt)[0])
    ordered=sorted({abs(z.d) for z in rows}|{0,40*U})
    for mode in ('separate','common'):
        n,fixed,points=graph(rows,mode,None)
        best=[]
        for lim in ordered:
            hits=[(u,v,clip(d,lim)) for u,v,d in points]
            e,p=simultaneous((n,fixed,hits),rows)
            if lim==40*U:
                print("Both at 10",mode,e,p,float(e),flush=True)
            best.append((e,lim,p))
        e,lim,p=max(best)
        print("Both maximum",mode,e,p,float(e),float(Q(lim,4*U)),flush=True)


def crossed():
    cases=[]
    for x in [90,230]:
        for y in [160,300]:
            assert 10<=360+x-y<=600 and 360-y>=25
            z=Case("day",0,len(cases)+1,x*U,y*U,360*U,None,Q(0),None,0,False)
            assert certain(physical(z))
            cases.append(z)
    for mode in ("free","separate"):
        assert closest(graph(cases,mode),cases)[0]==5
    # Positive sign on the diagonal, negative off, then reverse to make
    # the proposed alternating contrast positive. Shrink the contrast
    # by raising x and lowering y where the desired sign is positive.
    for delta in (2,10):
        perturbed=[]
        for z,sign in zip(cases,(-1,1,1,-1)):
            move=sign*delta*U
            r=z._replace(x=z.x+move,y=z.y-move)
            assert clip(r.d,40*U)==clip(z.d,40*U)
            perturbed.append(r)
        for mode in ("common","separate"):
            assert closest(graph(perturbed,mode),perturbed)[0]==5-Q(delta,2)
    print("Synthetic crossed design passed")


def extra(tags):
    for alt,screen in [(False,'strict'),(True,'strict'),(False,'loose'),(False,'tag')]:
        both=[]
        label=('alternate' if alt else 'primary')+'-'+screen
        original=label=='primary-strict'
        for panel in PANELS:
            sub=[]
            for tag in panel:
                if alt:
                    tag=REPLACE.get(tag,tag)
                sub+=roster(tag,tags[tag],screen)[0]
            if sub:
                family(sub,label+'-'+panel[0],original)
                if original:
                    timing(sub)
            both+=sub
        family(both,label+'-all',original)
        if original:
            design(both)
            for day in by_day(both):
                family([z for z in both if z.day!=day],'drop-'+day)


def main(root):
    tags=inputs(root)
    for alt,screen in [(False,'strict'),(True,'strict'),(False,'loose'),(False,'tag')]:
        detailed=not alt and screen=='strict'
        pooled=[]
        for panel in PANELS:
            sample=[]
            key=('alternate' if alt else 'primary')+'-'+screen+'-'+panel[0]
            print("Sample",key)
            for tag in panel:
                if alt:
                    tag=REPLACE.get(tag,tag)
                rows,counts=roster(tag,tags[tag],screen)
                print("Screen",tag,counts)
                sample.extend(rows)
            print("Cases",key,' '.join(f'{z.a}/{z.b}' for z in sample))
            forecast(sample,detailed)
            if sample:
                sensitivity(sample)
                check(sample,key,detailed)
            if detailed:
                for day,rows in by_day(sample).items():
                    check(rows,"date-"+day)
                    check([z for z in sample if z.day!=day],"omit-"+day)
            pooled+=sample
        group=('other-' if alt else 'both-')+screen
        check(pooled,group,detailed)
        if detailed:
            for day in by_day(pooled):
                check([z for z in pooled if z.day!=day],"both-omit-"+day)


    extra(tags)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    synthetic()
    crossed()
    if len(sys.argv)>1:
        main(Path(sys.argv[1]))
