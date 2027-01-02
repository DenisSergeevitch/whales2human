"""Finish one component at a time. Debit edits its answers already require."""
from functools import cache
from pathlib import Path
import runpy
import sys

seq=runpy.run_path(str(Path(__file__).with_name('sequential.py')))
blocks,costs,panels,table=(seq[k] for k in ['blocks','costs','panels','table'])


@cache
def best(rows,credits):
    """Minimize worst depth minus savings on subsequent components."""
    by_cost=[0]*len(credits)
    by_target={}
    for i,(pattern,p,t) in enumerate(rows):
        by_cost[p]|=1<<i
        by_target[t]=by_target.get(t,0)|(1<<i)
    all_bits=(1<<len(rows))-1
    questions=[]
    for b in range(max(z for z,p,t in rows).bit_length()):
        q=sum(1<<j for j,(z,p,t) in enumerate(rows) if (z>>b)&1)
        questions.append(min(q,all_bits^q))
    tests=sorted(set(questions)-{0})
    tags=[by_target[t] for z,p,t in rows]
    nodes=0

    def savings(S):
        return next(v for m,v in zip(by_cost,credits) if m&S)

    @cache
    def can(S,d):
        nonlocal nodes
        nodes+=1
        if nodes>2_000_000:
            raise OverflowError('tree cap')
        slack=d+savings(S)
        if slack<0:
            return False
        if slack>=len(tests) or S&~tags[(S&-S).bit_length()-1]==0:
            return True
        if not slack:
            return False
        # Different targets at the current minimum credit need different
        # leaves of depth at most slack, so their number is bounded.
        if slack<10:
            count=0
            for m in by_target.values():
                part=S&m
                if part and savings(part)==slack-d:
                    count+=1
                    if count>(1<<slack):
                        return False
        opts=set()
        for q in tests:
            yes=q&S
            no=yes^S
            if yes and no:
                opts.add((min(yes,no),max(yes,no)))
        if slack>=len(opts):
            return True
        for x,y in sorted(opts,key=lambda t:(max(t[0].bit_count(),t[1].bit_count()),t[0])):
            if (savings(x),-x.bit_count())>(savings(y),-y.bit_count()):
                x,y=y,x
            if can(x,d-1) and can(y,d-1):
                return True
        return False

    try:
        return next(d for d in range(len(tests)+1) if can(all_bits,d))
    finally:
        can.cache_clear()


def extend(dataset,rest):
    result=[]
    for c,tail in enumerate(rest):
        rows=tuple(sorted((m,p,t) for m,(p,t) in dataset.items() if p<=c))
        size=max(m.bit_length() for m,p,t in rows)
        credits=tuple(min(size,tail-rest[c-p]) for p in range(c+1))
        result.append(tail+best(rows,credits))
    # Any strategy for a larger allowance also covers a smaller one.
    return [min(result[i:]) for i in range(len(result))]


def bound(items,E,reserve=False):
    # Start with the last component while building the continuation.
    rest=[0]*(E+1)
    def priority(item):
        key,_=item
        if reserve:
            return key[0]!=3507, key[0]==3537, key
        return key[0] in (2163,3537), key
    for key,d in sorted(items,key=priority):
        rest=extend(d,rest)
    return rest


def run(folder,reader):
    groups={e:[] for e in range(4)}
    for date,line,a,b,ends in blocks(folder,reader):
        if not ends:
            continue
        _,options=costs(a,b,ends,3)
        for E in groups:
            for g,P in panels(ends,options,E):
                groups[E].append(((line,g[0],date),table(g,P)))
    for E,G in groups.items():
        for omit in ['none','sw090']:
            tasks=[(key,d) for key,d in G if key[-1]!=omit]
            print(E,omit,*bound(tasks,E),flush=True)
            if E==2 and omit=='sw090':
                print(E,'sw090-reserve',*bound(tasks,E,True),flush=True)


if __name__=='__main__':
    run(*sys.argv[1:])
