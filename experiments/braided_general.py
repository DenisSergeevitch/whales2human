"""Does one timing convention work beyond the selected onsets? Units ms."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    p = Path(__file__).with_name('braided_retiming.py')
    pin = 'ab00fca7d043d205b66aa80980b2e88f59bf37bdfb0ab06d3451bacd4db033dd'
    if not __debug__ or p.is_symlink() or sha256(p.read_bytes()).hexdigest()!=pin:
        raise ValueError('Check reader')
    return SimpleNamespace(**runpy.run_path(str(p)))


r = reader()
lo, hi = r.BAND
KIND = ('same','mixed','different')


def recordings(root):
    tags = defaultdict(list)
    for t in r.load(root, r.S01, True):
        tags[t.tag].append(t)
    grouped = defaultdict(list)
    for a,b in combinations(sorted(tags),2):
        if tags[a][0].day==tags[b][0].day:
            for x,y in r.links(tags[a],tags[b],True):
                grouped[x.rec,y.rec].append((x,y))
    for calls in grouped.values():
        calls.sort(key=lambda t:t[0].times[0])
    assert len(grouped)==41 and sum(map(len,grouped.values()))==319
    return grouped,tags


def roster(grouped):
    labels = Counter()
    pairs = []
    for calls in grouped.values():
        selected = any(x.i==2720 for x,y in calls)
        for a,b in combinations(calls,2):
            x,u = a
            y,v = b
            dt = y.times[0]-x.times[0]
            if dt>10000 or (dt<=1500 and len(x.times)==len(y.times)
                            and all(abs(i-j)<2 for i,j in zip(x.gaps(),y.gaps()))):
                continue
            k = KIND[int(x.role!=y.role)+int(u.role!=v.role)]
            one = all((p.role=='1')!=(q.role=='1') for p,q in (a,b))
            dy = v.times[0]-u.times[0]-dt
            labels[k] += 1
            labels[k+'-rounded'] += round(10*abs(dy))>20
            labels['motion-rounded'] += round(10*abs(dy))-round(F(6,100)*dt)>20
            pairs.append((a,b,k,one,selected))
    print('original',dict(labels))
    assert tuple(labels[k] for k in KIND)==(344,20,162)
    assert tuple(labels[k+'-rounded'] for k in KIND)==(5,1,29)
    assert labels['motion-rounded']==1
    return pairs


def traces(calls,rule):
    # time on A is a + b*d. Lag B-A is c + e*d. d is the common advance.
    for x,y in calls:
        i,j = [int((rule=='non' and t.role!='1') or (rule=='wear' and t.role=='1'))
               for t in (x,y)]
        yield [(a,-i,v-a,i-j) for a,v in zip(x.times,y.times,strict=True)]


def positions(points,d):
    return [(a+b*d,c+e*d) for a,b,c,e in points]


def fit(points,rate=6,band=r.BAND):
    lo,hi = band
    # Partition at A-order crossings. Each signed lag bound is then affine.
    cuts = {lo,hi}
    for (a,b,_,_),(u,v,_,_) in combinations(points,2):
        if v!=b and lo<(a-u)/(v-b)<hi:
            cuts.add((a-u)/(v-b))
    windows = []
    for l,h in pairwise(sorted(cuts)):
        mid = (l+h)/2
        order = sorted(points,key=lambda p:p[0]+p[1]*mid)
        for (a,b,c,e),(u,v,w,z) in combinations(order,2):
            for sign in (-1,1):
                rhs = 2000+rate*(u-a)-sign*1000*(w-c)
                slope = sign*1000*(z-e)-rate*(v-b)
                if slope>0:
                    h = min(h,rhs/slope)
                elif slope<0:
                    l = max(l,rhs/slope)
                elif rhs<0:
                    return []
            if l>h:
                break
        if l<=h:
            if windows and windows[-1][1]==l:
                windows[-1] = windows[-1][0],h
            else:
                windows.append((l,h))
    return windows


def describe(w):
    return [(round(float(a),9),round(float(b),9)) for a,b in w]


def compare(pairs,rule):
    intervals = []
    cuts = {lo,hi}
    for a,b,k,one,selected in pairs:
        p = [t[0] for t in traces([a,b],rule)]
        for rate in (0,6):
            w = fit(p,rate)
            intervals.append((w,k,one,selected,rate))
            cuts.update(t for edge in w for t in edge)
    tests = sorted(cuts | {(a+b)/2 for a,b in pairwise(sorted(cuts))})
    for subset,condition in (('all',lambda one,s:True),('outside',lambda one,s:not s),
                             ('outside-single-credit',lambda one,s:one and not s)):
        for rate in (0,6):
            counts = []
            for k in KIND:
                wins = [w for w,key,one,s,v in intervals if key==k and v==rate and condition(one,s)]
                n = [sum(not any(l<=d<=h for l,h in w) for w in wins) for d in tests]
                counts.append((len(wins),min(n),max(n)))
            print(rule,subset,rate,KIND,'N,min,max',counts)


def all_marks(cases,rule,label):
    totals = Counter()
    for calls in cases:
        key = calls[0][0].day
        selected = any(x.i==2720 for x,y in calls)
        p = [t for row in traces(calls,rule) for t in row]
        before = r.error(positions(p,0))
        w = fit(p)
        if label=='overlap':
            e = [calls[i][k] for k in (0,1) for i in (0,1)]
            for d in (lo,hi):
                advanced = [t.advance((d*int((rule=='non' and t.role!='1') or
                            (rule=='wear' and t.role=='1')),)*len(t.times)) for t in e]
                assert r.overlaps(advanced)
            # If A times coincide inside the band that point cannot be used.
            assert all(b==v or not lo<=(a-u)/(v-b)<=hi
                       for (a,b,_,_),(u,v,_,_) in combinations(p,2))
        status = 'full' if w==[r.BAND] else 'partial' if w else 'none'
        totals[before<=1,status] += 1
        if before>1 or status!='full' or selected:
            errors = [round(float(r.error(positions(p,d))),9) for d in (0,lo,hi)]
            print(label,rule,key,calls[0][0].i,len(calls),len(p),errors,describe(w))
        if selected and label=='record':
            active = [t for row,(x,y) in zip(traces(calls,rule),calls) if x.i!=2716 for t in row]
            print('active',rule,len(active),describe(fit(active,0)),
                  [float(r.error(positions(active,d),0)) for d in (0,lo,hi)])
    print('total',label,rule,dict(totals))



def measured(grouped,tags,by):
    calls, = [c for c in grouped.values() if any(x.i==2720 for x,y in c)]
    mapped = {t.i:r.match(t,by) for xy in calls for t in xy}
    assert len(mapped)==30 and all(mapped.values())
    print('role discrepancies',sum(t.role!=mapped[t.i].role for xy in calls for t in xy))
    for strict in (True,False):
        for kind in ('median','individual'):
            changed = {}
            sub = []
            for x,y in calls:
                a,b = mapped[x.i],mapped[y.i]
                if a.center() is None or b.center() is None or (
                        strict and abs(a.center()-b.center())>F(1,10)):
                    continue
                t, = [k for k in (x,y) if k.role!='1']
                row = mapped[t.i]
                offsets = (row.center(),)*len(t.times) if kind=='median' else row.ipi
                if None in offsets:
                    continue
                changed[t.i] = t.advance(offsets)
                assert min(changed[t.i].gaps())>0
                sub.append(tuple(changed.get(k.i,k) for k in (x,y)))
            rematched = r.links(*[[changed.get(t.i,t) for t in tags[tag]]
                                 for tag in ('sw091a','sw091b')],True)
            survived = set(sub).intersection(rematched)
            unpaired = sorted(x.i for x,y in set(sub)-survived)
            print('measured',strict,kind,'supported',len(sub),'retained',len(survived),
                  'lost',unpaired,'retained witness',
                  {2720,2721}.issubset({x.i for x,y in survived}))
            for label,c in [('forced',sub),('retained',survived)]:
                p = [t for row in traces(c,'raw') for t in row]
                print(label,len(p),[round(float(r.error(positions(p,0),rate)),9) for rate in (0,6)])



def april(records,by):
    # Post hoc. Also fit one trajectory on the tabulated clock across all seven groups.
    day = [c for c in records if c[0][0].day=='2015-04-01']
    pooled = sorted([xy for c in day for xy in c],key=lambda xy:xy[0].times[0])
    assert len(day)==7 and len(pooled)==57
    linked = {(x.i,y.i) for x,y in r.links(by['sw091a'],by['sw091b'])}
    for c in day+[pooled]:
        p = [t for row in traces(c,'non') for t in row]
        errors = [float(r.error(positions(p,d))) for d in (0,F('1.14'),lo,hi)]
        print('April record',c[0][0].i,len(c),len(p),errors,'fit',describe(fit(p,6,(F(-8),F(8)))))
        if c[0][0].i==2716 and len(c)==15:
            cross = [(r.match(x,by),r.match(y,by)) for x,y in c]
            print('nonunique under S19A', [c[i][0].i for i,(x,y) in enumerate(cross)
                                           if (x.i,y.i) not in linked])
    earlier, = [c for c in day if c[0][0].i==2701]
    later, = [c for c in day if c[0][0].i==2716]
    print('gap between linked A marks, seconds',
          float((later[0][0].times[0]-earlier[-1][0].times[-1])/1000))


def smaller(records,overlaps):
    # Post hoc. Intersect the two April cases with equal corrections.
    # Work in [-8,8], check timing order throughout the surviving region.
    intervals = [(F(-8),F(8))]
    for calls in overlaps:
        if calls[0][0].day!='2015-04-01':
            continue
        p = [t for row in traces(calls,'non') for t in row]
        w = fit(p,6,(F(-8),F(8)))
        print('April equal',calls[0][0].i,describe(w))
        intervals = [(max(a,l),min(b,h)) for a,b in intervals for l,h in w if max(a,l)<=min(b,h)]
    (l,h), = intervals
    print('both April overlaps',describe(intervals))
    for label,groups in (('overlap',overlaps),('record',records)):
        fails = []
        partial = []
        for calls in groups:
            p = [t for row in traces(calls,'non') for t in row]
            w = fit(p,6,(l,h))
            if label=='overlap':
                for d in (l,h):
                    e = [calls[i][k] for k in (0,1) for i in (0,1)]
                    assert r.overlaps([t.advance((d*int(t.role!='1'),)*len(t.times)) for t in e])
                assert all(b==v or not l<=(a-u)/(v-b)<=h
                           for (a,b,_,_),(u,v,_,_) in combinations(p,2))
            if not w:
                fails.append(calls[0][0].i)
            elif w!=intervals:
                partial.append((calls[0][0].i,describe(w)))
        print('small equal',label,'failed',fails,'partial',partial)


def main(root):
    grouped,tags = recordings(root)
    pairs = roster(grouped)
    ev,by = r.events(list(r.load(root,r.S19)))
    measured(grouped,tags,by)
    interleaved = [[(x,u),(y,v)] for x,y,u,v in ev]
    april(grouped.values(),by)
    smaller(grouped.values(),interleaved)
    for rule in ('raw','non','wear'):
        compare(pairs,rule)
        all_marks(grouped.values(),rule,'record')
        all_marks(interleaved,rule,'overlap')


if __name__=='__main__':
    main(Path(sys.argv[1]))
