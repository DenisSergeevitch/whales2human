"""Decision depth for local truth sets, then bounds under shared edit cost."""
from functools import cache
from itertools import product
from pathlib import Path
import runpy
import sys

api=runpy.run_path(str(Path(__file__).with_name('design.py')))
blocks,costs,panels,edges,outcome,design=(api[x] for x in
    ('blocks','costs','panels','edges','outcome','design'))


def table(group,patterns):
    pairs=edges(group)[2]
    return {p:(price,outcome(p,group,pairs)) for p,price in patterns.items()}


def engine(data):
    names=list(data)
    by_price={}
    by_target={}
    tests=[0]*max(p.bit_length() for p in names)
    for i,p in enumerate(names):
        cost,target=data[p]
        by_price[cost]=by_price.get(cost,0)|(1<<i)
        by_target[target]=by_target.get(target,0)|(1<<i)
        for j in range(p.bit_length()):
            if (p>>j)&1:
                tests[j]|=1<<i
    equal=[by_target[data[p][1]] for p in names]
    queries=tuple(sorted(set(tests)))

    def allowed(cap):
        return sum(v for k,v in by_price.items() if k<=cap)

    def depth(cap,adversary,trace=False):
        follow=allowed(adversary)
        visits=0

        @cache
        def play(state):
            nonlocal visits
            visits+=1
            if visits>2_000_000:
                raise OverflowError('decision cap')
            if not state&follow:
                return 0
            if state & ~equal[(state&-state).bit_length()-1]==0:
                return 0
            opts=set()
            for q in queries:
                a=state&q
                b=state^a
                if a and b:
                    if (a&follow).bit_count()<(b&follow).bit_count() or (
                            (a&follow).bit_count()==(b&follow).bit_count() and a<b):
                        a,b=b,a
                    opts.add((a,b))
            assert opts
            best=len(queries)+1
            for a,b in sorted(opts,key=lambda t:max(u.bit_count() for u in t)):
                v=play(a)
                if v+1<best:
                    best=min(best,1+max(v,play(b)))
                    if best==1:
                        break
            return best
        result=play(allowed(cap))
        if trace:
            print('patterns depth nodes',len(data),result,visits,flush=True)
        play.cache_clear()
        return result
    return depth


def component(group,patterns,E):
    data=table(group,patterns)
    depth=engine(data)
    upper=design(group,patterns)[0][3]
    known={(0,0):0}
    overflow=0
    for total in range(E,-1,-1):
        for a in range(total+1):
            k=E-total+a,a
            try:
                known[k]=depth(*k)
            except OverflowError:
                overflow+=1
    hi=known.get((E,E),upper)
    assert hi<=upper
    return hi,known,overflow


def aggregate(parts,E):
    upper=sum(h for h,_,_ in parts)
    lower=[]
    for total in range(E+1):
        acc={0:0}
        for _,known,_ in parts:
            tmp={}
            for partial,value in acc.items():
                for a in range(total-partial+1):
                    loc=known.get((E-total+a,a),0)
                    tmp[partial+a]=max(tmp.get(partial+a,0),value+loc)
            acc=tmp
        lower.append(acc[total])
    assert max(lower)<=upper
    return lower,upper


def main(folder,reader):
    sets={e:[] for e in range(4)}
    for date,line,a,b,ends in blocks(folder,reader):
        if not ends:
            continue
        _,options=costs(a,b,ends,3)
        for E in sets:
            for group,patterns in panels(ends,options,E):
                hi,known,overflow=component(group,patterns,E)
                sets[E].append((date,hi,known,overflow))
                if overflow or known.get((E,0))!=hi:
                    print('local gap',line,group[0],E,known.get((E,0)),hi,overflow,flush=True)
    print('E omit lower_for_each_allocation_total upper overflows')
    for E,items in sets.items():
        for omit in ['none']+sorted({d for d,*_ in items}):
            subset=[(hi,known,ov) for d,hi,known,ov in items if d!=omit]
            bounds,hi=aggregate(subset,E)
            print(E,omit,*bounds,hi,sum(ov for _,_,ov in subset),flush=True)


if __name__=='__main__':
    main(*sys.argv[1:])
