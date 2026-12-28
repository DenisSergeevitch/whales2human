"""A minimum multiset that distinguishes all different score vectors."""
from functools import cache
from itertools import combinations
from pathlib import Path
import runpy
import sys

data=runpy.run_path(str(Path(__file__).with_name('families.py')))
blocks,costs,panels,edges,outcome=(data[x] for x in ('blocks','costs','panels','edges','outcome'))


def differences(ends,patterns):
    pairs=edges(ends)[2]
    target={p:outcome(p,ends,pairs) for p in patterns}
    return {a^b for a,b in combinations(patterns,2) if target[a]!=target[b]}


def minimal(sets):
    result=[]
    for s in sorted(sets,key=lambda a:(a.bit_count(),a)):
        if not any(t&s==t for t in result):
            result.append(s)
    return result


def bits(n):
    while n:
        b=n&-n
        yield b
        n-=b


def solve(supports,required):
    """At least one copy of a bit in the next unsatisfied row is necessary."""
    rows=minimal(supports)
    assert 0 not in rows
    visits=0

    @cache
    def cover(need):
        nonlocal visits
        visits+=1
        if visits>1_000_000:
            raise OverflowError('search cap')
        i=next((j for j,x in enumerate(need) if x),None)
        if i is None:
            return ()
        options=[]
        # For this next choice a superset of the remaining coverage dominates.
        for b in bits(rows[i]):
            indices=frozenset(j for j,s in enumerate(rows) if need[j] and s&b)
            if any(indices<=u for u,c in options):
                continue
            options=[(u,c) for u,c in options if not u<indices]+[(indices,b)]
        def use(U,b):
            rest=tuple(x-int(j in U) for j,x in enumerate(need))
            return (b,)+cover(rest)
        return min((use(U,b) for U,b in options),key=lambda h:(len(h),h))

    answer=cover((required,)*len(rows))
    assert all(sum(bool(b&s) for b in answer)>=required for s in supports)
    return answer,visits


def design(group,patterns):
    direct,early,pairs=edges(group)
    cut=sum(1<<i for i,e in enumerate(pairs) if e in direct)
    context=sum(1<<i for i,e in enumerate(pairs) if e in early)
    tests=differences(group,patterns)
    variation=0
    first=next(iter(patterns))
    for p in patterns:
        variation|=p^first
    metrics=[(variation&cut).bit_count(),int(any((t&context)==0 for t in tests))]
    choices=[]
    for L in [1,3]:
        for allowed in [cut,(1<<len(pairs))-1]:
            answer,_=solve({t&allowed for t in tests},L)
            metrics.append(len(answer))
            choices.append([pairs[b.bit_length()-1] for b in answer])
    return metrics,choices


def evaluate(ends,options,E):
    if E==4:
        # Each direct edge is forced by the fresh-pair construction.
        direct,early,_=edges(ends)
        n=len(direct)
        assert len(set(direct)-set(early))>0
        return [n,1,n,n,3*n,3*n], [direct,direct,3*direct,3*direct]
    items=[design(group,p) for group,p in panels(ends,options,E)]
    row=[sum(l) for l in zip(*(v for v,a in items))]
    row[1]=int(row[1]>0)
    return row,[sum(l,[]) for l in zip(*(a for v,a in items))]


def report(folder,reader,show=False):
    stock=blocks(folder,reader)
    dates=sorted({d for d,_,_,_,_ in stock})
    totals={d:[[0]*6 for e in range(5)] for d in dates}
    minimum=0
    for d,line,a,b,ends in stock:
        base,options=costs(a,b,ends,3)
        minimum+=base
        if not ends:
            continue
        last=[0]*6
        for E in range(5):
            row,questions=evaluate(ends,options,E)
            assert all(x<=y for x,y in zip(last,row))
            v,fail,p,q,r,s=row
            assert q<=p<=v<=2*len(ends) and s<=r<=3*p and s<=3*q
            last=row
            for i,x in enumerate(row):
                totals[d][E][i]+=x
            if show:
                for name,query in zip(('direct','all','direct3','all3'),questions):
                    print(d,line,E,name,len(query),*(f'{u}-{v}' for u,v in sorted(query)))
    assert minimum==63
    if show:
        return
    print('date E varying_direct blocks_failing_UV direct all direct3 all3')
    for E in range(5):
        total=[sum(t) for t in zip(*(totals[d][E] for d in dates))]
        for d in dates:
            print(d,E,*totals[d][E])
        print('all',E,*total)
        remain=[total[3]-totals[d][E][3] for d in dates]
        print('delete_one',E,min(remain),max(remain))


if __name__=='__main__':
    report(sys.argv[1],sys.argv[2],len(sys.argv)>3)
